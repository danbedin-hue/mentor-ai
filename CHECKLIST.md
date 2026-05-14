# 🧠 Mentor AI — Complete Step-by-Step Checklist
> **How to use this file:** Work through every checkbox in order, top to bottom. Never skip ahead. Each section tells you exactly what to do, what to say to Claude Code, and what success looks like. Check off each box as you complete it.

---

## ⚠️ BEFORE YOU START — READ THIS

- **One step at a time.** Do not read ahead and try to do multiple steps at once.
- **If something goes wrong**, do not try to fix it yourself. Copy the error, paste it to Claude Code, and say *"I got this error, please fix it."*
- **Every time you open Claude Code**, start by saying: *"Read PROJECT_BRIEF.md. I am on Stage X, Step Y. Let's continue."*
- **Never delete any file** unless Claude Code specifically tells you to.
- **When in doubt, ask.** There are no stupid questions.

---

# 🔧 STAGE 0 — Setting Up Your Computer
> **Goal:** Get all the tools installed so your computer is ready to build. Nothing gets coded yet.
> **Time:** 30–60 minutes
> **Where to do this:** Your regular web browser + Windows, NOT Claude Code yet

---

### STEP 0.1 — Install Python
Python is the programming language everything is written in.

- [ ] Open your web browser and go to: **python.org/downloads**
- [ ] Click the big yellow download button (it will say Python 3.11 or similar)
- [ ] Run the installer that downloads
- [ ] ⚠️ **CRITICAL:** On the very first screen of the installer, check the box that says **"Add Python to PATH"** before clicking anything else. If you miss this, Python won't work.
- [ ] Click "Install Now"
- [ ] Wait for it to finish, then click Close

**How to confirm it worked:**
- [ ] Press the Windows key, type `cmd`, press Enter (this opens the Command Prompt — your terminal)
- [ ] Type exactly: `python --version` and press Enter
- [ ] You should see something like: `Python 3.11.x`
- [ ] ✅ If you see a version number — Python is installed. Check this box.
- [ ] ❌ If you see an error — paste it into Claude Code and say "Python installation failed, here's the error"

---

### STEP 0.2 — Install Git
Git is your safety net. It saves snapshots of your project so you can always go back.

- [ ] Go to: **git-scm.com**
- [ ] Click "Download for Windows"
- [ ] Run the installer
- [ ] Click "Next" on every single screen — the default settings are all correct
- [ ] Click "Install" when you reach that screen
- [ ] Click "Finish" when done

**How to confirm it worked:**
- [ ] Open Command Prompt again (Windows key → type `cmd` → Enter)
- [ ] Type: `git --version` and press Enter
- [ ] You should see something like: `git version 2.x.x`
- [ ] ✅ If you see a version number — Git is installed. Check this box.
- [ ] ❌ If you see an error — paste it to Claude Code

---

### STEP 0.3 — Install Claude Code
Claude Code is the AI programmer that will build everything for you.

- [ ] Go to: **docs.claude.com** and search for "Claude Code install"
- [ ] Follow the installation instructions on that page (it is a single command you paste into your terminal)
- [ ] Once installed, open Claude Code

**How to confirm it worked:**
- [ ] Claude Code opens and you can type to it
- [ ] ✅ Check this box when Claude Code is open and responding

---

### STEP 0.4 — Create Your Project Folder
- [ ] Open File Explorer (the folder icon on your taskbar)
- [ ] Go to your Documents folder (or wherever you want the project to live)
- [ ] Right-click in an empty area → New → Folder
- [ ] Name it exactly: `mentor-ai`
- [ ] ✅ Check this box when the folder exists

---

### STEP 0.5 — Put All Your Files in the Right Places
You should have downloaded these files from our chat. Place them exactly as shown below.

**Your folder structure should look like this:**
```
mentor-ai/
├── PROJECT_BRIEF.md        <- put directly in mentor-ai/
├── CHECKLIST.md            <- put directly in mentor-ai/
└── tests/                  <- create this subfolder, then put these 3 files inside:
    ├── check_everything.py
    ├── check_stage.py
    └── README.md
```

