from unittest.mock import patch

import httpx
import pytest

from job_watcher.extractors.ashby import (
    fetch_ashby_board,
    fetch_ashby_job,
    parse_ashby_url,
)
from job_watcher.models import JobPosting


def test_parse_ashby_url():
    # Arrange
    expected_board = "example-company"
    expected_job_id = "123"
    url = f"https://jobs.ashbyhq.com/{expected_board}/{expected_job_id}"

    # Act
    board_name, job_id = parse_ashby_url(url)

    # Assert
    assert board_name == expected_board
    assert job_id == expected_job_id


@pytest.mark.parametrize(
    "url",
    [
        "http://jobs.ashbyhq.com/example-company/123",
        "https://example.com/example-company/123",
        "https://jobs.ashbyhq.com/example-company",
        "https://jobs.ashbyhq.com/example-company/123/extra",
    ]
)
def test_parse_invalid_ashby_url(url):
    with pytest.raises(ValueError):
        parse_ashby_url(url)


def test_fetch_ashby_job():
    expected_source = "ashby"
    expected_board = "example-company"
    expected_job_id = "123"
    expected_url = f"https://jobs.ashbyhq.com/{expected_board}/{expected_job_id}"
    mock_jobs = [
        {
            "id": "456",
            "title": "Senior Software Engineer"
        },
        {
            "id": expected_job_id,
            "title": "Software Engineer",
            "jobUrl": expected_url,
            "descriptionPlain": "Build software applications.",
            "location": "Worldwide",
            "employmentType": "FullTime",
            "workplaceType": "Remote"
        }
    ]
    expected_job = mock_jobs[1]
    
    # Act
    with patch(
        "job_watcher.extractors.ashby.fetch_ashby_board",
        return_value=mock_jobs
    ) as mock_fetch:
        job = fetch_ashby_job(expected_url)

    # Assert
    mock_fetch.assert_called_once_with(expected_board)

    assert job is not None
    assert isinstance(job, JobPosting)
    assert job.job_id == expected_job["id"]
    assert job.source == expected_source
    assert job.company_slug == expected_board
    assert job.title == expected_job["title"]
    assert job.url == expected_job["jobUrl"]
    assert job.description == expected_job["descriptionPlain"]
    assert job.location == expected_job["location"]
    assert job.employment_type == expected_job["employmentType"]
    assert job.workplace_type == expected_job["workplaceType"]


def test_fetch_ashby_job_not_found():
    url = "https://jobs.ashbyhq.com/example-company/789"
    mock_jobs = [
        {
            "id": "456",
            "title": "Senior Software Engineer"
        }
    ]

    # Act
    with patch(
            "job_watcher.extractors.ashby.fetch_ashby_board",
            return_value=mock_jobs
    ):
        job = fetch_ashby_job(url)

    # Assert
    assert job is None


def test_fetch_ashby_board():
    # Arrange
    board_name = "example-company"

    mock_jobs = [
        {
            "id": "123",
            "title": "Software Engineer"
        }
    ]

    # Act
    with patch("job_watcher.extractors.ashby.httpx.get") as mock_get:
        mock_response = mock_get.return_value
        mock_response.json.return_value = {
            "jobs": mock_jobs
        }
        jobs = fetch_ashby_board(board_name)

    mock_get.assert_called_once_with(
        f"https://api.ashbyhq.com/posting-api/job-board/{board_name}",
        timeout=30.0
    )

    mock_response.raise_for_status.assert_called_once_with()

    # Assert
    assert jobs == mock_jobs


def test_fetch_ashby_board_raises_http_error():
    # Arrange
    board_name = "example-company"

    response = httpx.Response(
        status_code=500,
        request=httpx.Request(
            "GET",
            f"https://api.ashbyhq.com/posting-api/job-board/{board_name}"
        )
    )

    # Act & Assert
    with (
        patch(
            "job_watcher.extractors.ashby.httpx.get",
            return_value=response
        ),
        pytest.raises(httpx.HTTPStatusError)
    ):
        fetch_ashby_board(board_name)
