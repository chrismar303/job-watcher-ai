from job_watcher.models import JobPosting
from job_watcher.prompts import (
    CANDIDATE_PROFILE,
    EVALUATION_RULES,
    GENERAL_INSTRUCTIONS,
    SCORING_CRITERIA,
    SYSTEM_PROMPT,
    build_user_prompt,
)


def test_system_prompt_contains_components():
    assert CANDIDATE_PROFILE in SYSTEM_PROMPT
    assert EVALUATION_RULES in SYSTEM_PROMPT
    assert SCORING_CRITERIA in SYSTEM_PROMPT
    assert GENERAL_INSTRUCTIONS in SYSTEM_PROMPT


def test_build_user_prompt():
    job = JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Backend Engineer",
        url="https://example.com/jobs/123",
        description="Build Python REST APIs.",
        location="Worldwide",
        employment_type="FullTime",
        workplace_type="Remote",
    )

    prompt = build_user_prompt(job)

    assert f"Job Title: {job.title}" in prompt
    assert f"Company Slug: {job.company_slug}" in prompt
    assert f"Source: {job.source}" in prompt
    assert f"Location: {job.location}" in prompt
    assert f"Employment Type: {job.employment_type}" in prompt
    assert f"Workplace Type: {job.workplace_type}" in prompt
    assert job.description in prompt


def test_build_user_prompt_missing_optional_fields():
    job = JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Software Engineer",
        url="https://example.com/jobs/123",
        description="Build applications.",
    )

    prompt = build_user_prompt(job)

    assert "Location: Not specified" in prompt
    assert "Employment Type: Not specified" in prompt
    assert "Workplace Type: Not specified" in prompt