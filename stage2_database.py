#!/usr/bin/env python3
"""
stage2_database.py — Build ChromaDB vector database from transcripts + generate local embeddings

Usage:
    python stage2_database.py

Notes:
    - Requires Ollama running with 'nomic-embed-text' model
      If not available: ollama pull nomic-embed-text && ollama serve
    - First run processes all transcripts (15-25 minutes for 2 channels)
    - Subsequent runs only add new videos (idempotent, fast ~1 minute per new video)
    - RTX 3080 GPU processes ~30-50 chunks/minute
"""

import sys
import os
sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
sys.stderr.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
os.environ['PYTHONUNBUFFERED'] = '1'

import json
import re
import time
import threading
import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from tqdm import tqdm

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.embeddings import OllamaEmbeddings
    from langchain.vectorstores import Chroma
except ImportError:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.embeddings import OllamaEmbeddings
    from langchain_community.vectorstores import Chroma

import chromadb

# ── Paths & constants ────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
TRANSCRIPTS_DIR = BASE_DIR / 'transcripts'
LOGS_DIR        = BASE_DIR / 'logs'
ERRORS_DIR      = LOGS_DIR / 'errors'
DATABASE_DIR    = BASE_DIR / 'database'

CHUNK_SIZE      = 500
CHUNK_OVERLAP   = 50
EMBED_MODEL     = 'nomic-embed-text'
HEARTBEAT_INTERVAL = 10
TOTAL_STEPS     = 5

TODAY = datetime.date.today().isoformat()
_log_lines   = []
_error_lines = []


# ── Logging ──────────────────────────────────────────────────────────────────

def log(msg, error=False):
    print(msg, flush=True)
    _log_lines.append(msg)
    if error:
        _error_lines.append(msg)


def write_logs():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ERRORS_DIR.mkdir(parents=True, exist_ok=True)
    stem = f'stage2_{TODAY}'
    (LOGS_DIR / f'{stem}.log').write_text('\n'.join(_log_lines), encoding='utf-8')
    print(f'\n  📄 Log: logs/{stem}.log', flush=True)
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
            print(f'  ⏳ Still working... ({elapsed}s elapsed)', flush=True)


# ── Transcript parsing ───────────────────────────────────────────────────────

def parse_transcript_header(file_path):
    """
    Extract metadata from transcript header (first 2 lines).
    Format:
      # Video Title
      # https://www.youtube.com/watch?v=VIDEO_ID
    Returns: (video_title, video_id) or (None, None) if parse fails
    """
    try:
        lines = file_path.read_text(encoding='utf-8', errors='replace').splitlines()
        if len(lines) < 2:
            return None, None

        title_line = lines[0].strip()
        url_line = lines[1].strip()

        title = title_line.replace('# ', '').strip() if title_line.startswith('#') else None

        video_id = None
        if 'youtube.com/watch?v=' in url_line:
            match = re.search(r'v=([a-zA-Z0-9_-]{11})', url_line)
            if match:
                video_id = match.group(1)

        return title, video_id
    except Exception:
        return None, None


def load_transcript_text(file_path):
    """Load full transcript text, skipping header."""
    try:
        lines = file_path.read_text(encoding='utf-8', errors='replace').splitlines()
        if len(lines) > 3:
            return '\n'.join(lines[3:])
        return ''
    except Exception:
        return ''


# ── ChromaDB management ──────────────────────────────────────────────────────

def get_chroma_client():
    """Get or create persistent ChromaDB client."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(DATABASE_DIR))


def get_processed_video_ids(client):
    """Get set of already-processed video IDs from ChromaDB."""
    try:
        collection = client.get_or_create_collection('transcripts')
        metadata = collection.get(include=['metadatas'])
        if metadata and metadata.get('metadatas'):
            return {m.get('video_id') for m in metadata['metadatas'] if m.get('video_id')}
    except Exception:
        pass
    return set()


def chunk_transcript(text, metadata_base):
    """
    Split transcript into chunks and return list of (chunk_text, chunk_metadata) tuples.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=['\n\n', '\n', ' ', '']
    )

    chunks = splitter.split_text(text)

    chunked_data = []
    for i, chunk in enumerate(chunks):
        metadata = metadata_base.copy()
        metadata['chunk_index'] = i
        metadata['chunk_count'] = len(chunks)
        chunked_data.append((chunk, metadata))

    return chunked_data


