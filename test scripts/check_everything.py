"""
╔══════════════════════════════════════════════════════════════╗
║           MENTOR AI — MASTER SYSTEM CHECK                    ║
║  Run this before starting ANY stage to confirm you're ready  ║
╚══════════════════════════════════════════════════════════════╝

HOW TO RUN:
  Open Command Prompt, navigate to your mentor-ai folder, then type:
  python tests/check_everything.py

The results are ALSO saved to: tests/last_check.log
So even if your terminal scrolled too fast, open that file in
Notepad to see every single result.
"""

import sys
import os
import json
import subprocess
import importlib
import urllib.request
import urllib.error
from datetime import datetime

# ── Colors for terminal output ───────────────────────────────────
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


def section(title):
    try:
        bar = "-" * 60
        print(f"\n{BOLD}{BLUE}{bar}{RESET}")
        print(f"{BOLD}{BLUE}  {title}{RESET}")
        print(f"{BOLD}{BLUE}{bar}{RESET}")
        log_lines.append(f"\n{'='*60}")
        log_lines.append(f"  {title}")
        log_lines.append('='*60)
    except Exception:
        pass


def shell(command):
    """Run a shell command safely. NEVER raises."""
    try:
        out = subprocess.check_output(
            command, shell=True, stderr=subprocess.STDOUT,
            text=True, timeout=15
        )
        return True, out.strip()
    except Exception as e:
        return False, str(e)


def check_lib(import_name, pip_name):
    """Try importing a library. NEVER raises."""
    try:
        importlib.import_module(import_name)
        log("PASS", f"{pip_name} installed")
        return True
    except Exception:
        log("FAIL", f"{pip_name} NOT installed",
            f"Fix: pip install {pip_name}")
        return False


def check_url_reachable(url, label):
    """
    Check if a URL is reachable. A 401/403/404 from the server still
    means the server is UP and the internet is working — only a
    connection error means something is actually wrong.
    NEVER raises.
    """
    try:
        urllib.request.urlopen(url, timeout=6)
        log("PASS", f"Reachable: {label}")
    except urllib.error.HTTPError as e:
        # Any HTTP error means the server responded = internet is working
        log("PASS", f"Reachable: {label}  (server responded with HTTP {e.code} — that's fine)")
    except Exception as e:
        log("FAIL", f"Cannot reach: {label}",
            f"Check your internet connection. Error: {str(e)[:80]}")


def save_log(path):
    """Write the plain-text log file. NEVER raises."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("MENTOR AI SYSTEM CHECK\n")
            f.write(f"Run at : {datetime.now()}\n")
            f.write(f"Python : {sys.version}\n\n")
            for line in log_lines:
                f.write(line + "\n")
            passes = sum(1 for r in results if r[0] == "PASS")
            fails  = sum(1 for r in results if r[0] == "FAIL")
            warns  = sum(1 for r in results if r[0] == "WARN")
            f.write(f"\n{'='*60}\n")
            f.write(f"FINAL: PASS={passes}  FAIL={fails}  WARN={warns}\n")
        return path
    except Exception as e:
        return f"(could not save log: {e})"


# ════════════════════════════════════════════════════════════════
#  HEADER
# ════════════════════════════════════════════════════════════════

print(f"""
{BOLD}+--------------------------------------------------------------+
|           MENTOR AI - MASTER SYSTEM CHECK                    |
|           {datetime.now().strftime("%Y-%m-%d  %H:%M:%S")}                          |
+--------------------------------------------------------------+{RESET}
  NOTE: Full results saved to tests/last_check.log when done.
  Open that file in Notepad if the terminal scrolled too fast.
