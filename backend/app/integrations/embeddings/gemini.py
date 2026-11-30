"""Gemini embedding provider (google-genai), reusing the Gemini API key."""

from google import genai
from google.genai import types

from app.integrations.embeddings.base import EmbeddingProvider
from app.integrations.llm.exceptions import LLMError


class GeminiEmbeddingProvider(EmbeddingProvider):
    name = "gemini"

    def __init__(self, *, api_key: str, model: str, dimension: int) -> None:
        self.model = model
        self.dimension = dimension
        self._client = genai.Client(api_key=api_key)

    async def embed(self, texts: list[str], *, query: bool = False) -> list[list[float]]:
        if not texts:
            return []
        task_type = "RETRIEVAL_QUERY" if query else "RETRIEVAL_DOCUMENT"
        try:
            response = await self._client.aio.models.embed_content(
                model=self.model,
                contents=list(texts),
                config=types.EmbedContentConfig(
                    output_dimensionality=self.dimension,
                    task_type=task_type,
                ),
            )
        except Exception as exc:  # noqa: BLE001 - normalize SDK errors
            raise LLMError(f"Embedding failed: {exc}") from exc

        embeddings = response.embeddings or []
        return [list(e.values or []) for e in embeddings]
