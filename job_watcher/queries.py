ATS_DOMAINS = [
    "jobs.ashbyhq.com",
    "boards.greenhouse.io",
    "job-boards.greenhouse.io",
    "jobs.lever.co",
]

ROLE_QUERY = (
    '("Software Engineer" OR "Full Stack" OR "Backend Engineer" '
    'OR "Frontend Engineer" OR "AI Engineer" OR "Product Engineer" '
    'OR "Forward Deployed Engineer")'
)

WORK_QUERY = (
    '("remote" OR "worldwide" OR "work from anywhere" '
    'OR "contract" OR "contractor")'
)


def build_queries() -> list[str]:
    return [
        f"site:{domain} {ROLE_QUERY} {WORK_QUERY}"
        for domain in ATS_DOMAINS
    ]