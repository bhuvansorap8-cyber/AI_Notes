# Environment Setup – AI Presentation Generator

Use this guide to fix errors and run the project.

---

## 1. Backend setup

### Requirements

- **Python 3.9+**
- Backend runs from the **project root** (folder containing `app/`, `train.py`, `requirements.txt`).

### Install backend dependencies

```bash
cd /path/to/ai-notes-backend-main
pip install -r requirements.txt
```

Or with `py` on Windows:

```bash
py -m pip install -r requirements.txt
```

### Optional: API keys for AI outline generation

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Optional: use OpenAI for outline generation
# OPENAI_API_KEY=sk-...

# Optional: use Google Gemini for outline generation
# GEMINI_API_KEY=...
```

If neither key is set, the app uses the **rule-based** fallback (first 5 sentences → 5 slides).

### Run the backend

```bash
uvicorn app.main:app --reload
```

Or:

```bash
py -m uvicorn app.main:app --reload
```

- Backend: **http://localhost:8000**
- CORS is set for **http://localhost:3000** and **http://127.0.0.1:3000** so the frontend can call the API.

### Verify backend

```bash
py -c "from app.main import app; print('OK')"
```

---

## 2. Frontend setup

### Requirements

- **Node.js** and **npm**

### Install and run frontend

```bash
cd /path/to/ai-notes-backend-main
npm install
npm start
```

- Frontend: **http://localhost:3000**
- It will call the backend at **http://localhost:8000** (see `src/services/api.js`).

---

## 3. Optional: train the AI model

- **Quick run** (no extra deps): `python train.py` — validates data and saves prompt examples.
- **Full training** (T5 fine-tune): install `requirements-train.txt`, then run `python train.py` again. Model is saved under `models/outline_model/`.

See **TRAINING.md** for details.

---

## 4. Project layout (current)

```
ai-notes-backend-main/
├── app/
│   ├── main.py          # FastAPI app, CORS, .env load
│   ├── routes/
│   │   ├── generate.py  # /generate/ – validation & error handling
│   │   └── upload.py    # /upload/ – path from project root, safe filename
│   └── services/
│       ├── document_parser.py   # PDF/text extraction, path validation
│       ├── outline_generator.py # Trained model → OpenAI → Gemini → rule-based
│       └── ppt_exporter.py      # PPT export, safe .get() for outline
├── src/                 # React frontend
│   ├── App.jsx          # Error state, API error display
│   ├── components/
│   ├── services/
│   └── styles/
├── public/
│   └── index.html
├── training/
│   ├── data.json
│   └── outline_format.py
├── train.py
├── requirements.txt
├── requirements-train.txt
├── .env.example
└── .gitignore            # storage/, models/, .env, etc.
```

---

## 5. Common errors and fixes

| Error | Fix |
|-------|-----|
| CORS / blocked by browser | Backend must run with CORS (already in `app/main.py`). Use `http://localhost:3000` for frontend. |
| `Missing or invalid 'path'` | Send JSON `{ "path": "storage/uploads/yourfile.pdf" }` to `POST /generate/`. |
| `File not found` | Upload the file first via `POST /upload/`; use the returned `path` in `/generate/`. |
| `Filename is required` | Upload request must include a file with a non-empty filename. |
| Frontend shows “Failed to generate outline” | Check backend is running on port 8000 and see backend logs or `detail` in the API response. |
| `No module named 'dotenv'` | Run `pip install -r requirements.txt` (includes `python-dotenv`). |

---

## 6. Quick test

1. Start backend: `py -m uvicorn app.main:app --reload`
2. Start frontend: `npm start`
3. Open **http://localhost:3000**, upload a PDF or text file, click **Generate Outline**.
