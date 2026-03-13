from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request
from app.routes import upload, generate

# Load .env from project root so OPENAI_API_KEY / GEMINI_API_KEY work
try:
    from dotenv import load_dotenv
    root = Path(__file__).resolve().parent.parent
    load_dotenv(root / ".env")
except ImportError:
    pass

app = FastAPI(title="AI Presentation Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(generate.router)

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "dist"


PREVIEW_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AI Presentation Generator – Live Preview</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, sans-serif;
      background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 50%, #1e3a5f 100%);
      min-height: 100vh;
      color: #e2e8f0;
      padding: 24px;
    }
    .container { max-width: 720px; margin: 0 auto; }
    h1 { margin: 0 0 4px; font-size: 1.6rem; display: flex; align-items: center; gap: 10px; }
    .badge { font-size: 0.7rem; background: #22c55e; color: #fff; padding: 3px 8px; border-radius: 999px; }
    .sub { font-size: 0.9rem; opacity: 0.85; margin-bottom: 24px; }
    .card {
      background: rgba(255,255,255,0.08);
      border-radius: 14px;
      padding: 20px;
      margin-bottom: 16px;
      border: 1px solid rgba(255,255,255,0.12);
    }
    .card h2 { margin: 0 0 12px; font-size: 1rem; font-weight: 600; }
    .row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 12px; }
    input[type="file"] { font-size: 0.9rem; color: #e2e8f0; }
    .btn {
      display: inline-block;
      background: #3b82f6;
      color: #fff;
      border: none;
      padding: 10px 20px;
      border-radius: 10px;
      font-weight: 600;
      font-size: 0.9rem;
      cursor: pointer;
    }
    .btn:hover { background: #2563eb; }
    .btn:disabled { opacity: 0.6; cursor: not-allowed; }
    .btn.secondary { background: rgba(255,255,255,0.2); }
    .btn.secondary:hover { background: rgba(255,255,255,0.3); }
    .err { color: #f87171; font-size: 0.9rem; margin-top: 8px; }
    .outline { margin-top: 12px; }
    .slide-card {
      background: rgba(0,0,0,0.2);
      border-radius: 10px;
      padding: 12px 14px;
      margin-bottom: 10px;
      border-left: 4px solid #3b82f6;
    }
    .slide-card h3 { margin: 0 0 6px; font-size: 0.95rem; }
    .slide-card ul { margin: 0; padding-left: 20px; font-size: 0.88rem; opacity: 0.95; }
    .meta { font-size: 0.8rem; color: #94a3b8; margin-top: 16px; }
    a { color: #93c5fd; }
  </style>
</head>
<body>
  <div class="container">
    <h1>AI Presentation Generator <span class="badge">Live</span></h1>
    <p class="sub">Upload a PDF or text file, then generate a slide outline.</p>

    <div class="card">
      <h2>1. Upload file</h2>
      <div class="row">
        <input type="file" id="file" accept=".pdf,.txt,text/*" />
        <button class="btn" id="uploadBtn" onclick="upload()">Upload</button>
      </div>
      <p id="fileStatus" class="meta">No file uploaded yet.</p>
      <p id="uploadErr" class="err"></p>
    </div>

    <div class="card">
      <h2>2. Generate outline</h2>
      <button class="btn" id="genBtn" onclick="generate()" disabled>Generate outline</button>
      <p id="genErr" class="err"></p>
      <div id="outline" class="outline"></div>
    </div>

    <p class="meta"><a href="/docs">API docs (Swagger)</a></p>
  </div>

  <script>
    let uploadedPath = null;

    function $(id) { return document.getElementById(id); }
    function clearErr(id) { $(id).textContent = ''; }

    async function upload() {
      const fileInput = $('file');
      if (!fileInput.files.length) { $('uploadErr').textContent = 'Choose a file first.'; return; }
      clearErr('uploadErr');
      $('uploadBtn').disabled = true;
      $('uploadBtn').textContent = 'Uploading...';
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);
      try {
        const r = await fetch('/upload/', { method: 'POST', body: fd });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || r.statusText);
        uploadedPath = data.path;
        $('fileStatus').textContent = 'Uploaded: ' + (data.filename || data.path);
        $('genBtn').disabled = false;
      } catch (e) {
        $('uploadErr').textContent = e.message || 'Upload failed.';
      }
      $('uploadBtn').disabled = false;
      $('uploadBtn').textContent = 'Upload';
    }

    async function generate() {
      if (!uploadedPath) { $('genErr').textContent = 'Upload a file first.'; return; }
      clearErr('genErr');
      $('outline').innerHTML = '';
      $('genBtn').disabled = true;
      $('genBtn').textContent = 'Generating...';
      try {
        const r = await fetch('/generate/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ path: uploadedPath })
        });
        const data = await r.json();
        if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : (data.detail && data.detail[0] ? data.detail[0].msg : r.statusText));
        const outline = data.outline || [];
        if (outline.length === 0) {
          $('outline').innerHTML = '<p class="meta">No slides generated.</p>';
        } else {
          $('outline').innerHTML = outline.map(function(s) {
            var points = (s.points || []).map(function(p) { return '<li>' + (p || '').replace(/</g,'&lt;') + '</li>'; }).join('');
            return '<div class="slide-card"><h3>Slide ' + (s.slide || '') + ': ' + (s.title || '').replace(/</g,'&lt;') + '</h3><ul>' + points + '</ul></div>';
          }).join('');
        }
      } catch (e) {
        $('genErr').textContent = e.message || 'Generate failed.';
      }
      $('genBtn').disabled = false;
      $('genBtn').textContent = 'Generate outline';
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    # If the React app has been built, serve it (so one public URL works everywhere).
    index_path = DIST_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return PREVIEW_HTML


@app.get("/api/status")
def api_status():
    return {"message": "AI Presentation Generator Running", "status": "ok"}


# Serve built React assets from dist/ (SPA fallback). This keeps the API routes working.
if DIST_DIR.exists():
    _static = StaticFiles(directory=str(DIST_DIR), html=True)

    @app.get("/{full_path:path}")
    async def spa_assets(request: Request, full_path: str):
        if full_path.startswith(("api/", "docs", "openapi.json", "upload/", "generate/")):
            return {"detail": "Not Found"}
        return await _static.get_response(full_path, request.scope)
