#!/usr/bin/env python3
"""
stage1_5_updater.py — Daily auto-updater: check channels for new videos + process them incrementally

Usage:
    python stage1_5_updater.py                 # check all registered channels
    python stage1_5_updater.py --channel-url https://www.youtube.com/@YourChannel  # update one channel

Notes:
    - Run with VPN active to avoid YouTube IP blocks
    - Reads channel_registry.json to get all tracked channels
    - Checks each channel for videos uploaded since last_checked date
    - Skips any video already in the database
    - For new videos > 5 minutes: downloads transcript, removes sponsors, saves to /transcripts/
    - Updates registry with new last-checked date when done
"""

import sys
import os
sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
sys.stderr.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
os.environ['PYTHONUNBUFFERED'] = '1'

import argparse
import json
import re
import time
import threading
import datetime
import shutil
import subprocess
from pathlib import Path

import requests
from tqdm import tqdm

# ── Progress tracking ────────────────────────────────────────────────────────

def load_progress(slug):
    """Load set of already-downloaded video IDs from progress file."""
    PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
    path = PROGRESS_DIR / f'completed_{slug}.json'
    if path.exists():
        try:
            return set(json.loads(path.read_text(encoding='utf-8')))
        except Exception:
            pass
    return set()


def save_progress(slug, completed_ids):
    """Save completed video IDs so interrupted runs can resume."""
    path = PROGRESS_DIR / f'completed_{slug}.json'
    path.write_text(json.dumps(list(completed_ids)), encoding='utf-8')

# ── Paths & constants ────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
TRANSCRIPTS_DIR = BASE_DIR / 'transcripts'
LOGS_DIR        = BASE_DIR / 'logs'
UPDATER_LOGS    = LOGS_DIR / 'updater'
ERRORS_DIR      = LOGS_DIR / 'errors'
VTT_CACHE_DIR   = BASE_DIR / 'var' / 'vtt_cache'
PROGRESS_DIR    = BASE_DIR / 'var' / 'progress'
REGISTRY_FILE   = BASE_DIR / 'channel_registry.json'
COOKIES_FILE    = BASE_DIR / 'cookies.txt'

MIN_DURATION_SEC   = 300    # skip videos shorter than 5 minutes
REQUEST_DELAY      = 1.5    # seconds between downloads
SPONSORBLOCK_API   = 'https://sponsor.ajay.app/api/skipSegments'
SPONSORBLOCK_CATS  = {'sponsor', 'selfpromo'}
HEARTBEAT_INTERVAL = 10

TODAY = datetime.date.today().isoformat()
_log_lines   = []
_error_lines = []


# ── Logging ──────────────────────────────────────────────────────────────────

def log(msg, error=False):
    print(msg, flush=True)
    _log_lines.append(msg)
    if error:
        _error_lines.append(msg)


def write_logs(stem_prefix):
    UPDATER_LOGS.mkdir(parents=True, exist_ok=True)
    ERRORS_DIR.mkdir(parents=True, exist_ok=True)
    stem = f'{stem_prefix}_{TODAY}'
    (UPDATER_LOGS / f'{stem}.log').write_text('\n'.join(_log_lines), encoding='utf-8')
    print(f'\n  📄 Log: logs/updater/{stem}.log', flush=True)
    if _error_lines:
        (ERRORS_DIR / f'{stem}.log').write_text('\n'.join(_error_lines), encoding='utf-8')
        print(f'  ⚠️  Errors: logs/errors/{stem}.log', flush=True)


# ── Heartbeat ────────────────────────────────────────────────────────────────

class Heartbeat:
    def __init__(self, label):
        self._label      = label
        self._stop       = threading.Event()
        self._t          = threading.Thread(target=self._run, daemon=True)
        self._start_time = time.time()

    def start(self):
        self._t.start()
        return self

    def stop(self):
        self._stop.set()
        self._t.join(timeout=1)

    def _run(self):
        while not self._stop.wait(HEARTBEAT_INTERVAL):
            elapsed = int(time.time() - self._start_time)
            print(f'  ⏳ Still working... {self._label} ({elapsed}s elapsed)', flush=True)


# ── yt-dlp helpers ──────────────────────────────────────────────────────────

def _run_yt(args, use_cookies=False):
    """Run yt-dlp. use_cookies=True only for video list fetch."""
    cookies = ['--cookies', str(COOKIES_FILE)] if (use_cookies and COOKIES_FILE.exists()) else []
    return subprocess.run(
        [sys.executable, '-m', 'yt_dlp'] + cookies + args,
        capture_output=True, text=True, encoding='utf-8', errors='replace'
    )


