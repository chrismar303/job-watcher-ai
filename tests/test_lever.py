from unittest.mock import patch

import httpx
import pytest

from job_watcher.extractors.lever import (
    build_lever_description,
    fetch_lever_job,
    parse_lever_url,
)
from job_watcher.models import JobPosting


def test_parse_lever_url():
    board = "example-company"
    job_id = "123"
    url = f"https://jobs.lever.co/{board}/{job_id}"

    assert parse_lever_url(url) == (board, job_id)


@pytest.mark.parametrize(
    "url",
    [
        "http://jobs.lever.co/example-company/123",
        "https://example.com/example-company/123",
        "https://jobs.lever.co/example-company",
        "https://jobs.lever.co/example-company/123/extra",
    ],
)
def test_parse_invalid_lever_url(url):
    with pytest.raises(ValueError):
        parse_lever_url(url)


def test_build_lever_description():
    data = {
        "descriptionPlain": "Join our engineering team.",
        "lists": [
            {
                "text": "Requirements",
                "content": "<li>Python experience</li>",
            },
            {
                "text": "Responsibilities",
                "content": "<li>Build REST APIs</li>",
            },
        ],
        "additionalPlain": "Apply today.",
    }

    description = build_lever_description(data)

    expected = (
        "Join our engineering team.\n\n"
        "Requirements\n"
        "Python experience\n\n"
        "Responsibilities\n"
        "Build REST APIs\n\n"
        "Apply today."
    )

    assert description == expected


def test_build_lever_description_empty():
    assert build_lever_description({}) == ""


def test_fetch_lever_job():
    # Arrange
    board = "example-company"
    job_id = "123"
    url = f"https://jobs.lever.co/{board}/{job_id}"
    api_url = f"https://api.lever.co/v0/postings/{board}/{job_id}"

    mock_data = {
        "id": job_id,
        "text": "Software Engineer",
        "hostedUrl": url,
        "descriptionPlain": "Build software applications.",
        "categories": {
            "location": "Worldwide",
            "commitment": "Full Time",
        },
        "workplaceType": "remote",
    }

    response = httpx.Response(
        status_code=200,
        json=mock_data,
        request=httpx.Request("GET", api_url),
    )

    # Act
    with patch(
        "job_watcher.extractors.lever.httpx.get",
        return_value=response,
    ) as mock_get:
        job = fetch_lever_job(url)

    # Assert
    mock_get.assert_called_once_with(api_url, timeout=30.0)

    assert isinstance(job, JobPosting)
    assert job.job_id == job_id
    assert job.source == "lever"
    assert job.company_slug == board
    assert job.title == mock_data["text"]
    assert job.url == url
    assert job.description == mock_data["descriptionPlain"]
    assert job.location == "Worldwide"
    assert job.employment_type == "Full Time"
    assert job.workplace_type == "remote"
    assert job.published_at is None


def test_fetch_lever_job_not_found():
    url = "https://jobs.lever.co/example-company/123"

    response = httpx.Response(status_code=404)

    with patch(
        "job_watcher.extractors.lever.httpx.get",
        return_value=response,
    ):
        job = fetch_lever_job(url)

    assert job is None


def test_fetch_lever_job_raises_http_error():
    url = "https://jobs.lever.co/example-company/123"

    response = httpx.Response(
        status_code=500,
        request=httpx.Request(
            "GET",
            "https://api.lever.co/v0/postings/example-company/123",
        ),
    )

    with (
        patch(
            "job_watcher.extractors.lever.httpx.get",
            return_value=response,
        ),
        pytest.raises(httpx.HTTPStatusError),
    ):
        fetch_lever_job(url)