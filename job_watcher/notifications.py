import httpx

from job_watcher.config import DISCORD_WEBHOOK_URL
from job_watcher.models import JobEvaluation, JobPosting


def get_match_color(score: int) -> int:
    if score >= 85:
        return 0x2ECC71

    if score >= 70:
        return 0xF1C40F

    return 0xE67E22


def build_job_embed(job: JobPosting, evaluation: JobEvaluation) -> dict:
    years_required = (
        str(evaluation.years_required)
        if evaluation.years_required is not None
        else "Not specified"
    )

    return {
        "title": (f"{evaluation.role_title} @ {evaluation.company_name}")[:256],
        "url": job.url,
        "description": evaluation.summary_reason[:1000],
        "color": get_match_color(evaluation.match_score),
        "fields": [
            {
                "name": "Match Score",
                "value": f"{evaluation.match_score}/100",
                "inline": True,
            },
            {"name": "Experience Required", "value": years_required, "inline": True},
            {
                "name": "Location",
                "value": (job.location or "Not specified")[:1024],
                "inline": True,
            },
            {
                "name": "Employment Type",
                "value": (job.employment_type or "Not specified")[:1024],
                "inline": True,
            },
        ],
        "footer": {"text": f"Source: {job.source.capitalize()}"},
    }


def send_job_notification(
    job: JobPosting,
    evaluation: JobEvaluation
) -> None:
    if not DISCORD_WEBHOOK_URL:
        raise ValueError("Discord webhook URL is not configured")

    response = httpx.post(
        DISCORD_WEBHOOK_URL,
        params={"wait": "true"},
        json={
            "embeds": [build_job_embed(job, evaluation)],
            "allowed_mentions": {"parse": []}
        },
        timeout=30.0
    )

    response.raise_for_status()
