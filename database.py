# FILE: database.py

import sqlite3
import json

DB_NAME = "evaluations.db"

def init_db():
    """Initializes the database with new columns for batching and names."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            candidate_name TEXT,
            resume_filename TEXT NOT NULL,
            jd_hash TEXT NOT NULL,
            resume_hash TEXT NOT NULL,
            relevance_score INTEGER,
            verdict TEXT,
            summary TEXT,
            strengths TEXT,
            gaps TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(jd_hash, resume_hash)
        )
    """)
    conn.commit()
    conn.close()

def insert_evaluation(batch_id, candidate_name, filename, jd_hash, resume_hash, analysis_result):
    """Inserts a new evaluation with batch_id and candidate_name."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO evaluations (batch_id, candidate_name, resume_filename, jd_hash, resume_hash, relevance_score, verdict, summary, strengths, gaps)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            batch_id,
            candidate_name,
            filename,
            jd_hash,
            resume_hash,
            analysis_result.get('relevance_score'),
            analysis_result.get('verdict'),
            analysis_result.get('summary'),
            json.dumps(analysis_result.get('strengths', [])),
            json.dumps(analysis_result.get('gaps', []))
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        print(f"Evaluation for {filename} with this JD already exists.")
    finally:
        conn.close()

def find_evaluation_by_hash(jd_hash, resume_hash):
    """Finds a previously stored evaluation using content hashes."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT relevance_score, verdict, summary, strengths, gaps FROM evaluations WHERE jd_hash = ? AND resume_hash = ?", (jd_hash, resume_hash))
    row = cursor.fetchone()
    conn.close()
    if row:
        return { "relevance_score": row[0], "verdict": row[1], "summary": row[2], "strengths": json.loads(row[3]), "gaps": json.loads(row[4]) }
    return None

def get_distinct_batches():
    """Gets a list of all unique batch IDs."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT batch_id FROM evaluations ORDER BY timestamp DESC")
    batches = [row[0] for row in cursor.fetchall()]
    conn.close()
    return batches

def get_evaluations_by_batch(batch_id):
    """Retrieves all evaluations for a specific batch."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM evaluations WHERE batch_id = ? ORDER BY relevance_score DESC", (batch_id,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_full_details_for_display(filenames):
    """Retrieves full evaluation details for a given list of filenames."""
    if not filenames:
        return []
    
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    placeholders = ','.join('?' for _ in filenames)
    query = f"SELECT * FROM evaluations WHERE resume_filename IN ({placeholders})"
    
    cursor.execute(query, filenames)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows