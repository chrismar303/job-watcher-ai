from html import unescape
from urllib.parse import urlparse

import httpx

from job_watcher.extractors.html_utils import html_to_text
from job_watcher.models import JobPosting

GREENHOUSE_API_URL = "https://boards-api.greenhouse.io/v1/boards"

GREENHOUSE_HOSTS = {
    "boards.greenhouse.io",
    "job-boards.greenhouse.io"
}


def parse_greenhouse_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.hostname not in GREENHOUSE_HOSTS:
        raise ValueError("Invalid Greenhouse URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 3 or parts[1] != "jobs" or not all(parts):
        raise ValueError("Invalid Greenhouse job URL")

    board_name, _, job_id = parts

    return board_name, job_id


def fetch_greenhouse_job(url: str) -> JobPosting | None:
    board_name, job_id = parse_greenhouse_url(url)

    response = httpx.get(
        f"{GREENHOUSE_API_URL}/{board_name}/jobs/{job_id}",
        timeout=30.0
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    job = response.json()

    return JobPosting(
        job_id=str(job["id"]),
        source="greenhouse",
        company_slug=board_name,
        title=job["title"],
        url=job["absolute_url"],
        description=html_to_text(unescape(job["content"])),
        location=(job.get("location") or {}).get("name"),
        published_at=job.get("first_published")
    )