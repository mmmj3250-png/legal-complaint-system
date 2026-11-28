import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = "complaints.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_type TEXT NOT NULL,
            professional_name TEXT NOT NULL,
            professional_id TEXT,
            complainant_name TEXT,
            complainant_phone TEXT,
            kyc_verified INTEGER DEFAULT 0,
            description TEXT NOT NULL,
            priority_score REAL DEFAULT 0,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_complaint(data: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO complaints 
        (complaint_type, professional_name, professional_id, complainant_name, 
         complainant_phone, kyc_verified, description, priority_score, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["complaint_type"],
        data["professional_name"],
        data.get("professional_id", ""),
        data.get("complainant_name", ""),
        data.get("complainant_phone", ""),
        data.get("kyc_verified", 0),
        data["description"],
        data.get("priority_score", 0),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

def get_all_complaints():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM complaints ORDER BY created_at DESC", conn)
    conn.close()
    return df

def get_frequent_professionals(limit=10):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("""
        SELECT professional_name, complaint_type, COUNT(*) as count
        FROM complaints
        GROUP BY professional_name, complaint_type
        ORDER BY count DESC
        LIMIT ?
    """, conn, params=(limit,))
    conn.close()
    return df
