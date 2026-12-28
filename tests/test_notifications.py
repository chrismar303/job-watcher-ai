from unittest.mock import patch

import httpx
import pytest

from job_watcher.models import JobEvaluation, JobPosting
from job_watcher.notifications import (
    build_job_embed,
    get_match_color,
    send_job_notification,
)


@pytest.fixture
def job():
    return JobPosting(
        job_id="123",
        source="ashby",
        company_slug="example-company",
        title="Software Engineer",
        url="https://example.com/jobs/123",
        description="Build software applications.",
        location="Worldwide",
        employment_type="Full Time",
    )


@pytest.fixture
def evaluation():
    return JobEvaluation(
        is_match=True,
        match_score=92,
        role_title="Software Engineer",
        company_name="Example Company",
        years_required=2,
        is_global_or_contract=True,
        summary_reason="Strong technical alignment.",
    )


@pytest.mark.parametrize(
    "score, expected_color",
    [
        (100, 0x2ECC71),
        (85, 0x2ECC71),
        (84, 0xF1C40F),
        (70, 0xF1C40F),
        (69, 0xE67E22),
        (0, 0xE67E22),
    ],
)
def test_get_match_color(score, expected_color):
    assert get_match_color(score) == expected_color


def test_build_job_embed(job, evaluation):
    embed = build_job_embed(job, evaluation)

    assert embed["title"] == "Software Engineer @ Example Company"
    assert embed["url"] == job.url
    assert embed["description"] == evaluation.summary_reason
    assert embed["color"] == 0x2ECC71
    assert embed["fields"][0]["value"] == "92/100"


def test_send_job_notification(job, evaluation):
    webhook_url = "https://example.com/webhook"

    with (
        patch(
            "job_watcher.notifications.DISCORD_WEBHOOK_URL",
            webhook_url,
        ),
        patch(
            "job_watcher.notifications.httpx.post"
        ) as mock_post,
    ):
        send_job_notification(job, evaluation)

    mock_post.assert_called_once_with(
        webhook_url,
        params={"wait": "true"},
        json={
            "embeds": [build_job_embed(job, evaluation)],
            "allowed_mentions": {"parse": []},
        },
        timeout=30.0,
    )

    mock_post.return_value.raise_for_status.assert_called_once_with()


def test_send_job_notification_raises_http_error(job, evaluation):
    webhook_url = "https://example.com/webhook"

    response = httpx.Response(
        status_code=500,
        request=httpx.Request("POST", webhook_url),
    )

    with (
        patch(
            "job_watcher.notifications.DISCORD_WEBHOOK_URL",
            webhook_url,
        ),
        patch(
            "job_watcher.notifications.httpx.post",
            return_value=response,
        ),
        pytest.raises(httpx.HTTPStatusError),
    ):
        send_job_notification(job, evaluation)


def test_send_job_notification_without_webhook(job, evaluation):
    with (
        patch(
            "job_watcher.notifications.DISCORD_WEBHOOK_URL",
            None,
        ),
        pytest.raises(ValueError),
    ):
        send_job_notification(job, evaluation)