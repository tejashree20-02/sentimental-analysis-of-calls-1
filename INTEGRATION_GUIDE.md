# FDS 2 - Quick Integration Guide
## Complete Setup & Integration Instructions

---

## 🎯 Current State

### ✅ What's Already Done
- React frontend scaffold (Vite + Tailwind) ✓
- Backend FastAPI application structure ✓
- ML sentiment model (scikit-learn) ✓
- Upload and Dashboard components created ✓
- API client (axios) configured ✓

### ⚠️ What Needs to Be Done
1. Integrate Upload and Dashboard pages into main App.jsx
2. Add React Router for navigation
3. Create main layout with navigation
4. Implement error boundaries
5. Add environment variables
6. Complete backend implementation
7. Test end-to-end flow

---

## 🔧 Step 1: Update Frontend App.jsx

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\src\App.jsx`

```jsx
import { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Upload from './pages/Upload'
import Dashboard from './pages/Dashboard'
import './App.css'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        {/* Navigation Header */}
        <nav className="bg-azure shadow">
          <div className="max-w-7xl mx-auto px-4 py-4">
            <div className="flex justify-between items-center">
              <h1 className="text-2xl font-bold text-white">🎙️ Sentiment Analysis</h1>
              <div className="space-x-4">
                <Link
                  to="/"
                  className="text-white hover:bg-blue-700 px-3 py-2 rounded"
                >
                  Upload
                </Link>
                <Link
                  to="/dashboard"
                  className="text-white hover:bg-blue-700 px-3 py-2 rounded"
                >
                  Dashboard
                </Link>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Upload />} />
            <Route path="/dashboard" element={<Dashboard />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
```

---

## 🔧 Step 2: Create API Service

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\src\services\api.js`

```javascript
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
})

export const uploadAudio = async (formData) => {
  try {
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response
  } catch (error) {
    console.error('Upload error:', error)
    throw error
  }
}

export const predictText = async (text) => {
  try {
    const response = await api.post('/predict', { text })
    return response
  } catch (error) {
    console.error('Prediction error:', error)
    throw error
  }
}

export const getDashboard = async () => {
  try {
    const response = await api.get('/dashboard')
    return response
  } catch (error) {
    console.error('Dashboard error:', error)
    throw error
  }
}

export default api
```

---

## 🔧 Step 3: Create Upload Page Component

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\src\pages\Upload.jsx`

```jsx
import React, { useState } from "react"
import { uploadAudio } from "../services/api"

export default function Upload() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a file first")
      return
    }

    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append("file", file)

      const res = await uploadAudio(formData)
      setResult(res.data)
      setFile(null) // Reset file input
    } catch (err) {
      setError(
        err.response?.data?.detail || 
        err.message || 
        "Upload failed. Please try again."
      )
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-lg shadow p-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-6">📁 Upload Audio</h1>

        {/* File Input */}
        <div className="mb-6">
          <label className="block text-gray-700 font-semibold mb-2">
            Select audio file (mp3, wav, m4a):
          </label>
          <input
            type="file"
            accept="audio/*"
            onChange={(e) => setFile(e.target.files[0])}
            disabled={loading}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg cursor-pointer disabled:opacity-50"
          />
          {file && (
            <p className="text-sm text-gray-600 mt-2">
              Selected: {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
            </p>
          )}
        </div>

        {/* Upload Button */}
        <button
          onClick={handleUpload}
          disabled={loading || !file}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed text-white font-bold py-3 px-6 rounded-lg transition"
        >
          {loading ? "🔄 Analyzing..." : "✨ Analyze Sentiment"}
        </button>

        {/* Error Message */}
        {error && (
          <div className="mt-4 bg-red-50 border border-red-300 rounded-lg p-4">
            <p className="text-red-700 font-semibold">❌ Error</p>
            <p className="text-red-600 text-sm">{error}</p>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="mt-6 bg-green-50 border border-green-300 rounded-lg p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">✅ Results</h2>

            {/* Transcription */}
            <div className="mb-4">
              <p className="font-semibold text-gray-700">📝 Transcription:</p>
              <p className="mt-2 text-gray-600 bg-white p-3 rounded border border-gray-200">
                {result.transcription || "N/A"}
              </p>
            </div>

            {/* Sentiment */}
            <div className="mb-4">
              <p className="font-semibold text-gray-700">💭 Sentiment:</p>
              <div className="mt-2">
                <span
                  className={`inline-block px-4 py-2 rounded-lg font-bold text-white ${
                    result.sentiment === "positive"
                      ? "bg-green-500"
                      : result.sentiment === "negative"
                      ? "bg-red-500"
                      : "bg-yellow-500"
                  }`}
                >
                  {result.sentiment?.toUpperCase() || "N/A"}
                </span>
              </div>
            </div>

            {/* Confidence */}
            <div>
              <p className="font-semibold text-gray-700">🎯 Confidence:</p>
              <div className="mt-2">
                <div className="w-full bg-gray-200 rounded-full h-4">
                  <div
                    className={`h-4 rounded-full ${
                      result.confidence > 0.7
                        ? "bg-green-500"
                        : result.confidence > 0.5
                        ? "bg-yellow-500"
                        : "bg-red-500"
                    }`}
                    style={{ width: `${(result.confidence || 0) * 100}%` }}
                  />
                </div>
                <p className="mt-1 text-sm text-gray-600">
                  {((result.confidence || 0) * 100).toFixed(1)}%
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
```

---

## 🔧 Step 4: Create Dashboard Component

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\src\pages\Dashboard.jsx`

```jsx
import { useEffect, useState } from "react"
import { PieChart, Pie, Cell, Legend, Tooltip, ResponsiveContainer } from "recharts"
import { getDashboard } from "../services/api"

export default function Dashboard() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      setLoading(true)
      const res = await getDashboard()
      setData(res.data.sentiments || [])
    } catch (err) {
      setError(err.message || "Failed to load dashboard data")
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const COLORS = {
    positive: "#10b981", // Green
    negative: "#ef4444", // Red
    neutral: "#f59e0b", // Amber
  }

  if (loading) {
    return (
      <div className="text-center py-12">
        <p className="text-lg text-gray-600">📊 Loading analytics...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-300 rounded-lg p-4">
        <p className="text-red-700 font-semibold">❌ Error</p>
        <p className="text-red-600 text-sm">{error}</p>
        <button
          onClick={fetchData}
          className="mt-4 bg-red-600 hover:bg-red-700 text-white py-2 px-4 rounded"
        >
          Retry
        </button>
      </div>
    )
  }

  const isEmpty = data.length === 0

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow p-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-6">📊 Sentiment Analytics</h1>

        {isEmpty ? (
          <div className="text-center py-12 bg-gray-50 rounded-lg">
            <p className="text-gray-600 text-lg">No data yet</p>
            <p className="text-gray-500">Upload some audio files to see analytics</p>
          </div>
        ) : (
          <div>
            {/* Chart */}
            <div className="mb-8">
              <ResponsiveContainer width="100%" height={400}>
                <PieChart>
                  <Pie
                    data={data}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}`}
                    outerRadius={120}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {data.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[entry.name] || "#888"} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `${value} calls`} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Statistics */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {data.map((item) => (
                <div
                  key={item.name}
                  className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg p-4 border-l-4"
                  style={{ borderColor: COLORS[item.name] }}
                >
                  <p className="text-sm text-gray-600 capitalize">{item.name}</p>
                  <p className="text-3xl font-bold" style={{ color: COLORS[item.name] }}>
                    {item.value}
                  </p>
                </div>
              ))}
            </div>

            {/* Total Count */}
            <div className="mt-6 text-center">
              <p className="text-gray-600">
                <span className="font-semibold text-lg">
                  {data.reduce((sum, item) => sum + item.value, 0)}
                </span>{" "}
                total calls analyzed
              </p>
            </div>
          </div>
        )}

        {/* Refresh Button */}
        <button
          onClick={fetchData}
          className="mt-6 w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded"
        >
          🔄 Refresh
        </button>
      </div>
    </div>
  )
}
```

---

## 🔧 Step 5: Create Pages Directory Structure

Run in terminal:
```bash
cd c:\Users\teja2\Desktop\FDS 2\frontend\src

