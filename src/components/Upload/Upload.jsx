import React, { useState } from "react";
import API, { baseURL } from "../../services/api.js";

export default function Upload({ setPath, setPastedText, onError }) {
  const [file, setFile] = useState(null);
  const [pastedText, setLocalPastedText] = useState("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [inputMode, setInputMode] = useState("paste"); // "paste" | "file"

  const handlePasteChange = (e) => {
    const text = e.target.value;
    setLocalPastedText(text);
    setPastedText?.(text);
    setFile(null);
    setPath?.("");
    setError(null);
  };

  const handleFileChange = (e) => {
    const f = e.target.files?.[0];
    setFile(f);
    if (f) {
      setLocalPastedText("");
      setPastedText?.("");
      setError(null);
    }
    e.target.value = "";
  };

  const upload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await API.post("/upload/", formData);
      setPath?.(res.data.path);
      setLocalPastedText("");
      setPastedText?.("");
    } catch (err) {
      const msg =
        err.code === "ERR_NETWORK"
          ? `Cannot reach the server. Make sure the backend is running at ${baseURL} (run: npm run dev)`
          : err.response?.data?.detail || err.message || "Upload failed.";
      setError(Array.isArray(msg) ? msg.join(" ") : String(msg));
      onError?.(msg);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="upload-row">
      <div className="input-tabs">
        <button
          type="button"
          className={`tab ${inputMode === "paste" ? "active" : ""}`}
          onClick={() => setInputMode("paste")}
        >
          Paste Text
        </button>
        <button
          type="button"
          className={`tab ${inputMode === "file" ? "active" : ""}`}
          onClick={() => setInputMode("file")}
        >
          Upload File
        </button>
      </div>

      {inputMode === "paste" ? (
        <textarea
          className="paste-textarea"
          placeholder="Paste your text here..."
          value={pastedText}
          onChange={handlePasteChange}
          rows={6}
        />
      ) : (
        <label className="upload-input upload-zone">
          <input
            type="file"
            accept=".pdf,.txt,.png,.jpg,.jpeg"
            onChange={handleFileChange}
            className="upload-file-input"
          />
          <span className="file-label">
            {file ? (
              <span className="file-name">{file.name}</span>
            ) : (
              "Choose a PDF, image, or text file to upload"
            )}
          </span>
        </label>
      )}

      {inputMode === "file" && file && (
        <button
          className="primary-button"
          onClick={upload}
          disabled={uploading}
        >
          {uploading ? "Uploading..." : "Upload & Attach"}
        </button>
      )}

      {error && (
        <p className="upload-error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
