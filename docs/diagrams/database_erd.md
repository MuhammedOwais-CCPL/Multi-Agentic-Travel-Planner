# Database ER Diagram — AI Travel Planner

**Sprint:** 1.3 (Database Foundation) · **Last updated:** 2026-06-29

This diagram shows the core relational schema created in Sprint 1.3. All tables
use UUID primary keys and database-managed `created_at` / `updated_at`
timestamps (via shared mixins). Audit and soft-delete columns exist on the main
entities but their logic is implemented in later sprints.

> Vector embeddings are **not** stored here — semantic memory lives in the vector
> database and references these rows by ID (see `TECH_DEBT.md` TD-001).

```mermaid
erDiagram
    USER ||--o| USER_PREFERENCE : "has profile"
    USER ||--o{ TRIP : "plans"
    USER ||--o{ CONVERSATION : "starts"
    TRIP ||--o| BUDGET : "has"
    TRIP ||--o{ CONVERSATION : "discussed in"

    USER {
        uuid id PK
        string email UK "unique, indexed"
        string username UK "unique, indexed"
        string hashed_password
        string full_name "nullable"
        string profile_image_url "nullable"
        bool is_active "default true"
        bool is_verified "default false"
        datetime created_at
        datetime updated_at
    }

    USER_PREFERENCE {
        uuid id PK
        uuid user_id FK "unique -> one-to-one"
        string preferred_budget_range "nullable"
        string preferred_accommodation "nullable"
        string travel_style "nullable"
        json favorite_destinations "nullable"
        json preferred_airlines "nullable"
        datetime created_at
        datetime updated_at
    }

    TRIP {
        uuid id PK
        uuid user_id FK "indexed"
        string destination
        date departure_date "nullable"
        date return_date "nullable"
        numeric total_budget "nullable"
        enum planning_status "draft|planning|planned|booked|cancelled"
        datetime created_at
        datetime updated_at
    }

    BUDGET {
        uuid id PK
        uuid trip_id FK "unique -> one-to-one"
        numeric estimated_cost "nullable"
        numeric actual_cost "nullable"
        string currency "default USD"
        datetime created_at
        datetime updated_at
    }

    CONVERSATION {
        uuid id PK
        uuid user_id FK "indexed"
        uuid trip_id FK "nullable, indexed"
        string title "nullable"
        text summary "nullable"
        datetime last_message_at "nullable"
        datetime created_at
        datetime updated_at
    }
```

## Relationships

| From | To | Cardinality | Notes |
|------|----|-------------|-------|
| User | UserPreference | 1 : 0..1 | one preference profile per user (unique FK); `ON DELETE CASCADE` |
| User | Trip | 1 : N | a user owns many trips; `ON DELETE CASCADE` |
| User | Conversation | 1 : N | a user starts many conversations; `ON DELETE CASCADE` |
| Trip | Budget | 1 : 0..1 | one budget per trip (unique FK); `ON DELETE CASCADE` |
| Trip | Conversation | 1 : N | optional link; `trip_id` nullable, `ON DELETE SET NULL` |

## Indexing decisions

- `users.email`, `users.username` — unique + indexed (login lookup keys).
- `trips.user_id`, `conversations.user_id`, `conversations.trip_id` — indexed
  foreign keys (the common "list a user's trips / a trip's conversations" reads).
- Unique FKs on `user_preferences.user_id` and `budgets.trip_id` enforce the
  one-to-one relationships at the database level.

## Reserved for later sprints (not yet implemented)

`itinerary_items`, `booking_records`, `flight_segments`, `hotel_bookings`,
`ai_memory` — the schema and relationships above are designed to extend to these
without restructuring existing tables.
