# Sprint 1.3 – Database Foundation

---

# Sprint Overview

**Sprint ID:** Sprint 1.3

**Title:** Database Foundation

**Status:** Ready

**Estimated Duration:** 3–5 hours

---

# Required Reading

Before implementation, review:

1. 00_Master_Claude_Code_Guide.md
2. PRODUCT_CHARTER.md
3. Phase-00.md
4. Sprint-01.1-Foundation-and-Experience-Setup.md
5. Sprint-01.2-Backend-Foundation.md

Do not begin implementation until the existing architecture is understood.

---

# Sprint Goal

Build a production-ready database layer that will support every future feature of the AI Travel Planner.

This sprint focuses on:

- PostgreSQL integration
- SQLAlchemy 2.0 Async
- Alembic migrations
- Base ORM architecture
- Repository-ready models
- Database session management

Do NOT implement authentication or business logic.

---

# Implementation Philosophy

Design the database for long-term scalability.

Every model should be easy to extend.

Avoid redesigning tables later.

Think like a Senior Database Engineer.

---

# Phase 1 – Review Existing Backend

Before making changes:

- Review the backend architecture from Sprint 1.2.
- Verify configuration, dependency injection, logging, and middleware.
- Reuse existing patterns rather than introducing new ones.
- Explain any architectural improvements before implementing them.

---

# Phase 2 – Database Connection

Configure PostgreSQL using SQLAlchemy 2.0 Async.

Requirements:

- Async engine
- Async session factory
- Dependency injection
- Connection pooling
- Proper session lifecycle management
- Environment-based configuration
- Health check integration

No synchronous SQLAlchemy code.

---

# Phase 3 – Alembic

Configure Alembic correctly.

Requirements:

- Async migrations
- Auto-generated migrations
- Naming conventions
- Clean migration structure
- Proper migration documentation

Create the initial migration.

---

# Phase 4 – Base ORM Model

Create a reusable declarative base.

Every future model should inherit from it.

Do not duplicate common fields.

---

# Phase 5 – Common Mixins

Implement reusable mixins.

Required:

### TimestampMixin

Automatically manages:

- created_at
- updated_at

---

### UUIDMixin

Use UUID primary keys.

Do not use integer IDs.

---

### SoftDeleteMixin

Prepare support for soft deletion.

Do not implement delete logic yet.

---

### AuditMixin

Prepare fields for future auditing.

Examples:

- created_by
- updated_by

These may initially be nullable.

---

# Phase 6 – Core Domain Models

Create the foundational models.

Do not implement business logic.

Required models:

## User

Include only fields required for future authentication.

Examples:

- id
- email
- username
- hashed_password
- full_name
- profile_image_url
- is_active
- is_verified
- created_at
- updated_at

---

## UserPreference

Store long-term travel preferences.

Examples:

- preferred_budget_range
- preferred_accommodation
- travel_style
- favorite_destinations
- preferred_airlines

This prepares the application for personalization.

---

## Conversation

Represents AI conversations.

Examples:

- user_id
- title
- summary
- last_message_at

Do NOT store vector embeddings here.

---

## Trip

Represents a planned trip.

Examples:

- destination
- departure_date
- return_date
- total_budget
- planning_status

---

## Budget

Represents trip budget information.

Examples:

- estimated_cost
- actual_cost
- currency

---

Leave room for future tables such as:

- itinerary_items
- booking_records
- flight_segments
- hotel_bookings
- ai_memory

Do not implement them yet.

---

# Phase 7 – Relationships

Create proper relationships.

Examples:

User

↓

Trips

↓

Budgets

↓

Conversations

Use SQLAlchemy relationship definitions.

Avoid circular imports.

---

# Phase 8 – Database Constraints

Implement:

- unique constraints
- indexes
- foreign keys
- nullable rules
- cascade behavior where appropriate

Explain important indexing decisions.

---

# Phase 9 – Repository Integration

Update repository base classes if needed.

Repositories should be ready to work with Async SQLAlchemy sessions.

Do not implement CRUD services yet.

---

# Phase 10 – Database Health

Update the readiness endpoint.

It should verify database connectivity.

If PostgreSQL is unavailable, readiness should fail gracefully.

---

# Phase 11 – Testing

Create database tests.

Verify:

- connection
- migrations
- model creation
- relationships
- repository initialization

Use a separate test database configuration.

---

# Phase 12 – Documentation

Update:

- AI_CONTEXT.md
- PROJECT_STATE.md
- ARCHITECTURE_DECISIONS.md
- DEVELOPMENT_JOURNAL.md

Document:

- entity relationships
- database decisions
- migration strategy
- future scalability

---

# Code Quality

Follow:

- Ruff
- Black
- Mypy
- Pytest

Type hints are required.

Comment every non-obvious architectural decision.

---

# Constraints

Do NOT implement:

- Login
- Signup
- JWT
- OAuth
- LangGraph
- Gemini
- Pinecone
- External APIs
- Budget calculations
- AI memory logic

Only implement the persistence layer.

---

# Acceptance Criteria

Sprint 1.3 is complete only if:

✓ PostgreSQL is fully integrated

✓ SQLAlchemy Async is operational

✓ Alembic migrations work

✓ Initial migration created

✓ Models implemented

✓ Relationships configured

✓ Repository layer updated

✓ Readiness endpoint validates DB connectivity

✓ Tests pass

✓ Documentation updated

---

# Manual Testing

Provide commands to verify:

- PostgreSQL connection
- Migration execution
- Database rollback
- Readiness endpoint
- Repository initialization

Include expected outputs.

---

# Learning Section

Explain:

1. Why UUIDs were chosen.
2. Why async SQLAlchemy is used.
3. Why repositories should not expose raw SQL.
4. Why migrations are important.
5. How entity relationships support future AI features.
6. How this schema will support authentication in Sprint 1.4.
7. How Pinecone will relate to (but not replace) PostgreSQL.

---

# Sprint Deliverables

Provide:

1. Summary of work completed
2. Folder structure
3. Files created
4. Files modified
5. Packages installed
6. Migration summary
7. Entity relationship explanation
8. Architectural decisions
9. Technical debt
10. Testing instructions

Do not proceed to Sprint 1.4 until approval is given.