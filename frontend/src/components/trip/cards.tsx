/**
 * Trip workspace widgets.
 *
 * Reusable, prop-driven cards that will later receive live data from the AI/API
 * layer. Designed now (Sprint 2.1) with the real shapes they'll consume. All use
 * shadcn design tokens so they theme correctly in light/dark.
 */

import {
  CalendarClock,
  CloudSun,
  MapPin,
  Plane,
  Sparkles,
  Star,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("bg-card rounded-2xl border p-5", className)}>{children}</div>;
}

function CardTitle({
  icon: Icon,
  children,
}: {
  icon: React.ElementType;
  children: React.ReactNode;
}) {
  return (
    <div className="mb-3 flex items-center gap-2 text-sm font-semibold">
      <Icon className="text-teal size-4" />
      {children}
    </div>
  );
}

export function DestinationCard({
  city,
  country,
  description,
}: {
  city: string;
  country: string;
  description: string;
}) {
  return (
    <Card className="overflow-hidden p-0">
      <div className="from-teal/30 to-violet/20 relative h-28 bg-gradient-to-br">
        <MapPin className="text-foreground/30 absolute top-3 right-3 size-5" />
      </div>
      <div className="p-5">
        <div className="flex items-baseline justify-between">
          <h3 className="text-lg font-semibold">{city}</h3>
          <span className="text-muted-foreground text-sm">{country}</span>
        </div>
        <p className="text-muted-foreground mt-1 text-sm">{description}</p>
      </div>
    </Card>
  );
}

export function FlightCard({
  airline,
  from,
  to,
  depart,
  duration,
  price,
}: {
  airline: string;
  from: string;
  to: string;
  depart: string;
  duration: string;
  price: string;
}) {
  return (
    <Card>
      <CardTitle icon={Plane}>Flight</CardTitle>
      <div className="flex items-center justify-between">
        <div className="text-center">
          <div className="text-lg font-semibold">{from}</div>
          <div className="text-muted-foreground text-xs">{depart}</div>
        </div>
        <div className="mx-3 flex-1">
          <div className="bg-border relative h-px">
            <Plane className="bg-card text-muted-foreground absolute top-1/2 left-1/2 size-3.5 -translate-x-1/2 -translate-y-1/2 rotate-90" />
          </div>
          <div className="text-muted-foreground mt-1 text-center text-[1.075rem]">{duration}</div>
        </div>
        <div className="text-center">
          <div className="text-lg font-semibold">{to}</div>
          <div className="text-muted-foreground text-xs">Nonstop</div>
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between border-t pt-3">
        <span className="text-muted-foreground text-sm">{airline}</span>
        <span className="font-semibold">{price}</span>
      </div>
    </Card>
  );
}

export function HotelCard({
  name,
  area,
  rating,
  pricePerNight,
}: {
  name: string;
  area: string;
  rating: number;
  pricePerNight: string;
}) {
  return (
    <Card>
      <CardTitle icon={MapPin}>Stay</CardTitle>
      <div className="flex items-start justify-between gap-3">
        <div>
          <h4 className="font-semibold">{name}</h4>
          <p className="text-muted-foreground text-sm">{area}</p>
        </div>
        <Badge variant="secondary" className="gap-1">
          <Star className="size-3 fill-current text-amber-400" />
          {rating.toFixed(1)}
        </Badge>
      </div>
      <div className="mt-4 border-t pt-3 text-sm">
        <span className="font-semibold">{pricePerNight}</span>
        <span className="text-muted-foreground"> / night</span>
      </div>
    </Card>
  );
}

export function RestaurantCard({
  name,
  cuisine,
  priceLevel,
  rating,
}: {
  name: string;
  cuisine: string;
  priceLevel: string;
  rating: number;
}) {
  return (
    <Card>
      <CardTitle icon={UtensilsCrossed}>Dining</CardTitle>
      <h4 className="font-semibold">{name}</h4>
      <p className="text-muted-foreground text-sm">{cuisine}</p>
      <div className="mt-4 flex items-center justify-between border-t pt-3 text-sm">
        <span className="text-muted-foreground">{priceLevel}</span>
        <span className="flex items-center gap-1">
          <Star className="size-3.5 fill-current text-amber-400" />
          {rating.toFixed(1)}
        </span>
      </div>
    </Card>
  );
}

export function ActivitiesCard({ title, items }: { title: string; items: string[] }) {
  return (
    <Card>
      <CardTitle icon={Sparkles}>{title}</CardTitle>
      <ul className="space-y-2">
        {items.map((item) => (
          <li key={item} className="flex items-center gap-2 text-sm">
            <span className="bg-teal size-1.5 shrink-0 rounded-full" />
            {item}
          </li>
        ))}
      </ul>
    </Card>
  );
}

export function BudgetCard({
  estimated,
  spent,
  currency,
  percent,
}: {
  estimated: string;
  spent: string;
  currency: string;
  percent: number;
}) {
  return (
    <Card>
      <CardTitle icon={Wallet}>Budget</CardTitle>
      <div className="flex items-baseline justify-between">
        <span className="text-2xl font-semibold">
          {currency}
          {spent}
        </span>
        <span className="text-muted-foreground text-sm">
          of {currency}
          {estimated}
        </span>
      </div>
      <div className="bg-muted mt-3 h-2 overflow-hidden rounded-full">
        <div
          className="from-teal to-violet h-full rounded-full bg-gradient-to-r"
          style={{ width: `${Math.min(percent, 100)}%` }}
        />
      </div>
    </Card>
  );
}

export function TimelineCard({
  day,
  items,
}: {
  day: string;
  items: { time: string; title: string }[];
}) {
  return (
    <Card>
      <CardTitle icon={CalendarClock}>{day}</CardTitle>
      <ol className="space-y-3">
        {items.map((it) => (
          <li key={it.time} className="flex gap-3">
            <span className="text-muted-foreground w-12 shrink-0 font-mono text-xs">{it.time}</span>
            <span className="text-sm">{it.title}</span>
          </li>
        ))}
      </ol>
    </Card>
  );
}

export function WeatherCard({
  location,
  temp,
  condition,
  range,
}: {
  location: string;
  temp: string;
  condition: string;
  range: string;
}) {
  return (
    <Card>
      <CardTitle icon={CloudSun}>Weather</CardTitle>
      <div className="flex items-center justify-between">
        <div>
          <div className="text-3xl font-semibold">{temp}</div>
          <div className="text-muted-foreground text-sm">{condition}</div>
        </div>
        <div className="text-muted-foreground text-right text-sm">
          <div>{location}</div>
          <div>{range}</div>
        </div>
      </div>
    </Card>
  );
}
