from job_watcher.queries import build_queries
from job_watcher.search import search_jobs

def main() -> None:
    print("Starting JobWatcher AI...")

    queries = build_queries()
    jobs = []

    for query in queries:
        jobs.extend(search_jobs(query))

    print(f"Found {len(jobs)} jobs.\n")

    for job in jobs:
        print(job.title)
        print(job.link)
        print()


    
if __name__ == "__main__":
    main()