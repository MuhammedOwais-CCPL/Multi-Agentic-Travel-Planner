"""Memory layer tests (offline: hashing embeddings + in-memory vector store)."""

from app.integrations.embeddings.hashing import HashingEmbeddingProvider
from app.integrations.vectorstore.memory import InMemoryVectorStore
from app.services.memory import EmbeddingService, MemoryManager, MemoryType


def _manager() -> MemoryManager:
    return MemoryManager(
        embeddings=EmbeddingService(HashingEmbeddingProvider(dimension=128)),
        store=InMemoryVectorStore(),
    )


async def test_store_and_recall() -> None:
    m = _manager()
    await m.remember(
        user_id="u1",
        memory_type=MemoryType.USER_PREFERENCE,
        content="Loves Japanese food and quiet ryokans",
    )
    await m.remember(
        user_id="u1", memory_type=MemoryType.TRIP, content="Visited Kyoto in autumn 2024"
    )
    hits = await m.recall(user_id="u1", query="japanese food preferences", top_k=3)
    assert hits
    assert any("Japanese food" in h.item.content for h in hits)


async def test_user_isolation() -> None:
    m = _manager()
    await m.remember(user_id="alice", memory_type=MemoryType.TRIP, content="Alice loves Paris")
    await m.remember(user_id="bob", memory_type=MemoryType.TRIP, content="Bob loves Tokyo")

    bob_hits = await m.recall(user_id="bob", query="Paris", top_k=5)
    assert bob_hits  # only bob's namespace is searched
    assert all(h.item.user_id == "bob" for h in bob_hits)
    assert all("Alice" not in h.item.content for h in bob_hits)


async def test_type_filter() -> None:
    m = _manager()
    await m.remember(
        user_id="u", memory_type=MemoryType.USER_PREFERENCE, content="prefers a window seat"
    )
    await m.remember(user_id="u", memory_type=MemoryType.TRIP, content="trip to Rome")
    prefs = await m.recall(
        user_id="u", query="seat", memory_type=MemoryType.USER_PREFERENCE, top_k=5
    )
    assert prefs
    assert all(h.item.memory_type is MemoryType.USER_PREFERENCE for h in prefs)


async def test_forget() -> None:
    m = _manager()
    item = await m.remember(user_id="u", memory_type=MemoryType.TRIP, content="forgettable")
    await m.forget(user_id="u", ids=[item.id])
    hits = await m.recall(user_id="u", query="forgettable", top_k=5)
    assert all(h.item.id != item.id for h in hits)
