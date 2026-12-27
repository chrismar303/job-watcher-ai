from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SearchResult(BaseModel):
    title: str
    link: str
    snippet: str = ""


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


class JobEvaluation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    is_match: bool
    match_score: int = Field(ge=0, le=100)
    role_title: str
    company_name: str
    years_required: int | None
    is_global_or_contract: bool
    summary_reason: str
