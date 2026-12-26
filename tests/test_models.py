import pytest
from pydantic import ValidationError

from job_watcher.models import SearchResult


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