from urllib.parse import urlparse

import httpx

from job_watcher.models import JobPosting

ASHBY_API_URL = "https://api.ashbyhq.com/posting-api/job-board"


def fetch_ashby_board(board_name: str) -> list[dict]:
    response = httpx.get(
        f"{ASHBY_API_URL}/{board_name}",
        timeout=30.0
    )

    response.raise_for_status()
    return response.json()["jobs"]
 

def parse_ashby_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.hostname != "jobs.ashbyhq.com":
        raise ValueError("Invalid Ashby URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        raise ValueError("Invalid Ashby job URL")

    board_name, job_id = parts
    return board_name, job_id


def fetch_ashby_job(url: str) -> JobPosting | None:
    board_name, job_id = parse_ashby_url(url)

    jobs = fetch_ashby_board(board_name)

    for job in jobs:
        if job["id"] == job_id:
            return JobPosting(
                job_id=job["id"],
                source="ashby",
                company_slug=board_name,
                title=job["title"],
                url=job["jobUrl"],
                description=job["descriptionPlain"],
                location=job.get("location"),
                employment_type=job.get("employmentType"),
                workplace_type=job.get("workplaceType"),
                published_at=job.get("publishedAt")
            )

    return None