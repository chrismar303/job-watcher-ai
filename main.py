from job_watcher.search import search_jobs


def main() -> None:
    print("Starting JobWatcher AI...")

    query = 'site:jobs.ashbyhq.com "Software Engineer" "remote"'
    jobs = search_jobs(query)

    print(f"Found {len(jobs)} jobs.\n")

    for job in jobs:
        print(job.title)
        print(job.link)
        print()


    
if __name__ == "__main__":
    main()