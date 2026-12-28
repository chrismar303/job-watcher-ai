from unittest.mock import patch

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