from google import genai

from job_watcher.config import LLM_API_KEY, LLM_MODEL
from job_watcher.models import JobEvaluation, JobPosting
from job_watcher.prompts import SYSTEM_PROMPT, build_user_prompt


def evaluate_job(job: JobPosting) -> JobEvaluation:
    if not LLM_API_KEY:
        raise ValueError("LLM API key is not configured")

    with genai.Client(api_key=LLM_API_KEY) as client:
        response = client.interactions.create(
            model=LLM_MODEL,
            system_instruction=SYSTEM_PROMPT,
            input=build_user_prompt(job),
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": JobEvaluation.model_json_schema()
            },
            store=False
        )

    if not response.output_text:
        raise ValueError("LLM returned an empty response")

    return JobEvaluation.model_validate_json(response.output_text)