- [ ] Copy `PROJECT_BRIEF.md` into your `mentor-ai` folder
- [ ] Copy `CHECKLIST.md` into your `mentor-ai` folder
- [ ] Create a folder called `tests` inside `mentor-ai`
- [ ] Copy `check_everything.py`, `check_stage.py`, and `README.md` into the `tests` folder
- [ ] ✅ Check this box when all files are in the right places

---

### STEP 0.5b — Run the System Check for the First Time
Before opening Claude Code, run the master system check to confirm everything installed correctly.

- [ ] Open Command Prompt (Windows key → type `cmd` → Enter)
- [ ] Navigate to your mentor-ai folder by typing:
  `cd Documents\mentor-ai`  (adjust path if you put it somewhere else)
- [ ] Run the check:
  `python tests/check_everything.py`
- [ ] Wait for it to finish — it will pause at the end and say "Press ENTER to close"
- [ ] Read through the results
- [ ] Open `tests/last_check.log` in Notepad to see the full output

**What you should see at this point:**
- All libraries: PASS
- Ollama + both models: PASS
- Internet connectivity: PASS (all 4)
- Everything else: INFO (meaning "not set up yet" — that is correct and expected)
- FAIL count: 0
- WARN count: 0

- [ ] ✅ Check this box if you see 0 FAILs and 0 WARNs
- [ ] ❌ If you see any FAILs — paste `tests/last_check.log` to Claude Code and say "Fix all the FAILs"

> **Note:** Run `python tests/check_everything.py` any time something feels wrong.
> Run `python tests/check_stage.py [number]` before starting each individual stage.

---

### STEP 0.6 — Open Claude Code Inside Your Project Folder
This is important. Claude Code needs to be opened FROM your project folder so it can see your files.

- [ ] In Claude Code, tell it: *"Please open the folder C:\Users\[YourName]\Documents\mentor-ai as my working directory"* (adjust the path to wherever you made the folder)
- [ ] Or look for a "Open Folder" option in Claude Code's interface
- [ ] ✅ Check this box when Claude Code is running inside the mentor-ai folder

---

### STEP 0.7 — Say This to Claude Code (Copy and Paste Exactly)
```
Read PROJECT_BRIEF.md. I am starting Stage 0. 
I am on Windows 11 and have never coded before. 
Please do the following one at a time and wait for me to confirm each step works before moving to the next:
1. Initialize Git in this folder
2. Create the requirements.txt file with all libraries we need
3. Create the config.py file with placeholder settings
4. Create all the empty folders (transcripts, database, logs, logs/errors, logs/updater)
5. Install all Python libraries from requirements.txt
6. Run a test to confirm everything installed correctly
7. Set up Windows Task Scheduler for the daily auto-update
8. Do the first git commit
```

- [ ] Paste that message, press Enter, and follow Claude Code's instructions one step at a time
- [ ] ✅ Check this box when Claude Code says Stage 0 is complete and all tests pass

---

### STEP 0.8 — Add Your API Key to config.py
- [ ] Go to **console.anthropic.com** and sign in (or create an account)
- [ ] Find the API Keys section and create a new key
- [ ] Copy the key (it starts with `sk-ant-...`)
- [ ] Tell Claude Code: *"I have my Claude API key. Please show me how to add it to config.py safely without it being visible in git history"*
- [ ] Follow its instructions
- [ ] ✅ Check this box when the API key is saved

---

### 🎯 STAGE 0 COMPLETE
Tell Claude Code: *"Stage 0 is complete. Please do the git commit for Stage 0."*
- [ ] Git commit done ✅

---
---

# 📥 STAGE 1 — The Scraper
> **Goal:** Type in a YouTube channel URL and get clean, sponsor-free, timestamped transcripts saved to your computer.
> **Time:** 1–2 hours (most of it is waiting for transcripts to download)
> **Where:** Claude Code

---

