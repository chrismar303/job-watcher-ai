from datetime import datetime

from pydantic import BaseModel


class SearchResult(BaseModel):
    title: str
    link: str
    snippet: str =""


class JobPosting(BaseModel):
    job_id: str
    source: str
    company_slug: str
    title: str
    url: str
    description: str
    location: str | None = None
    employment_type: str | None = None
    workplace_type: str | None = None
    published_at: datetime | None = None