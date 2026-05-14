"""
MENTOR AI — STAGE READINESS CHECK
Run this before starting each individual stage.

USAGE:
  python tests/check_stage.py 0      <- before Stage 0
  python tests/check_stage.py 1      <- before Stage 1
  python tests/check_stage.py 1.5    <- before Stage 1.5
  python tests/check_stage.py 2      <- before Stage 2
  python tests/check_stage.py 2.5    <- before Stage 2.5
  python tests/check_stage.py 3      <- before Stage 3
  python tests/check_stage.py 4      <- before Stage 4
  python tests/check_stage.py 5      <- before Stage 5
  python tests/check_stage.py 6      <- before Stage 6

Results are also saved to tests/last_stage_check.log
Open that file in Notepad if your terminal scrolled too fast.
"""

import sys
import os
import importlib
import subprocess
import json
import urllib.request
from datetime import datetime

# ── Colors ───────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

PASS_SYM = f"{GREEN}[PASS]{RESET}"
FAIL_SYM = f"{RED}[FAIL]{RESET}"
WARN_SYM = f"{YELLOW}[WARN]{RESET}"
INFO_SYM = f"{BLUE}[INFO]{RESET}"

results   = []
log_lines = []

# ── Helpers ──────────────────────────────────────────────────────

def log(status, label, detail=""):
    """Print and record a result. NEVER raises."""
    try:
        symbols = {"PASS": PASS_SYM, "FAIL": FAIL_SYM,
                   "WARN": WARN_SYM, "INFO": INFO_SYM}
        print(f"  {symbols[status]}  {label}")
        if detail:
            print(f"           {YELLOW}-> {detail}{RESET}")
        results.append((status, label, detail))
        log_lines.append(f"[{status}] {label}")
        if detail:
            log_lines.append(f"       -> {detail}")
    except Exception:
        pass


def shell(command):
    """Run a shell command. NEVER raises."""
    try:
        out = subprocess.check_output(
            command, shell=True, stderr=subprocess.STDOUT,
            text=True, timeout=15
        )
        return True, out.strip()
    except Exception as e:
        return False, str(e)


def check_lib(import_name, pip_name):
    """Check if a Python library is installed. NEVER raises."""
    try:
        importlib.import_module(import_name)
        log("PASS", f"{pip_name} installed")
        return True
    except Exception:
        log("FAIL", f"{pip_name} NOT installed",
            f"Fix: pip install {pip_name}")
        return False


def check_url(url, label):
    """Check if a URL is reachable. NEVER raises."""
    try:
        urllib.request.urlopen(url, timeout=6)
        log("PASS", f"Reachable: {label}")
    except Exception as e:
        log("FAIL", f"Cannot reach: {label}",
            f"Check your internet. Error: {str(e)[:80]}")


def check_folder(rel_path, label):
    """Check if a folder exists inside the project. NEVER raises."""
    try:
        full = os.path.join(base_dir, rel_path)
        if os.path.exists(full):
            log("PASS", f"Folder exists: /{label}/")
        else:
            log("FAIL", f"Folder missing: /{label}/",
                "Tell Claude Code to create it, or it will be made in Stage 0")
    except Exception as e:
        log("FAIL", f"Could not check folder /{label}/: {e}", "")


def check_file(rel_path, label):
    """Check if a file exists inside the project. NEVER raises."""
    try:
        full = os.path.join(base_dir, rel_path)
        if os.path.exists(full):
            log("PASS", f"File exists: {label}")
            return True
        else:
            log("FAIL", f"File missing: {label}",
                "Previous stage may not be complete yet")
            return False
    except Exception as e:
        log("FAIL", f"Could not check file {label}: {e}", "")
        return False


def save_log(stage_name):
    """Write results to last_stage_check.log. NEVER raises."""
    try:
        log_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "last_stage_check.log"
        )
        passes = sum(1 for r in results if r[0] == "PASS")
        fails  = sum(1 for r in results if r[0] == "FAIL")
        warns  = sum(1 for r in results if r[0] == "WARN")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"MENTOR AI — STAGE READINESS CHECK\n")
            f.write(f"Stage  : {stage_name}\n")
            f.write(f"Run at : {datetime.now()}\n\n")
            for line in log_lines:
                f.write(line + "\n")
            f.write(f"\n{'='*50}\n")
            f.write(f"FINAL: PASS={passes}  FAIL={fails}  WARN={warns}\n")
        return log_path
    except Exception as e:
        return f"(could not save log: {e})"