### STEP 1.0 — Run the Stage Readiness Check
Before building anything, confirm you are ready for Stage 1.
- [ ] In Command Prompt, run: `python tests/check_stage.py 1`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 1

---

### STEP 1.1 — Tell Claude Code to Build the Scraper
Say this to Claude Code:
```
Read PROJECT_BRIEF.md. I am on Stage 1.
Please build stage1_scraper.py. It must:
- Ask me to paste a YouTube channel URL
- Find all videos longer than 5 minutes
- Download transcripts for each one with timestamps
- Check SponsorBlock for each video and remove sponsor segments
- Save clean transcripts to the /transcripts/[channel-name]/ folder
- Show a progress bar and step-by-step status messages
- Write a log file to /logs/ when done
- Never crash silently — if one video fails, skip it and continue
- Register the channel in channel_registry.json when done
```

- [ ] Paste that, press Enter, wait for Claude Code to finish writing the script
- [ ] ✅ Check this box when Claude Code says the script is ready

---

### STEP 1.2 — Test the Scraper on ONE Channel
- [ ] Tell Claude Code: *"Let's test stage1_scraper.py. Please run it now."*
- [ ] When it asks for a YouTube channel URL, paste in ONE channel you want to use
- [ ] Watch the progress bars and status messages appear
- [ ] Wait for it to finish (could take 10–60 minutes depending on how many videos the channel has)

**What success looks like:**
```
✅ STAGE 1 COMPLETE
   Videos processed: 47
   Sponsor segments removed: 89 segments
   Transcripts saved: /transcripts/[channel-name]/
```

- [ ] Open your `transcripts` folder and confirm you can see text files inside
- [ ] ✅ Check this box when transcripts are saved and look correct
- [ ] ❌ If anything went wrong — paste the error log to Claude Code

---

### STEP 1.3 — Git Commit
- [ ] Tell Claude Code: *"Stage 1 test passed. Please do the git commit."*
- [ ] ✅ Commit done

---

### STEP 1.4 — Add the Rest of Your Channels (Optional Now)
You can do this now or later. For now, even one channel is enough to keep building.

- [ ] If you want to add more channels now, tell Claude Code: *"Run stage1_scraper.py again"* and paste the next channel URL
- [ ] Repeat for each channel
- [ ] ✅ Check this box when you're done adding channels for now

---

### 🎯 STAGE 1 COMPLETE

---
---

# 🏗️ STAGE 1.5 — The Auto-Updater
> **Goal:** Build the script that checks for new videos every day automatically.
> **Time:** 30 minutes to build, then it runs on its own forever
> **Where:** Claude Code

---

### STEP 1.5.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 1.5`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 1.5

---

### STEP 1.5.1 — Tell Claude Code to Build the Auto-Updater
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 1.5.
Please build stage1_5_updater.py. It must:
- Read channel_registry.json to get all my channels
- Check each channel for videos uploaded since the last check
- Skip any video already in the database
- For new videos only: download transcript, remove sponsors, save to /transcripts/
- Show exactly what it found and what it added
- Write a log to /logs/updater/ with today's date
- Update channel_registry.json with the new last-checked date when done
```

- [ ] Wait for Claude Code to finish
- [ ] ✅ Script is ready

---

### STEP 1.5.2 — Test the Auto-Updater
- [ ] Tell Claude Code: *"Run stage1_5_updater.py now so I can see it working"*
- [ ] It should check your channels and report back (since you just scraped them, it will likely say everything is up to date — that's correct)

**What success looks like:**
```
✅ Update check complete
   Channels checked: 1
   New videos found: 0
   All channels up to date.
   Next automatic check: tomorrow at 9:00 AM