""")

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# ════════════════════════════════════════════════════════════════
section("1 / 8  -  PYTHON VERSION")
# ════════════════════════════════════════════════════════════════

try:
    major, minor, micro = (sys.version_info.major,
                           sys.version_info.minor,
                           sys.version_info.micro)
    ver_str = f"Python {major}.{minor}.{micro}"
    if major == 3 and minor >= 10:
        log("PASS", f"Python version OK  ({ver_str})")
    elif major == 3 and minor >= 8:
        log("WARN", f"Python {ver_str} works but 3.11+ is recommended",
            "Download Python 3.11 from python.org/downloads")
    else:
        log("FAIL", f"Python {ver_str} is too old - need 3.10+",
            "Download Python 3.11 from python.org/downloads")
except Exception as e:
    log("FAIL", f"Could not read Python version: {e}", "")

# ════════════════════════════════════════════════════════════════
section("2 / 8  -  REQUIRED PYTHON LIBRARIES")
# ════════════════════════════════════════════════════════════════

libraries = {
    "yt_dlp":                 "yt-dlp",
    "youtube_transcript_api": "youtube-transcript-api",
    "chromadb":               "chromadb",
    "tqdm":                   "tqdm",
    "requests":               "requests",
    "anthropic":              "anthropic",
    "streamlit":              "streamlit",
    "langchain":              "langchain",
    "langchain_community":    "langchain-community",
    "ollama":                 "ollama",
    "dotenv":                 "python-dotenv",
    "schedule":               "schedule",
}

missing_libs = []
for import_name, pip_name in libraries.items():
    ok = check_lib(import_name, pip_name)
    if not ok:
        missing_libs.append(pip_name)

if missing_libs:
    one_liner = "pip install " + " ".join(missing_libs)
    print(f"\n  {YELLOW}Install everything missing in ONE command:{RESET}")
    print(f"  {BOLD}  {one_liner}{RESET}\n")
    log_lines.append(f"\nONE-LINE INSTALL COMMAND:\n  {one_liner}\n")

# ════════════════════════════════════════════════════════════════
section("3 / 8  -  OLLAMA + AI MODELS")
# ════════════════════════════════════════════════════════════════

try:
    ok, out = shell("ollama --version")
    if ok:
        log("PASS", f"Ollama installed  ({out})")
        ok2, out2 = shell("ollama list")
        if ok2:
            for model in ["mistral", "nomic-embed-text"]:
                if model in out2:
                    log("PASS", f"Model ready: {model}")
                else:
                    log("FAIL", f"Model missing: {model}",
                        f"Fix: open a terminal and run:  ollama pull {model}")
        else:
            log("WARN", "Ollama installed but 'ollama list' failed",
                "Open the Ollama app first, then re-run this check")
    else:
        log("FAIL", "Ollama not installed",
            "Download from ollama.com and install it")
        log("INFO", "Models not checked (install Ollama first)", "")
except Exception as e:
    log("FAIL", f"Ollama check crashed: {e}", "Tell Claude Code about this error")

# ════════════════════════════════════════════════════════════════
section("4 / 8  -  CLAUDE API KEY")
# ════════════════════════════════════════════════════════════════

try:
    api_key_found     = False
    api_key_valid_fmt = False

    for fname in [".env", "config.py"]:
        fpath = os.path.join(base_dir, fname)
        if os.path.exists(fpath):
            content = open(fpath, encoding="utf-8", errors="ignore").read()
            if "ANTHROPIC_API_KEY" in content:
                api_key_found = True
            if "sk-ant-" in content:
                api_key_valid_fmt = True

    if not api_key_found:
        # Not a FAIL — config.py and .env are created in Stage 0,
        # so this is expected if Stage 0 hasn't been done yet.
        log("INFO", "Claude API key not set up yet",
            "This is normal before Stage 0. Claude Code will create config.py for you.")
    elif not api_key_valid_fmt:
        log("WARN", "API key variable found but value looks like a placeholder",
            "Replace it with your real key from console.anthropic.com")
    else:
        log("PASS", "Claude API key found and format looks correct")
except Exception as e:
    log("FAIL", f"API key check crashed: {e}", "Tell Claude Code about this error")

# ════════════════════════════════════════════════════════════════
section("5 / 8  -  INTERNET CONNECTIVITY")
# ════════════════════════════════════════════════════════════════

check_url_reachable("https://www.youtube.com",    "YouTube")
check_url_reachable("https://sponsor.ajay.app",   "SponsorBlock API")
check_url_reachable("https://api.anthropic.com",  "Claude API endpoint")
check_url_reachable("https://pypi.org",           "PyPI (pip installs)")

# ════════════════════════════════════════════════════════════════
section("6 / 8  -  FOLDER STRUCTURE")
# ════════════════════════════════════════════════════════════════

try:
    required_folders = [
        "transcripts",
        "database",
        "logs",
        os.path.join("logs", "errors"),
        os.path.join("logs", "updater"),
    ]
    for folder in required_folders:
        full_path = os.path.join(base_dir, folder)
        if os.path.exists(full_path):
            log("PASS", f"Folder exists: /{folder}/")
        else:
            log("INFO", f"Folder not created yet: /{folder}/",
                "Will be created automatically when Stage 0 runs")

    required_files = [
        ("PROJECT_BRIEF.md",  "Project brief"),
        ("config.py",         "Config / settings file"),
        ("requirements.txt",  "Library list"),
    ]
    for fname, desc in required_files:
        fpath = os.path.join(base_dir, fname)
        if os.path.exists(fpath):
            log("PASS", f"File exists: {fname}  ({desc})")
        else:
            if fname == "PROJECT_BRIEF.md":
                log("WARN", f"File missing: {fname}  ({desc})",
                    "This file should already be in your mentor-ai folder")
            else:
                log("INFO", f"Not created yet: {fname}  ({desc})",
                    "Created automatically during Stage 0 - nothing to do now")

    reg_path = os.path.join(base_dir, "channel_registry.json")
    if os.path.exists(reg_path):
        try:
            reg   = json.loads(open(reg_path, encoding="utf-8").read())
            count = len(reg.get("channels", []))
            log("PASS", f"channel_registry.json found  ({count} channel(s) registered)")
        except Exception:
            log("FAIL", "channel_registry.json is corrupted",
                "Tell Claude Code: 'My channel_registry.json is corrupted, please fix it'")
    else:
        log("INFO", "channel_registry.json not created yet",
            "Created automatically when you run stage1_scraper.py for the first time")
except Exception as e:
    log("FAIL", f"Folder check crashed: {e}", "Tell Claude Code about this error")

# ════════════════════════════════════════════════════════════════
section("7 / 8  -  GIT")
# ════════════════════════════════════════════════════════════════

try:
    ok, out = shell("git --version")
    if ok:
        log("PASS", f"Git installed  ({out})")
    else:
        log("FAIL", "Git not found",
            "Download and install from git-scm.com")

    ok, out = shell(f'git -C "{base_dir}" rev-parse --is-inside-work-tree')
    if ok:
        log("PASS", "Git repository initialized in project folder")
        ok2, out2 = shell(f'git -C "{base_dir}" log --oneline -5')
        if ok2 and out2.strip():
            count = len(out2.strip().splitlines())
            log("INFO", f"{count} commit(s) found in git history", "")
        else:
            log("INFO", "No git commits yet",
                "Do your first commit after Stage 0 is complete - nothing to do now")
    else:
        log("INFO", "Git not initialized yet in this folder",
            "Claude Code will run 'git init' during Stage 0 - nothing to do now")
except Exception as e:
    log("FAIL", f"Git check crashed: {e}", "Tell Claude Code about this error")

# ════════════════════════════════════════════════════════════════
section("8 / 8  -  WINDOWS TASK SCHEDULER  (Auto-Updater)")
# ════════════════════════════════════════════════════════════════

try:
    ok, out = shell('schtasks /query /tn "MentorAI_DailyUpdate" /fo LIST')
    if ok and "MentorAI_DailyUpdate" in out:
        log("PASS", "Daily auto-update task found in Task Scheduler")
        if "Ready" in out or "Running" in out:
            log("PASS", "Task is active and scheduled")
        else:
            log("WARN", "Task exists but may be disabled",
                "Tell Claude Code: 'My Task Scheduler task is disabled, please fix it'")
    else:
        log("INFO", "Auto-update task not set up yet",
            "Configured automatically in Stage 1.5 - nothing to do right now")
except Exception as e:
    log("FAIL", f"Task Scheduler check crashed: {e}", "Tell Claude Code about this error")

# ════════════════════════════════════════════════════════════════
#  FINAL SUMMARY
# ════════════════════════════════════════════════════════════════

passes = sum(1 for r in results if r[0] == "PASS")
fails  = sum(1 for r in results if r[0] == "FAIL")
warns  = sum(1 for r in results if r[0] == "WARN")
infos  = sum(1 for r in results if r[0] == "INFO")

print(f"""
{BOLD}+--------------------------------------------------------------+
|                      FINAL SUMMARY                           |
+--------------------------------------------------------------+
|  {GREEN}PASSED  : {passes:<4}{RESET}{BOLD}                                              |
|  {RED}FAILED  : {fails:<4}{RESET}{BOLD}                                              |
|  {YELLOW}WARNINGS: {warns:<4}{RESET}{BOLD}                                              |
|  {BLUE}INFO    : {infos:<4}{RESET}{BOLD}  (things not set up yet - expected)          |
+--------------------------------------------------------------+{RESET}""")

if fails == 0 and warns == 0:
    print(f"\n{GREEN}{BOLD}  Everything looks perfect! You are ready to start Stage 0.{RESET}")
elif fails == 0:
    print(f"\n{YELLOW}{BOLD}  No failures - fix warnings above, then you are good to go.{RESET}")
    print(f"{YELLOW}  INFO items are expected at this stage - ignore them.{RESET}")
else:
    print(f"\n{RED}{BOLD}  {fails} item(s) need fixing before you continue.{RESET}")
    print(f"  Open tests/last_check.log in Notepad, paste it to Claude Code,")
    print(f"  and say: 'Fix all the FAILs in my system check log.'")

print(f"\n  {BLUE}INFO items mean 'not set up yet' - they are all expected{RESET}")
print(f"  {BLUE}before Stage 0 and will go away as you build each stage.{RESET}")

# ── Save log ─────────────────────────────────────────────────────
log_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "last_check.log"
)
save_log(log_path)

print(f"""
  Full results saved to:
  {BOLD}{log_path}{RESET}

  Open that file in Notepad anytime to see the complete results.
  Paste it to Claude Code if you need help fixing anything.
""")

input("  Press ENTER to close this window...")