# Create pages directory if it doesn't exist
mkdir pages 2>$null

# Move the uploaded files or create new ones
# The Upload.jsx and Dashboard.jsx files created above should go here
```

---

## 🔧 Step 6: Update package.json with React Router

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\package.json`

Add to dependencies:
```json
{
  "dependencies": {
    "react": "^19.2.4",
    "react-dom": "^19.2.4",
    "react-router-dom": "^6.x",
    "axios": "^1.x",
    "recharts": "^2.x"
  }
}
```

Then run:
```bash
cd frontend
npm install
```

---

## 🔧 Step 7: Create Environment Configuration

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\.env`

```
VITE_API_URL=http://localhost:8000
```

**File:** `c:\Users\teja2\Desktop\FDS 2\frontend\.env.production`

```
VITE_API_URL=https://api.yourdomain.com
```

---

## 🔧 Step 8: Backend Implementation

### Create Backend Structure

```bash
cd "c:\Users\teja2\Desktop\FDS 2\BACKEND (FastAPI)"

# Create Python structure
python -m venv venv
venv\Scripts\activate

# Create main.py, services/ directory, etc.
```

### **File:** `c:\Users\teja2\Desktop\FDS 2\BACKEND (FastAPI)\main.py`

```python
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import sys

# Add ML service to path
sys.path.append("../ML service(scikit-learn)")