```

- [ ] ✅ Check this box when it runs without errors
- [ ] ❌ If errors — paste to Claude Code

---

### STEP 1.5.3 — Confirm Windows Task Scheduler is Set Up
- [ ] Tell Claude Code: *"Please confirm that Windows Task Scheduler is configured to run stage1_5_updater.py once per day, and show me how to verify it in Windows."*
- [ ] Follow its instructions to open Task Scheduler and confirm the task exists
- [ ] ✅ Daily schedule confirmed

---

### STEP 1.5.4 — Git Commit
- [ ] Tell Claude Code: *"Stage 1.5 complete. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 1.5 COMPLETE

---
---

# 🧠 STAGE 2 — Building the Database
> **Goal:** Load all your transcripts into ChromaDB so they can be searched by meaning, not just keywords.
> **Time:** 30 minutes to a few hours depending on how many transcripts you have (your 3080 handles this)
> **Where:** Claude Code

---

### STEP 2.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 2`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 2

---

### STEP 2.1 — Install Ollama (Your Local AI Engine)
Before building the database, you need Ollama installed. It runs Mistral and the embedding model on your GPU.

- [ ] Tell Claude Code: *"I need to install Ollama on Windows 11. Please give me the exact steps."*
- [ ] Follow its instructions (it will send you to ollama.com to download the installer)
- [ ] Once Ollama is installed, tell Claude Code: *"Ollama is installed. Please pull the nomic-embed-text model and the Mistral 7B model."*
- [ ] Wait for both models to download (Mistral 7B is about 4GB — this may take a while on your internet connection)
- [ ] ✅ Check this box when both models are downloaded and Claude Code confirms they work

---

### STEP 2.2 — Tell Claude Code to Build the Database Script
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 2.
Please build stage2_database.py. It must:
- Read all transcript files from the /transcripts/ folder
- Split each transcript into ~500 word chunks with 50 word overlap
- Generate embeddings for each chunk using Ollama nomic-embed-text on my RTX 3080
- Store everything in ChromaDB in the /database/ folder
- Each chunk must store metadata: channel name, video title, timestamp, YouTube URL
- Show a progress bar for the embedding process
- Print heartbeat messages every 10 seconds so I know it hasn't frozen
- Write a log when complete
```

- [ ] Wait for Claude Code to finish
- [ ] ✅ Script is ready

---

### STEP 2.3 — Run the Database Builder
- [ ] Tell Claude Code: *"Run stage2_database.py now."*
- [ ] Watch the progress — this will take several minutes depending on how many transcripts you have
- [ ] Do not close the terminal while it runs

**What success looks like:**
```
✅ STAGE 2 COMPLETE
   Chunks stored: 4,847
   Database size: 142 MB
   Location: /database/
```

- [ ] ✅ Check this box when the database is built
- [ ] ❌ If it errors — paste the error log to Claude Code

---

### STEP 2.4 — Git Commit
- [ ] Tell Claude Code: *"Stage 2 complete. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 2 COMPLETE

---
---

# 🔍 STAGE 2.5 — Verify the Search Works
> **Goal:** Confirm the database is actually finding the right content before we spend any API money.
> **Time:** 10 minutes
> **Where:** Claude Code

---

### STEP 2.5.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 2.5`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 2.5

---

### STEP 2.5.1 — Build and Run the Search Tester
Say this to Claude Code:
```
Read PROJECT_BRIEF.md. I am on Stage 2.5.
Please build and immediately run stage2_5_verify_search.py.
It should ask me to type a question, then show me the top 5 transcript chunks 
it found, with the video title and timestamp for each one.
No AI involved yet — just raw search results so I can verify they make sense.
```

- [ ] Type a question about something you know is covered in your transcripts
- [ ] Read the 5 results it shows you
- [ ] Ask yourself: *"Do these results make sense for my question?"*

**What success looks like:**
```
Your question: "what does he say about sleep?"

Result 1: [Video: "Optimize Your Sleep" | 04:22]
"...the single most important thing you can do for cognitive
performance is protect your sleep window..."
Relevance: 0.94
```

- [ ] ✅ Results make sense — check this box and move on
- [ ] ❌ Results look wrong or random — tell Claude Code: *"The search results don't look right, here's what I got: [paste results]. Please diagnose the problem."*

---

### STEP 2.5.2 — Git Commit
- [ ] Tell Claude Code: *"Stage 2.5 verified. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 2.5 COMPLETE

