
import sqlite3
import json
from pathlib import Path
from datetime import datetime
import hashlib

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "dashguard.db"

# Create data directory automatically
DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_connection():
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create all personal-use database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    # Uploaded dataset information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            file_path TEXT,
            file_type TEXT,
            file_size INTEGER,
            row_count INTEGER,
            column_count INTEGER,
            checksum TEXT,
            uploaded_at TEXT NOT NULL
        )
    """)

    # Analysis history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dataset_id INTEGER,
            analysis_type TEXT NOT NULL,
            status TEXT DEFAULT 'completed',
            result_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (dataset_id)
                REFERENCES datasets(id)
                ON DELETE SET NULL
        )
    """)

    # Alerts history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dataset_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            severity TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'open',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (dataset_id)
                REFERENCES datasets(id)
                ON DELETE SET NULL
        )
    """)

    connection.commit()
    connection.close()


def save_dataset(
    filename,
    file_path=None,
    file_type=None,
    file_size=None,
    row_count=None,
    column_count=None,
    checksum=None
):
    """Save uploaded dataset details."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO datasets (
            filename,
            file_path,
            file_type,
            file_size,
            row_count,
            column_count,
            checksum,
            uploaded_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        str(file_path) if file_path else None,
        file_type,
        file_size,
        row_count,
        column_count,
        checksum,
        datetime.now().isoformat(timespec="seconds")
    ))

    dataset_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return dataset_id


def save_analysis(dataset_id, analysis_type, result, status="completed"):
    """Save an analysis result as JSON."""

    connection = get_connection()
    cursor = connection.cursor()

    result_json = json.dumps(result, default=str)

    cursor.execute("""
        INSERT INTO analysis_runs (
            dataset_id,
            analysis_type,
            status,
            result_json,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        dataset_id,
        analysis_type,
        status,
        result_json,
        datetime.now().isoformat(timespec="seconds")
    ))

    analysis_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return analysis_id


def save_alert(
    dataset_id,
    title,
    description,
    severity="medium",
    status="open"
):
    """Save an alert."""

    connection = get_connection()
    cursor = connection.cursor()

    current_time = datetime.now().isoformat(timespec="seconds")

    cursor.execute("""
        INSERT INTO alerts (
            dataset_id,
            title,
            description,
            severity,
            status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        dataset_id,
        title,
        description,
        severity,
        status,
        current_time,
        current_time
    ))

    alert_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return alert_id


def get_datasets():
    """Retrieve all uploaded datasets."""

    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM datasets
        ORDER BY uploaded_at DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def get_analysis_history():
    """Retrieve previous analysis runs."""

    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM analysis_runs
        ORDER BY created_at DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def get_alerts():
    """Retrieve all alerts."""

    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM alerts
        ORDER BY created_at DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def update_alert_status(alert_id, new_status):
    """Update an alert's status."""

    connection = get_connection()

    connection.execute("""
        UPDATE alerts
        SET status = ?, updated_at = ?
        WHERE id = ?
    """, (
        new_status,
        datetime.now().isoformat(timespec="seconds"),
        alert_id
    ))

    connection.commit()
    connection.close()


# Initialize database when this module is imported
initialize_database()


def register_uploaded_dataset(uploaded_file, dataframe):
    """Register an uploaded dataset in the database."""

    file_bytes = uploaded_file.getvalue()

    checksum = hashlib.sha256(file_bytes).hexdigest()

    filename = uploaded_file.name
    file_type = filename.rsplit(".", 1)[-1].lower()

    dataset_id = save_dataset(
        filename=filename,
        file_path=None,
        file_type=file_type,
        file_size=len(file_bytes),
        row_count=len(dataframe),
        column_count=len(dataframe.columns),
        checksum=checksum
    )

    return dataset_id
