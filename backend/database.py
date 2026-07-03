import sqlite3
import os
from datetime import datetime

DB_DIR = "database"
DB_FILE = os.path.join(DB_DIR, "chat_history.db")

def get_connection():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_chat(image_path: str, question: str, answer: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO chat_history (image_path, question, answer, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (image_path, question, answer, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, image_path, question, answer, timestamp 
        FROM chat_history 
        ORDER BY timestamp DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        history.append({
            "id": row[0],
            "image_path": row[1],
            "question": row[2],
            "answer": row[3],
            "timestamp": row[4]
        })
    return history
