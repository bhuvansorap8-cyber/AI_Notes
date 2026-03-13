import React, { useState } from "react";
import API from "../../services/api";

export default function Upload({ setPath }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  const upload = async () => {
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await API.post("/upload/", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setPath(res.data.path);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="upload-row">
      <div className="upload-input">
        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
        />
        <span className="file-label">
          {file ? (
            <span className="file-name">{file.name}</span>
          ) : (
            "Choose a PDF or text file to start"
          )}
        </span>
      </div>
      <button
        className="primary-button"
        onClick={upload}
        disabled={uploading || !file}
      >
        {uploading ? "Uploading..." : "Upload & Attach"}
      </button>
    </div>
  );
}