---
---

# 💬 STAGE 3 — Local AI Conversations (Free)
> **Goal:** Have real conversations with your mentor AI using Mistral running on your own GPU. Zero API cost.
> **Time:** 1–2 hours to build and test
> **Where:** Claude Code

---

### STEP 3.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 3`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 3

---

### STEP 3.1 — Tell Claude Code to Build the Q&A Script
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 3.
Please build stage3_local_qa.py. It must:
- Let me type questions in the terminal
- Search ChromaDB for the top 5 most relevant transcript chunks
- Send those chunks + my question to Mistral 7B via Ollama
- Display the answer with source citations: video title + timestamp + YouTube URL
- Show how many chunks were used and a rough token count after each answer
- Keep the conversation going (remember what we talked about in this session)
- Type "exit" to end the session
- Write a session log to /logs/ when I exit
```

- [ ] Wait for Claude Code to finish
- [ ] ✅ Script is ready

---

### STEP 3.2 — Test It
- [ ] Tell Claude Code: *"Run stage3_local_qa.py now."*
- [ ] Ask your mentor a real question about something from the channel
- [ ] Check that the answer cites a real video with a real timestamp
- [ ] Have a short back-and-forth conversation (3–5 questions)

**What success looks like:**
- Answers feel relevant to the channel content
- Every answer shows a source video and timestamp
- It remembers context from earlier in the conversation

- [ ] ✅ Conversations working with sources — check this box
- [ ] ❌ Problems — paste the error or describe what went wrong to Claude Code

---

### STEP 3.3 — Git Commit
- [ ] Tell Claude Code: *"Stage 3 complete. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 3 COMPLETE

---
---

# 🎓 STAGE 4 — Socratic Mode + Quizzes + Fact-Checking
> **Goal:** Add real Socratic teaching behavior, manual quizzes, and Claude API fact-checking.
> **Time:** 2–3 hours
> **Where:** Claude Code

---

### STEP 4.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 4`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 4

---

### STEP 4.1 — Tell Claude Code to Build the Hybrid Script
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 4.
Please build stage4_hybrid.py. It must have these modes:

SOCRATIC MODE (Mistral — free):
- Never give direct answers immediately
- Ask guiding questions to make me think first
- After I attempt an answer, confirm and explain fully
- Keep a Socratic tone throughout

QUIZ MODE (triggered by typing "quiz me"):
- Generate 3 questions based on what we discussed this session
- One at a time — wait for my answer before showing the next
- After I answer each one, send my answer to Claude API to verify if I'm right
- Claude API must cite the transcript source when it confirms or corrects me

FACT-CHECK MODE (triggered by typing "fact check this"):
- Take the last claim from our conversation
- Send it to Claude API with web search enabled
- Claude API checks it against both the transcripts AND the wider internet
- Returns: Confirmed / Partially correct / Incorrect — with explanation and sources
- Display token count and estimated cost after each Claude API call

GENERAL RULES:
- Local Mistral handles all regular conversation (free)
- Claude API is only called for quiz verification and fact-checking
- Every Claude API call shows: tokens used + estimated cost
- Running session total of API cost shown at all times
```

- [ ] Wait for Claude Code to finish
- [ ] ✅ Script is ready

---

### STEP 4.2 — Test Socratic Mode
- [ ] Tell Claude Code: *"Run stage4_hybrid.py"*
- [ ] Ask a question and see if it responds Socratically (with a question back, not a direct answer)
- [ ] Answer its question and see if it then explains fully
- [ ] ✅ Socratic behavior working

---

### STEP 4.3 — Test Quiz Mode
- [ ] Type: `quiz me`
- [ ] Answer the questions it generates
- [ ] Check that Claude API verifies your answers and shows the token cost
- [ ] ✅ Quiz + verification working

---

### STEP 4.4 — Test Fact-Check Mode
- [ ] Have a short conversation, then type: `fact check this`
- [ ] Watch it send the claim to Claude API
- [ ] Check that it returns a clear Confirmed / Incorrect result with sources
- [ ] ✅ Fact-check working

---

### STEP 4.5 — Git Commit
- [ ] Tell Claude Code: *"Stage 4 complete. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 4 COMPLETE

---
---

# 🖥️ STAGE 5 — The Browser UI
> **Goal:** Replace the terminal with a proper app you open in your browser. This becomes your daily driver.
> **Time:** 2–4 hours
> **Where:** Claude Code

---

### STEP 5.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 5`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 5

