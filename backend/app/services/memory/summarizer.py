"""Conversation summarizer.

Summarizes long planning context into a short, embeddable note via the LLM
service (falls back to a truncation when no model is configured). Summaries keep
conversation continuity and reduce token usage on future turns.
"""

from app.integrations.llm import LLMService


class ConversationSummarizer:
    def __init__(self, llm: LLMService) -> None:
        self.llm = llm

    async def summarize(self, text: str) -> str:
        if not self.llm.enabled or not text.strip():
            return text.strip()[:280]
        response = await self.llm.complete(
            prompt=f"Summarize this trip-planning context in two concise sentences:\n\n{text}",
            system="You write short, factual trip summaries for long-term memory.",
        )
        return response.text.strip() or text.strip()[:280]
