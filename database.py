import sqlite3
from contextlib import contextmanager

from config import settings
from models import RecruiterJob


SCHEMA = """
CREATE TABLE IF NOT EXISTS recruiter_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gmail_message_id TEXT UNIQUE NOT NULL,
    recruiter_email TEXT NOT NULL,
    staffing_company TEXT,
    client_name TEXT,
    job_title TEXT,
    job_id TEXT,
    location TEXT,
    employment_type TEXT,
    compensation TEXT,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


@contextmanager
def connection():
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize_database() -> None:
    with connection() as conn:
        conn.executescript(SCHEMA)


def is_message_processed(message_id: str) -> bool:
    """Return True when this Gmail message was already evaluated."""
    with connection() as conn:
        row = conn.execute(
            """
            SELECT 1
            FROM recruiter_jobs
            WHERE gmail_message_id = ?
            LIMIT 1
            """,
            (message_id,),
        ).fetchone()
    return row is not None


def save_job(job: RecruiterJob) -> None:
    with connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO recruiter_jobs (
                gmail_message_id, recruiter_email, staffing_company,
                client_name, job_title, job_id, location, employment_type,
                compensation, subject, body
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job.message_id,
                job.recruiter_email,
                job.staffing_company,
                job.client_name,
                job.job_title,
                job.job_id,
                job.location,
                job.employment_type,
                job.compensation,
                job.raw_subject,
                job.raw_body,
            ),
        )


def list_existing_jobs() -> list[dict]:
    with connection() as conn:
        rows = conn.execute(
            "SELECT * FROM recruiter_jobs ORDER BY created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]
