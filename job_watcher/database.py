import sqlite3
from contextlib import closing

from job_watcher.models import JobPosting

DB_PATH = "seen_jobs.db"


def initialize_database(db_path: str = DB_PATH) -> None:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS seen_jobs (
                source TEXT NOT NULL,
                company_slug TEXT NOT NULL,
                job_id TEXT NOT NULL,
                job_url TEXT NOT NULL,
                first_seen_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                is_match INTEGER NOT NULL CHECK (is_match IN (0, 1)),
                PRIMARY KEY (source, company_slug, job_id)
            )
        """)

        connection.commit()


def has_seen_job(job: JobPosting, db_path: str = DB_PATH) -> bool:
    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.execute(
            """
            SELECT 1
            FROM seen_jobs
            WHERE source = ?
                AND company_slug = ?
                AND job_id = ?
            """,
            (job.source, job.company_slug, job.job_id)
        )

        return cursor.fetchone() is not None


def save_seen_job(
    job: JobPosting,
    is_match: bool,
    db_path: str = DB_PATH
) -> None:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute(
            """
            INSERT INTO seen_jobs (
                source,
                company_slug,
                job_id,
                job_url,
                is_match
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (source, company_slug, job_id)
            DO NOTHING
            """,
            (
                job.source,
                job.company_slug,
                job.job_id,
                job.url,
                int(is_match)
            )
        )

        connection.commit()