def fetch_new_videos(url, since_date=None):
    """
    Fetch all videos from channel, filter to > MIN_DURATION_SEC, optionally by date.
    Returns list of {id, title, duration, upload_date}.
    """
    target = url.rstrip('/') + '/videos'
    r = _run_yt(['--flat-playlist',
                 '--print', '%(id)s\t%(title)s\t%(duration)s\t%(upload_date)s',
                 '--no-warnings', '--quiet', target], use_cookies=True)
    videos = []
    for line in r.stdout.splitlines():
        parts = line.strip().split('\t')
        if len(parts) < 4:
            continue
        vid_id, title, dur_raw, upload_date = parts[0], parts[1], parts[2], parts[3]
        try:
            duration = int(float(dur_raw))
        except (ValueError, TypeError):
            duration = 0
        if duration >= MIN_DURATION_SEC:
            if since_date is None or upload_date >= since_date:
                videos.append({
                    'id': vid_id,
                    'title': title,
                    'duration': duration,
                    'upload_date': upload_date
                })
    return videos


def fetch_channel_name(first_video_id):
    """Get channel display name from a single video's metadata."""
    r = _run_yt(['--no-playlist', '--skip-download', '--print', 'uploader',
                 '--no-warnings', '--quiet',
                 f'https://www.youtube.com/watch?v={first_video_id}'])
    lines = [l.strip() for l in r.stdout.splitlines()
             if l.strip() and l.strip().upper() != 'NA']
    return lines[0] if lines else None


def slug_from_url(url):
    part = url.rstrip('/').split('/')[-1]
    return re.sub(r'[^a-zA-Z0-9_-]', '_', part) or 'unknown_channel'


# ── VTT parsing ─────────────────────────────────────────────────────────────

_CUE_RE = re.compile(
    r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s*-->\s*\d{1,2}:\d{2}:\d{2}\.\d{3}[^\n]*\n'
    r'((?:.+\n?)+?)(?=\n\n|\Z)',
    re.MULTILINE,
)


def _ts_to_sec(ts):
    p = ts.strip().split(':')
    return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 \
           else int(p[0]) * 60 + float(p[1])


def _fmt_ts(sec):
    s = int(sec)
    h, m, s = s // 3600, (s % 3600) // 60, s % 60
    return f'[{h:02d}:{m:02d}:{s:02d}]' if h else f'[{m:02d}:{s:02d}]'


def _clean_text(txt):
    txt = re.sub(r'<\d{1,2}:\d{2}:\d{2}\.\d{3}>', '', txt)
    txt = re.sub(r'<[^>]+>', '', txt)
    return ' '.join(
        txt.replace('&amp;', '&').replace('&#39;', "'")
           .replace('&nbsp;', ' ').replace('&quot;', '"').split()
    )


def vtt_to_text(vtt_path, video_id, title):
    """Parse a VTT subtitle file into a clean timestamped transcript."""
    raw  = vtt_path.read_text(encoding='utf-8', errors='replace')
    cues = [(_ts_to_sec(m.group(1)), _clean_text(m.group(2)))
            for m in _CUE_RE.finditer(raw) if _clean_text(m.group(2))]
    if not cues:
        return None

    deduped, prev = [], []
    for sec, txt in cues:
        words = txt.split()
        overlap = next((i for i in range(min(len(prev), len(words)), 0, -1)
                        if prev[-i:] == words[:i]), 0)
        if words[overlap:]:
            deduped.append((sec, ' '.join(words[overlap:])))
        prev = words

    segs, seg_start, seg_words = [], (deduped[0][0] if deduped else 0), []
    for sec, txt in deduped:
        if seg_words and sec - seg_start >= 30:
            segs.append((seg_start, ' '.join(seg_words)))
            seg_start, seg_words = sec, []
        seg_words.extend(txt.split())
    if seg_words:
        segs.append((seg_start, ' '.join(seg_words)))

    lines = [f'# {title}', f'# https://www.youtube.com/watch?v={video_id}', '']
    lines += [f'{_fmt_ts(s)} {t}' for s, t in segs]
    return '\n'.join(lines)


# ── SponsorBlock ─────────────────────────────────────────────────────────────

_TS_LINE_RE = re.compile(r'^\[(\d{2}):(\d{2}):(\d{2})\]|^\[(\d{2}):(\d{2})\]')


