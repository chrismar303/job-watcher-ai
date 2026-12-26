from unittest.mock import patch

import httpx
import pytest

from job_watcher.models import SearchResult
from job_watcher.search import search_jobs


def test_search_jobs_returns_results():
    mock_data = {
        "organic": [
            {
                "title": "Software Engineer",
                "link": "https://example.com/job",
                "snippet": "Remote position"
            }
        ]
    }

    with patch("job_watcher.search.httpx.post") as mock_post:
        mock_post.return_value.json.return_value = mock_data

        results = search_jobs("Software Engineer")

    assert len(results) == 1
    assert isinstance(results[0], SearchResult)
    assert results[0].title == "Software Engineer"
    assert results[0].link == "https://example.com/job"


def test_search_jobs_returns_empty_results():
    with patch("job_watcher.search.httpx.post") as mock_post:
        mock_post.return_value.json.return_value = {}
        results = search_jobs("Software Engineer")

    assert results == []


def test_search_jobs_raises_http_error():
    response = httpx.Response(
        status_code=401,
        request=httpx.Request(
            "POST",
            "https://google.serper.dev/search"
        )
    )

    with patch("job_watcher.search.httpx.post") as mock_post:
        mock_post.return_value = response

        with pytest.raises(httpx.HTTPStatusError):
            search_jobs("Software Engineer")


def test_search_jobs_sends_correct_request():
    query = "Software Engineer"

    with (
        patch("job_watcher.search.SEARCH_API_KEY", "test-key"),
        patch("job_watcher.search.httpx.post") as mock_post
    ):
        mock_post.return_value.json.return_value = {
            "organic": []
        }

        search_jobs(query)

        mock_post.assert_called_once_with(
            "https://google.serper.dev/search",
            headers={
                "X-API-KEY": "test-key"
            },
            json={
                "q": query,
                "tbs": "qdr:d"
            },
            timeout=30.0
        )