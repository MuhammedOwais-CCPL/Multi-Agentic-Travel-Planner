/**
 * Application navigation model.
 *
 * Single source of truth for the sidebar and breadcrumbs so routes, labels, and
 * icons never drift apart. Split into a primary group and a bottom (account)
 * group.
 */

import {
  Brain,
  Briefcase,
  CalendarDays,
  Compass,
  Heart,
  LayoutDashboard,
  type LucideIcon,
  Settings,
  Sparkles,
  User,
  Wallet,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

export const PRIMARY_NAV: NavItem[] = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { label: "AI Planner", href: "/ai-planner", icon: Sparkles },
  { label: "My Trips", href: "/trips", icon: Briefcase },
  { label: "Itineraries", href: "/itineraries", icon: CalendarDays },
  { label: "Budget", href: "/budget", icon: Wallet },
  { label: "Saved Places", href: "/saved", icon: Heart },
  { label: "Travel Memory", href: "/memory", icon: Brain },
  { label: "Explore", href: "/explore", icon: Compass },
];

export const ACCOUNT_NAV: NavItem[] = [
  { label: "Settings", href: "/settings", icon: Settings },
  { label: "Profile", href: "/profile", icon: User },
];

export const ALL_NAV: NavItem[] = [...PRIMARY_NAV, ...ACCOUNT_NAV];
