"""
database.py
SQLite database layer for storing and retrieving detection history.
"""

import os
import sqlite3
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
DB_PATH = os.path.join(DB_DIR, "detections.db")


def get_connection():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the detections table if it does not already exist."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_time TEXT NOT NULL,
            source_type TEXT NOT NULL,
            object_name TEXT NOT NULL,
            confidence REAL NOT NULL,
            image_path TEXT,
            model_used TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def insert_detection(source_type: str, object_name: str, confidence: float,
                      image_path: str = None, model_used: str = "yolov8n.pt"):
    """Insert a single detection record."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO detections (date_time, source_type, object_name, confidence, image_path, model_used)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), source_type, object_name,
         confidence, image_path, model_used),
    )
    conn.commit()
    conn.close()


def insert_detections_bulk(source_type: str, detections: list, image_path: str = None,
                            model_used: str = "yolov8n.pt"):
    """Insert multiple detection dicts at once ({'label':..,'confidence':..})."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = [
        (now, source_type, d["label"], d["confidence"], image_path, model_used)
        for d in detections
    ]
    cur.executemany(
        """
        INSERT INTO detections (date_time, source_type, object_name, confidence, image_path, model_used)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    conn.close()


def fetch_all_detections():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM detections ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_detections(keyword: str = "", start_date: str = None, end_date: str = None,
                       min_confidence: float = 0.0):
    """Search/filter detection history by object name, date range, and confidence."""
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT * FROM detections WHERE confidence >= ?"
    params = [min_confidence]

    if keyword:
        query += " AND object_name LIKE ?"
        params.append(f"%{keyword}%")
    if start_date:
        query += " AND date(date_time) >= date(?)"
        params.append(start_date)
    if end_date:
        query += " AND date(date_time) <= date(?)"
        params.append(end_date)

    query += " ORDER BY id DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_detection(detection_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM detections WHERE id = ?", (detection_id,))
    conn.commit()
    conn.close()


def clear_all_history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM detections")
    conn.commit()
    conn.close()
