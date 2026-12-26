from job_watcher.queries import build_queries


def test_query_count():
    queries = build_queries()

    assert len(queries) == 4


def test_query_target_ats_domains():
    queries = build_queries()

    expected_domains = [
        "jobs.ashbyhq.com",
        "boards.greenhouse.io",
        "job-boards.greenhouse.io",
        "jobs.lever.co",
    ]

    for domain in expected_domains:
        assert any(
            query.startswith(f"site:{domain} ")
            for query in queries
        )


def test_queries_contain_search_keywords():
    queries = build_queries()

    for query in queries:
        assert '"Software Engineer"' in query
        assert '"remote"' in query
        assert '"contractor"' in query


def test_queries_are_unique():
    queries = build_queries()

    assert len(queries) == len(set(queries))