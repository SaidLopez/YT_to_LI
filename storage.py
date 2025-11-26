import sqlite3
import json
from datetime import datetime


DB_PATH = "history.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS generations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            video_title TEXT,
            video_url TEXT,
            content_type TEXT,
            generated_content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def save_generation(video_id: str, video_title: str, video_url: str, 
                    content_type: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO generations (video_id, video_title, video_url, content_type, generated_content)
        VALUES (?, ?, ?, ?, ?)
    ''', (video_id, video_title, video_url, content_type, content))
    conn.commit()
    conn.close()


def save_all_generations(video_id: str, video_title: str, video_url: str, 
                         results: dict):
    for content_type, content in results.items():
        save_generation(video_id, video_title, video_url, content_type, content)


def get_history(limit: int = 50) -> list:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        SELECT DISTINCT video_id, video_title, video_url, created_at
        FROM generations
        ORDER BY created_at DESC
        LIMIT ?
    ''', (limit,))
    rows = c.fetchall()
    conn.close()
    return [{'video_id': r[0], 'title': r[1], 'url': r[2], 'date': r[3]} for r in rows]


def get_generation_by_video(video_id: str) -> dict:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        SELECT content_type, generated_content
        FROM generations
        WHERE video_id = ?
    ''', (video_id,))
    rows = c.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}


init_db()
