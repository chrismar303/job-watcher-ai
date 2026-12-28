from unittest.mock import patch

import httpx

from job_watcher.database import has_seen_job
from job_watcher.models import JobEvaluation, JobPosting, SearchResult
from main import main


def test_main_filters_and_ranks_jobs(capsys, tmp_path):
    # Arrange
    jobs = [
        JobPosting(
            job_id=str(i),
            source="ashby",
            company_slug="example-company",
            title=f"Software Engineer {i}",
            url=f"https://jobs.ashbyhq.com/example-company/{i}",
            description="Build software applications.",
        )
        for i in range(1, 4)
    ]

    search_results = [
        SearchResult(title=job.title, link=job.url)
        for job in jobs
    ]

    evaluations = [
        JobEvaluation(
            is_match=score > 0,
            match_score=score,
            role_title=job.title,
            company_name="Example Company",
            years_required=1,
            is_global_or_contract=True,
            summary_reason="Test evaluation",
        )
        for job, score in zip(jobs, [70, 0, 95], strict=True)
    ]

    # Act
    with (
        patch("main.DISCORD_WEBHOOK_URL", None),
        patch("main.build_queries", return_value=["test query"]),
        patch("main.search_jobs", return_value=search_results),
        patch("main.extract_job", side_effect=jobs),
        patch("main.evaluate_job", side_effect=evaluations),
    ):
        main(db_path=str(tmp_path / "test.db"))

    # Assert
    output = capsys.readouterr().out

    assert "Found 2 matching jobs." in output
    assert jobs[1].url not in output
    assert output.index(jobs[2].url) < output.index(jobs[0].url)
    assert f"[Rejected] {jobs[1].title}: {evaluations[1].summary_reason}" in output


def test_main_skips_duplicate_jobs(capsys, tmp_path):
    db_path = str(tmp_path / "test.db")

    job = JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Software Engineer",
        url="https://example.com/jobs/123",
        description="Build software applications.",
    )

    result = SearchResult(
        title=job.title,
        link=job.url
    )

    evaluation = JobEvaluation(
        is_match=True,
        match_score=90,
        role_title=job.title,
        company_name="Example Company",
        years_required=1,
        is_global_or_contract=True,
        summary_reason="Strong alignment."
    )

    with (
        patch("main.DISCORD_WEBHOOK_URL", None),
        patch("main.build_queries", return_value=["test query"]),
        patch("main.search_jobs", return_value=[result, result]),
        patch("main.extract_job", return_value=job),
        patch(
            "main.evaluate_job",
            return_value=evaluation,
        ) as mock_evaluate
    ):
        main(db_path=db_path)
        first_output = capsys.readouterr().out

        main(db_path=db_path)
        second_output = capsys.readouterr().out

    mock_evaluate.assert_called_once_with(job)

    assert "Found 1 matching jobs." in first_output
    assert "Found 0 matching jobs." in second_output


def test_main_retries_failed_notification(tmp_path):
    db_path = str(tmp_path / "test.db")

    job = JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Software Engineer",
        url="https://example.com/jobs/123",
        description="Build software applications.",
    )

    result = SearchResult(
        title=job.title,
        link=job.url,
    )

    evaluation = JobEvaluation(
        is_match=True,
        match_score=90,
        role_title=job.title,
        company_name="Example Company",
        years_required=1,
        is_global_or_contract=True,
        summary_reason="Strong alignment.",
    )

    with (
        patch("main.DISCORD_WEBHOOK_URL", "test-webhook"),
        patch("main.build_queries", return_value=["test query"]),
        patch("main.search_jobs", return_value=[result]),
        patch("main.extract_job", return_value=job),
        patch("main.evaluate_job", return_value=evaluation),
        patch(
            "main.send_job_notification",
            side_effect=[
                httpx.ConnectError("Connection failed"),
                None,
            ],
        ) as mock_notify,
    ):
        # First run: notification fails
        main(db_path=db_path)

        assert not has_seen_job(job, db_path)

        # Second run: notification succeeds
        main(db_path=db_path)

        assert has_seen_job(job, db_path)

    assert mock_notify.call_count == 2
