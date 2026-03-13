import React, { useState, useEffect } from "react";
import Upload from "./components/Upload/Upload.jsx";
import OutlineViewer from "./components/OutlineViewer/OutlineViewer.jsx";
import API, { baseURL } from "./services/api.js";

function LogoIcon() {
  return (
    <svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="14" cy="14" r="9" stroke="currentColor" strokeWidth="2" fill="none" />
      <path d="M19 19l6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      <path d="M10 11h8M13 8v6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function HomePage({ onGoToCreate, onGoToStudent, onGoToSavesTime }) {
  return (
    <section className="home-page">
      <div className="home-hero">
        <h1 className="home-headline">AI Notes Generator</h1>
        <p className="home-subtitle">Quickly generate concise notes from text using AI. Paste your content or upload a file to get started.</p>
        <button type="button" className="generate-button home-cta" onClick={onGoToCreate}>
          Generate Notes
        </button>
      </div>
      <section className="features-section">
        <button type="button" className="feature-card" onClick={onGoToStudent}>
          <span className="feature-icon">🎓</span>
          <span className="feature-text">Ideal for Students</span>
        </button>
        <button type="button" className="feature-card" onClick={onGoToSavesTime}>
          <span className="feature-icon">⏱</span>
          <span className="feature-text">Saves Time</span>
        </button>
        <button type="button" className="feature-card" onClick={onGoToCreate}>
          <span className="feature-icon">📋</span>
          <span className="feature-text">Summarizes Documents</span>
        </button>
      </section>
    </section>
  );
}

function AboutPage() {
  const [showProjectInfo, setShowProjectInfo] = useState(false);

  const handleShowProject = () => {
    setShowProjectInfo(true);
  };

  return (
    <section className="about-page">
      <h1 className="about-headline">about</h1>
      <p className="about-intro">Learn more about this project.</p>
      <button type="button" className="generate-button about-btn" onClick={handleShowProject}>
        Tell me about the project
      </button>
      {showProjectInfo && (
        <div className="project-description">
          <h2>AI Tool for Automatic Notes Generation</h2>
          <p>
            An AI Notes Generator is a tool that converts raw information or text into structured, easy-to-read notes using
            Artificial Intelligence. You provide input such as a paragraph, document, lecture text, or topic, and the AI analyzes
            the content and generates summarized key points automatically.
          </p>
          <p>
            The tool works like a chatbot interface where you enter information in a text box. The AI processes the input using
            Natural Language Processing (NLP) techniques to understand the meaning of the text, then extracts the most important
            ideas and turns them into short, clear notes or bullet points.
          </p>
          <p>
            For example, if you enter a long paragraph about Artificial Intelligence, the AI will read the text, identify important
            concepts, and generate notes such as key points, headings, and summaries. This helps students and professionals save
            time because they do not need to manually read and summarize large amounts of text.
          </p>
          <p><strong>Example input:</strong></p>
          <p>
            Artificial Intelligence is a branch of computer science that focuses on creating intelligent machines that can perform
            tasks that normally require human intelligence.
          </p>
          <p><strong>AI generated notes:</strong></p>
          <ul>
            <li>Artificial Intelligence is a branch of computer science.</li>
            <li>It focuses on creating intelligent machines.</li>
            <li>These machines can perform tasks that normally require human intelligence.</li>
          </ul>
          <p><strong>Benefits:</strong></p>
          <ul>
            <li>Saves time in note making.</li>
            <li>Converts long text into short summaries.</li>
            <li>Helps in studying and revision.</li>
            <li>Easy to use like a chatbot.</li>
          </ul>
          <p>
            In this project, the frontend provides the text box and buttons, and the backend AI model or API (FastAPI + LLMs or
            rule-based logic) processes the input and returns structured notes that are shown in the interface.
          </p>
        </div>
      )}
    </section>
  );
}

function CreateNotesPage({ path, setPath, pastedText, setPastedText, outline, setOutline, loading, setLoading, error, setError, studentMode }) {
  const canGenerate = path || (pastedText && pastedText.trim());
  const mode = studentMode ? "student" : "notes";
  const generatePayload = path ? { path, mode } : { text: pastedText.trim(), mode };

  const generate = async () => {
    if (!canGenerate) return;
    setLoading(true);
    setError(null);
    try {
      const res = await API.post("/generate/", generatePayload);
      setOutline(res.data.outline || []);
    } catch (err) {
      const msg =
        err.code === "ERR_NETWORK"
          ? `Cannot reach the backend at ${baseURL}. Open a terminal in the project folder and run: npm run dev`
          : err.response?.data?.detail || err.message || "Failed to generate outline.";
      setError(Array.isArray(msg) ? msg.join(" ") : msg);
      setOutline([]);
    } finally {
      setLoading(false);
    }
  };

function SavesTimePage({ savedFiles }) {
  return (
    <section className="about-page">
      <h1 className="about-headline">Saves Time</h1>
      <p className="about-intro">
        Here you can quickly access the files and notes you have already saved, so you do not need to upload or generate them again.
      </p>
      {savedFiles.length === 0 ? (
        <p className="about-intro">No saved notes yet. Generate notes and click \"Save Notes\" to store them here.</p>
      ) : (
        <section className="features-section">
          {savedFiles.map((file) => (
            <div key={file.id} className="feature-card">
              <span className="feature-icon">📄</span>
              <span className="feature-text">{file.name}</span>
            </div>
          ))}
        </section>
      )}
    </section>
  );
}

  return (
    <section className="hero-section">
      <div className="hero-content">
        <h1 className="hero-headline">
          AI Notes Generator
          <span className="hero-headline-accent"> from Text</span>
        </h1>
        <p className="hero-subtitle">
          {studentMode
            ? "Paste or upload your study material and get an easy-to-understand explanation, ideal for students."
            : "Quickly generate concise notes from longer text using AI."}
        </p>
        <div id="input-zone" className="input-zone">
          <Upload setPath={setPath} setPastedText={setPastedText} />
        </div>
        {error && <p className="input-error">{error}</p>}
        <button
          className="generate-button"
          onClick={generate}
          disabled={!canGenerate || loading}
        >
          {loading ? "Generating notes..." : "Generate Notes"}
        </button>
      </div>
      <div className="preview-panel">
        <div className="preview-mockup">
          <div className="preview-screen">
            <div className="preview-header">
              <span className="preview-doc-icon">📄</span>
              <span className="preview-title">AI Notes</span>
            </div>
            <div className="preview-body">
              <OutlineViewer outline={outline} />
            </div>
          </div>
          <div className="preview-base" />
        </div>
      </div>
    </section>
  );
}

export default function App() {
  const [page, setPage] = useState("home");
  const [path, setPath] = useState("");
  const [pastedText, setPastedText] = useState("");
  const [outline, setOutline] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendOk, setBackendOk] = useState(null);
  const [studentMode, setStudentMode] = useState(false);
  const [savedFiles, setSavedFiles] = useState([]);

  useEffect(() => {
    let cancelled = false;
    const check = () => {
      API.get("/api/status")
        .then(() => !cancelled && setBackendOk(true))
        .catch(() => !cancelled && setBackendOk(false));
    };
    check();
    const id = setInterval(check, 5000);
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  const handleSaveNotes = () => {
    if (!outline || outline.length === 0) return;
    const lines = outline
      .map((item) => {
        const title = item.title || `Slide ${item.slide || ""}`;
        const points = (item.points || []).map((p) => `- ${p}`).join("\n");
        return `Slide ${item.slide || ""}: ${title}\n${points}`;
      })
      .join("\n\n");
    setSavedFiles((prev) => {
      const name = path ? path.split("/").pop() || "Uploaded file" : `Notes ${prev.length + 1}`;
      const id = Date.now() + Math.random();
      return [...prev, { id, name, content: lines }];
    });
  };

  return (
    <div className="app-root">
      <header className="app-header">
        <button
          type="button"
          className="header-brand header-brand-btn"
          onClick={() => {
            setPage("home");
            setStudentMode(false);
          }}
        >
          <span className="logo-icon"><LogoIcon /></span>
          <span className="header-title">AI Notes Generator</span>
        </button>
        <nav className="header-nav">
          {backendOk === false && (
            <span className="backend-status offline">● Backend offline — run: npm run dev</span>
          )}
          {backendOk === true && (
            <span className="backend-status online">● Backend connected</span>
          )}
          <button
            type="button"
            className={`nav-link ${page === "home" ? "active" : ""}`}
            onClick={() => {
              setPage("home");
              setStudentMode(false);
            }}
          >
            <span className="nav-icon">⌂</span> Home
          </button>
          <button
            type="button"
            className={`nav-link ${page === "create" ? "active" : ""}`}
            onClick={() => {
              setPage("create");
              setStudentMode(false);
            }}
          >
            <span className="nav-icon">✎</span> Create Notes
          </button>
          <button
            type="button"
            className={`nav-link ${page === "about" ? "active" : ""}`}
            onClick={() => setPage("about")}
          >
            <span className="nav-icon"></span> about
          </button>
        </nav>
      </header>

      <main className="app-main">
        {page === "home" && (
          <HomePage
            onGoToCreate={() => {
              setStudentMode(false);
              setPage("create");
            }}
            onGoToStudent={() => {
              setStudentMode(true);
              setPage("create");
            }}
            onGoToSavesTime={() => {
              setStudentMode(false);
              setPage("saves");
            }}
          />
        )}
        {page === "about" && <AboutPage />}
        {page === "saves" && <SavesTimePage savedFiles={savedFiles} />}
        {page === "create" && (
          <>
            <CreateNotesPage
              path={path}
              setPath={setPath}
              pastedText={pastedText}
              setPastedText={setPastedText}
              outline={outline}
              setOutline={setOutline}
              loading={loading}
              setLoading={setLoading}
              error={error}
              setError={setError}
              studentMode={studentMode}
            />
            <section className="features-section">
              <button
                type="button"
                className="feature-card"
                onClick={() => {
                  setStudentMode(true);
                  document.getElementById("input-zone")?.scrollIntoView({ behavior: "smooth" });
                }}
              >
                <span className="feature-icon">🎓</span>
                <span className="feature-text">Ideal for Students</span>
              </button>
              <button
                type="button"
                className="feature-card"
                onClick={() => {
                  setStudentMode(false);
                  setPage("saves");
                }}
              >
                <span className="feature-icon">⏱</span>
                <span className="feature-text">Saves Time</span>
              </button>
              <button
                type="button"
                className="generate-button"
                onClick={handleSaveNotes}
                disabled={!outline || outline.length === 0}
              >
                Save Notes
              </button>
              <button
                type="button"
                className="feature-card"
                onClick={() => {
                  setStudentMode(false);
                  document.getElementById("input-zone")?.scrollIntoView({ behavior: "smooth" });
                }}
              >
                <span className="feature-icon">📋</span>
                <span className="feature-text">Summarizes Documents</span>
              </button>
            </section>
            {savedFiles.length > 0 && (
              <section className="features-section">
                {savedFiles.map((file) => (
                  <div key={file.id} className="feature-card">
                    <span className="feature-icon">📄</span>
                    <span className="feature-text">{file.name}</span>
                  </div>
                ))}
              </section>
            )}
          </>
        )}
      </main>
    </div>
  );
}
