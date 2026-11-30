"""Memory utilities — namespace strategy.

Per-user isolation is enforced by using the **user id as the vector-store
namespace** (vectors for different users never share a namespace). Within a
user's namespace, memory type and conversation are stored as metadata and used
as query filters. This is simple, strictly isolated, and works the same on
Pinecone and the in-memory store.
"""


def user_namespace(user_id: str) -> str:
    """The namespace holding all of a user's memories."""
    return f"user::{user_id}"
