from unittest.mock import Mock

import pytest

from app.services.llm_services import (
    LLMService,
    LLMServiceError,
)


@pytest.fixture
def llm_service():
    service = LLMService()

    # Replace the real Gemini client with a mock.
    service.client = Mock()

    return service


def test_generate_response_success(llm_service):
    llm_service.client.models.generate_content.return_value = (
        Mock(text="Python is a programming language.")
    )

    result = llm_service.generate_response(
        "What is Python?"
    )

    assert result == "Python is a programming language."

    llm_service.client.models.generate_content.assert_called_once()


def test_generate_response_failure(llm_service):
    llm_service.client.models.generate_content.side_effect = (
        RuntimeError("Simulated Gemini failure")
    )

    with pytest.raises(LLMServiceError):
        llm_service.generate_response("What is Python?")


def test_generate_response_empty_result(llm_service):
    llm_service.client.models.generate_content.return_value = (
        Mock(text=None)
    )

    with pytest.raises(LLMServiceError):
        llm_service.generate_response("What is Python?")

def test_generate_structured_response_success(llm_service):
    expected_result = {
        "job_title": "Junior Python Developer",
        "required_technical_skills": ["Python", "FastAPI"],
    }

    mock_response = Mock()
    mock_response.parsed = expected_result

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = llm_service.generate_structured_response(
        "Analyze this job description.",
        response_schema=dict,
    )

    assert result == expected_result
    llm_service.client.models.generate_content.assert_called_once()


def test_generate_structured_response_empty_result(llm_service):
    mock_response = Mock()
    mock_response.parsed = None

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(LLMServiceError):
        llm_service.generate_structured_response(
            "Analyze this job description.",
            response_schema=dict,
        )


def test_generate_structured_response_failure(llm_service):
    llm_service.client.models.generate_content.side_effect = (
        RuntimeError("Simulated Gemini failure")
    )

    with pytest.raises(LLMServiceError):
        llm_service.generate_structured_response(
            "Analyze this job description.",
            response_schema=dict,
        )