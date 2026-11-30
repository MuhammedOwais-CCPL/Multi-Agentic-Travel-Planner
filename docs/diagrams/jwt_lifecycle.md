# JWT Lifecycle — AI Travel Planner

**Sprint:** 1.4 (Authentication & Identity) · **Last updated:** 2026-06-30

Two-token scheme: a short-lived **access token** authorizes each request; a
long-lived **refresh token** mints new access tokens without re-login. Both are
signed (HS256) with `JWT_SECRET` and carry `sub` (user id), `type`, `iat`,
`exp`, and `jti` (a unique id enabling future revocation/blacklisting).

| Token | Lifetime (default) | Purpose |
|-------|--------------------|---------|
| Access | 15 minutes | Sent on every authenticated request |
| Refresh | 7 days | Exchanged for a new token pair |

## Access token lifecycle

```mermaid
stateDiagram-v2
    [*] --> Issued: login / register / refresh
    Issued --> Active: stored client-side
    Active --> Active: request succeeds (exp not reached)
    Active --> Expired: exp time passes
    Expired --> Refreshing: 401 triggers refresh
    Refreshing --> Issued: refresh token valid (rotate)
    Refreshing --> Revoked: refresh invalid/expired
    Active --> Revoked: logout (client discards)
    Revoked --> [*]
```

## Refresh + rotation sequence

```mermaid
sequenceDiagram
    participant FE as Frontend (api client)
    participant API as FastAPI
    participant SEC as tokens.decode_token

    FE->>API: request with expired access -> 401
    FE->>API: POST /refresh {refresh_token}
    API->>SEC: decode_token(expected_type=REFRESH)
    alt valid & type==refresh & user active
        API-->>FE: 200 {new access, new refresh}
        Note over FE: replace stored pair (rotation)
    else expired / wrong type / unknown user
        API-->>FE: 401 Invalid refresh token
        Note over FE: clear session, redirect to /login
    end
```

## Validation rules (`decode_token`)

```mermaid
flowchart TD
    T["Incoming JWT"] --> S{"Signature valid?<br/>(HS256, JWT_SECRET)"}
    S -- no --> R1["401 Invalid token"]
    S -- yes --> X{"Expired? (exp)"}
    X -- yes --> R2["401 Token has expired"]
    X -- no --> C{"Has sub, type, jti?"}
    C -- no --> R3["401 Malformed token"]
    C -- yes --> TY{"type == expected?"}
    TY -- no --> R4["401 Wrong token type"]
    TY -- yes --> OK["Return TokenData(sub, type, jti)"]
```

## Design notes & future hardening

- **Rotation:** every `/refresh` issues a brand-new pair, shrinking the window a
  leaked refresh token is useful.
- **Type checking:** an access token cannot be used where a refresh token is
  required (and vice-versa) — enforced via the `type` claim.
- **`jti`:** present now so a later sprint can add a Redis blacklist for true
  server-side logout/revocation without changing the API.
- **Storage:** tokens currently live in `localStorage` (pragmatic); the backend
  is cookie-ready for a future move to httpOnly cookies. Tracked in TECH_DEBT.
