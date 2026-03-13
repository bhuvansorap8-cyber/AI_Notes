import React, { useState } from "react";
import Upload from "./components/Upload/Upload.jsx";
import OutlineViewer from "./components/OutlineViewer/OutlineViewer.jsx";
import API from "./services/api.js";

export default function App() {
  const [path, setPath] = useState("");
  const [outline, setOutline] = useState([]);
  const [loading, setLoading] = useState(false);

  const generate = async () => {
    if (!path) return;
    setLoading(true);
    try {
      const res = await API.post("/generate/", { path });
      setOutline(res.data.outline || []);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-root">
      <div className="app-shell">
        <header className="app-header">
          <div>
            <div className="app-title">
              AI Presentation Generator
              <span className="badge">MVP</span>
            </div>
            <p className="app-subtitle">
              Upload a document, auto-generate a slide outline, and refine your deck.
            </p>
          </div>
          <span className="ghost-button">FastAPI · React</span>
        </header>

        <main className="app-grid">
          <section className="card">
            <div className="card-header">
              <h2 className="card-title">1. Upload & Connect</h2>
            </div>
            <p className="card-muted">
              Choose a source document and attach it to the generator.
            </p>
            <Upload setPath={setPath} />
            <div style={{ marginTop: 14 }}>
              <button
                className="primary-button"
                onClick={generate}
                disabled={!path || loading}
              >
                {loading ? "Generating outline..." : "Generate Outline"}
              </button>
            </div>
          </section>

          <section className="card">
            <div className="card-header">
              <h2 className="card-title">2. Slide Outline</h2>
              {outline && outline.length > 0 && (
                <span className="status-pill">{outline.length} slides</span>
              )}
            </div>
            <p className="card-muted">
              Preview the AI-generated structure of your presentation.
            </p>
            <OutlineViewer outline={outline} />
          </section>
        </main>
      </div>
    </div>
  );
}

