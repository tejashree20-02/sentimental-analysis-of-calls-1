// src/pages/Upload.js
import React, { useState } from "react";
import { uploadAudio } from "../services/api";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a file first");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await uploadAudio(formData);
      setResult(res.data);
    } catch (err) {
      setError(err.message || "Upload failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold text-azure">Upload Call</h1>

      <input type="file" onChange={(e) => setFile(e.target.files[0])} disabled={loading} />

      <button
        onClick={handleUpload}
        disabled={loading || !file}
        className="bg-azure text-white px-4 py-2 mt-3 rounded disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? "Analyzing..." : "Analyze"}
      </button>

      {error && <div className="mt-3 text-red-600">{error}</div>}

      {result && (
        <div className="mt-5">
          <p><b>Text:</b> {result.transcription || "N/A"}</p>
          <p><b>Sentiment:</b> {result.sentiment || "N/A"}</p>
          <p><b>Confidence:</b> {result.confidence || "N/A"}</p>
        </div>
      )}
    </div>
  );
}