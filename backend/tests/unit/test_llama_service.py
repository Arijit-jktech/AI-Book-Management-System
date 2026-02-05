"""
Unit tests for Llama service.
"""

import json
from unittest.mock import MagicMock, patch
import pytest
import httpx
from app.services.llama_service import LlamaService
from app.utils.exceptions import AIServiceError

@pytest.fixture
def llama_service():
    """Initializes LlamaService for testing."""
    with patch("app.core.config.settings.openrouter_api_key", "fake-key"):
         return LlamaService()

@pytest.mark.asyncio
async def test_generate_summary_success(llama_service):
    """Test successful summary generation."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "This is a summary."}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        summary = await llama_service.generate_summary("Some content")
        assert summary == "This is a summary."

@pytest.mark.asyncio
async def test_generate_summary_api_error(llama_service):
    """Test summary generation with API error."""
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        with pytest.raises(AIServiceError) as exc_info:
            await llama_service.generate_summary("Some content")
        assert "Failed to generate summary" in str(exc_info.value)

@pytest.mark.asyncio
async def test_generate_embeddings_success(llama_service):
    """Test successful embedding generation using SentenceTransformer."""
    mock_model = MagicMock()
    mock_model.encode.return_value = MagicMock(tolist=lambda: [0.1, 0.2, 0.3])
    
    with patch("sentence_transformers.SentenceTransformer", return_value=mock_model):
        embeddings = await llama_service.generate_embeddings("text")
        assert embeddings == [0.1, 0.2, 0.3]

@pytest.mark.asyncio
async def test_analyze_sentiment_success(llama_service):
    """Test successful sentiment analysis."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "0.8"}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        score = await llama_service.analyze_sentiment("I love this!")
        assert score == 0.8

@pytest.mark.asyncio
async def test_analyze_sentiment_invalid_response(llama_service):
    """Test sentiment analysis with malformed response."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Not a number"}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        score = await llama_service.analyze_sentiment("Context")
        assert score == 0.0

@pytest.mark.asyncio
async def test_generate_consensus_success(llama_service):
    """Test successful consensus generation."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Consensus reached."}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        consensus = await llama_service.generate_consensus("Reviews text")
        assert consensus == "Consensus reached."

@pytest.mark.asyncio
async def test_get_recommendations_from_list_success(llama_service):
    """Test successful recommendation filtering from list."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "[1, 3, 5]"}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        ids = await llama_service.get_recommendations_from_list("prefs", "books")
        assert ids == [1, 3, 5]

@pytest.mark.asyncio
async def test_get_recommendations_from_list_complex_json(llama_service):
    """Test recommendation filtering with markdown-wrapped JSON."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Here are the IDs: ```json\n[2, 4]\n```"}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        ids = await llama_service.get_recommendations_from_list("prefs", "books")
        assert ids == [2, 4]

@pytest.mark.asyncio
async def test_generate_answer_success(llama_service):
    """Test successful Q&A generation."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "The answer is 42."}}]
    }
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        answer = await llama_service.generate_answer("What is the meaning?", "Context")
        assert answer == "The answer is 42."
