# FDS 2 Project - Comprehensive Analysis
## Sentiment Analysis Platform for Audio & Text

---

## 📊 Executive Summary

This is a **full-stack sentiment analysis application** that:
- ✅ Accepts audio file uploads from users
- ✅ Transcribes audio to text using OpenAI Whisper
- ✅ Analyzes sentiment using a scikit-learn ML model
- ✅ Stores results in a SQLite database
- ✅ Displays analytics via an interactive dashboard

**Tech Stack:**
- **Frontend:** React + Vite + Tailwind CSS + JavaScript
- **Backend:** FastAPI + Python
- **ML:** scikit-learn (TF-IDF + Logistic Regression)
- **Database:** SQLite
- **Storage:** Azure Blob Storage
- **Speech-to-Text:** OpenAI Whisper API

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                             │
│                   (React + Vite + Tailwind)                      │
│                                                                   │
│  ┌─────────────────────┐          ┌──────────────────────┐      │
│  │   Upload Page       │          │   Dashboard Page     │      │
│  │ - File selector     │          │ - Sentiment charts   │      │
│  │ - Upload button     │          │ - Analytics display  │      │
│  │ - Result display    │          │ - Real-time updates  │      │
│  └─────────────────────┘          └──────────────────────┘      │
│                                                                   │
└────────────────────────┬──────────────────────────────────────────┘
                         │ HTTP Requests (Axios)
                         │ (REST API calls)
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND (Python)                       │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  POST /upload                                               │ │
│  │  - Receives: Audio file (mp3, wav, m4a, etc.)             │ │
│  │  - Validates: File type, size                              │ │
│  │  - Process:                                                 │ │
│  │    1. Save to Azure Blob Storage                          │ │
│  │    2. Call OpenAI Whisper API for transcription           │ │
│  │    3. Send transcription to ML service for sentiment      │ │
│  │    4. Save results to SQLite database                     │ │
│  │  - Returns: {transcription, sentiment, confidence}        │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  POST /predict                                              │ │
│  │  - Receives: {text: "user input"}                          │ │
│  │  - Process: Send to ML service for sentiment analysis      │ │
│  │  - Returns: {label, confidence}                            │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  GET /dashboard                                             │ │
│  │  - Process: Query database for sentiment distribution      │ │
│  │  - Returns: {sentiments: [{name, value}, ...]}            │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
└──┬───────────┬──────────────────────────────┬───────────────────┘
   │           │                              │
   ▼           ▼                              ▼
┌─────────┐  ┌──────────┐          ┌──────────────────────┐
│ Azure   │  │ OpenAI   │          │  ML Service          │
│ Blob    │  │ Whisper  │          │  (scikit-learn)      │
│ Storage │  │ API      │          │                      │
│         │  │          │          │ ┌────────────────┐   │
│ Stores: │  │ Input:   │          │ │ TF-IDF Vector  │   │
│ - Audio │  │ - Audio  │          │ │ Logistic Reg   │   │
│ - Blobs │  │ Output:  │          │ └────────────────┘   │
└─────────┘  │ - Text   │          │                      │
             └──────────┘          │ Input: Transcription │
                                   │ Output: {label,      │
                                   │         confidence}  │
                                   └──────────────────────┘
   ▼
