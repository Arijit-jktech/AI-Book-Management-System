"""
AI Service Module

Handles integration with Llama3 via OpenRouter for content summarization
and embedding generation.
"""

from typing import List, Optional

import httpx
from app.core.config import settings
from app.core.logging import get_logger
from app.utils.exceptions import AIServiceError

logger = get_logger(__name__)


class LlamaService:
    """Service for Llama3 model integration."""

    def __init__(self):
        """Initialize Llama service."""
        self.api_key = settings.openrouter_api_key
        self.model = settings.llama_model
        self.base_url = "https://openrouter.ai/api/v1"
        
        if not self.api_key:
            logger.warning("OpenRouter API Key is missing. AI features will fail.")
            # Try to load explicitly if settings failed (though settings should handle it)
            # This is a fallback debugging step
            import os
            from dotenv import load_dotenv
            load_dotenv()
            self.api_key = os.getenv("OPENROUTER_API_KEY", "")
            if self.api_key:
                 logger.info("Loaded OpenRouter API Key from environment directly.")
            else:
                 logger.error("OpenRouter API Key is definitely missing.")

    async def generate_summary(
        self, content: str, max_length: int = 500
    ) -> str:
        """
        Generate a summary for the given content using Llama3.

        Args:
            content: Content to summarize
            max_length: Maximum length of summary

        Returns:
            str: Generated summary

        Raises:
            AIServiceError: If API call fails
        """
        try:
            prompt = f"""Please provide a concise summary of the following content in {max_length} characters or less:

{content}

Summary:"""

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a helpful assistant."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.7,
                        "max_tokens": int(max_length / 4),  # Rough estimate
                    },
                )

            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"Llama3 API error: {error_detail}")
                raise AIServiceError(f"Failed to generate summary: {error_detail}")

            result = response.json()
            summary = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            if not summary:
                raise AIServiceError("Empty summary generated")

            logger.info("Summary generated successfully")
            return summary.strip()

        except httpx.HTTPError as e:
            logger.error(f"HTTP error during summarization: {str(e)}")
            raise AIServiceError(f"HTTP error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error during summarization: {str(e)}")
            raise AIServiceError(f"Summarization failed: {str(e)}")

    async def generate_embeddings(self, text: str) -> List[float]:
        """
        Generate embeddings for the given text.

        Note: For production, consider using a dedicated embedding model.
        This is a placeholder implementation.

        Args:
            text: Text to embed

        Returns:
            List[float]: Embedding vector

        Raises:
            AIServiceError: If embedding generation fails
        """
        try:
            # In production, use a proper embedding model like sentence-transformers
            # For now, this is a placeholder
            logger.warning("Using placeholder embeddings. Use proper embedding model in production.")
            
            # Generate a simple hash-based embedding
            from sentence_transformers import SentenceTransformer
            
            model = SentenceTransformer('all-MiniLM-L6-v2')
            embeddings = model.encode(text)
            
            return embeddings.tolist()

        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise AIServiceError(f"Embedding generation failed: {str(e)}")

    async def generate_recommendations(
        self, user_preferences: str, top_k: int = 5
    ) -> str:
        """
        Generate book recommendations based on user preferences.

        Args:
            user_preferences: User's preferences description
            top_k: Number of recommendations to return

        Returns:
            str: Recommendations

        Raises:
            AIServiceError: If API call fails
        """
        try:
            prompt = f"""Based on the following user preferences, suggest {top_k} books that the user might enjoy:

User Preferences: {user_preferences}

Please provide {top_k} book recommendations with brief explanations.

Recommendations:"""

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a helpful book recommendation assistant."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.7,
                        "max_tokens": 1000,
                    },
                )

            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"Llama3 API error: {error_detail}")
                raise AIServiceError(f"Failed to generate recommendations: {error_detail}")

            result = response.json()
            recommendations = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            if not recommendations:
                raise AIServiceError("Empty recommendations generated")

            logger.info("Recommendations generated successfully")
            return recommendations.strip()

        except httpx.HTTPError as e:
            logger.error(f"HTTP error during recommendation generation: {str(e)}")
            raise AIServiceError(f"HTTP error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error during recommendation generation: {str(e)}")
            raise AIServiceError(f"Recommendation generation failed: {str(e)}")

    async def generate_answer(
        self, question: str, context: str
    ) -> str:
        """
        Generate an answer to a question based on the provided context.

        Args:
            question: User question
            context: Relevant content context

        Returns:
            str: Generated answer
        """
        try:
            prompt = f"""Use the following context to answer the question. If the answer is not in the context, say so.

Context:
{context}

Question:
{question}

Answer:"""

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a helpful assistant that answers questions based on provided text."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.3, # Lower temperature for defining facts
                        "max_tokens": 500,
                    },
                )

            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"Llama3 API error: {error_detail}")
                raise AIServiceError(f"Failed to generate answer: {error_detail}")

            result = response.json()
            answer = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            return answer.strip()

        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            raise AIServiceError(f"Failed to generate answer: {str(e)}")


    async def analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of text. Returns score between -1.0 (negative) and 1.0 (positive).
        """
        try:
            prompt = f"""Analyze the sentiment of the following text. Respond ONLY with a number between -1.0 (extremely negative) and 1.0 (extremely positive).

Text: {text}

Score:"""
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a sentiment analysis tool."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.1,
                    },
                )
            
            if response.status_code != 200:
                logger.error(f"Sentiment analysis failed: {response.text}")
                return 0.0

            content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            try:
                score = float(content)
                return max(-1.0, min(1.0, score))
            except ValueError:
                logger.warning(f"Could not parse sentiment score from '{content}'")
                return 0.0

        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            return 0.0

    async def generate_consensus(self, reviews_text: str) -> str:
        """
        Generate a consensus summary from multiple reviews.
        """
        try:
            prompt = f"""Read the following reviews and provide a "rolling consensus" summary of what users feel about the book. Capture the overall sentiment, key praises, and common criticisms. Keep it concise (under 200 words).

Reviews:
{reviews_text}

Consensus Summary:"""

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a helpful assistant."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.5,
                    },
                )
            
            if response.status_code != 200:
                logger.error(f"Consensus generation failed: {response.text}")
                return "Consensus generation unavailable."

            return response.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()

        except Exception as e:
            logger.error(f"Error generating consensus: {str(e)}")
            return "Consensus generation failed."

    async def get_recommendations_from_list(self, user_prefs: str, books_list: str) -> List[int]:
        """
        Select recommended book IDs from a list based on user preferences.
        """
        try:
            prompt = f"""You are a book recommendation engine.
            
User Preferences:
{user_prefs}

Available Books:
{books_list}

Task: Return a JSON array of the IDs of the top 3-5 books that match the user's preferences.
Example Response: [1, 4, 12]
Return ONLY the JSON array.
"""
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost:8000",
                        "X-Title": "Intelligent Book Management System",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "You are a helpful assistant that returns only JSON."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.1,
                    },
                )

            if response.status_code != 200:
                logger.error(f"Recommendation generation failed: {response.text}")
                return []

            content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            
            # Simple parsing of JSON array
            import json
            try:
                # Find start and end of array
                start = content.find('[')
                end = content.find(']') + 1
                if start != -1 and end != -1:
                    json_str = content[start:end]
                    return json.loads(json_str)
                return []
            except Exception as e:
                logger.warning(f"Failed to parse recommendations JSON: {content} - {e}")
                return []

        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return []

llama_service = LlamaService()
