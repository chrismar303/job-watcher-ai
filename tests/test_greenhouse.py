from datetime import UTC, datetime
from unittest.mock import patch

import httpx
import pytest

from job_watcher.extractors.greenhouse import (
    fetch_greenhouse_job,
    parse_greenhouse_url,
)
from job_watcher.models import JobPosting


@pytest.mark.parametrize(
    "hostname",
    [
        "boards.greenhouse.io",
        "job-boards.greenhouse.io",
    ],
)
def test_parse_greenhouse_url(hostname):
    board = "example-company"
    job_id = "123"
    url = f"https://{hostname}/{board}/jobs/{job_id}"

    assert parse_greenhouse_url(url) == (board, job_id)


@pytest.mark.parametrize(
    "url",
    [
        "http://boards.greenhouse.io/example-company/jobs/123",
        "https://example.com/example-company/jobs/123",
        "https://boards.greenhouse.io/example-company/jobs",
        "https://boards.greenhouse.io/example-company/123",
        "https://boards.greenhouse.io/example-company/positions/123",
    ],
)
def test_parse_invalid_greenhouse_url(url):
    with pytest.raises(ValueError):
        parse_greenhouse_url(url)


def test_fetch_greenhouse_job():
    # Arrange
    board = "example-company"
    job_id = "123"
    url = f"https://boards.greenhouse.io/{board}/jobs/{job_id}"
    api_url = (
        f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}"
    )

    mock_data = {
        "id": 123,
        "title": "Software Engineer",
        "absolute_url": url,
        "content": "&lt;p&gt;Build software applications.&lt;/p&gt;",
        "location": {
            "name": "Worldwide",
        },
        "first_published": "2026-12-24T10:00:00Z",
    }

    response = httpx.Response(
        status_code=200,
        json=mock_data,
        request=httpx.Request("GET", api_url),
    )

    # Act
    with patch(
        "job_watcher.extractors.greenhouse.httpx.get",
        return_value=response,
    ) as mock_get:
        job = fetch_greenhouse_job(url)

    # Assert
    mock_get.assert_called_once_with(api_url, timeout=30.0)

    assert isinstance(job, JobPosting)
    assert job.job_id == job_id
    assert job.source == "greenhouse"
    assert job.company_slug == board
    assert job.title == mock_data["title"]
    assert job.url == url
    assert job.description == "Build software applications."
    assert job.location == "Worldwide"
    assert job.published_at == datetime(
        2026, 12, 24, 10, 0, tzinfo=UTC
    )


def test_fetch_greenhouse_job_not_found():
    url = "https://boards.greenhouse.io/example-company/jobs/123"

    response = httpx.Response(status_code=404)

    with patch(
        "job_watcher.extractors.greenhouse.httpx.get",
        return_value=response,
    ):
        job = fetch_greenhouse_job(url)

    assert job is None


def test_fetch_greenhouse_job_raises_http_error():
    url = "https://boards.greenhouse.io/example-company/jobs/123"

    response = httpx.Response(
        status_code=500,
        request=httpx.Request(
            "GET",
            "https://boards-api.greenhouse.io/v1/boards/example-company/jobs/123",
        ),
    )

    with (
        patch(
            "job_watcher.extractors.greenhouse.httpx.get",
            return_value=response,
        ),
        pytest.raises(httpx.HTTPStatusError),
    ):
        fetch_greenhouse_job(url)