┌──────────────────────────┐
│  SQLite Database         │
│  (calls.db)              │
│                          │
│  Table: calls            │
│  ├─ id (int)             │
│  ├─ text (string)        │
│  ├─ sentiment (string)   │
│  ├─ confidence (float)   │
│  └─ timestamp (datetime) │
└──────────────────────────┘
```

---

## 🔄 Complete Data Flow: From Audio to Sentiment

### **Step 1: User Uploads Audio File**
```javascript
// Frontend: src/pages/Upload.js
User selects audio file → Click "Analyze" button → 
FormData with file → axios POST /upload
```

### **Step 2: Backend Processes Upload**
```python
# Backend: main.py - POST /upload endpoint
├─ Receive audio file
├─ Save to Azure Blob Storage (storage.upload_file)
├─ Transcribe using OpenAI Whisper (speech.transcribe)
├─ Extract text from audio
└─ Pass text to ML service
```

### **Step 3: Speech-to-Text Conversion**
```python
# Backend: services/speech.py
Input: Audio file (mp3, wav, m4a, etc.)
↓
OpenAI Whisper API
↓
Output: Transcribed text (English/Multi-language)
Example: "Good morning, thank you for your service"
```

### **Step 4: Sentiment Analysis (ML Service)**
```python
# ML Service: predict.py
Input: "Good morning, thank you for your service"
↓
1. Vectorization (TF-IDF):
   - "good" → [0.5, 0.2, 0.1, ...]
   - "thank" → [0.3, 0.8, 0.2, ...]
   - "service" → [0.4, 0.3, 0.9, ...]
↓
2. Logistic Regression Classification:
   - Model learned patterns from training data
   - Positive words/patterns → Higher positive score
   - Negative words/patterns → Higher negative score
↓
3. Confidence Scoring:
   - model.predict_proba() → [0.15, 0.75, 0.10]
   - max(probabilities) = 0.75 → Confidence: 75%
↓
Output: {
  "label": "positive",
  "confidence": 0.75
}
```

### **Step 5: Store Results**
```python
# Backend: services/db.py - save_call()
INSERT INTO calls (text, sentiment, confidence)
VALUES (
  "Good morning, thank you for your service",
  "positive",
  0.75
)
```

### **Step 6: Return to Frontend**
```json
Response from /upload:
{
  "transcription": "Good morning, thank you for your service",
  "sentiment": "positive",
  "confidence": 0.75
}
```

### **Step 7: Display Results**
```javascript
// Frontend: Upload.js
Display in result section:
- Text: Good morning, thank you for your service
- Sentiment: positive (green indicator)
- Confidence: 75%
```

### **Step 8: Dashboard Analytics**
```javascript
// Frontend: Dashboard.js
GET /dashboard → Backend queries analytics
↓
SELECT sentiment, COUNT(*) FROM calls GROUP BY sentiment
↓
Returns:
{
  "sentiments": [
    {"name": "positive", "value": 45},
    {"name": "negative", "value": 12},
    {"name": "neutral", "value": 23}
  ]
}
↓
Recharts displays PieChart with sentiment distribution
```

---

## 📁 Project Structure & Files

### **Frontend (React + Vite)**
```
frontend/
├── index.html                 # React DOM mount point
├── package.json              # Dependencies: react, axios, recharts
├── vite.config.js            # Vite bundler config
├── src/
│   ├── main.jsx              # React entry point (v19.2.4)
│   ├── App.jsx               # Main component (boilerplate)
│   ├── App.css               # App styling
│   ├── index.css             # Global styles
│   ├── services/
│   │   └── api.js            # Axios instance with API methods
│   │       ├── uploadAudio(formData)
│   │       ├── predictText(text)
│   │       └── getDashboard()
│   └── pages/
│       ├── Upload.js         # Audio upload component
│       │   ├── File input
│       │   ├── Upload handler with error handling
│       │   └── Result display (transcription, sentiment, confidence)
│       └── Dashboard.js      # Analytics component
│           ├── Fetch sentiment data
│           ├── PieChart visualization (Recharts)
│           └── Color-coded by sentiment type
└── public/                   # Static assets
```

### **Backend (FastAPI)**
```
BACKEND (FastAPI)/
├── Main App                  # main.py - FastAPI application
│   ├── POST /upload         # Audio upload + analysis
│   ├── POST /predict        # Text sentiment prediction
│   └── GET /dashboard       # Analytics data
├── Services/
│   ├── speech.py            # OpenAI Whisper integration
│   ├── storage.py           # Azure Blob Storage
│   ├── sentiment.py         # ML model prediction
│   └── db.py                # SQLite operations
├── Database                 # Database schema & functions
│   └── calls.db             # SQLite database
├── Install                  # Dependencies list
└── Requirements
    ├── fastapi
    ├── uvicorn
    ├── python-multipart
    ├── azure-storage-blob
    └── openai
