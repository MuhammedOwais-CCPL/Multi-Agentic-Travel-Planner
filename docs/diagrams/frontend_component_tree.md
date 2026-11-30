# Frontend Component Tree — AI Travel Planner

**Sprint:** 2.1 (Premium Application Shell) · **Last updated:** 2026-06-30

Component hierarchy for the authenticated app and the shared design system.
Reusable primitives live in `components/ui`; feature areas under `components/app`,
`components/auth`, `components/trip`, `components/landing`.

```mermaid
flowchart TD
    RL["RootLayout"] --> PR["Providers"]
    PR --> AppGroup["(app) layout → AppShell"]

    AppShell --> Guard["AuthGuard (protected)"]
    AppShell --> Sidebar["AppSidebar / MobileSidebar"]
    AppShell --> Topbar["AppTopbar"]
    AppShell --> Page["route page"]

    Sidebar --> SBody["SidebarBody → NavLink* (active, tooltip)"]
    Topbar --> TT["ThemeToggle"]
    Topbar --> UM["User menu (DropdownMenu + Avatar)"]

    Page --> Dash["Dashboard"]
    Page --> AIP["AI Planner workspace"]
    Page --> Trips["Trips / preview"]
    Page --> Other["Itineraries · Budget · Saved · Memory · Explore · Settings · Profile"]

    Dash --> SC["StatCard*"]
    Dash --> ES["EmptyState"]
    AIP --> Tabs["Tabs (Trip/Agents/Budget)"]
    AIP --> ES
    Trips --> Cards["Trip widgets"]

    subgraph DS["Design system (components/ui)"]
        Button & Input & Label & Badge
        Dialog & DropdownMenu & Tabs2["Tabs"] & Tooltip
        Avatar & Separator & Skeleton & ScrollArea
        EmptyState2["EmptyState"] & PageHeader & StatCard2["StatCard"] & Sonner
    end

    subgraph Widgets["Trip widgets (components/trip/cards)"]
        DestinationCard & FlightCard & HotelCard & RestaurantCard
        ActivitiesCard & BudgetCard & TimelineCard & WeatherCard
    end
```

## State stores (Zustand)

```mermaid
flowchart LR
    UI["use-ui-store<br/>(sidebar collapse · mobile drawer)"]
    AUTH["use-auth-store<br/>(user · tokens · persisted)"]
    CONV["use-conversation-store"]
    TRIP["use-trip-store"]
    BUDGET["use-budget-store"]
    UI -.persisted.- LS["localStorage"]
    AUTH -.persisted.- LS
```

Server state (future trips/conversations) is fetched via **TanStack Query**;
client/UI state via **Zustand**. The conversation/trip/budget stores are typed
foundations (empty — no mock data) ready for the AI sprint.
