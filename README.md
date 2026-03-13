## AI Presentation Generator (Mini Project)

Minimal end-to-end AI Presentation Generator:

- **Backend**: Python FastAPI
- **Frontend**: React (Parcel)
- **Features**: Paste text or upload PDF/text → generate outline (AI or rule-based) → live preview; PPT export ready

### Project structure

- `app/` – FastAPI app (`main.py`, `routes/`, `services/`)
- `src/` – React app (`App.jsx`, `components/`, `services/`, `styles/`)
- `public/` – `index.html`
- `training/` – training data and outline format
- `storage/uploads/` – uploads (created automatically)
- `storage/exports/` – exported PPTs (created automatically)

### Run everything (recommended)

```bash
pip install -r requirements.txt
npm install
npm run dev
```

This starts both backend and frontend together. Backend: **http://localhost:8000**, Frontend: **http://localhost:3000**.

### Run separately

**Backend:**
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0
```

**Frontend:**
```bash
npm install
npm start
```

### Environment setup and troubleshooting

See **SETUP.md** for:

- Backend and frontend dependency install
- Optional `.env` (OpenAI / Gemini API keys)
- Training the AI (`train.py`, `TRAINING.md`)
- Common errors and fixes

### Backend behaviour (summary)

- **app/main.py**: CORS for frontend; loads `.env` from project root.
- **app/routes/generate.py**: Accepts `path` (file path from upload) or `text` (pasted content); 404 for file not found, 422 for read errors, 500 for outline errors.
- **app/routes/upload.py**: `UPLOAD_DIR` from project root; rejects empty filename (400); uses `os.path.basename` for safe paths.
- **app/services/outline_generator.py**: `Optional[List]` typing; device handling for trained model; order: trained model → OpenAI → Gemini → rule-based.
- **app/services/document_parser.py**: Validates `file_path` (non-empty string).
- **app/services/ppt_exporter.py**: Safe `.get()` for title/points; non-string points converted to string.
