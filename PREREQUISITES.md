# 🛠️ PREREQUISITES.md — Complete A-to-Z Setup Guide

> **Who is this for?** Everyone. Whether you're a developer or someone who has never opened a terminal before — this guide walks you through every single step to get the project running.

---

## ⏱️ Time Required

| Step | Approx. Time |
|---|---|
| Install Python | 5 minutes |
| Install MySQL (if not done) | 10 minutes |
| Configure the project | 5 minutes |
| Install Python packages | 3 minutes |
| Create database | 2 minutes |
| Generate sample PDFs | 1 minute |
| Start the server | 1 minute |
| **Total** | **~27 minutes** |

---

## 📋 What You Need (Checklist Before Starting)

- [ ] A Windows 10/11 computer (Mac/Linux also works — steps are similar)
- [ ] Internet connection (for downloading tools)
- [ ] A Google Gemini API key (free — instructions below)
- [ ] MySQL installed and running on your computer

---

---

# PART 1: INSTALL THE TOOLS

---

## 🐍 Step 1 — Install Python

Python is the programming language this project is written in.

### Check if you already have Python:
1. Press `Windows Key + R`, type `cmd`, press Enter
2. In the black window (command prompt), type:
   ```
   python --version
   ```
3. If you see `Python 3.10.x` or higher → **you're good, skip to Step 2**
4. If you see an error → install Python:

### Install Python:
1. Go to: **https://www.python.org/downloads/**
2. Click the big yellow **"Download Python 3.x.x"** button
3. Open the downloaded file
4. ⚠️ **IMPORTANT**: Check the box **"Add Python to PATH"** at the bottom before clicking Install
5. Click **"Install Now"**
6. When done, close and reopen the command prompt
7. Type `python --version` again to confirm it worked

---

## 🗄️ Step 2 — Set Up MySQL Database

MySQL is where all the data is stored. You already have it installed. Let's configure it.

### Create the database:

**Option A — MySQL Command Line:**
1. Open Command Prompt
2. Type:
   ```
   mysql -u root -p
   ```
3. Enter your MySQL root password when prompted
4. Type this command and press Enter:
   ```sql
   CREATE DATABASE IF NOT EXISTS fileanalyser CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
5. Type `exit` and press Enter

**Option B — MySQL Workbench (easier for beginners):**
1. Open MySQL Workbench
2. Connect to your local instance
3. In the query window, paste:
   ```sql
   CREATE DATABASE IF NOT EXISTS fileanalyser CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
4. Press the lightning bolt ⚡ button to run it

**Verify it worked:**
```sql
SHOW DATABASES;
```
You should see `fileanalyser` in the list.

---

## 🔑 Step 3 — Get a Google Gemini API Key

This is what powers the AI. It's free to get.

1. Go to: **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Click **"Create API key in new project"** (or select existing)
5. Copy the key — it starts with `AIzaSy...`
6. **Keep this key secret** — don't share it or put it in public code

---

---

# PART 2: CONFIGURE THE PROJECT

---

## 📁 Step 4 — Open the Project Folder

Open Command Prompt and navigate to the project:
```cmd
cd C:\Users\INDIA\Downloads\FileAnalyserRag
```

**Tip**: You can also type `cd ` in Command Prompt, then drag the folder from Windows Explorer into the command prompt window — it will fill in the path automatically.

---

## ⚙️ Step 5 — Create the Configuration File

The project needs a `.env` file with your settings. Let's create it:

### Method 1 — Using Command Prompt (recommended):
```cmd
copy .env.example .env
```

### Method 2 — Using File Explorer:
1. Open the project folder `C:\Users\INDIA\Downloads\FileAnalyserRag`
2. Find the file `.env.example`
3. Right-click → Copy, then Paste in the same folder
4. Right-click the new file → Rename → name it `.env` (just `.env`, nothing else)

### Edit the .env file:
1. Find `.env` in the project folder
2. Right-click it → **Open with** → **Notepad**
3. Edit these two lines:

```
GEMINI_API_KEY=AIzaSy...your-key-here...
MYSQL_URL=mysql+pymysql://root:your-mysql-password@localhost:3306/fileanalyser
```

Replace:
- `AIzaSy...your-key-here...` with your actual Gemini API key from Step 3
- `your-mysql-password` with your MySQL root password

4. Save the file (Ctrl+S)

**Example of a filled .env:**
```
GEMINI_API_KEY=AIzaSyABCDEFGHIJKLMNOPQRSTUVWXYZ
MYSQL_URL=mysql+pymysql://root:MyPassword123@localhost:3306/fileanalyser
```

---

## 🐍 Step 6 — Create a Virtual Environment

A virtual environment keeps this project's Python packages separate from other things on your computer (good practice):

```cmd
python -m venv venv
```

Then activate it:

**Windows:**
```cmd
venv\Scripts\activate
```

You'll see `(venv)` appear at the start of your command line — that means it's active. ✅

**If you see an error about execution policy:**
```cmd
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

---

## 📦 Step 7 — Install Python Packages

Make sure your virtual environment is active (you see `(venv)` in the prompt), then run:

```cmd
pip install -r requirements.txt
```

This downloads and installs everything the project needs. This takes 2–5 minutes.

**If pip is slow:**
```cmd
pip install -r requirements.txt --no-cache-dir
```

**If you get an error about PyMuPDF:**
```cmd
pip install PyMuPDF --upgrade
pip install -r requirements.txt
```

---

---

# PART 3: SET UP THE DATABASE & DATA

---

## 🗃️ Step 8 — Create Database Tables

This creates all the tables MySQL needs:

```cmd
python scripts/init_db.py
```

**Expected output:**
```
✅ Database connection successful
✅ Tables created successfully:
   • raw_documents
   • doc_chunks
   • incidents
   • ingest_log
