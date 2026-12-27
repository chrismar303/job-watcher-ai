from unittest.mock import patch

import httpx
import pytest

from job_watcher.url_resolution import resolve_url


@pytest.mark.parametrize(
    "url",
    [
        "https://jobs.ashbyhq.com/example-company/123",
        "https://boards.greenhouse.io/example-company/jobs/123",
        "https://job-boards.greenhouse.io/example-company/jobs/123",
        "https://jobs.lever.co/example-company/123",
    ],
)
def test_resolve_direct_ats_url(url):
    with patch("job_watcher.url_resolution.httpx.get") as mock_get:
        assert resolve_url(url) == url

    mock_get.assert_not_called()


@pytest.mark.parametrize(
    "url",
    [
        "http://jobs.ashbyhq.com/example-company/123",
        "https://example.com/job/123",
        "https://www.google.com/search?q=jobs",
    ],
)
def test_resolve_invalid_url(url):
    with (
        patch("job_watcher.url_resolution.httpx.get") as mock_get,
        pytest.raises(ValueError),
    ):
        resolve_url(url)

    mock_get.assert_not_called()


def test_resolve_google_redirect():
    url = "https://www.google.com/goto?url=example"
    destination = "https://jobs.ashbyhq.com/example-company/123"

    response = httpx.Response(
        status_code=302,
        headers={"location": destination},
    )

    with patch(
        "job_watcher.url_resolution.httpx.get",
        return_value=response,
    ) as mock_get:
        result = resolve_url(url)

    mock_get.assert_called_once_with(
        url,
        follow_redirects=False,
        timeout=30.0,
    )

    assert result == destination


def test_resolve_google_without_redirect():
    url = "https://www.google.com/goto?url=example"

    response = httpx.Response(
        status_code=200,
        text="<html>Loading...</html>",
        request=httpx.Request("GET", url),
    )

    with (
        patch(
            "job_watcher.url_resolution.httpx.get",
            return_value=response,
        ),
        pytest.raises(ValueError),
    ):
        resolve_url(url)


def test_resolve_redirect_without_location():
    url = "https://www.google.com/goto?url=example"

    response = httpx.Response(status_code=302)

    with (
        patch(
            "job_watcher.url_resolution.httpx.get",
            return_value=response,
        ),
        pytest.raises(ValueError),
    ):
        resolve_url(url)


@pytest.mark.parametrize(
    "destination",
    [
        "https://example.com/job/123",
        "http://jobs.ashbyhq.com/example-company/123",
    ],
)
def test_resolve_unsupported_redirect_destination(destination):
    url = "https://www.google.com/goto?url=example"

    response = httpx.Response(
        status_code=302,
        headers={"location": destination},
    )

    with (
        patch(
            "job_watcher.url_resolution.httpx.get",
            return_value=response,
        ),
        pytest.raises(ValueError),
    ):
        resolve_url(url)