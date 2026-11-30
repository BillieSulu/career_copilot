import pytest, json
from unittest.mock import MagicMock

from app.services.llm_services import LLMService, LLMServiceError

@pytest.fixture
def llm_service():
    service = LLMService.__new__(LLMService)
    service.client = MagicMock()

    return service

def test_generate_response_success(llm_service):
    mock_response = MagicMock()
    mock_response.text = "This is a test response."

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = llm_service.generate_response("Test prompt")

    assert result == "This is a test response."

def test_generate_response_empty(llm_service):
    mock_response = MagicMock()
    mock_response.text = "   "

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(LLMServiceError):
        llm_service.generate_response("Test prompt")

def test_generate_response_timeout(llm_service):
    llm_service.client.models.generate_content.side_effect = (
        TimeoutError("Request timed out")
    )

    with pytest.raises(LLMServiceError) as exc:
        llm_service.generate_response("Test prompt")

    assert "too long" in str(exc.value).lower()

def test_generate_structured_response_success(llm_service):
    mock_response = MagicMock()

    mock_response.parsed = {
        "technical_skills": ["Python", "FastAPI"],
        "soft_skills": ["Communication"],
    }

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = llm_service.generate_structured_response(
        "Analyze this job description",
        response_schema=dict
    )

    assert result["technical_skills"] == ["Python", "FastAPI"]
    assert result["soft_skills"] == ["Communication"]

def test_generate_structured_response_json_fallback(llm_service):
    mock_response = MagicMock()

    mock_response.parsed = None
    mock_response.text = json.dumps({
        "technical_skills": ["Python", "FastAPI"],
        "soft_skills": ["Communication"],
    })

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = llm_service.generate_structured_response(
        "Analyze this job description",
        response_schema=dict
    )

    assert result["technical_skills"] == ["Python", "FastAPI"]

def test_generate_structured_response_invalid_json(llm_service):
    mock_response = MagicMock()

    mock_response.parsed = None
    mock_response.text = '{"technical_skills": ["Python"'

    llm_service.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(LLMServiceError) as exc:
        llm_service.generate_structured_response(
            "Analyze this job description",
            response_schema=dict
        )

    assert "invalid json" in str(exc.value).lower()