def summary(stage_name):
    """Print final summary, save log, pause. NEVER raises."""
    try:
        passes = sum(1 for r in results if r[0] == "PASS")
        fails  = sum(1 for r in results if r[0] == "FAIL")
        warns  = sum(1 for r in results if r[0] == "WARN")

        print(f"""
{BOLD}+--------------------------------------------------+
|  PASS: {passes:<4}  FAIL: {fails:<4}  WARN: {warns:<4}               |
+--------------------------------------------------+{RESET}""")

        if fails == 0 and warns == 0:
            print(f"\n{GREEN}{BOLD}  You are ready to start {stage_name}!{RESET}")
        elif fails == 0:
            print(f"\n{YELLOW}{BOLD}  No failures - fix warnings above when you can.{RESET}")
            print(f"{YELLOW}  You can still proceed with {stage_name}.{RESET}")
        else:
            print(f"\n{RED}{BOLD}  Fix the {fails} FAIL(s) above before starting {stage_name}.{RESET}")
            print(f"  Open tests/last_stage_check.log in Notepad,")
            print(f"  paste it to Claude Code and say: 'Please fix these issues.'")

        log_path = save_log(stage_name)
        print(f"""
  Full results saved to:
  {BOLD}{log_path}{RESET}
""")
    except Exception:
        pass

    try:
        input("  Press ENTER to close this window...")
    except Exception:
        pass


# ════════════════════════════════════════════════════════════════
#  SETUP
# ════════════════════════════════════════════════════════════════

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

if len(sys.argv) < 2:
    print(f"""
{YELLOW}Usage: python tests/check_stage.py [stage number]{RESET}
Example: python tests/check_stage.py 1

Available stages: 0, 1, 1.5, 2, 2.5, 3, 4, 5, 6
""")
    input("Press ENTER to close...")
    sys.exit(0)

stage = sys.argv[1].strip()

print(f"""
{BOLD}+--------------------------------------------------+
|    MENTOR AI - STAGE READINESS CHECK            |
|    Checking: Stage {stage:<28} |
|    {datetime.now().strftime("%Y-%m-%d  %H:%M:%S")}                      |
+--------------------------------------------------+{RESET}
  Results saved to tests/last_stage_check.log when done.
""")

# ════════════════════════════════════════════════════════════════
#  STAGE 0
# ════════════════════════════════════════════════════════════════
if stage == "0":
    print(f"{BOLD}Checking: Ready for Stage 0 — Environment Setup{RESET}\n")
    try:
        ok, out = shell("python --version")
        if ok and "3." in out:
            log("PASS", f"Python installed: {out}")
        else:
            log("FAIL", "Python not found or wrong version",
                "Install Python 3.11 from python.org/downloads")
    except Exception as e:
        log("FAIL", f"Python check failed: {e}", "")

    try:
        ok, out = shell("git --version")
        log("PASS" if ok else "FAIL",
            f"Git: {out}" if ok else "Git not found",
            "" if ok else "Install from git-scm.com")
    except Exception as e:
        log("FAIL", f"Git check failed: {e}", "")

    check_url("https://pypi.org", "PyPI (for pip installs)")
    check_url("https://www.google.com", "Internet connectivity")
    summary("Stage 0")

# ════════════════════════════════════════════════════════════════
#  STAGE 1
# ════════════════════════════════════════════════════════════════
elif stage == "1":
    print(f"{BOLD}Checking: Ready for Stage 1 — Scraper{RESET}\n")
    check_lib("yt_dlp",                 "yt-dlp")
    check_lib("youtube_transcript_api", "youtube-transcript-api")
    check_lib("tqdm",                   "tqdm")
    check_lib("requests",               "requests")
    check_url("https://www.youtube.com",   "YouTube")
    check_url("https://sponsor.ajay.app",  "SponsorBlock API")
    check_folder("transcripts",            "transcripts")
    check_folder("logs",                   "logs")
    check_folder("logs/errors",            "logs/errors")
    check_file("config.py",               "config.py")
    summary("Stage 1")

