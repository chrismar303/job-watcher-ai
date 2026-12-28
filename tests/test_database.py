import sqlite3
from contextlib import closing

import pytest

from job_watcher.database import (
    has_seen_job,
    initialize_database,
    save_seen_job,
)
from job_watcher.models import JobPosting


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "test.db")
    initialize_database(path)
    return path


@pytest.fixture
def job():
    return JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Software Engineer",
        url="https://example.com/jobs/123",
        description="Build software applications.",
    )


def test_initialize_database_is_idempotent(db_path):
    initialize_database(db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        result = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'seen_jobs'
            """
        ).fetchone()

    assert result == ("seen_jobs",)


@pytest.mark.parametrize("is_match", [True, False])
def test_save_seen_job(job, db_path, is_match):
    assert not has_seen_job(job, db_path)

    save_seen_job(job, is_match, db_path)

    assert has_seen_job(job, db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        result = connection.execute(
            "SELECT is_match FROM seen_jobs"
        ).fetchone()

    assert result == (int(is_match), )


def test_duplicate_job_insertion(job, db_path):
    save_seen_job(job, True, db_path)
    save_seen_job(job, False, db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        records = connection.execute(
            "SELECT is_match FROM seen_jobs"
        ).fetchall()

    assert records == [(1,)]


def test_job_identity(job, db_path):
    save_seen_job(job, True, db_path)

    different_url = job.model_copy(
        update={"url": "https://example.com/another-url"}
    )

    different_company = job.model_copy(
        update={"company_slug": "another-company"}
    )

    different_source = job.model_copy(
        update={"source": "lever"}
    )

    different_id = job.model_copy(
        update={"job_id": "456"}
    )

    assert has_seen_job(different_url, db_path)

    assert not has_seen_job(different_company, db_path)

    assert not has_seen_job(different_source, db_path)

    assert not has_seen_job(different_id, db_path)
