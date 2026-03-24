"""
Speech-to-Text Service - OpenAI Whisper Integration
"""

import asyncio
import os
from pathlib import Path

# Try to import OpenAI
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: OpenAI library not installed")
    print("   Install with: pip install openai")
    OPENAI_AVAILABLE = False

# Get API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

async def transcribe_audio(file_path):
    """
    Transcribe audio file using OpenAI Whisper API
    
    Args:
        file_path (str): Path to audio file
    
    Returns:
        str: Transcribed text
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    
    try:
        if OPENAI_AVAILABLE and OPENAI_API_KEY:
            # Use OpenAI Whisper API
            return await transcribe_with_whisper(file_path)
        else:
            # Use local transcription or demo
            return await transcribe_demo(file_path)
    
    except Exception as e:
        print(f"❌ Error transcribing audio: {e}")
        # Fallback to demo
        return await transcribe_demo(file_path)

async def transcribe_with_whisper(file_path):
    """Transcribe using OpenAI Whisper API"""
    try:
        # Set API key
        openai.api_key = OPENAI_API_KEY
        
        print(f"🎙️  Transcribing with Whisper: {file_path}")
        
        # Open and transcribe
        with open(file_path, "rb") as audio_file:
            transcript = openai.Audio.transcribe("whisper-1", audio_file)
        
        text = transcript.get("text", "").strip()
        
        if not text:
            raise ValueError("Empty transcription result")
        
        print(f"✅ Whisper Transcription: {text[:100]}...")
        return text
    
    except Exception as e:
        print(f"❌ Whisper API error: {e}")
        raise

async def transcribe_demo(file_path):
    """
    Demo transcription using pattern matching
    In production, this would use a local speech-to-text model
    """
    try:
        # Get file info
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        print(f"📋 Demo Transcription for: {file_name} ({file_size / 1024 / 1024:.2f}MB)")
        
        # Simulate processing delay based on file size
        await asyncio.sleep(min(2, file_size / (1000 * 1000)))  # Max 2 seconds
        
        # Generate demo transcript with sentiment-bearing words
        demo_transcripts = [
            "Thank you for calling, I really appreciate your excellent service and support.",
            "This is absolutely terrible, I'm very disappointed with the quality and service.",
            "The product is okay, it has some good features and some areas that need improvement.",
            "I'm very satisfied with my experience, everything was perfect and exactly what I needed.",
            "This is the worst experience ever, I will never recommend this to anyone.",
            "Good morning, thank you for your time and attention to my concerns.",
        ]
        
        # Return a random demo transcript
        import random
        transcript = random.choice(demo_transcripts)
        
        print(f"✅ Demo Transcript: {transcript}")
        return transcript
    
    except Exception as e:
        print(f"❌ Error in demo transcription: {e}")
        raise

def validate_audio_file(file_path):
    """Validate audio file"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Check file size
    file_size = os.path.getsize(file_path)
    max_size = 25 * 1024 * 1024  # 25MB in bytes
    
    if file_size > max_size:
        raise ValueError(f"File too large: {file_size} bytes (max {max_size} bytes)")
    
    # Check file extension
    valid_extensions = ['.mp3', '.wav', '.ogg', '.m4a', '.flac']
    file_ext = Path(file_path).suffix.lower()
    
    if file_ext not in valid_extensions:
        raise ValueError(f"Invalid file type: {file_ext}")
    
    return True

def get_supported_formats():
    """Get list of supported audio formats"""
    return {
        "format": ["MP3", "WAV", "OGG", "M4A", "FLAC"],
        "max_size_mb": 25,
        "languages": ["English", "Multiple - auto-detected by Whisper"]
    }