---

### STEP 5.1 — Tell Claude Code to Build the UI
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 5.
Please build stage5_ui.py using Streamlit. The UI must have:

LEFT SIDEBAR:
- Dropdown to pick which mentor/channel to talk to
- Session stats: questions asked, API calls made today
- Running API cost counter for this session
- Last updated date for selected channel

MAIN CHAT WINDOW:
- Chat interface showing the full conversation
- Each answer shows the source video + timestamp as a clickable link
- Typing "quiz me" triggers the quiz panel
- Typing "fact check this" triggers fact-check and shows result inline

QUIZ PANEL (appears when triggered):
- Shows one question at a time
- Text box for my answer
- Submit button
- Shows verification result after I submit

CHANNEL MANAGER (separate tab):
- List of all channels with: name, video count, last updated date
- Button to add a new channel (paste URL)
- "Check for updates now" button that runs the auto-updater
- Status indicator showing result of last update check

LOG PANEL (expandable at the bottom):
- Shows live status of what the app is doing right now
- Last 20 log lines visible
- "Open full log file" button

STYLE:
- Dark theme
- Clean and easy to read
- Nothing fancy — clarity over style
```

- [ ] Wait for Claude Code — this is the biggest script, it may take a while
- [ ] ✅ Script is ready

---

### STEP 5.2 — Run the UI
- [ ] Tell Claude Code: *"Run stage5_ui.py now."*
- [ ] It will give you a local URL like `http://localhost:8501`
- [ ] Open that URL in your browser
- [ ] The app should appear

---

### STEP 5.3 — Test Every Feature
Go through this list one by one:
- [ ] Pick a mentor from the dropdown — conversation starts
- [ ] Ask a question — answer appears with source link
- [ ] Click the source link — goes to the right YouTube video
- [ ] Type "quiz me" — quiz panel appears
- [ ] Answer a quiz question — verification appears
- [ ] Type "fact check this" — fact-check result appears with cost
- [ ] Go to Channel Manager tab — channels listed with dates
- [ ] Click "Check for updates now" — updater runs and reports
- [ ] Open log panel — recent activity visible

- [ ] ✅ All features working — check this box
- [ ] ❌ Anything broken — paste the error to Claude Code with a description of what happened

---

### STEP 5.4 — Git Commit
- [ ] Tell Claude Code: *"Stage 5 complete. Please do the git commit."*
- [ ] ✅ Commit done

---

### 🎯 STAGE 5 COMPLETE — You now have a fully working Mentor AI app.

---
---

# 🌐 STAGE 6 — Mega Mentor
> **Goal:** Select multiple channels and ask one question that pulls answers from all of them.
> **Time:** 1–2 hours
> **Where:** Claude Code

---

### STEP 6.0 — Run the Stage Readiness Check
- [ ] Run: `python tests/check_stage.py 6`
- [ ] Confirm 0 FAILs before continuing
- [ ] ✅ Ready for Stage 6

---

### STEP 6.1 — First, Add More Channels
If you haven't already added all 10–20 channels, do it now:
- [ ] In the UI, go to Channel Manager tab
- [ ] Click "Add new channel" and paste a URL
- [ ] Wait for it to scrape and embed
- [ ] Repeat for each channel
- [ ] ✅ All channels added

---

### STEP 6.2 — Tell Claude Code to Build Mega Mentor
Say this:
```
Read PROJECT_BRIEF.md. I am on Stage 6.
Please add a Mega Mentor mode to stage5_ui.py. It must:
- Let me select multiple channels simultaneously using checkboxes
- When I ask a question, search all selected channels at once
- Group the answer by channel/mentor — clearly labeled
- Highlight when mentors agree on something
- Highlight when mentors contradict each other
- Show source video + timestamp for each mentor's answer
- "fact check this" still works and checks against all selected channels
- API cost shown per query as usual
```

