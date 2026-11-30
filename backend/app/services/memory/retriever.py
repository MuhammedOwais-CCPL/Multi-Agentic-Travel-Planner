"""Memory retriever — turns recalled memories into personalization context."""

from app.services.memory.manager import MemoryManager
from app.services.memory.schemas import MemoryType


class MemoryRetriever:
    """Builds short, user-safe context strings from a user's memories."""

    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager

    async def context_for(self, *, user_id: str, query: str, top_k: int = 5) -> list[str]:
        """Return up to ``top_k`` relevant memory snippets for the request."""
        hits = await self.manager.recall(user_id=user_id, query=query, top_k=top_k)
        return [h.item.content for h in hits if h.item.content]

    async def preferences(self, *, user_id: str, top_k: int = 10) -> list[str]:
        """Return the user's known travel preferences."""
        hits = await self.manager.recall(
            user_id=user_id,
            query="travel preferences",
            memory_type=MemoryType.USER_PREFERENCE,
            top_k=top_k,
        )
        return [h.item.content for h in hits]