# Import services
from services.speech import transcribe
from services.sentiment import predict
from services.storage import upload_file
from services.db import save_call, get_analytics

app = FastAPI()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Sentiment Analysis API is running"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        # Save to Azure Blob Storage
        file_url = await upload_file(file)
        
        # Transcribe using Whisper
        transcription = await transcribe(file)
        
        # Predict sentiment
        result = predict(transcription)
        
        # Save to database
        save_call(transcription, result)
        
        return {
            "transcription": transcription,
            "sentiment": result["label"],
            "confidence": result["confidence"]
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": str(e)})

@app.post("/predict")
async def predict_endpoint(data: dict):
    try:
        result = predict(data.get("text", ""))
        return result
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": str(e)})

@app.get("/dashboard")
async def dashboard():
    try:
        analytics = get_analytics()
        return analytics
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### **File:** `c:\Users\teja2\Desktop\FDS 2\BACKEND (FastAPI)\services\db.py`

```python
import sqlite3
from datetime import datetime

DB_PATH = "calls.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            confidence REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def save_call(text, result):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO calls (text, sentiment, confidence) VALUES (?, ?, ?)",
        (text, result["label"], result["confidence"])
    )
    conn.commit()
    conn.close()

def get_analytics():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT sentiment, COUNT(*) FROM calls GROUP BY sentiment")
    rows = cursor.fetchall()
    conn.close()
    
    data = [{"name": row[0], "value": row[1]} for row in rows]
    return {"sentiments": data}

# Initialize database on import
init_db()
```

### **File:** `c:\Users\teja2\Desktop\FDS 2\BACKEND (FastAPI)\services\sentiment.py`

```python
import sys
sys.path.append("../ML service(scikit-learn)")

from predict import predict as ml_predict

def predict(text):
    """Wrapper around ML model prediction"""
    result = ml_predict(text)
    
    # Optional: Add alerting logic
    if result["label"] == "negative":
        print(f"⚠️ ALERT: Negative sentiment detected in: {text[:50]}...")
    
    return result
```

---

## 🚀 Installation & Launch Checklist

### **1. Frontend Setup**
```bash
cd c:\Users\teja2\Desktop\FDS 2\frontend

# Install dependencies
npm install

# Run dev server
npm run dev
# Should show: ➜ Local: http://localhost:5173/
```

### **2. Backend Setup**
```bash
cd "c:\Users\teja2\Desktop\FDS 2\BACKEND (FastAPI)"

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn python-multipart azure-storage-blob openai

# Run backend
uvicorn main:app --reload
# Should show: Uvicorn running on http://127.0.0.1:8000
```

### **3. Test the Application**
1. Open http://localhost:5173/ in browser
2. You should see the app with Upload and Dashboard navigation
3. Try uploading an audio file
4. Check if results appear
5. Navigate to Dashboard to see analytics

---

## ✅ Success Criteria

- ✅ Frontend loads on http://localhost:5173/
- ✅ Navigation between Upload and Dashboard works
- ✅ Can select and upload audio file
- ✅ Transcription appears after upload
- ✅ Sentiment label and confidence score displayed
- ✅ Dashboard shows sentiment distribution
- ✅ No console errors
- ✅ API calls succeed (check Network tab)

---

## 🐛 Troubleshooting

### **Problem: Frontend won't load**
```
Solution: 
1. Check if npm run dev is running in frontend folder
2. Check port 5173 is available
3. Clear browser cache (Ctrl+Shift+Delete)
```

### **Problem: Can't upload file**
```
Solution:
1. Check backend is running: http://localhost:8000
2. Check network tab in DevTools for error
3. Check backend logs for error messages
4. Verify CORS configuration in main.py
```

### **Problem: ML model not found**
```
Solution:
1. Run c:\Users\teja2\Desktop\FDS 2\ML service(scikit-learn)\model.py
2. This will create model.pkl and vectorizer.pkl
3. Place them in services directory or update path in predict.py
```

### **Problem: Azure Blob Storage errors**
```
Solution:
1. Add AZURE_STORAGE_CONNECTION_STRING to environment
2. Or modify storage.py to mock Azure (for testing)
3. Or remove storage upload and save locally
```

---

## 📝 Next Steps

1. ✅ Integrate components (this guide)
2. ⬜ Complete backend services (speech, storage, db)
3. ⬜ Test end-to-end flow
4. ⬜ Add proper error handling
5. ⬜ Implement authentication
6. ⬜ Add unit tests
7. ⬜ Deploy to Azure

---

**Status:** Ready to implement
**Last Updated:** March 24, 2026
