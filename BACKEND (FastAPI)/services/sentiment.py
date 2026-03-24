"""
Sentiment Analysis Service - ML Model Integration
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../ML service(scikit-learn)'))

try:
    from predict import predict as ml_predict
    ML_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Warning: ML model not available - {e}")
    print("   Running in demo mode with random predictions")
    ML_AVAILABLE = False

def predict_sentiment(text):
    """
    Predict sentiment from text
    
    Args:
        text (str): Input text to analyze
    
    Returns:
        dict: {
            "label": "positive"|"negative"|"neutral",
            "confidence": float (0-1)
        }
    """
    if not text or not text.strip():
        return {"label": "neutral", "confidence": 0.0}
    
    try:
        if ML_AVAILABLE:
            # Use trained ML model
            result = ml_predict(text)
            print(f"✅ ML Prediction: {result['label']} ({result['confidence']:.2%})")
            return result
        else:
            # Demo mode: Use pattern matching
            return predict_sentiment_demo(text)
    
    except Exception as e:
        print(f"❌ Error in sentiment prediction: {e}")
        # Fallback to demo mode
        return predict_sentiment_demo(text)

def predict_sentiment_demo(text):
    """
    Demo sentiment prediction using simple pattern matching
    Used when ML model is not available
    """
    text_lower = text.lower()
    
    # Positive keywords
    positive_keywords = [
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
        'love', 'happy', 'satisfied', 'thanks', 'thank you', 'appreciate',
        'perfect', 'best', 'awesome', 'brilliant', 'outstanding', 'super',
        'beautiful', 'nice', 'pleasure', 'delighted', 'impressed'
    ]
    
    # Negative keywords
    negative_keywords = [
        'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst',
        'disappointing', 'poor', 'useless', 'broken', 'angry', 'frustrated',
        'disgusting', 'stupid', 'waste', 'disaster', 'pathetic', 'sick',
        'unhappy', 'dissatisfied', 'angry', 'furious'
    ]
    
    # Count keywords
    positive_count = sum(1 for word in positive_keywords if word in text_lower)
    negative_count = sum(1 for word in negative_keywords if word in text_lower)
    
    # Determine sentiment
    if positive_count > negative_count:
        sentiment = "positive"
        # Confidence based on keyword count
        confidence = min(0.95, 0.5 + (positive_count * 0.15))
    elif negative_count > positive_count:
        sentiment = "negative"
        confidence = min(0.95, 0.5 + (negative_count * 0.15))
    else:
        sentiment = "neutral"
        confidence = 0.6
    
    print(f"📋 Demo Prediction: {sentiment} ({confidence:.2%})")
    return {"label": sentiment, "confidence": float(confidence)}

def is_negative(result):
    """Check if sentiment is negative"""
    return result.get("label") == "negative"

def is_positive(result):
    """Check if sentiment is positive"""
    return result.get("label") == "positive"

def is_neutral(result):
    """Check if sentiment is neutral"""
    return result.get("label") == "neutral"

def get_confidence_level(confidence):
    """
    Get confidence level description
    
    Args:
        confidence (float): Confidence score 0-1
    
    Returns:
        str: "Low", "Medium", or "High"
    """
    if confidence >= 0.8:
        return "High"
    elif confidence >= 0.6:
        return "Medium"
    else:
        return "Low"

def get_sentiment_emoji(sentiment):
    """Get emoji for sentiment"""
    emojis = {
        "positive": "😊",
        "negative": "😞",
        "neutral": "😐"
    }
    return emojis.get(sentiment, "❓")

def post_process_result(result, text):
    """
    Post-process sentiment result
    Can add additional logic like alerts or special handling
    """
    label = result.get("label")
    confidence = result.get("confidence", 0)
    
    # Add alerts for high-confidence negative sentiments
    if label == "negative" and confidence > 0.8:
        print(f"⚠️  ALERT: High-confidence negative sentiment detected!")
        print(f"    Text: {text[:100]}...")
        print(f"    Confidence: {confidence:.2%}")
    
    # Add metadata
    result["confidence_level"] = get_confidence_level(confidence)
    result["emoji"] = get_sentiment_emoji(label)
    result["is_negative"] = is_negative(result)
    result["is_positive"] = is_positive(result)
    result["is_neutral"] = is_neutral(result)
    
    return result
