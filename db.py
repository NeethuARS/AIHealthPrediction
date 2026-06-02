import sqlite3
from pathlib import Path

DB_PATH = Path("patients.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                dob TEXT NOT NULL,
                email TEXT NOT NULL,
                glucose REAL NOT NULL,
                haemoglobin REAL NOT NULL,
                cholesterol REAL NOT NULL,
                remarks TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def create_patient(full_name, dob, email, glucose, haemoglobin, cholesterol, remarks):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO patients (
                full_name, dob, email, glucose, haemoglobin, cholesterol, remarks
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks))
        conn.commit()
        return cursor.lastrowid


def get_all_patients():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks, created_at
            FROM patients
            ORDER BY id DESC
        """).fetchall()
        return [dict(row) for row in rows]


def get_patient_by_id(patient_id):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks, created_at
            FROM patients
            WHERE id = ?
        """, (patient_id,)).fetchone()
        return dict(row) if row else None


def update_patient(patient_id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks):
    with get_connection() as conn:
        conn.execute("""
            UPDATE patients
            SET full_name = ?,
                dob = ?,
                email = ?,
                glucose = ?,
                haemoglobin = ?,
                cholesterol = ?,
                remarks = ?
            WHERE id = ?
        """, (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks, patient_id))
        conn.commit()


def delete_patient(patient_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        conn.commit()