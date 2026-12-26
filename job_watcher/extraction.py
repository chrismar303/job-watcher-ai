from urllib.parse import urlparse

from job_watcher.extractors.ashby import fetch_ashby_job
from job_watcher.extractors.greenhouse import fetch_greenhouse_job
from job_watcher.extractors.lever import fetch_lever_job
from job_watcher.models import JobPosting


def extract_job(url: str) -> JobPosting | None:
    hostname = urlparse(url).hostname

    if hostname == "jobs.ashbyhq.com":
        return fetch_ashby_job(url)

    if hostname in {"boards.greenhouse.io", "job-boards.greenhouse.io"}:
        return fetch_greenhouse_job(url)

    if hostname == "jobs.lever.co":
        return fetch_lever_job(url)

    raise ValueError(f"Unsupported ATS hostname: {hostname}")