```

### **ML Service (scikit-learn)**
```
ML service(scikit-learn)/
├── model.py                 # Training script
│   ├── TfidfVectorizer      # Text → numerical features
│   ├── LogisticRegression   # Classification model
│   └── Saves: model.pkl, vectorizer.pkl
├── predict.py               # Prediction function
│   ├── Load pickled model & vectorizer
│   ├── Vectorize input text
│   ├── Get prediction & confidence
│   └── Return {label, confidence}
├── sentiment.py             # Post-prediction processing
│   └── Alert logic (e.g., negative sentiment detection)
└── Models/
    ├── model.pkl            # Trained classifier
    └── vectorizer.pkl       # Text transformer
```

---

## 🧠 ML Model Details

### **Training Data**
```python
texts = [
  "good service",
  "bad support",
  "average experience"
]
labels = ["positive", "negative", "neutral"]
```

### **Feature Engineering: TF-IDF**
- **TF (Term Frequency):** How often a word appears in a document
- **IDF (Inverse Document Frequency):** How unique a word is across all documents
- **Result:** Numerical vector representation of text

Example:
```
"good service" → [0.7, 0.2, 0.1, ...]  (weights for each word)
"bad support"  → [0.1, 0.8, 0.2, ...]
"neutral call" → [0.4, 0.3, 0.3, ...]
```

### **Classification: Logistic Regression**
- Binary and multi-class classification
- Learns decision boundaries between sentiment classes
- Output: Probability for each class

Example prediction:
```python
text = "Great customer service!"
X = vectorizer.transform([text])
probabilities = model.predict_proba(X)
# Result: [0.05, 0.9, 0.05] for [negative, positive, neutral]
label = "positive"
confidence = 0.9 (90%)
```

### **Model Limitations**
⚠️ **Current Model Issues:**
- Only trained on 3 examples (toy dataset)
- Uses simple TF-IDF (no word embeddings)
- No context understanding (no transformers/BERT)
- No sarcasm detection
- Static vocabulary (out-of-vocabulary words ignored)

✅ **Recommendations for Production:**
- Train on larger dataset (20,000+ labeled examples)
- Use pre-trained word embeddings (Word2Vec, GloVe)
- Consider transformer models (BERT, RoBERTa)
- Add data augmentation and cross-validation
- Implement A/B testing for model improvements

---

## 🔌 API Endpoints

### **1. Upload Audio & Analyze**
```http
POST /upload
Content-Type: multipart/form-data

Request:
{
  "file": <audio file>
}

Response (200):
{
  "transcription": "Thank you for your business",
  "sentiment": "positive",
  "confidence": 0.82
}

Response (400):
{
  "detail": "Invalid file type or size"
}
```

### **2. Predict Sentiment from Text**
```http
POST /predict
Content-Type: application/json

Request:
{
  "text": "The service was terrible"
}

Response (200):
{
  "label": "negative",
  "confidence": 0.87
}
```

### **3. Get Dashboard Analytics**
```http
GET /dashboard

Response (200):
{
  "sentiments": [
    {"name": "positive", "value": 45},
    {"name": "negative", "value": 12},
    {"name": "neutral", "value": 35}
  ]
}
```

---

## 🎨 Frontend Components

### **Upload.js Component**
```javascript
Feature: Upload audio file and display sentiment analysis

State Management:
- file: Selected audio file
- result: Analysis result {transcription, sentiment, confidence}
- loading: Upload in progress
- error: Error message if any

Form Elements:
- <input type="file">          // File selection
- <button onClick={}>           // Upload trigger
- Result display section        // Shows transcription, sentiment, confidence

Error Handling:
- Validate file selected
- Try-catch for upload failure
- User-friendly error messages

