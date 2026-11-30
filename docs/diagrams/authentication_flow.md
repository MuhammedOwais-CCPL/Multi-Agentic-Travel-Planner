# Authentication Flow — AI Travel Planner

**Sprint:** 1.4 (Authentication & Identity) · **Last updated:** 2026-06-30

Covers registration, login, authenticated requests with transparent token
refresh, and logout. Passwords are hashed with **Argon2id**; sessions use a
**JWT access + refresh** pair. See also [`jwt_lifecycle.md`](jwt_lifecycle.md).

## Registration → auto sign-in

```mermaid
sequenceDiagram
    actor U as User (browser)
    participant FE as Frontend (Next.js)
    participant API as FastAPI /api/v1/auth
    participant SVC as AuthService
    participant DB as PostgreSQL

    U->>FE: Fill register form
    FE->>FE: Client-side validation (email/username/password)
    FE->>API: POST /register {email, username, password}
    API->>SVC: register(data)
    SVC->>DB: get_by_email / get_by_username (uniqueness)
    alt duplicate
        SVC-->>API: ConflictError
        API-->>FE: 409 (standard error envelope)
    else unique
        SVC->>SVC: hash_password (Argon2id)
        SVC->>DB: INSERT user
        SVC-->>API: User
        API-->>FE: 201 {data: UserRead}
        FE->>API: POST /login (auto sign-in)
        API-->>FE: 200 {access, refresh}
        FE->>FE: store tokens + user (Zustand/localStorage)
        FE-->>U: Redirect to /dashboard
    end
```

## Login + authenticated request + refresh

```mermaid
sequenceDiagram
    actor U as User
    participant FE as Frontend
    participant API as FastAPI
    participant SVC as AuthService

    U->>FE: Submit login
    FE->>API: POST /login {email, password}
    API->>SVC: authenticate() -> verify_password (Argon2)
    alt invalid
        API-->>FE: 401 Invalid email or password
    else valid
        API-->>FE: 200 {access, refresh}
        FE->>FE: persist tokens
    end

    Note over FE,API: Later — calling a protected endpoint
    FE->>API: GET /auth/me (Authorization: Bearer access)
    alt access valid
        API-->>FE: 200 {data: UserRead}
    else access expired (401)
        FE->>API: POST /refresh {refresh_token}
        alt refresh valid
            API-->>FE: 200 {new access, new refresh}
            FE->>API: retry GET /auth/me with new access
            API-->>FE: 200 {data: UserRead}
        else refresh invalid/expired
            API-->>FE: 401
            FE->>FE: clear session -> redirect /login
        end
    end
```

## Authorization dependency chain (backend)

```mermaid
flowchart LR
    REQ["Request w/ Bearer token"] --> CU["get_current_user<br/>(decode access, load user)"]
    CU --> AU["get_current_active_user<br/>(is_active)"]
    AU --> VU["get_current_verified_user<br/>(is_verified)"]
    AU --> ADM["require_admin<br/>(is_superuser)"]
    CU -. "invalid/expired" .-> E401["401 Unauthorized"]
    AU -. "inactive" .-> E403["403 Forbidden"]
    VU -. "unverified" .-> E403
    ADM -. "not admin" .-> E403
```

## Security controls applied

- **Argon2id** password hashing (memory-hard; OWASP-recommended).
- **Rate limiting** on `/login` (5/min) and `/register` (10/min) via slowapi.
- Generic "invalid email or password" to avoid account enumeration.
- Standardized error envelope with `request_id`; stack traces never exposed.
- Security headers + CORS from the middleware stack (Sprint 1.2).
- Auth events logged by `user_id` only — never email/password.
