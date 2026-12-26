from urllib.parse import urlparse

import httpx

SUPPORTED_ATS_HOSTS = {
    "jobs.ashbyhq.com",
    "boards.greenhouse.io",
    "job-boards.greenhouse.io",
    "jobs.lever.co",
}


def resolve_url(url: str) -> str:
    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Invalid URL scheme")

    if parsed.hostname in SUPPORTED_ATS_HOSTS:
        return url

    if parsed.hostname != "www.google.com" or parsed.path != "/goto":
        raise ValueError(f"Unsupported URL: {url}")

    response = httpx.get(
        url,
        follow_redirects=False,
        timeout=30.0
    )

    if not response.is_redirect:
        response.raise_for_status()
        raise ValueError("Expected a redirect response")

    location = response.headers.get("location")

    if not location:
        raise ValueError("Redirect destination is missing")

    destination = urlparse(location)

    if (
        destination.scheme != "https"
        or destination.hostname not in SUPPORTED_ATS_HOSTS
    ):
        raise ValueError("Unsupported redirect destination")

    return location