"""MemoryService tests (PostgreSQL metadata via SQLite + in-memory vectors)."""

import uuid

from app.integrations.embeddings.hashing import HashingEmbeddingProvider
from app.integrations.vectorstore.memory import InMemoryVectorStore
from app.services.memory import EmbeddingService, MemoryManager, MemoryService, MemoryType
from sqlalchemy.ext.asyncio import AsyncSession


def _service(session: AsyncSession) -> MemoryService:
    manager = MemoryManager(
        embeddings=EmbeddingService(HashingEmbeddingProvider(dimension=128)),
        store=InMemoryVectorStore(),
    )
    return MemoryService(session, manager=manager)


async def test_remember_persists_row_and_recalls(session: AsyncSession) -> None:
    svc = _service(session)
    uid = str(uuid.uuid4())

    await svc.remember(
        user_id=uid, memory_type=MemoryType.USER_PREFERENCE, content="Loves scenic train rides"
    )

    recents = await svc.list_recent(user_id=uid)
    assert len(recents) == 1
    assert recents[0].content == "Loves scenic train rides"

    hits = await svc.recall(user_id=uid, query="train rides")
    assert hits and "train" in hits[0].item.content.lower()


async def test_delete_removes_row_and_vector(session: AsyncSession) -> None:
    svc = _service(session)
    uid = str(uuid.uuid4())
    await svc.remember(user_id=uid, memory_type=MemoryType.TRIP, content="Trip to Oslo")

    record = (await svc.list_recent(user_id=uid))[0]
    assert await svc.delete(user_id=uid, record_id=str(record.id)) is True
    assert await svc.list_recent(user_id=uid) == []
    # vector also gone
    assert await svc.recall(user_id=uid, query="Oslo") == []


async def test_clear_removes_all_rows_and_vectors(session: AsyncSession) -> None:
    svc = _service(session)
    uid = str(uuid.uuid4())
    await svc.remember(user_id=uid, memory_type=MemoryType.TRIP, content="Trip to Oslo")
    await svc.remember(
        user_id=uid, memory_type=MemoryType.USER_PREFERENCE, content="Likes museums"
    )
    # A second user's memory must be untouched.
    other = str(uuid.uuid4())
    await svc.remember(user_id=other, memory_type=MemoryType.TRIP, content="Trip to Lima")

    cleared = await svc.clear(user_id=uid)
    assert cleared == 2
    assert await svc.list_recent(user_id=uid) == []
    assert await svc.recall(user_id=uid, query="Oslo") == []
    # Other user still has theirs.
    assert len(await svc.list_recent(user_id=other)) == 1

    # Clearing an already-empty memory is a no-op returning 0.
    assert await svc.clear(user_id=uid) == 0


async def test_scoped_clear_keeps_the_other_category(session: AsyncSession) -> None:
    svc = _service(session)
    uid = str(uuid.uuid4())
    await svc.remember(user_id=uid, memory_type=MemoryType.TRIP, content="Trip to Oslo")
    await svc.remember(user_id=uid, memory_type=MemoryType.TRIP, content="Trip to Lima")
    await svc.remember(
        user_id=uid, memory_type=MemoryType.USER_PREFERENCE, content="Loves croissants"
    )

    # Clearing preferences leaves the trip memories intact.
    assert await svc.clear(user_id=uid, scope="preferences") == 1
    remaining = await svc.list_recent(user_id=uid)
    assert {m.memory_type for m in remaining} == {MemoryType.TRIP}
    assert len(remaining) == 2

    # Clearing memories leaves preferences intact (re-add one to prove it).
    await svc.remember(user_id=uid, memory_type=MemoryType.USER_PREFERENCE, content="Likes trains")
    assert await svc.clear(user_id=uid, scope="memories") == 2
    remaining = await svc.list_recent(user_id=uid)
    assert [m.memory_type for m in remaining] == [MemoryType.USER_PREFERENCE]
