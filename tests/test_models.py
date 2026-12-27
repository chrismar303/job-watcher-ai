import pytest
from pydantic import ValidationError

from job_watcher.models import JobEvaluation, SearchResult


def test_valid_search_result():
    # Arrange
    data = {
        "title": "Software Engineer",
        "link": "https://example.com/job",
        "snippet": "Remote position"
    }

    # Act
    result = SearchResult.model_validate(data)

    # Assert
    assert result.title == data["title"]
    assert result.link == data["link"]
    assert result.snippet == data["snippet"]


def test_missing_required_field():
    data = {
        "title": "Software Engineer"
    }

    with pytest.raises(ValidationError):
        SearchResult.model_validate(data)


def test_missing_optional_field():
    data = {
        "title": "Software Engineer",
        "link": "https://example.com/job"
    }

    result = SearchResult.model_validate(data)

    assert result.snippet == ""


def test_invalid_field_type():
    data = {
        "title": 123,
        "link": "https://example.com/job"
    }

    with pytest.raises(ValidationError):
        SearchResult.model_validate(data)


def test_unexpected_field():
    data = {
        "title": "Software Engineer",
        "link": "https://example.com/job",
        "position": 1
    }

    result = SearchResult.model_validate(data)

    assert not hasattr(result, "position")


@pytest.fixture
def evaluation_data():
    return {
        "is_match": True,
        "match_score": 85,
        "role_title": "Software Engineer",
        "company_name": "Example Company",
        "years_required": None,
        "is_global_or_contract": True,
        "summary_reason": "Good technical alignment.",
    }


def test_valid_job_evaluation(evaluation_data):
    evaluation = JobEvaluation.model_validate(evaluation_data)

    assert evaluation.is_match is True
    assert evaluation.match_score == 85
    assert evaluation.years_required is None


@pytest.mark.parametrize(
    "field, value",
    [
        ("match_score", -1),
        ("match_score", 101),
        ("match_score", "85"),
        ("is_match", "true"),
        ("years_required", "2"),
    ],
)
def test_invalid_job_evaluation_field(evaluation_data, field, value):
    evaluation_data[field] = value

    with pytest.raises(ValidationError):
        JobEvaluation.model_validate(evaluation_data)


def test_job_evaluation_unexpected_field(evaluation_data):
    evaluation_data["unexpected"] = "value"

    with pytest.raises(ValidationError):
        JobEvaluation.model_validate(evaluation_data)


def test_job_evaluation_missing_field(evaluation_data):
    del evaluation_data["match_score"]

    with pytest.raises(ValidationError):
        JobEvaluation.model_validate(evaluation_data)