def add_chunks_to_chromadb(client, chunked_data, embeddings_model):
    """Add chunks with embeddings to ChromaDB using batch embedding + parallel processing for GPU optimization."""
    if not chunked_data:
        return 0

    collection = client.get_or_create_collection('transcripts')

    BATCH_SIZE = 64
    MAX_WORKERS = 12
    total_batches = (len(chunked_data) + BATCH_SIZE - 1) // BATCH_SIZE

    def embed_batch(batch_idx):
        """Embed a single batch. Returns (embeddings, chunk_data, batch_start, batch_end)."""
        batch_end = min(batch_idx + BATCH_SIZE, len(chunked_data))
        batch_chunk_data = chunked_data[batch_idx:batch_end]
        batch_texts = [chunk_text for chunk_text, _ in batch_chunk_data]

        try:
            batch_start_time = time.time()
            batch_embeddings = embeddings_model.embed_documents(batch_texts)
            elapsed = time.time() - batch_start_time
            chunks_per_sec = len(batch_texts) / elapsed if elapsed > 0 else 0
            print(f'  ⏱️  Batch {len(batch_texts)} chunks: {elapsed:.2f}s ({chunks_per_sec:.1f} chunks/sec)', flush=True)
            return batch_embeddings, batch_chunk_data, batch_idx, batch_end
        except Exception as e:
            log(f'    ⚠️  Batch embedding failed: {e}', error=True)
            return None, None, batch_idx, batch_end

    ids = []
    documents = []
    metadatas = []
    embeddings_list = []
    processed_batches = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        for batch_idx in range(0, len(chunked_data), BATCH_SIZE):
            future = executor.submit(embed_batch, batch_idx)
            futures[future] = batch_idx

        for future in as_completed(futures):
            batch_embeddings, batch_chunk_data, batch_idx, batch_end = future.result()

            if batch_embeddings is None:
                processed_batches += 1
                continue

            for j, (chunk_text, metadata) in enumerate(batch_chunk_data):
                chunk_id = f"{metadata['video_id']}_chunk_{metadata['chunk_index']}"
                ids.append(chunk_id)
                documents.append(chunk_text)
                metadatas.append(metadata)
                embeddings_list.append(batch_embeddings[j])

            processed_batches += 1
            progress = batch_end
            print(f'  ⏳ Embedded {progress}/{len(chunked_data)} chunks ({processed_batches}/{total_batches})', flush=True)

    if ids:
        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings_list
        )

    return len(ids)


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print()
    print('=' * 62)
    print('  Mentor AI — Stage 2 Database Builder')
    print(f'  {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 62)
    print()

    # Step 1: Scan transcript files
    log(f'[1/{TOTAL_STEPS}] Scanning transcript files...')
    if not TRANSCRIPTS_DIR.exists():
        log(f'  ❌ {TRANSCRIPTS_DIR} not found', error=True)
        write_logs()
        sys.exit(1)

    transcript_files = list(TRANSCRIPTS_DIR.glob('*/*.txt'))
    if not transcript_files:
        log(f'  ❌ No transcript files found in {TRANSCRIPTS_DIR}', error=True)
        write_logs()
        sys.exit(1)

    log(f'  ✅ Found {len(transcript_files)} transcript files')
    print()

    # Step 2: Check for already-processed videos (incremental)
    log(f'[2/{TOTAL_STEPS}] Checking ChromaDB for already-processed videos...')
    hb = Heartbeat('connecting to ChromaDB').start()
    try:
        client = get_chroma_client()
        processed_ids = get_processed_video_ids(client)
    except Exception as e:
        hb.stop()
        log(f'  ❌ ChromaDB error: {e}', error=True)
        write_logs()
        sys.exit(1)
    hb.stop()

    log(f'  ✅ Database has {len(processed_ids)} videos already processed')

    videos_to_process = []
    for fpath in transcript_files:
        title, vid_id = parse_transcript_header(fpath)
        if vid_id and vid_id not in processed_ids:
            videos_to_process.append((fpath, title, vid_id))

    log(f'  📹 {len(videos_to_process)} new videos to process')

    if not videos_to_process:
        log('  ✅ Everything is up to date!')
        write_logs()
        return

    print()

    # Step 3: Initialize embedding model
    log(f'[3/{TOTAL_STEPS}] Loading embedding model ({EMBED_MODEL})...')
    try:
        embeddings = OllamaEmbeddings(
            model=EMBED_MODEL,
            base_url='http://localhost:11434'
        )
        test_emb = embeddings.embed_query('test')
        if not test_emb or len(test_emb) == 0:
            raise ValueError('Embedding returned empty vector')
    except Exception as e:
        log(f'  ❌ Ollama connection failed: {e}', error=True)
        log(f'  💡 Make sure Ollama is running: ollama serve', error=True)
        log(f'  💡 Then pull the model: ollama pull {EMBED_MODEL}', error=True)
        write_logs()
        sys.exit(1)

    log(f'  ✅ Connected to Ollama ({EMBED_MODEL})')
    print()

    # Step 4: Process transcripts
    log(f'[4/{TOTAL_STEPS}] Chunking and embedding transcripts...')
    print()

    total_chunks_added = 0
    total_videos_processed = 0
    failed_videos = 0

    bar_fmt = '{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
    with tqdm(total=len(videos_to_process), unit='vid', ncols=72, bar_format=bar_fmt) as pbar:
        for fpath, title, vid_id in videos_to_process:
            try:
                channel_name = fpath.parent.name

                text = load_transcript_text(fpath)
                if not text.strip():
                    pbar.set_postfix_str('skip:empty')
                    pbar.update(1)
                    continue

                metadata_base = {
                    'channel': channel_name,
                    'video_id': vid_id,
                    'video_title': title or 'Unknown',
                    'youtube_url': f'https://www.youtube.com/watch?v={vid_id}',
                    'file_path': str(fpath)
                }

                chunked_data = chunk_transcript(text, metadata_base)
                chunks_added = add_chunks_to_chromadb(client, chunked_data, embeddings)

                total_chunks_added += chunks_added
                total_videos_processed += 1

                label = (title[:25] + '..') if title and len(title) > 27 else title
                pbar.set_postfix_str(f'✓ {chunks_added} chunks')

            except Exception as e:
                failed_videos += 1
                log(f'\n  ERROR on {vid_id}: {e}', error=True)
                pbar.set_postfix_str('ERROR')
            finally:
                pbar.update(1)

    print()

    # Step 5: Summary and logs
    log(f'\n[5/{TOTAL_STEPS}] Finalizing database...')

    try:
        collection = client.get_or_create_collection('transcripts')
        total_chunks_in_db = collection.count()
    except Exception:
        total_chunks_in_db = total_chunks_added

    log('  ✅ Database saved to database/')

    print()
    print('=' * 62)
    log(f'  ✅ Stage 2 Complete')
    print('=' * 62)
    log(f'  📺 New videos processed : {total_videos_processed}')
    log(f'  📦 Chunks added         : {total_chunks_added}')
    log(f'  💾 Total chunks in DB   : {total_chunks_in_db}')
    log(f'  📁 Database location    : database/')
    if failed_videos:
        log(f'  ❌ Failed              : {failed_videos}', error=True)
    print('=' * 62)
    print()

    write_logs()


if __name__ == '__main__':
    main()