Styling: Tailwind CSS
- p-6: Padding
- text-2xl font-bold: Title styling
- bg-azure text-white: Button styling
- mt-3, mt-5: Margin utilities
```

### **Dashboard.js Component**
```javascript
Feature: Display sentiment distribution

Data Flow:
1. useEffect(() => { getDashboard() })
2. Parse API response
3. Pass data to Recharts PieChart

Visualization:
- Recharts PieChart component
- Labels: positive, negative, neutral
- Colors: Green, Red, Yellow
- Legend: Shows sentiment distribution

Interactivity:
- Hover tooltips
- Click legend to toggle series
- Responsive design
```

---

## 📦 Dependencies & Installation

### **Frontend Dependencies**
```json
{
  "dependencies": {
    "react": "^19.2.4",
    "react-dom": "^19.2.4",
    "axios": "^1.x",
    "recharts": "^2.x",
    "react-router-dom": "^6.x"
  },
  "devDependencies": {
    "vite": "^8.0.1",
    "@vitejs/plugin-react": "^4.x",
    "tailwindcss": "^3.x",
    "eslint": "^8.x"
  }
}
```

Installation:
```bash
cd frontend
npm install
npm run dev        # Start dev server (port 5173)
npm run build      # Production build
```

### **Backend Dependencies**
```bash
pip install fastapi uvicorn python-multipart azure-storage-blob openai
```

Installation & Run:
```bash
cd "BACKEND (FastAPI)"
pip install -r requirements.txt
python main.py     # Or: uvicorn main:app --reload
# Server runs on: http://localhost:8000
```

### **ML Service Dependencies**
```bash
pip install scikit-learn numpy pickle
```

Training:
```bash
cd "ML service(scikit-learn)"
python model.py    # Trains and saves model.pkl, vectorizer.pkl
```

---

## 🔗 Integration & Environment Setup

### **Configuration Files**
```python
# Frontend: src/services/api.js
const API_BASE_URL = "http://localhost:8000"
// Update for production: API_BASE_URL = "https://api.yourdomain.com"

# Backend: main.py (CORS)
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend URL
    allow_methods=["*"],
    allow_headers=["*"]
)

# Azure Configuration: storage.py
AZURE_STORAGE_CONNECTION_STRING = "your-connection-string"
CONTAINER_NAME = "audio-files"

# OpenAI Configuration: speech.py
OPENAI_API_KEY = "sk-your-api-key"
```

### **Database Initialization**
```python
# backend/services/db.py
conn.execute("""
    CREATE TABLE IF NOT EXISTS calls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT NOT NULL,
        sentiment TEXT NOT NULL,
        confidence REAL NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
""")
```

---

## 🚀 Execution Flow Summary

### **User Journey: Upload Audio**
```
1. User opens Upload page
2. Selects audio file from computer
3. Clicks "Analyze" button
4. Frontend validates file
5. FormData sent to backend: POST /upload
   │
   ▼ Backend Processing:
6. Save file to Azure Blob Storage
7. Call OpenAI Whisper: transcribe(audio) → text
8. Call ML service: predict(text) → {sentiment, confidence}
9. Save to database: INSERT INTO calls (...)
10. Return response: {transcription, sentiment, confidence}
    │
    ▼ Frontend Display:
11. Show loading spinner while processing
12. Display transcribed text
13. Show sentiment badge (green/red/yellow)
14. Display confidence percentage
15. User can upload another file or view dashboard
```

### **User Journey: View Dashboard**
```
1. User opens Dashboard page
2. Component mounts: useEffect(() => getDashboard())
3. Request sent: GET /dashboard
   │
   ▼ Backend:
4. Query database: SELECT sentiment, COUNT(*) FROM calls GROUP BY sentiment
5. Aggregate data: {sentiments: [{name, value}, ...]}
6. Return JSON response
   │
   ▼ Frontend:
