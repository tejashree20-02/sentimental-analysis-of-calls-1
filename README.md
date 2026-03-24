# 🎤 Real-time Sentiment Analysis Platform

A modern, full-stack application that analyzes sentiment from audio files and text in real-time using FastAPI, React, WebSockets, and Machine Learning.

## ✨ Features

- **📤 Audio Upload**: Upload MP3, WAV, OGG, M4A files up to 25MB
- **🎙️ Speech-to-Text**: Automatic transcription using OpenAI Whisper
- **🧠 AI Sentiment Analysis**: TF-IDF + Logistic Regression ML model
- **⚡ Real-time Updates**: WebSocket connection for live sentiment updates
- **📊 Interactive Dashboard**: Beautiful charts and analytics with Recharts
- **💾 Data Persistence**: SQLite database for call history
- **☁️ Cloud Storage**: Optional Azure Blob Storage integration
- **🔐 Secure API**: FastAPI with CORS and error handling
- **📱 Responsive Design**: Works on desktop and mobile

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 React Frontend (Vite)                    │
│                                                           │
│    ┌──────────────┐              ┌──────────────────┐   │
│    │   Upload     │              │    Dashboard     │   │
│    │   Component  │              │    Component     │   │
│    └──────────────┘              └──────────────────┘   │
│                                                           │
│         ↓ REST API + WebSocket ↓                         │
│                                                           │
├─────────────────────────────────────────────────────────┤
│              FastAPI Backend (Python)                    │
│                                                           │
│    /upload → Speech-to-Text → ML Model → DB → WebSocket │
│    /predict → ML Model → DB → WebSocket                 │
│    /dashboard → Analytics Query                          │
│    /ws → Real-time Updates                              │
│                                                           │
├─────────────────────────────────────────────────────────┤
│                ML Service (scikit-learn)                 │
│                                                           │
│    TF-IDF Vectorizer + Logistic Regression              │
│    Trained on sentiment examples                        │
│                                                           │
├─────────────────────────────────────────────────────────┤
│                 Data Layer                              │
│                                                           │
│    ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│    │ SQLite   │  │  Azure   │  │ OpenAI   │            │
│    │Database  │  │  Blob    │  │ Whisper  │            │
│    └──────────┘  └──────────┘  └──────────┘            │
└─────────────────────────────────────────────────────────┘
```

## 📋 Requirements

- **Node.js** >= 16.0.0
- **Python** >= 3.9
- **npm** >= 8.0.0
- **Git** (for cloning)
- **Optional**: Azure account for Blob Storage, OpenAI API key for Whisper

## 🚀 Quick Start

### Option 1: Automated Setup (Windows)

```bash
# Run the setup script
setup.bat
```

### Option 2: Automated Setup (macOS/Linux)

```bash
# Make script executable
chmod +x setup.sh

# Run the setup script
./setup.sh
```

### Option 3: Manual Setup

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
# App will be available at http://localhost:5173
```

#### Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Train ML model
cd "ML service(scikit-learn)"
python model.py
cd ..

# Start server
cd "BACKEND (FastAPI)"
python main.py
# API will be available at http://localhost:8000
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Azure Configuration (Optional)
AZURE_STORAGE_CONNECTION_STRING=your-connection-string-here
AZURE_CONTAINER_NAME=audio-files

# OpenAI Configuration (Optional)
OPENAI_API_KEY=sk-your-api-key-here
```

Create a `frontend/.env` file:

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## 📚 API Endpoints

### REST Endpoints

#### `POST /upload`
Upload audio file and analyze sentiment

**Request:**
```
Content-Type: multipart/form-data
Body: {
  file: <audio file>
}
```

**Response:**
```json
{
  "transcription": "Thank you for calling",
  "sentiment": "positive",
  "confidence": 0.87,
  "timestamp": "2024-03-24T10:30:00.000Z"
}
```

#### `POST /predict`
Predict sentiment from text

**Request:**
```json
{
  "text": "This is amazing!"
}
```

**Response:**
```json
{
  "label": "positive",
  "confidence": 0.95,
  "timestamp": "2024-03-24T10:30:00.000Z"
}
```

#### `GET /dashboard`
Get sentiment distribution

**Response:**
```json
{
  "sentiments": [
    {"name": "positive", "value": 45},
    {"name": "negative", "value": 12},
    {"name": "neutral", "value": 35}
  ]
}
```

#### `GET /stats`
Get detailed statistics

**Response:**
```json
{
  "total_calls": 92,
  "avg_confidence": 0.85,
  "most_common": "positive",
  "analysis_rate": 12.5
}
```

### WebSocket Endpoint

#### `WS /ws`
Real-time sentiment updates

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
  // {
  //   "type": "new_sentiment",
  //   "text": "Great service!",
  //   "sentiment": "positive",
  //   "confidence": 0.92,
  //   "timestamp": "2024-03-24T10:30:00.000Z"
  // }
};
```

## 🎨 Component Structure

### Frontend Components