✅ Database initialisation complete!
```

**If you see "Access denied":**
- Check your MySQL password in the `.env` file
- Make sure MySQL is running (check Services in Windows)

**If you see "Can't connect to MySQL server":**
- Open Windows Services (press Win+R, type `services.msc`)
- Find "MySQL80" (or "MySQL57" depending on version)
- Right-click → Start

---

## 📄 Step 9 — Generate Sample PDF Documents

This creates the two policy PDF documents used in the demo:

```cmd
python data/generate_pdfs.py
```

**Expected output:**
```
📄 Generating sample PDF documents...
✅ Created: data/Incident_Management_Policy.pdf
✅ Created: data/Support_Handbook.pdf

✅ All PDFs generated successfully!
```

After this, check the `data/` folder — you should see two new PDF files.

---

---

# PART 4: START THE APPLICATION

---

## 🚀 Step 10 — Start the Server

Make sure your virtual environment is still active (you see `(venv)` in the prompt), then run:

```cmd
uvicorn backend.main:app --reload
```

**Expected output:**
```
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
🚀 FileAnalyser RAG running at http://0.0.0.0:8000
📖 API docs at http://0.0.0.0:8000/docs
🌐 Frontend at http://0.0.0.0:8000/
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this window open** — closing it stops the server.

---

## 🌐 Step 11 — Open the Application

Open your web browser (Chrome, Edge, Firefox) and go to:

**http://localhost:8000**

You should see the FileAnalyser RAG interface with 4 tabs!

---

---

# PART 5: FIRST-TIME DEMO

---

## 📤 Step 12 — Upload the Sample Data

1. Click the **Upload** tab
2. Under "Upload PDF Document":
   - Click **"Choose PDF File"**
   - Navigate to `C:\Users\INDIA\Downloads\FileAnalyserRag\data\`
   - Select `Incident_Management_Policy.pdf`
   - Wait for the progress bar to complete (this embeds the PDF — takes ~30 seconds)
3. Repeat for `Support_Handbook.pdf`
4. Under "Upload Incidents CSV":
   - Click **"Choose CSV File"**
   - Select `incidents.csv`
   - Wait for the success message

---

## 🤖 Step 13 — Run the Demo Question

1. Click the **Ask AI** tab
2. Click the **"📋 Demo Question"** button to fill in the question
3. Click **"Ask"**
4. Wait ~10–20 seconds for the response
5. You should see:
   - ✅ An SQL query result with average ack times
   - ✅ Top retrieved chunks from the policy PDF
   - ✅ A complete answer with citations and confidence score

---

## 🛡️ Step 14 — Test the Refusal

1. Click **"🛡️ Refusal Test"** to fill in a dangerous question
2. Click **"Ask"**
3. You should see a red refusal banner — the system refused to answer!

---

## 📊 Step 15 — Explore the API (Optional)

Open: **http://localhost:8000/docs**

This is Swagger UI — an interactive interface where you can:
- Test any API endpoint directly
- See request/response formats
- Read endpoint documentation

---

---

# TROUBLESHOOTING

---

## ❌ "ModuleNotFoundError" when starting the server

**Cause**: Virtual environment not activated, or packages not installed

**Fix**:
```cmd
venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

---

## ❌ "Access denied for user 'root'" (MySQL error)

**Cause**: Wrong MySQL password in .env

**Fix**: Open `.env` in Notepad and double-check:
```
MYSQL_URL=mysql+pymysql://root:YOUR_ACTUAL_PASSWORD@localhost:3306/fileanalyser
```

---

## ❌ "Can't connect to MySQL server on localhost"

**Cause**: MySQL service is not running

**Fix**:
1. Press `Win + R`, type `services.msc`, press Enter
2. Find "MySQL80" in the list
3. Right-click → Start
4. Try running the server again

---

## ❌ "GEMINI_API_KEY not set" warning

**Cause**: The `.env` file has the placeholder key, not your real key

**Fix**: Open `.env` and replace `<your-google-gemini-api-key-here>` with your real key from Google AI Studio

---

## ❌ PDF upload stuck at "Processing..."

**Cause**: Gemini API rate limit or network issue

**Fix**: Wait 30 seconds and retry. If it keeps failing, check your Gemini API key is valid.

---

## ❌ "The system cannot find the path specified"

**Cause**: Wrong directory in command prompt

**Fix**:
```cmd
cd C:\Users\INDIA\Downloads\FileAnalyserRag
```

---

## ❌ Port 8000 already in use

**Fix**:
```cmd
uvicorn backend.main:app --reload --port 8001
```
Then visit http://localhost:8001

---

---

# DAILY USAGE (After First Setup)

Once everything is set up, to use the project each day:

```cmd
# 1. Open Command Prompt
# 2. Navigate to project
cd C:\Users\INDIA\Downloads\FileAnalyserRag

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Start the server
uvicorn backend.main:app --reload

# 5. Open browser to:
#    http://localhost:8000
```

That's it! Steps 1–3 of the original setup only need to be done once.

---

## 🔄 Stopping the Server

Press `Ctrl + C` in the command prompt window where the server is running.

---

## 📞 Still Having Issues?

Check the full error message in the command prompt. The error text usually tells you exactly what's wrong. Common places to look:

1. Is MySQL running? (Services window)
2. Is `.env` file correctly filled in?
3. Is the virtual environment activated? (You should see `(venv)` in the prompt)
4. Are you in the right directory? (`cd C:\Users\INDIA\Downloads\FileAnalyserRag`)