7. Parse response
8. Render Recharts PieChart
9. Display sentiment distribution
10. User can interact with chart (hover, click legend)
```

---

## ✅ Implementation Status

### **Fully Implemented**
- ✅ fastAPI backend with 3 endpoints
- ✅ Audio upload handling
- ✅ OpenAI Whisper integration
- ✅ ML sentiment model (TF-IDF + LogisticRegression)
- ✅ Prediction function with confidence scores
- ✅ SQLite database schema and queries
- ✅ Azure Blob Storage integration
- ✅ React frontend scaffold with Vite
- ✅ Upload page component (with error handling)
- ✅ Dashboard component (with Recharts visualization)
- ✅ Axios API client
- ✅ Tailwind CSS configuration

### **In Progress**
- ⚠️ Component integration into main App.jsx
- ⚠️ React Router setup for navigation
- ⚠️ Authentication/Authorization
- ⚠️ Frontend styling refinement

### **Not Yet Implemented**
- ❌ Environment variable management (.env)
- ❌ Input validation on frontend
- ❌ Loading states and animations
- ❌ Error boundary components
- ❌ API timeout handling
- ❌ Unit tests and integration tests
- ❌ Deployment configuration (Docker/Azure)

---

## 🎯 Key Technologies Explained

### **1. TF-IDF (Sentiment Feature Extraction)**
- Converts text into numbers that ML models can understand
- "Good" service → High positive weight
- "Bad" support → High negative weight

### **2. Logistic Regression (Classification)**
- Predicts probability of each sentiment class
- Output: 0-1 probability for each class
- Most likely class = predicted sentiment

### **3. OpenAI Whisper (Speech-to-Text)**
- State-of-the-art speech recognition
- Handles multiple languages automatically
- Robust to accents and background noise

### **4. FastAPI (Web Framework)**
- Modern, fast Python web framework
- Automatic API documentation (Swagger UI)
- Type hints for validation
- Async support for concurrent requests

### **5. React + Vite (Frontend)**
- React: Component-based UI library
- Vite: Lightning-fast build tool and dev server
- Hot Module Replacement (HMR) for instant feedback
- Optimized production builds

### **6. SQLite (Local Database)**
- Lightweight, serverless database
- Perfect for small to medium projects
- Data persists in single file (calls.db)
- SQL queries for analytics

### **7. Azure Blob Storage (File Storage)**
- Cloud-based file storage on Microsoft Azure
- Scalable, secure, globally distributed
- Pay-per-use pricing model
- Integrates with FastAPI via SDK

---

## 💡 Sentiment Analysis Workflow

```
Audio Input
    │
    ▼
Speech-to-Text (OpenAI Whisper)
Uses: Deep learning speech recognition
Output: Transcribed text
    │
    ▼
Text Preprocessing
- Lowercase conversion
- Remove special characters
- Tokenization
    │
    ▼
Feature Extraction (TF-IDF)
- Converts words to numerical vectors
- Learns word importance across corpus
    │
    ▼
Classification (Logistic Regression)
- Learned from training data
- Predicts: positive/negative/neutral
- Outputs: confidence probability
    │
    ▼
Confidence Scoring
- How sure is the model about prediction?
- 0.5 = 50% confident
- 0.95 = 95% confident
    │
    ▼
Result {label, confidence}
    │
    ▼
Database Storage
    │
    ▼
