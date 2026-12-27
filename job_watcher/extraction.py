from urllib.parse import urlparse

from job_watcher.extractors.ashby import fetch_ashby_job
from job_watcher.extractors.greenhouse import fetch_greenhouse_job
from job_watcher.extractors.lever import fetch_lever_job
from job_watcher.models import JobPosting
from job_watcher.url_resolution import resolve_url


def extract_job(url: str) -> JobPosting | None:
    resolved_url = resolve_url(url)
    hostname = urlparse(resolved_url).hostname

    if hostname == "jobs.ashbyhq.com":
        return fetch_ashby_job(resolved_url)

    if hostname in {"boards.greenhouse.io", "job-boards.greenhouse.io"}:
        return fetch_greenhouse_job(resolved_url)

    if hostname == "jobs.lever.co":
        return fetch_lever_job(resolved_url)

    raise ValueError(f"Unsupported ATS hostname: {hostname}")
