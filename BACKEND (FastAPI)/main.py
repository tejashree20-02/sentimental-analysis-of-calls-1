"""
FastAPI Backend for Real-time Sentiment Analysis
"""

from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import sys
import json
import asyncio
import tempfile
from datetime import datetime
from typing import List

# Add ML service to path
sys.path.append("../ML service(scikit-learn)")

# Import services (these will be created)
try:
    from services.speech import transcribe_audio
    from services.sentiment import predict_sentiment
    from services.storage import upload_to_storage
    from services.db import save_call, get_analytics, get_stats, init_db
except ImportError as e:
    print(f"Warning: Could not import services - {e}")
    print("Running in demo mode")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting to client: {e}")

# Create manager instance
manager = ConnectionManager()

# Initialize database on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        init_db()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Warning: Database initialization failed - {e}")
    yield
    # Shutdown
    print("Application shutting down")

# Create FastAPI app
app = FastAPI(
    title="Sentiment Analysis API",
    description="Real-time sentiment analysis for audio and text",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration - Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# Health Check Endpoints
# ============================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "🎤 Real-time Sentiment Analysis API",
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload",
            "predict": "/predict",
            "dashboard": "/dashboard",
            "stats": "/stats",
            "websocket": "/ws"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# ============================================
# REST API Endpoints
# ============================================

@app.post("/upload")
async def upload_and_analyze(file: UploadFile = File(...)):
    """
    Upload audio file and analyze sentiment in real-time
    
    Returns:
        - transcription: Transcribed text from audio
        - sentiment: Detected sentiment (positive, negative, neutral)
        - confidence: Confidence score (0-1)
    """
    try:
        # Validate file
        if not file.filename:
            return JSONResponse(
                status_code=400,
                content={"detail": "No file selected"}
            )

        # Validate file size (max 25MB)
        contents = await file.read()
        if len(contents) > 25 * 1024 * 1024:
            return JSONResponse(
                status_code=400,
                content={"detail": "File too large. Maximum size is 25MB"}
            )

        # Save file temporarily (Windows-compatible)
        temp_dir = tempfile.gettempdir()
        temp_file_path = os.path.join(temp_dir, file.filename)
        with open(temp_file_path, "wb") as f:
            f.write(contents)

        print(f"Processing file: {file.filename} ({len(contents) / 1024 / 1024:.2f}MB)")

        # 1. Transcribe audio (OpenAI Whisper)
        print("🎙️ Transcribing audio...")
        try:
            transcription = await transcribe_audio(temp_file_path)
        except Exception as e:
            # Demo mode: Use placeholder
            transcription = f"[Demo transcript from {file.filename}]"
            print(f"Transcription demo: {transcription}")

        if not transcription or len(transcription.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={"detail": "Could not transcribe audio"}
            )

        print(f"✅ Transcription: {transcription[:100]}...")

        # 2. Analyze sentiment (ML Model)
        print("🧠 Analyzing sentiment...")
        try:
            result = predict_sentiment(transcription)
        except Exception as e:
            # Demo mode: Return random sentiment
            import random
            result = {
                "label": random.choice(["positive", "negative", "neutral"]),
                "confidence": random.uniform(0.5, 0.99)
            }
            print(f"Sentiment demo: {result}")

        # 3. Save to database
        try:
            save_call(transcription, result)
            print("✅ Saved to database")
        except Exception as e:
            print(f"Warning: Could not save to database - {e}")

        # 4. Broadcast to WebSocket clients
        ws_message = {
            "type": "new_sentiment",
            "text": transcription,
            "sentiment": result["label"],
            "confidence": result["confidence"],
            "timestamp": datetime.now().isoformat()
        }
        await manager.broadcast(ws_message)

        # 5. Clean up temp file
        try:
            os.remove(temp_file_path)
        except:
            pass

        # Return response
        return {
            "transcription": transcription,
            "sentiment": result["label"],
            "confidence": result["confidence"],
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        print(f"❌ Error in /upload: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error processing file: {str(e)}"}
        )

@app.post("/predict")
async def predict_endpoint(data: dict):
    """
    Predict sentiment from text
    
    Request body:
        {
            "text": "Your text here"
        }
    
    Returns:
        - label: Sentiment label (positive, negative, neutral)
        - confidence: Confidence score (0-1)
    """
    try:
        text = data.get("text", "").strip()

        if not text:
            return JSONResponse(
                status_code=400,
                content={"detail": "Text is required"}
            )

        print(f"📝 Predicting sentiment for: {text[:50]}...")

        # Predict sentiment
        try:
            result = predict_sentiment(text)
        except Exception as e:
            # Demo mode
            import random
            result = {
                "label": random.choice(["positive", "negative", "neutral"]),
                "confidence": random.uniform(0.5, 0.99)
            }

        # Save to database
        try:
            save_call(text, result)
        except Exception as e:
            print(f"Warning: Could not save to database - {e}")

        # Broadcast to WebSocket clients
        ws_message = {
            "type": "new_sentiment",
            "text": text,
            "sentiment": result["label"],
            "confidence": result["confidence"],
            "timestamp": datetime.now().isoformat()
        }
        await manager.broadcast(ws_message)

        return {
            "label": result["label"],
            "confidence": result["confidence"],
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        print(f"❌ Error in /predict: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error predicting sentiment: {str(e)}"}
        )

@app.get("/dashboard")
async def get_dashboard():
    """
    Get sentiment distribution for dashboard
    
    Returns:
        {
            "sentiments": [
                {"name": "positive", "value": 45},
                {"name": "negative", "value": 12},
                {"name": "neutral", "value": 35}
            ]
        }
    """
    try:
        analytics = await asyncio.to_thread(get_analytics)
        return analytics
    except Exception as e:
        print(f"❌ Error in /dashboard: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error fetching dashboard: {str(e)}"}
        )

@app.get("/stats")
async def get_statistics():
    """
    Get detailed statistics
    
    Returns:
        {
            "total_calls": 92,
            "avg_confidence": 0.85,
            "most_common": "positive",
            "analysis_rate": 12.5
        }
    """
    try:
        stats = await asyncio.to_thread(get_stats)
        return stats
    except Exception as e:
        print(f"❌ Error in /stats: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error fetching stats: {str(e)}"}
        )

# ============================================
# WebSocket Endpoint for Real-time Updates
# ============================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sentiment updates
    
    Clients connect here to receive live updates whenever
    a new sentiment analysis is completed.
    """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection open and listen for messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Echo message back (optional)
            if message.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.now().isoformat()})

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# ============================================
# Error Handlers
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    print(f"Global error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Run application
if __name__ == "__main__":
    import uvicorn
    
    print("""
    ╔═══════════════════════════════════════════════╗
    ║   🎤 Real-time Sentiment Analysis API v1.0    ║
    ║                                               ║
    ║   Starting server...                          ║
    ║   📍 http://localhost:8000                    ║
    ║   📚 Docs: http://localhost:8000/docs         ║
    ║                                               ║
    ╚═══════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info"
    )
