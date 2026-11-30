# Application Shell — AI Travel Planner

**Sprint:** 2.1 (Premium Application Shell) · **Last updated:** 2026-06-30

The authenticated app renders inside a reusable shell: a collapsible sidebar, a
sticky top bar, and a centered content area. Marketing and auth screens live
outside the shell (dark-brand, no chrome).

## Layout structure

```mermaid
flowchart TB
    subgraph Root["RootLayout (html/body)"]
        P["Providers<br/>(next-themes · TanStack Query · Tooltip)"]
        P --> Toaster["Toaster (sonner)"]
        P --> Routes
    end

    subgraph Routes["Route groups"]
        M["(marketing) /  → landing (dark)"]
        A["(auth) /login /register → AuthGuard mode=guest"]
        APP["(app) → AppShell (AuthGuard mode=protected)"]
    end

    subgraph Shell["AppShell"]
        direction LR
        SB["AppSidebar<br/>(collapsible · ⌘B)"]
        MAIN["Main column"]
    end
    APP --> Shell
    MAIN --> TB["AppTopbar<br/>(menu · title · search · bell · theme · user)"]
    MAIN --> CONTENT["&lt;main&gt; page content<br/>(max-w-7xl)"]
    SB -. "mobile" .-> MOBILE["MobileSidebar<br/>(Framer Motion drawer)"]
```

## Responsive behavior

```mermaid
flowchart LR
    D["Desktop ≥ lg"] --> D1["Persistent sidebar (264px / 76px collapsed)"]
    T["Tablet/Mobile &lt; lg"] --> T1["Sidebar hidden; hamburger opens drawer"]
    T --> T2["Search hidden &lt; md; stat grid 2-col"]
```

## Theming

- `next-themes` toggles a `class` on `<html>` (default **dark**).
- App-shell surfaces use shadcn **semantic tokens** (`bg-background`, `bg-card`,
  `bg-sidebar`, `text-muted-foreground`, `border`) so light/dark both work.
- Marketing + auth set explicit dark backgrounds and ignore the toggle by design.
