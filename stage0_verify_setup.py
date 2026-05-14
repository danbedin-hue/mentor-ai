import sys
import os
import datetime
from pathlib import Path

# Force UTF-8 output so emoji print correctly on Windows
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

print()
print("=" * 55)
print("  Mentor AI — Stage 0 Verification")
print(f"  {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 55)
print()

BASE_DIR = Path(__file__).parent
LOGS_DIR = BASE_DIR / "logs"
ERRORS_DIR = LOGS_DIR / "errors"
ERRORS_DIR.mkdir(parents=True, exist_ok=True)

log_path   = LOGS_DIR / f"stage0_{datetime.date.today()}.log"
error_path = ERRORS_DIR / f"stage0_{datetime.date.today()}.log"

log_lines   = []
error_lines = []

def log(msg):
    print(msg)
    log_lines.append(msg)

def log_error(msg):
    print(msg)
    log_lines.append(msg)
    error_lines.append(msg)

# ── 1. Library checks ────────────────────────────────────────────────────────

LIBRARIES = [
    ("yt_dlp",                  "yt-dlp"),
    ("youtube_transcript_api",  "youtube-transcript-api"),
    ("requests",                "requests"),
    ("tqdm",                    "tqdm"),
    ("chromadb",                "chromadb"),
    ("langchain",               "langchain"),
    ("langchain_community",     "langchain-community"),
    ("ollama",                  "ollama"),
    ("anthropic",               "anthropic"),
    ("streamlit",               "streamlit"),
    ("dotenv",                  "python-dotenv"),
]

log(f"[1/{len(LIBRARIES) + 3}] Checking Python version...")
version = sys.version_info
if version.major == 3 and version.minor >= 9:
    log(f"  ✅ Python {version.major}.{version.minor}.{version.micro}")
else:
    log_error(f"  ❌ Python {version.major}.{version.minor} — need 3.9 or higher")

passed = 0
failed = 0
for i, (import_name, display_name) in enumerate(LIBRARIES, start=2):
    log(f"[{i}/{len(LIBRARIES) + 3}] Checking {display_name}...")
    try:
        __import__(import_name)
        log(f"  ✅ {display_name}")
        passed += 1
    except ImportError as e:
        log_error(f"  ❌ {display_name} — {e}")
        failed += 1

# ── 2. Folder checks ─────────────────────────────────────────────────────────

log(f"[{len(LIBRARIES) + 2}/{len(LIBRARIES) + 3}] Checking folders...")
required_folders = [
    BASE_DIR / "transcripts",
    BASE_DIR / "database",
    BASE_DIR / "logs",
    BASE_DIR / "logs" / "errors",
    BASE_DIR / "logs" / "updater",
]
folders_ok = True
for folder in required_folders:
    if folder.exists():
        log(f"  ✅ {folder.relative_to(BASE_DIR)}")
    else:
        log_error(f"  ❌ Missing folder: {folder.relative_to(BASE_DIR)}")
        folders_ok = False

# ── 3. Ollama check (optional) ───────────────────────────────────────────────

log(f"[{len(LIBRARIES) + 3}/{len(LIBRARIES) + 3}] Checking Ollama (local LLM)...")
try:
    import requests as req
    r = req.get("http://localhost:11434", timeout=3)
    log("  ✅ Ollama is running and reachable")
except Exception:
    log("  ⚠️  Ollama not running — that's OK for now, needed in Stage 3")

# ── Summary ───────────────────────────────────────────────────────────────────

print()
print("=" * 55)
if failed == 0 and folders_ok:
    log("  ✅ ALL CHECKS PASSED — Stage 0 environment is ready!")
else:
    log(f"  ⚠️  {failed} library check(s) failed — see errors log")
print("=" * 55)
print()

# ── Write logs ────────────────────────────────────────────────────────────────

log_path.write_text("\n".join(log_lines), encoding="utf-8")
print(f"  Log written to: logs/stage0_{datetime.date.today()}.log")

if error_lines:
    error_path.write_text("\n".join(error_lines), encoding="utf-8")
    print(f"  Errors written to: logs/errors/stage0_{datetime.date.today()}.log")

print()
