import httpx

from job_watcher.config import SEARCH_API_KEY
from job_watcher.models import SearchResult


def search_jobs(query: str) -> list[SearchResult]:
    response = httpx.post(
        "https://google.serper.dev/search",
        headers={
            "X-API-KEY": SEARCH_API_KEY
        },
        json={
            "q": query,
            "tbs": "qdr:d" # qdr:d past 24h 
        },
        timeout=30.0
    )
    
    response.raise_for_status()
    data = response.json()

    return [
        SearchResult.model_validate(result)
        for result in data.get("organic", [])
    ]