# ════════════════════════════════════════════════════════════════
#  STAGE 1.5
# ════════════════════════════════════════════════════════════════
elif stage == "1.5":
    print(f"{BOLD}Checking: Ready for Stage 1.5 — Auto-Updater{RESET}\n")
    check_file("stage1_scraper.py",     "stage1_scraper.py (Stage 1 must be done first)")
    check_file("channel_registry.json", "channel_registry.json (created by Stage 1)")
    check_lib("schedule",               "schedule")
    check_url("https://www.youtube.com", "YouTube")

    try:
        reg_path = os.path.join(base_dir, "channel_registry.json")
        if os.path.exists(reg_path):
            reg   = json.loads(open(reg_path, encoding="utf-8").read())
            count = len(reg.get("channels", []))
            if count > 0:
                log("PASS", f"{count} channel(s) registered — updater has channels to check")
            else:
                log("WARN", "No channels registered yet",
                    "Run stage1_scraper.py on at least one channel first")
    except Exception as e:
        log("FAIL", f"Could not read channel_registry.json: {e}", "")

    summary("Stage 1.5")

# ════════════════════════════════════════════════════════════════
#  STAGE 2
# ════════════════════════════════════════════════════════════════
elif stage == "2":
    print(f"{BOLD}Checking: Ready for Stage 2 — Database Builder{RESET}\n")
    check_lib("chromadb", "chromadb")
    check_lib("ollama",   "ollama")

    try:
        ok, out = shell("ollama list")
        if ok:
            log("PASS", "Ollama is running")
            log("PASS" if "nomic-embed-text" in out else "FAIL",
                "Model: nomic-embed-text",
                "" if "nomic-embed-text" in out else "Fix: ollama pull nomic-embed-text")
        else:
            log("FAIL", "Ollama not running or not installed",
                "Open the Ollama app first, then re-run this check")
    except Exception as e:
        log("FAIL", f"Ollama check failed: {e}", "")

    try:
        trans_dir = os.path.join(base_dir, "transcripts")
        if os.path.exists(trans_dir):
            channels = [d for d in os.listdir(trans_dir)
                        if os.path.isdir(os.path.join(trans_dir, d))]
            files = sum(
                len([f for f in os.listdir(os.path.join(trans_dir, c))
                     if f.endswith(".txt")])
                for c in channels
            )
            if files > 0:
                log("PASS",
                    f"Transcripts found: {files} file(s) across {len(channels)} channel(s)")
            else:
                log("FAIL", "No transcript files found",
                    "Run stage1_scraper.py first")
        else:
            log("FAIL", "Transcripts folder missing",
                "Complete Stage 1 first")
    except Exception as e:
        log("FAIL", f"Transcript check failed: {e}", "")

    check_folder("database", "database")
    summary("Stage 2")

# ════════════════════════════════════════════════════════════════
#  STAGE 2.5
# ════════════════════════════════════════════════════════════════
elif stage == "2.5":
    print(f"{BOLD}Checking: Ready for Stage 2.5 — Search Verification{RESET}\n")
    check_file("stage2_database.py", "stage2_database.py (Stage 2 must be done first)")
    check_lib("chromadb", "chromadb")

    try:
        db_dir = os.path.join(base_dir, "database")
        if os.path.exists(db_dir) and os.listdir(db_dir):
            log("PASS", "Database folder exists and has content")
        else:
            log("FAIL", "Database is empty or missing",
                "Run stage2_database.py first to build the database")
    except Exception as e:
        log("FAIL", f"Database check failed: {e}", "")

    summary("Stage 2.5")

# ════════════════════════════════════════════════════════════════
#  STAGE 3
# ════════════════════════════════════════════════════════════════
elif stage == "3":
    print(f"{BOLD}Checking: Ready for Stage 3 — Local AI Q&A{RESET}\n")
    check_lib("chromadb", "chromadb")
    check_lib("ollama",   "ollama")

    try:
        ok, out = shell("ollama list")
        if ok:
            log("PASS", "Ollama is running")
            log("PASS" if "mistral" in out else "FAIL",
                "Model: mistral (7B)",
                "" if "mistral" in out else "Fix: ollama pull mistral")
            log("PASS" if "nomic-embed-text" in out else "FAIL",
                "Model: nomic-embed-text",
                "" if "nomic-embed-text" in out else "Fix: ollama pull nomic-embed-text")
        else:
            log("FAIL", "Ollama not running",
                "Open the Ollama app first, then re-run this check")
    except Exception as e:
        log("FAIL", f"Ollama check failed: {e}", "")

    try:
        db_dir = os.path.join(base_dir, "database")
        if os.path.exists(db_dir) and os.listdir(db_dir):
            log("PASS", "Database exists and has content")
        else:
            log("FAIL", "Database is empty or missing",
                "Complete Stage 2 first")
    except Exception as e:
        log("FAIL", f"Database check failed: {e}", "")

    summary("Stage 3")

