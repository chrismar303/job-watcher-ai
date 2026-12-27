from unittest.mock import patch

import httpx
import pytest

from job_watcher.evaluation import evaluate_job
from job_watcher.models import JobEvaluation, JobPosting
from job_watcher.prompts import SYSTEM_PROMPT, build_user_prompt


@pytest.fixture
def job():
    return JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Backend Engineer",
        url="https://example.com/jobs/123",
        description="Build Python REST APIs.",
        location="Worldwide",
    )


@pytest.fixture
def mock_gemini():
    with (
        patch("job_watcher.evaluation.LLM_API_KEY", "test-key"),
        patch("job_watcher.evaluation.LLM_MODEL", "test-model"),
        patch("job_watcher.evaluation.genai.Client") as mock_client,
    ):
        client = mock_client.return_value.__enter__.return_value
        yield mock_client, client.interactions.create


def test_evaluate_job(job, mock_gemini):
    mock_client, mock_create = mock_gemini

    expected = JobEvaluation(
        is_match=True,
        match_score=90,
        role_title=job.title,
        company_name="Example Company",
        years_required=1,
        is_global_or_contract=True,
        summary_reason="Strong alignment.",
    )

    mock_create.return_value.output_text = expected.model_dump_json()

    evaluation = evaluate_job(job)

    assert evaluation == expected

    mock_client.assert_called_once_with(api_key="test-key")

    mock_create.assert_called_once_with(
        model="test-model",
        system_instruction=SYSTEM_PROMPT,
        input=build_user_prompt(job),
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": JobEvaluation.model_json_schema(),
        },
        store=False,
    )


def test_evaluate_job_empty_response(job, mock_gemini):
    _, mock_create = mock_gemini

    mock_create.return_value.output_text = ""

    with pytest.raises(ValueError, match="empty response"):
        evaluate_job(job)


def test_evaluate_job_invalid_response(job, mock_gemini):
    _, mock_create = mock_gemini

    mock_create.return_value.output_text = "{}"

    with pytest.raises(ValueError):
        evaluate_job(job)


def test_evaluate_job_missing_api_key(job):
    with (
        patch("job_watcher.evaluation.LLM_API_KEY", None),
        patch("job_watcher.evaluation.genai.Client") as mock_client,
        pytest.raises(ValueError, match="API key"),
    ):
        evaluate_job(job)

    mock_client.assert_not_called()


def test_evaluate_job_network_error(job, mock_gemini):
    _, mock_create = mock_gemini

    mock_create.side_effect = httpx.ConnectError("Connection failed")

    with pytest.raises(httpx.ConnectError):
        evaluate_job(job)