```
frontend/src/
├── App.jsx                    # Main app with routing
├── App.css                    # Global styles
├── main.jsx                   # React entry point
│
├── pages/
│   ├── Upload.jsx             # Audio upload & analysis
│   └── Dashboard.jsx          # Analytics dashboard
│
├── services/
│   └── api.js                 # API client with WebSocket
│
├── styles/
│   ├── Upload.css             # Upload page styles
│   └── Dashboard.css          # Dashboard styles
│
└── index.css                  # Global styles
```

### Backend Services

```
BACKEND (FastAPI)/
├── main.py                    # FastAPI application
│
├── services/
│   ├── db.py                  # SQLite database
│   ├── sentiment.py           # ML sentiment analysis
│   ├── speech.py              # OpenAI Whisper API
│   └── storage.py             # Azure Blob Storage
│
└── calls.db                   # SQLite database (created at runtime)
```

## 📊 Sentiment Analysis Details

The platform uses **TF-IDF** (Term Frequency-Inverse Document Frequency) combined with **Logistic Regression** for sentiment classification.

### How It Works

1. **Tokenization**: Text is split into words
2. **TF-IDF Vectorization**: Each word is converted to a numerical weight
3. **Classification**: Logistic Regression predicts one of 3 classes:
   - 🟢 **Positive** - Satisfied, happy, appreciative
   - 🔴 **Negative** - Dissatisfied, frustrated, angry
   - 🟡 **Neutral** - Factual, no strong emotion
4. **Confidence**: Probability score (0-1) for the prediction

### ML Model Training

```python
# Training data
texts = [
  "good service",
  "bad support",
  "average experience"
]
labels = ["positive", "negative", "neutral"]

# Model: TfidfVectorizer + LogisticRegression
```

## 🌐 Deployment

### Docker

```bash
# Build backend image
docker build -t sentiment-api ./BACKEND\ \(FastAPI\)

# Build frontend image
docker build -t sentiment-ui ./frontend

# Run containers
docker run -p 8000:8000 sentiment-api
docker run -p 5173:5173 sentiment-ui
```

### Azure App Service

```bash
# Deploy backend
az webapp deployment source config-zip \
  --resource-group myGroup \
  --name myAppService \
  --src backend.zip

# Deploy frontend
az staticwebapp deployment environment create-zip --source frontend/dist
```

## 🧪 Testing

### Manual Testing

1. **Upload Audio**: Navigate to Upload page, select audio file, click Analyze
2. **View Results**: Check transcription, sentiment, and confidence
3. **Dashboard**: Navigate to Dashboard to see analytics
4. **Real-time**: Upload multiple files to see live updates

### API Testing with cURL

```bash
# Upload audio file
curl -X POST -F "file=@audio.mp3" http://localhost:8000/upload

# Predict sentiment
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "This is amazing!"}'

# Get dashboard
curl http://localhost:8000/dashboard

# Get stats
curl http://localhost:8000/stats
```

## 🐛 Troubleshooting

### Frontend won't load

```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Backend connection error

```bash
# Check if backend is running
curl http://localhost:8000/health

# Verify CORS settings in main.py
# Allow your frontend URL in allow_origins
```

### ML model not found

```bash
# Train the model
cd "ML service(scikit-learn)"
python model.py

# Check if model.pkl and vectorizer.pkl exist
ls -la
```

### Database errors

```bash
# Delete old database and reinitialize
rm BACKEND\ \(FastAPI\)/calls.db

# Run script to create new database
python -c "from services.db import init_db; init_db()"
```

## 📈 Performance Tips

1. **Database Indexing**: Already indexed on sentiment and created_at
2. **WebSocket**: Efficient for real-time updates vs. polling
3. **File Size**: Limit to 25MB for faster processing
4. **Batch Processing**: Process multiple files sequentially

## 🔒 Security Considerations

- ✅ Input validation on file size and type
- ✅ CORS enabled for frontend
- ✅ API error handling
- ⚠️ TODO: Add authentication (JWT)
- ⚠️ TODO: Add rate limiting
- ⚠️ TODO: Use environment variables for secrets

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **React Documentation**: https://react.dev/
- **Recharts Documentation**: https://recharts.org/
- **scikit-learn**: https://scikit-learn.org/
- **OpenAI Whisper**: https://github.com/openai/whisper
- **Azure SDK**: https://azure.microsoft.com/en-us/sdk/

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For issues or questions:

1. Check the Troubleshooting section
2. Review the API documentation
3. Check backend logs for errors
4. Ensure all dependencies are installed

## 🎯 Roadmap

- [ ] User authentication with JWT
- [ ] Advanced ML models (BERT, RoBERTa)
- [ ] Multi-language support
- [ ] Batch processing API
- [ ] Advanced analytics with time-series data
- [ ] Sentiment trend analysis
- [ ] Custom model training UI
- [ ] Export reports functionality
- [ ] Mobile app version
- [ ] Deployment automation

---

**Version**: 1.0.0  
**Last Updated**: March 24, 2026  
**Status**: Production Ready

🚀 **Happy Analyzing!**
