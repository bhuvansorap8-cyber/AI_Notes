# Quick Start

## Run everything in one command

```bash
npm run dev
```

This starts the backend, waits for it to be ready, then opens the frontend.

---

## If "Cannot reach the server" or backend won't start

### Step 1: Install Python dependencies

```bash
pip install -r requirements.txt
```

Or with a virtual environment (recommended):

```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Start backend manually (Terminal 1)

```bash
cd /path/to/ai_notes_backend-main   # replace with your project folder
uvicorn app.main:app --reload --host 0.0.0.0
```

If `uvicorn` is not found, try:
```bash
python3 -m uvicorn app.main:app --reload --host 0.0.0.0
```

Wait until you see: `Uvicorn running on http://0.0.0.0:8000`

### Step 3: Start frontend (Terminal 2)

```bash
cd /path/to/ai_notes_backend-main   # same project folder
npm start
```

### Step 4: Open the app

Go to **http://localhost:3000** in your browser.

---

## Check backend status

- In the app: you'll see "● Backend connected" (green) when the backend is running
- Or open: http://127.0.0.1:8000/api/status
