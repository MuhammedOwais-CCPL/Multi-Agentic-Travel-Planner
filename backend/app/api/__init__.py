"""HTTP API layer.

Contains FastAPI routers only — no business logic. The root-level ``system``
router exposes diagnostics; versioned feature routers live under ``v1``.
"""
