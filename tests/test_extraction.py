from unittest.mock import patch

import pytest

from job_watcher.extraction import extract_job
from job_watcher.models import JobPosting


@pytest.mark.parametrize(
    "url, source, extractor",
    [
        (
            "https://jobs.ashbyhq.com/example-company/123",
            "ashby",
            "fetch_ashby_job",
        ),
        (
            "https://boards.greenhouse.io/example-company/jobs/123",
            "greenhouse",
            "fetch_greenhouse_job",
        ),
        (
            "https://job-boards.greenhouse.io/example-company/jobs/123",
            "greenhouse",
            "fetch_greenhouse_job",
        ),
        (
            "https://jobs.lever.co/example-company/123",
            "lever",
            "fetch_lever_job",
        ),
    ],
)
def test_extract_job_routes_to_correct_extractor(url, source, extractor):
    expected_job = JobPosting(
        job_id="123",
        source=source,
        company_slug="example-company",
        title="Software Engineer",
        url=url,
        description="Build software applications.",
    )

    with patch(
        f"job_watcher.extraction.{extractor}",
        return_value=expected_job,
    ) as mock_fetch:
        job = extract_job(url)

    mock_fetch.assert_called_once_with(url)
    assert job is expected_job


def test_extract_job_uses_resolved_url():
    original_url = "https://www.google.com/goto?url=example"
    resolved_url = "https://jobs.ashbyhq.com/example-company/123"

    with (
        patch(
            "job_watcher.extraction.resolve_url",
            return_value=resolved_url,
        ) as mock_resolve,
        patch(
            "job_watcher.extraction.fetch_ashby_job",
            return_value=None,
        ) as mock_fetch,
    ):
        job = extract_job(original_url)

    mock_resolve.assert_called_once_with(original_url)
    mock_fetch.assert_called_once_with(resolved_url)

    assert job is None


def test_extract_job_unsupported_url():
    with pytest.raises(ValueError):
        extract_job("https://example.com/job/123")