def get_sponsor_segments(video_id):
    try:
        r = requests.get(
            SPONSORBLOCK_API,
            params={'videoID': video_id,
                    'categories': json.dumps(list(SPONSORBLOCK_CATS))},
            timeout=5
        )
        if r.status_code == 200:
            return [(int(seg['segment'][0]), int(seg['segment'][1]))
                    for seg in r.json()
                    if seg.get('category') in SPONSORBLOCK_CATS]
    except Exception:
        pass
    return []


def remove_sponsor_segments(text, segments):
    if not segments:
        return text, 0

    def line_sec(line):
        m = _TS_LINE_RE.match(line)
        if not m:
            return None
        if m.group(1) is not None:
            return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
        return int(m.group(4)) * 60 + int(m.group(5))

    kept, removed = [], 0
    for line in text.splitlines():
        sec = line_sec(line)
        if sec is not None and any(s <= sec < e for s, e in segments):
            removed += 1
        else:
            kept.append(line)
    return '\n'.join(kept), removed


# ── Per-video worker ────────────────────────────────────────────────────────

def _safe_filename(name):
    return re.sub(r'[\\/:*?"<>|]', '', name).strip()[:120]


def process_video(video, vtt_dir, out_dir):
    """
    Download + parse + sponsor-clean transcript for one video via yt-dlp.
    Returns (success, sponsor_count_or_reason, title_or_None)
    """
    vid_id = video['id']
    title  = _safe_filename(video['title']) or vid_id

    result = _run_yt([
        '--write-auto-subs', '--skip-download',
        '--sub-lang', 'en', '--sub-format', 'vtt',
        '--no-playlist', '--no-warnings', '--quiet',
        '-o', str(vtt_dir / '%(title)s [%(id)s].%(ext)s'),
        f'https://www.youtube.com/watch?v={vid_id}'
    ])

    vtts = list(vtt_dir.glob(f'*{vid_id}*.vtt'))

    if not vtts:
        combined = (result.stdout or '') + (result.stderr or '')
        if 'does not pass filter' in combined or 'Filtered' in combined:
            return False, 'too_short', None
        if any(x in combined for x in ['Private video', 'not available', 'Sign in',
                                        'been removed', 'Forbidden', 'members-only',
                                        'rate-limited', '429']):
            return False, 'unavailable', None
        return False, 'no_captions', None

    vtt_path = vtts[0]
    text     = vtt_to_text(vtt_path, vid_id, title)
    try:
        vtt_path.unlink()
    except Exception:
        pass

    if not text:
        return False, 'no_captions', None

    segments            = get_sponsor_segments(vid_id)
    text, sponsor_count = remove_sponsor_segments(text, segments)

    (out_dir / f'{title}.txt').write_text(text, encoding='utf-8')
    return True, sponsor_count, title


# ── Channel registry ────────────────────────────────────────────────────────

def load_registry():
    """Load channel_registry.json."""
    if REGISTRY_FILE.exists():
        try:
            return json.loads(REGISTRY_FILE.read_text(encoding='utf-8'))
        except Exception:
            pass
    return {'channels': []}


def save_registry(registry):
    """Save channel_registry.json."""
    REGISTRY_FILE.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False), encoding='utf-8'
    )


