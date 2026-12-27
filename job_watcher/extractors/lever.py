from urllib.parse import urlparse

import httpx

from job_watcher.extractors.html_utils import html_to_text
from job_watcher.models import JobPosting

LEVER_API_URL = "https://api.lever.co/v0/postings"


def parse_lever_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.hostname != "jobs.lever.co":
        raise ValueError("Invalid Lever URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        raise ValueError("Invalid Lever job URL")

    board_name, job_id = parts
    return board_name, job_id


def build_lever_description(job: dict) -> str:
    sections = [job.get("descriptionPlain") or ""]

    for section in job.get("lists") or []:
        heading = section.get("text") or ""
        content = html_to_text(section.get("content") or "")

        sections.append(f"{heading}\n{content}".strip())

    sections.append(job.get("additionalPlain") or "")

    return "\n\n".join(section for section in sections if section)


def fetch_lever_job(url: str) -> JobPosting | None:
    board_name, job_id = parse_lever_url(url)

    response = httpx.get(
        f"{LEVER_API_URL}/{board_name}/{job_id}",
        timeout=30.0
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    job = response.json()
    categories = job.get("categories") or {}

    return JobPosting(
        job_id=job["id"],
        source="lever",
        company_slug=board_name,
        title=job["text"],
        url=job["hostedUrl"],
        description=build_lever_description(job),
        location=categories.get("location"),
        employment_type=categories.get("commitment"),
        workplace_type=job.get("workplaceType")
    )