- [ ] Wait for Claude Code to finish
- [ ] ✅ Mega Mentor added to the UI

---

### STEP 6.3 — Test Mega Mentor
- [ ] Open the UI
- [ ] Select 2 or more channels using the checkboxes
- [ ] Ask a question that multiple channels would cover
- [ ] Confirm you see separate answers labeled by mentor
- [ ] Check for any agreement/disagreement callouts
- [ ] ✅ Mega Mentor working

---

### STEP 6.4 — Final Git Commit
- [ ] Tell Claude Code: *"Stage 6 complete. This is the final stage. Please do the final git commit and give me a summary of the whole project."*
- [ ] ✅ Final commit done

---

### 🎯 STAGE 6 COMPLETE — Your full Mentor AI system is built.

---
---

# 🛟 RECOVERY GUIDE — When Things Go Wrong

> Keep this section bookmarked. You will need it at some point and that's completely normal.

### If a script crashes or shows a red error:
1. Do not panic — errors are normal and fixable
2. Run the system check first: `python tests/check_everything.py`
3. Open `tests/last_check.log` in Notepad — this has the full picture
4. Also open `logs/errors/` folder and find today's log file
5. Paste both to Claude Code and say: *"I got this error in Stage X. Here's my system check and error log: [paste]"*
6. Follow its fix instructions one step at a time

### If a fix makes things worse:
```
Tell Claude Code: "The fix made it worse. Please roll back to the last working git commit."
```
Claude Code will run: `git checkout [last working commit]` and you're back to safety.

### If the app stops responding or freezes:
1. Close the terminal window
2. Open a new terminal
3. Tell Claude Code: *"The app froze. Please help me restart it cleanly."*

### If the daily auto-update stops working:
1. Tell Claude Code: *"My daily auto-update isn't running. Please check Windows Task Scheduler and fix it."*

### If you run out of API budget:
1. Go to **console.anthropic.com** and check your usage
2. Tell Claude Code: *"I'm close to my API budget. Please show me which features use the most tokens and how to reduce usage."*

---

# 📋 QUICK REFERENCE — Commands You'll Use Every Day

| What you want to do | What to type in the chat |
|---|---|
| Start a conversation | Just type your question |
| Get a quiz | `quiz me` |
| Fact-check the last claim | `fact check this` |
| End the session | `exit` |
| Add a new channel | Go to Channel Manager tab → Add Channel |
| Check for new videos now | Go to Channel Manager tab → Check for updates now |
| See what the app is doing | Open the Log Panel at the bottom |

---

# 🔑 IMPORTANT FILES — What Each One Does

| File | What it is |
|---|---|
| `PROJECT_BRIEF.md` | The master plan — paste this to Claude Code at the start of every session |
| `CHECKLIST.md` | This file — your step-by-step guide |
| `config.py` | Your settings and API key — never share this file with anyone |
| `channel_registry.json` | Tracks all your channels and when they were last updated |
| `requirements.txt` | List of all Python libraries — Claude Code uses this to install everything |
| `tests/check_everything.py` | Full system check — run this any time something feels wrong |
| `tests/check_stage.py` | Stage readiness check — run before starting each stage |
| `tests/last_check.log` | Last full system check result — open in Notepad, paste to Claude Code if needed |
| `tests/last_stage_check.log` | Last stage check result — open in Notepad, paste to Claude Code if needed |
| `logs/` | All activity logs — open these when something goes wrong |
| `logs/errors/` | Only errors — the first place to look when something breaks |
| `transcripts/` | All your saved transcripts — one folder per channel |
| `database/` | Your ChromaDB vector database — do not touch this folder manually |

---

*Last updated: May 2026 — Added test scripts (check_everything.py + check_stage.py) to every stage*