def update_channel_in_registry(registry, url, last_video_id, last_checked_date):
    """Update a channel entry with new last_video_id and last_checked date."""
    for channel in registry.get('channels', []):
        if channel.get('url') == url:
            channel['last_video_id'] = last_video_id or channel.get('last_video_id', '')
            channel['last_checked'] = last_checked_date
            break


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Mentor AI Stage 1.5 — auto-updater for registered channels',
        epilog='Tip: Run with VPN active to avoid YouTube IP blocks'
    )
    parser.add_argument('--channel-url', help='Optional: update only this channel URL (default: all)')
    args = parser.parse_args()

    print()
    print('=' * 62)
    print('  Mentor AI — Stage 1.5 Auto-Updater')
    print(f'  {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 62)
    print()

    if COOKIES_FILE.exists():
        log('  🍪 cookies.txt found (used for video list fetch only)')
    else:
        log('  ⚠️  No cookies.txt — run with VPN to avoid rate limits')
    log('  💡 Tip: keep VPN active during the full run')
    print()

    # Load registry
    registry = load_registry()
    if not registry.get('channels'):
        log('  ❌ No channels found in channel_registry.json', error=True)
        write_logs('updater')
        sys.exit(1)

    # Filter channels to update
    if args.channel_url:
        channels_to_update = [
            c for c in registry['channels']
            if c.get('url') == args.channel_url
        ]
        if not channels_to_update:
            log(f'  ❌ Channel {args.channel_url} not found in registry', error=True)
            write_logs('updater')
            sys.exit(1)
    else:
        channels_to_update = registry['channels']

    log(f'  📋 Checking {len(channels_to_update)} channel(s) for updates...')
    print()

    total_new_videos = 0
    total_sponsor_segments = 0
    channels_with_updates = 0
    channels_up_to_date = 0

    for channel in channels_to_update:
        url = channel.get('url')
        last_checked = channel.get('last_checked')
        channel_name = channel.get('name', slug_from_url(url))
        channel_slug = re.sub(r'[\\/:*?"<>|]', '_', channel_name).strip()

        log(f'\n[Channel] {channel_name}')
        log(f'  Last checked: {last_checked}')

        hb = Heartbeat('fetching video list').start()
        new_videos = fetch_new_videos(url, since_date=last_checked)
        hb.stop()

        if not new_videos:
            log(f'  ✅ No new videos since {last_checked}')
            channels_up_to_date += 1
            continue

        log(f'  📹 Found {len(new_videos)} new videos')

        out_dir = TRANSCRIPTS_DIR / channel_slug
        vtt_dir = VTT_CACHE_DIR / channel_slug
        out_dir.mkdir(parents=True, exist_ok=True)
        vtt_dir.mkdir(parents=True, exist_ok=True)

        # Check which videos are already downloaded
        completed_ids = load_progress(channel_slug)
        existing_titles = {f.stem[:80] for f in out_dir.glob('*.txt')}
        to_do = [
            v for v in new_videos
            if v['id'] not in completed_ids
            and _safe_filename(v['title'])[:80] not in existing_titles
        ]
        skipped_existing = len(new_videos) - len(to_do)

        if skipped_existing:
            log(f'  ⏭  {skipped_existing} already downloaded, {len(to_do)} new to process')

        if not to_do:
            channels_up_to_date += 1
            shutil.rmtree(vtt_dir, ignore_errors=True)
            update_channel_in_registry(registry, url, channel.get('last_video_id'), TODAY)
            save_registry(registry)
            continue

        channels_with_updates += 1
        ok              = 0
        skipped_short   = 0
        skipped_unavail = 0
        skipped_nocaps  = 0
        skipped_error   = 0
        sponsor_total   = 0
        last_video_id   = channel.get('last_video_id')

        bar_fmt = '{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
        with tqdm(total=len(to_do), unit='vid', ncols=72, bar_format=bar_fmt) as pbar:
            for video in to_do:
                try:
                    success, result, info = process_video(video, vtt_dir, out_dir)
                    if success:
                        ok            += 1
                        sponsor_total += result
                        last_video_id  = video['id']
                        completed_ids.add(video['id'])
                        save_progress(channel_slug, completed_ids)
                        label = (info[:28] + '..') if info and len(info) > 30 else info
                        pbar.set_postfix_str(f'OK {label}')
                    else:
                        if result == 'too_short':     skipped_short   += 1
                        elif result == 'unavailable': skipped_unavail += 1
                        else:                         skipped_nocaps  += 1
                        pbar.set_postfix_str(f'skip:{result}')
                except Exception as exc:
                    skipped_error += 1
                    log(f'\n  ERROR on {video["id"]}: {exc}', error=True)
                    pbar.set_postfix_str('error')
                finally:
                    pbar.update(1)
                    time.sleep(REQUEST_DELAY)

        shutil.rmtree(vtt_dir, ignore_errors=True)

        log(f'  ✅ Processed {ok} new videos, removed {sponsor_total} sponsor segments')
        if skipped_nocaps:
            log(f'  ⏭  {skipped_nocaps} skipped (no captions)')
        if skipped_unavail:
            log(f'  ⏭  {skipped_unavail} skipped (unavailable/blocked)')
        if skipped_error:
            log(f'  ❌ {skipped_error} failed with errors', error=True)

        total_new_videos += ok
        total_sponsor_segments += sponsor_total

        # Update registry
        update_channel_in_registry(registry, url, last_video_id, TODAY)

    save_registry(registry)

    # Summary
    print()
    print('=' * 62)
    if total_new_videos > 0:
        log(f'  ✅ {total_new_videos} new videos added')
        log(f'  🚫 {total_sponsor_segments} sponsor segments removed')
        log(f'  ✅ {channels_with_updates} channel(s) updated')
    else:
        log(f'  ℹ️  No new videos found')

    if channels_up_to_date > 0:
        log(f'  ℹ️  {channels_up_to_date} channel(s) already up to date')
    print('=' * 62)
    print()

    write_logs('updater')


if __name__ == '__main__':
    main()