Dashboard Aggregation
- Group by sentiment type
- Count occurrences
- Display distribution chart
```

---

## 🔒 Security Considerations

**Current Implementation:**
- ⚠️ No input validation on file size
- ⚠️ No rate limiting on uploads
- ⚠️ No authentication required
- ⚠️ Azure credentials in code (should use environment variables)
- ⚠️ OpenAI API key exposed (should use environment variables)

**Recommendations:**
- Implement JWT authentication
- Add file size limits (max 25MB for audio)
- Rate limiting (max 10 uploads per minute)
- Use environment variables for secrets (.env file)
- Implement CORS properly for production domain
- Add input sanitization
- Enable HTTPS in production
- Add API key management

---

## 📈 Performance Considerations

**Current Bottlenecks:**
1. **OpenAI Whisper API latency**: 5-30 seconds depending on audio length
2. **ML model inference**: 10-50ms per prediction
3. **Database operations**: Usually <100ms
4. **Network round-trip**: 50-500ms depending on location

**Optimization Strategies:**
- Implement caching for duplicate requests
- Use async/await for parallel processing
- Batch process multiple uploads
- Pre-load ML model on startup
- Consider local speech-to-text (faster but less accurate)
- Database indexing on sentiment column
- Frontend skeleton loading screens

---

## 🧪 Testing Workflow

### **Manual Testing Checklist**

```
Frontend:
☐ Upload valid audio file → Check transcription accuracy
☐ Try invalid file type → Check error message
☐ View dashboard → Check chart renders correctly
☐ Upload multiple files → Check aggregated analytics
☐ Check responsive design on mobile

Backend:
☐ Test with various audio formats (mp3, wav, m4a)
☐ Test with different text inputs for prediction
☐ Check database persistence (restart server, data still there)
☐ Monitor error logs for issues
☐ Test API with Postman/curl

ML Service:
☐ Test with positive sentiment text
☐ Test with negative sentiment text
☐ Test with neutral sentiment text
☐ Verify confidence scores are within 0-1
☐ Check for false positives/negatives
```

---

## 🚀 Deployment Roadmap

### **Phase 1: Local Development** (✅ Done)
- Frontend: Vite dev server on localhost:5173
- Backend: FastAPI uvicorn on localhost:8000
- Database: SQLite with calls.db

### **Phase 2: Containerization** (Recommended)
- Dockerfile for backend (Python + FastAPI)
- Dockerfile for frontend (Node.js + React build)
- docker-compose.yml for services integration
- Environment variables in .env

### **Phase 3: Cloud Deployment** (Microsoft Azure)
- Azure App Service for backend
- Static Web App for frontend
- Azure SQL Database (or managed SQLite)
- Azure Blob Storage (already integrated)
- Application Insights for monitoring

### **Phase 4: Production Hardening**
- Load balancing for multiple instances
- Auto-scaling based on traffic
- Monitoring and alerting
- Backup and disaster recovery
- API rate limiting and throttling

---

## 📚 Code Examples

### **Example 1: Upload and Analyze Audio (End-to-End)**
```
User Interface (React):
const [file, setFile] = useState(null);

const handleUpload = async () => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await axios.post("http://localhost:8000/upload", formData);
  console.log(response.data);
  // Output: {
  //   transcription: "Thank you for calling",
  //   sentiment: "positive",
  //   confidence: 0.87
  // }
};
```

### **Example 2: Get Sentiment Analytics (Dashboard)**
```
const [analytics, setAnalytics] = useState([]);

useEffect(() => {
  axios.get("http://localhost:8000/dashboard")
    .then(res => setAnalytics(res.data.sentiments))
    .catch(err => console.error(err));
}, []);

// Data format:
// [
//   {name: "positive", value: 45},
//   {name: "negative", value: 15},
//   {name: "neutral", value: 40}
// ]
```

### **Example 3: ML Model Prediction**
```
from predict import predict

text = "This service is amazing!"
result = predict(text)
print(result)
# Output: {"label": "positive", "confidence": 0.92}
```

---

## 📞 Contact & Support

For issues or questions about sentiment analysis:
1. Check backend logs: `BACKEND (FastAPI)/logs.txt`
2. Check database: `BACKEND (FastAPI)/calls.db`
3. Verify OpenAI API key in environment
4. Test ML model directly: `python predict.py`

---

## 📚 Additional Resources

- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **React Docs:** https://react.dev/
- **scikit-learn:** https://scikit-learn.org/
- **OpenAI Whisper:** https://github.com/openai/whisper
- **Azure SDK:** https://docs.microsoft.com/en-us/azure/

---

**Generated:** March 24, 2026
**Project Status:** Development Ready
**Next Action:** Integrate components into App.jsx and test end-to-end flow
