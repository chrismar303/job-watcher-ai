import httpx

from job_watcher.extraction import extract_job
from job_watcher.queries import build_queries
from job_watcher.search import search_jobs


def main() -> None:
    print("Starting JobWatcher AI...")

    queries = build_queries()
    search_results = []
    jobs = []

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


    
if __name__ == "__main__":
    main()