"""
Database Service - SQLite Integration
"""

import sqlite3
from datetime import datetime
import os

DB_PATH = "calls.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database and create tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create calls table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            sentiment TEXT NOT NULL CHECK(sentiment IN ('positive', 'negative', 'neutral')),
            confidence REAL NOT NULL CHECK(confidence >= 0 AND confidence <= 1),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create index for better query performance
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_sentiment ON calls(sentiment)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_created_at ON calls(created_at)
    """)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")

def save_call(text, result):
    """Save sentiment analysis result to database"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO calls (text, sentiment, confidence, created_at)
               VALUES (?, ?, ?, ?)""",
            (text, result["label"], result["confidence"], datetime.now().isoformat())
        )
        
        conn.commit()
        call_id = cursor.lastrowid
        conn.close()
        
        print(f"✅ Call saved: ID {call_id}, Sentiment: {result['label']}, Confidence: {result['confidence']:.2%}")
        return call_id
        
    except Exception as e:
        print(f"❌ Error saving call: {e}")
        raise

def get_analytics():
    """Get sentiment distribution for dashboard"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Count by sentiment
        cursor.execute("""
            SELECT sentiment, COUNT(*) as count
            FROM calls
            GROUP BY sentiment
            ORDER BY sentiment
        """)
        
        rows = cursor.fetchall()
        sentiments = [{"name": row["sentiment"], "value": row["count"]} for row in rows]
        conn.close()
        
        return {"sentiments": sentiments}
        
    except Exception as e:
        print(f"❌ Error getting analytics: {e}")
        return {"sentiments": []}

def get_stats():
    """Get detailed statistics"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Total calls
        cursor.execute("SELECT COUNT(*) as count FROM calls")
        total_calls = cursor.fetchone()["count"]
        
        # Average confidence
        cursor.execute("SELECT AVG(confidence) as avg FROM calls")
        avg_confidence = cursor.fetchone()["avg"] or 0
        
        # Most common sentiment
        cursor.execute("""
            SELECT sentiment, COUNT(*) as count
            FROM calls
            GROUP BY sentiment
            ORDER BY count DESC
            LIMIT 1
        """)
        most_common_row = cursor.fetchone()
        most_common = most_common_row["sentiment"] if most_common_row else "N/A"
        
        # Analysis rate (calls per minute in last hour)
        cursor.execute("""
            SELECT COUNT(*) as count
            FROM calls
            WHERE created_at >= datetime('now', '-1 hour')
        """)
        calls_last_hour = cursor.fetchone()["count"]
        analysis_rate = round(calls_last_hour / 60, 2)
        
        conn.close()
        
        return {
            "total_calls": total_calls,
            "avg_confidence": float(avg_confidence),
            "most_common": most_common,
            "analysis_rate": analysis_rate
        }
        
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return {
            "total_calls": 0,
            "avg_confidence": 0,
            "most_common": "N/A",
            "analysis_rate": 0
        }

def get_recent_calls(limit=20):
    """Get recent calls"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, text, sentiment, confidence, created_at
            FROM calls
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        calls = [dict(row) for row in rows]
        conn.close()
        
        return calls
        
    except Exception as e:
        print(f"❌ Error getting recent calls: {e}")
        return []

def delete_old_calls(days=30):
    """Delete calls older than specified days"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM calls
            WHERE created_at < datetime('now', '-' || ? || ' days')
        """, (days,))
        
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        print(f"✅ Deleted {deleted_count} old calls")
        return deleted_count
        
    except Exception as e:
        print(f"❌ Error deleting old calls: {e}")
        return 0

# Initialize database on import
try:
    init_db()
except Exception as e:
    print(f"Warning: Could not initialize database - {e}")