# ════════════════════════════════════════════════════════════════
#  STAGE 4
# ════════════════════════════════════════════════════════════════
elif stage == "4":
    print(f"{BOLD}Checking: Ready for Stage 4 — Socratic + Quizzes + Fact-Check{RESET}\n")
    check_file("stage3_local_qa.py", "stage3_local_qa.py (Stage 3 must be done first)")
    check_lib("anthropic", "anthropic")

    try:
        key_found = False
        api_key = ""
        for fname in [".env", "config.py"]:
            fpath = os.path.join(base_dir, fname)
            if os.path.exists(fpath):
                content = open(fpath, encoding="utf-8", errors="ignore").read()
                if "sk-ant-" in content:
                    key_found = True
                    for line in content.splitlines():
                        if "sk-ant-" in line:
                            start = line.index("sk-ant-")
                            api_key = line[start:].strip().strip('"').strip("'")
                            break
        log("PASS" if key_found else "FAIL",
            "Claude API key configured",
            "" if key_found else "Add your key to config.py or .env")
    except Exception as e:
        log("FAIL", f"API key check failed: {e}", "")

    try:
        import anthropic as _ant
        _client = _ant.Anthropic(api_key=api_key)
        _client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1,
            messages=[{"role": "user", "content": "hi"}]
        )
        log("PASS", "Claude API reachable and key valid")
    except Exception as e:
        log("FAIL", "Cannot reach Claude API", f"{str(e)[:100]}")

    try:
        ok, out = shell("ollama list")
        log("PASS" if (ok and "mistral" in out) else "FAIL",
            "Mistral model ready",
            "" if (ok and "mistral" in out) else "Fix: ollama pull mistral")
    except Exception as e:
        log("FAIL", f"Ollama check failed: {e}", "")

    summary("Stage 4")

# ════════════════════════════════════════════════════════════════
#  STAGE 5
# ════════════════════════════════════════════════════════════════
elif stage == "5":
    print(f"{BOLD}Checking: Ready for Stage 5 — Streamlit UI{RESET}\n")
    check_file("stage4_hybrid.py", "stage4_hybrid.py (Stage 4 must be done first)")
    check_lib("streamlit",  "streamlit")
    check_lib("anthropic",  "anthropic")
    check_lib("chromadb",   "chromadb")
    check_lib("ollama",     "ollama")

    try:
        ok, out = shell("streamlit --version")
        log("PASS" if ok else "WARN",
            f"Streamlit CLI: {out}" if ok else "Streamlit CLI not found in PATH",
            "" if ok else "Try: pip install streamlit --upgrade")
    except Exception as e:
        log("WARN", f"Could not check Streamlit CLI: {e}", "")

    summary("Stage 5")

# ════════════════════════════════════════════════════════════════
#  STAGE 6
# ════════════════════════════════════════════════════════════════
elif stage == "6":
    print(f"{BOLD}Checking: Ready for Stage 6 — Mega Mentor{RESET}\n")
    check_file("stage5_ui.py", "stage5_ui.py (Stage 5 must be done first)")
    check_lib("streamlit", "streamlit")
    check_lib("chromadb",  "chromadb")

    try:
        reg_path = os.path.join(base_dir, "channel_registry.json")
        if os.path.exists(reg_path):
            reg   = json.loads(open(reg_path, encoding="utf-8").read())
            count = len(reg.get("channels", []))
            if count >= 2:
                log("PASS", f"{count} channels registered — enough for Mega Mentor")
            elif count == 1:
                log("WARN", "Only 1 channel registered",
                    "Mega Mentor needs at least 2 channels. Add more via the UI Channel Manager.")
            else:
                log("FAIL", "No channels registered",
                    "Run stage1_scraper.py on at least 2 channels first")
        else:
            log("FAIL", "channel_registry.json not found",
                "Stage 1 must be completed first")
    except Exception as e:
        log("FAIL", f"Channel registry check failed: {e}", "")

    summary("Stage 6")

# ════════════════════════════════════════════════════════════════
#  UNKNOWN STAGE
# ════════════════════════════════════════════════════════════════
else:
    print(f"\n{RED}Unknown stage: '{stage}'{RESET}")
    print("Valid options: 0, 1, 1.5, 2, 2.5, 3, 4, 5, 6\n")
    input("Press ENTER to close...")
