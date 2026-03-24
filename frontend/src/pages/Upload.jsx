import React, { useState, useRef } from 'react'
import { uploadAudio } from '../services/api'
import '../styles/Upload.css'

export default function Upload() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(0)
  const [status, setStatus] = useState('idle') // idle, uploading, transcribing, analyzing, complete
  const fileInputRef = useRef(null)

  const handleFileSelect = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      // Validate file type
      const validTypes = ['audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/mp4', 'audio/x-m4a']
      if (!validTypes.some(type => selectedFile.type.startsWith(type.split('/')[0]))) {
        setError('❌ Invalid file type. Please upload an audio file (mp3, wav, ogg, m4a)')
        return
      }

      // Validate file size (max 25MB)
      const maxSize = 25 * 1024 * 1024
      if (selectedFile.size > maxSize) {
        setError('❌ File too large. Maximum size is 25MB')
        return
      }

      setFile(selectedFile)
      setError(null)
      setResult(null)
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError('❌ Please select a file first')
      return
    }

    setLoading(true)
    setError(null)
    setProgress(0)
    setStatus('uploading')

    try {
      const formData = new FormData()
      formData.append('file', file)

      // Show progress for upload
      const handleProgress = (percentCompleted) => {
        setProgress(percentCompleted)
        if (percentCompleted < 100) {
          setStatus('uploading')
        } else {
          setStatus('transcribing')
        }
      }

      // Simulate transcription progress
      const uploadPromise = uploadAudio(formData, handleProgress)

      // Show transcribing status
      const transcribingTimeout = setTimeout(() => {
        setStatus('transcribing')
      }, 500)

      // Show analyzing status
      const analyzingTimeout = setTimeout(() => {
        setStatus('analyzing')
      }, 2500)

      const res = await uploadPromise

      clearTimeout(transcribingTimeout)
      clearTimeout(analyzingTimeout)

      setStatus('complete')
      setProgress(100)
      setResult(res.data)
      setFile(null) // Reset file input
    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.')
      setStatus('idle')
      console.error('Upload error:', err)
    } finally {
      setLoading(false)
    }
  }

  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return '#10b981' // green
      case 'negative':
        return '#ef4444' // red
      case 'neutral':
        return '#f59e0b' // amber
      default:
        return '#6b7280' // gray
    }
  }

  const getSentimentEmoji = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return '😊'
      case 'negative':
        return '😞'
      case 'neutral':
        return '😐'
      default:
        return '❓'
    }
  }

  const getStatusMessage = () => {
    switch (status) {
      case 'uploading':
        return '📤 Uploading audio file...'
      case 'transcribing':
        return '🎙️ Transcribing audio to text...'
      case 'analyzing':
        return '🧠 Analyzing sentiment...'
      case 'complete':
        return '✅ Analysis complete!'
      default:
        return 'Ready to analyze'
    }
  }

  return (
    <div className="upload-container">
      <div className="upload-card">
        <div className="upload-header">
          <h1>🎙️ Upload & Analyze</h1>
          <p>Upload an audio file to analyze sentiment in real-time</p>
        </div>

        {/* File Input Section */}
        <div className="file-input-section">
          <label className="file-label">Select audio file:</label>
          <div
            className="file-drop-zone"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault()
              const droppedFile = e.dataTransfer.files[0]
              if (droppedFile) {
                handleFileSelect({ target: { files: [droppedFile] } })
              }
            }}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="audio/*"
              onChange={handleFileSelect}
              disabled={loading}
              style={{ display: 'none' }}
            />
            {file ? (
              <div className="file-info">
                <p className="file-icon">🎵</p>
                <p className="file-name">{file.name}</p>
                <p className="file-size">
                  {(file.size / 1024 / 1024).toFixed(2)} MB
                </p>
                <button
                  className="change-file-btn"
                  onClick={(e) => {
                    e.stopPropagation()
                    fileInputRef.current?.click()
                  }}
                >
                  Change File
                </button>
              </div>
            ) : (
              <div className="drop-text">
                <p className="drop-icon">📁</p>
                <p className="drop-title">Drag audio file here or click to select</p>
                <p className="drop-subtitle">Supports: MP3, WAV, OGG, M4A</p>
                <p className="drop-size">Max size: 25MB</p>
              </div>
            )}
          </div>
        </div>

        {/* Progress Section */}
        {loading && (
          <div className="progress-section">
            <p className="status-message">{getStatusMessage()}</p>
            <div className="progress-container">
              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{
                    width: `${Math.min(progress, 100)}%`,
                    transition: 'width 0.3s ease',
                  }}
                />
              </div>
              <p className="progress-text">{Math.round(progress)}%</p>
            </div>
          </div>
        )}

        {/* Upload Button */}
        <button
          onClick={handleUpload}
          disabled={loading || !file}
          className="upload-button"
        >
          {loading ? '⏳ Processing...' : '🚀 Analyze Sentiment'}
        </button>

        {/* Error Message */}
        {error && (
          <div className="error-box">
            <p className="error-title">Error</p>
            <p className="error-message">{error}</p>
          </div>
        )}

        {/* Results Section */}
        {result && (
          <div className="results-section">
            <h2>📊 Analysis Results</h2>

            {/* Transcription */}
            <div className="result-item">
              <label className="result-label">📝 Transcription:</label>
              <div className="transcription-box">
                <p>{result.transcription || 'N/A'}</p>
              </div>
            </div>

            {/* Sentiment Badge */}
            <div className="result-item">
              <label className="result-label">💭 Sentiment:</label>
              <div className="sentiment-badge" style={{ borderColor: getSentimentColor(result.sentiment) }}>
                <span className="sentiment-emoji">{getSentimentEmoji(result.sentiment)}</span>
                <span
                  className="sentiment-label"
                  style={{ color: getSentimentColor(result.sentiment) }}
                >
                  {result.sentiment?.toUpperCase() || 'N/A'}
                </span>
              </div>
            </div>

            {/* Confidence Score */}
            <div className="result-item">
              <label className="result-label">🎯 Confidence Score:</label>
              <div className="confidence-section">
                <div className="confidence-bar-container">
                  <div className="confidence-bar">
                    <div
                      className="confidence-fill"
                      style={{
                        width: `${(result.confidence || 0) * 100}%`,
                        backgroundColor: getSentimentColor(result.sentiment),
                      }}
                    />
                  </div>
                </div>
                <p className="confidence-text">
                  {((result.confidence || 0) * 100).toFixed(1)}% confident
                </p>
              </div>
            </div>

            {/* Sentiment Details */}
            <div className="sentiment-details">
              <div className="detail-card">
                <p className="detail-label">Accuracy</p>
                <p className="detail-value">{((result.confidence || 0) * 100).toFixed(1)}%</p>
              </div>
              <div className="detail-card">
                <p className="detail-label">Model</p>
                <p className="detail-value">TF-IDF + LR</p>
              </div>
              <div className="detail-card">
                <p className="detail-label">Language</p>
                <p className="detail-value">Detected</p>
              </div>
            </div>

            {/* Reset Button */}
            <button
              onClick={() => {
                setResult(null)
                setFile(null)
                setProgress(0)
                setStatus('idle')
              }}
              className="reset-button"
            >
              Analyze Another File
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
