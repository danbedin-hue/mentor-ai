# 🧪 Mentor AI — Tests Folder

This folder contains two scripts that tell you exactly what's working and what isn't — before you waste time building on a broken foundation.

---

## The Two Scripts

### 1. `check_everything.py` — Full System Check
Checks **everything** at once. Run this:
- When you first set up your computer
- When something random breaks and you don't know why
- After installing a new tool or library
- If Claude Code asks "can you run the system check?"

**How to run:**
```
python tests/check_everything.py
```

---

### 2. `check_stage.py` — Stage Readiness Check
Checks only what's needed for a **specific stage**. Run this right before you start each stage.

**How to run:**
```
python tests/check_stage.py 0      ← before Stage 0
python tests/check_stage.py 1      ← before Stage 1
python tests/check_stage.py 1.5    ← before Stage 1.5
python tests/check_stage.py 2      ← before Stage 2
python tests/check_stage.py 2.5    ← before Stage 2.5
python tests/check_stage.py 3      ← before Stage 3
python tests/check_stage.py 4      ← before Stage 4
python tests/check_stage.py 5      ← before Stage 5
python tests/check_stage.py 6      ← before Stage 6
```

---

## What the Results Mean

| Symbol | Meaning | What to do |
|---|---|---|
| ✅ PASS | Everything is fine | Nothing — keep going |
| ❌ FAIL | Something is missing or broken | Read the fix hint, or paste output to Claude Code |
| ⚠️ WARN | Works but not ideal | Fix when you can, not an emergency |
| ℹ️ INFO | Just letting you know | No action needed |

---

## When Something Fails

1. Copy the **entire terminal output**
2. Open Claude Code
3. Say: *"I ran the system check and got these results. Please fix all the FAILs: [paste output]"*
4. Follow Claude Code's instructions
5. Re-run the check to confirm everything is fixed before continuing

---

## Important

- These scripts **never change your files** — they only read and check things
- It is completely safe to run them at any time
- Running them often is a good habit — takes less than 30 seconds
