# Navigation Flow — AI Travel Planner

**Sprint:** 2.1 (Premium Application Shell) · **Last updated:** 2026-06-30

Route map and the client-side guard logic that protects the app and keeps
authenticated users out of the auth screens.

## Route map

```mermaid
flowchart LR
    subgraph Public
        Landing["/  (landing)"]
    end
    subgraph Auth["(auth) — guest only"]
        Login["/login"]
        Register["/register"]
    end
    subgraph App["(app) — protected shell"]
        Dashboard["/dashboard"]
        Planner["/ai-planner"]
        Trips["/trips"]
        Preview["/trips/preview"]
        Itin["/itineraries"]
        Budget["/budget"]
        Saved["/saved"]
        Memory["/memory"]
        Explore["/explore"]
        Settings["/settings"]
        Profile["/profile"]
    end

    Landing --> Login
    Landing --> Register
    Login --> Dashboard
    Register --> Dashboard
    Dashboard --> Planner
    Explore --> Planner
```

## Guard decision flow

```mermaid
flowchart TD
    Visit["User visits a route"] --> Hyd{"Auth store hydrated?"}
    Hyd -- no --> Loader["Show loader (avoid flicker/false redirect)"]
    Hyd -- yes --> Kind{"Route group"}

    Kind -- "(app) protected" --> A{"Has access token?"}
    A -- yes --> Render["Render shell + page"]
    A -- no --> ToLogin["redirect → /login"]

    Kind -- "(auth) guest" --> G{"Has access token?"}
    G -- yes --> ToDash["redirect → /dashboard"]
    G -- no --> RenderAuth["Render login/register"]
```

## Session continuity

```mermaid
sequenceDiagram
    participant U as User
    participant Shell as AppShell
    participant API as Backend

    U->>Shell: Hard refresh on /dashboard
    Note over Shell: token rehydrated from localStorage, user object empty
    Shell->>API: GET /auth/me (bootstrap)
    alt token valid
        API-->>Shell: user → store; render
    else expired
        API-->>Shell: 401 → api client refreshes; on failure clear + /login
    end
```
