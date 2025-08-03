import pytest
import json
from src.services.llm_service import LLMService
from src.utils.logger import logger
from unittest.mock import AsyncMock, patch

@pytest.fixture
def llm_service(mocker):
    mocker.patch("google.generativeai.configure")
    mock_model = mocker.Mock()
    mock_model.generate_content_async = AsyncMock()
    mocker.patch("google.generativeai.GenerativeModel", return_value=mock_model)
    service = LLMService()
    service.model = mock_model
    return service

@pytest.mark.asyncio
async def test_generate_diagram_spec(mocker, llm_service):
    mock_response = type("MockResponse", (), {"text": '```json\n{"name": "Test", "nodes": [], "connections": []}\n```'})
    with patch.object(llm_service.model, "generate_content_async", new_callable=AsyncMock, return_value=mock_response):
        spec = await llm_service.generate_diagram_spec("Test description")
    assert json.loads(spec) == {"name": "Test", "nodes": [], "connections": []}
    logger.info("Tested diagram spec generation")

@pytest.mark.asyncio
async def test_generate_diagram_spec_invalid_json(mocker, llm_service):
    mock_response = type("MockResponse", (), {"text": '```json\ninvalid json\n```'})
    with patch.object(llm_service.model, "generate_content_async", new_callable=AsyncMock, return_value=mock_response):
        with pytest.raises(ValueError, match="LLM returned invalid JSON"):
            await llm_service.generate_diagram_spec("Test description")
    logger.info("Tested invalid JSON handling")

@pytest.mark.asyncio
async def test_assistant_response_diagram(mocker, llm_service):
    mock_response = type("MockResponse", (), {"text": '```json\n{"type": "diagram_spec", "content": {"name": "Test", "nodes": [], "connections": []}}\n```'})
    with patch.object(llm_service.model, "generate_content_async", new_callable=AsyncMock, return_value=mock_response):
        response = await llm_service.assistant_response("Create a diagram")
    assert response == {"type": "diagram_spec", "content": {"name": "Test", "nodes": [], "connections": []}}
    logger.info("Tested assistant diagram response")

@pytest.mark.asyncio
async def test_assistant_response_clarification(mocker, llm_service):
    mock_response = type("MockResponse", (), {"text": '```json\n{"type": "clarification", "content": "Please specify components."}\n```'})
    with patch.object(llm_service.model, "generate_content_async", new_callable=AsyncMock, return_value=mock_response):
        response = await llm_service.assistant_response("I want a diagram")
    assert response == {"type": "clarification", "content": "Please specify components."}
    logger.info("Tested assistant clarification response")