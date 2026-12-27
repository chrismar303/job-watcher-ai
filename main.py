import httpx
from google.genai.errors import APIError

from job_watcher.evaluation import evaluate_job
from job_watcher.extraction import extract_job
from job_watcher.queries import build_queries
from job_watcher.search import search_jobs


def main() -> None:
    print("Starting JobWatcher AI...")

    queries = build_queries()
    search_results = []
    jobs = []
    matches = []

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
        try:
            evaluation = evaluate_job(job)

            if evaluation.is_match:
                matches.append((job, evaluation))
                print(f"[Match] {job.title}: {evaluation.match_score}/100")
            else:
                print(f"[Rejected] {job.title}")
        except (APIError, httpx.HTTPError, ValueError) as error:
            print(f"[Evaluation failed] {job.title}: {error}")

    # Sort matches by score (ranking)
    matches.sort(
        key=lambda match: match[1].match_score,
        reverse=True
    )

    # Display approved matches
    print(f"\nFound {len(matches)} matching jobs.\n")

    for job, evaluation in matches:
        print(f"{evaluation.role_title} @ {evaluation.company_name}")
        print(f"Match score: {evaluation.match_score}/100")
        print(f"Reason: {evaluation.summary_reason}")
        print(f"URL: {job.url}")
        print()




    
if __name__ == "__main__":
    main()