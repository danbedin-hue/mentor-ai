import os
from pathlib import Path
from dotenv import load_dotenv

# Load secrets from .env file (create this file yourself — never commit it)
load_dotenv()

# ── API Keys ──────────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ── Models ────────────────────────────────────────────────────────────────────
OLLAMA_MODEL  = "mistral"           # Local LLM — free, runs on RTX 3080
EMBED_MODEL   = "nomic-embed-text"  # Local embeddings — free, runs on RTX 3080
CLAUDE_MODEL  = "claude-sonnet-4-20250514"  # Claude API — used only for fact-check + quiz verify

# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE    = 500   # words per chunk
CHUNK_OVERLAP = 50    # word overlap between chunks

# ── Search ────────────────────────────────────────────────────────────────────
TOP_K_RESULTS = 5     # how many transcript chunks to retrieve per query

# ── Video filter ──────────────────────────────────────────────────────────────
MIN_VIDEO_DURATION_SECONDS = 300   # skip videos shorter than 5 minutes

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR         = Path(__file__).parent
TRANSCRIPTS_DIR  = BASE_DIR / "transcripts"
DATABASE_DIR     = BASE_DIR / "database"
LOGS_DIR         = BASE_DIR / "logs"
ERRORS_DIR       = LOGS_DIR / "errors"
UPDATER_LOGS_DIR = LOGS_DIR / "updater"
REGISTRY_FILE    = BASE_DIR / "channel_registry.json"

# ── Auto-updater schedule ─────────────────────────────────────────────────────
UPDATER_SCHEDULE_TIME = "06:00"   # daily run time (24-hour format)
