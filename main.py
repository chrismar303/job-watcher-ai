import httpx
from google.genai.errors import APIError

from job_watcher.config import DISCORD_WEBHOOK_URL
from job_watcher.database import (
    DB_PATH,
    has_seen_job,
    initialize_database,
    save_seen_job,
)
from job_watcher.evaluation import evaluate_job
from job_watcher.extraction import extract_job
from job_watcher.notifications import send_job_notification
from job_watcher.queries import build_queries
from job_watcher.search import search_jobs


def main(db_path: str = DB_PATH) -> None:
    print("Starting JobWatcher AI...")
    initialize_database(db_path)

    queries = build_queries()
    search_results = []
    jobs = []
    matches = []
    processed_this_run = set()

    # Job discovery
    for query in queries:
        search_results.extend(search_jobs(query))

    print(f"Discovered {len(search_results)} search results.\n")

    # Job extraction
    for result in search_results:
        try:
            job = extract_job(result.link)

            if job is not None:
                jobs.append(job)
                print(f"[Extracted] {job.title}")
            else:
                print(f"[Unavailable] {result.title}")
        except (httpx.HTTPError, ValueError, KeyError) as error:
            print(f"[Failed] {result.title}: {error}")

    print(f"\nSuccessfully extracted {len(jobs)} job postings.")

    # AI evaluation
    for job in jobs:
        identity = (job.source, job.company_slug, job.job_id)
        if identity in processed_this_run or has_seen_job(job, db_path):
            print(f"[Skipped] {job.title}: Already processed")
            continue

        try:
            evaluation = evaluate_job(job)
            processed_this_run.add(identity)

            if evaluation.is_match:
                matches.append((job, evaluation))
                print(f"[Match] {job.title}: {evaluation.match_score}/100")
            else:
                print(f"[Rejected] {job.title}: {evaluation.summary_reason}")
                save_seen_job(job, False, db_path)

        except (APIError, httpx.HTTPError, ValueError) as error:
            print(f"[Evaluation failed] {job.title}: {error}")

    # Sort matches by score (ranking)
    matches.sort(
        key=lambda match: match[1].match_score,
        reverse=True
    )

    # Deliver approved matches
    print(f"\nFound {len(matches)} matching jobs.\n")

    for job, evaluation in matches:
        print(f"{evaluation.role_title} @ {evaluation.company_name}")
        print(f"Match score: {evaluation.match_score}/100")
        print(f"Reason: {evaluation.summary_reason}")
        print(f"URL: {job.url}")
        print()

        try:
            if DISCORD_WEBHOOK_URL:
                send_job_notification(job, evaluation)
                print(f"[Notified] {job.title}")

        except (httpx.HTTPError, ValueError):
            print(f"[Notification failed] {job.title}")
            continue

        save_seen_job(job, True, db_path)



if __name__ == "__main__":
    main()
