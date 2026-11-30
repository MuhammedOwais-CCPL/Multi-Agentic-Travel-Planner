import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import {
  ActivitiesCard,
  BudgetCard,
  DestinationCard,
  FlightCard,
  HotelCard,
  RestaurantCard,
  TimelineCard,
  WeatherCard,
} from "@/components/trip/cards";

/**
 * Trip workspace preview — a design gallery of the reusable trip widgets with
 * illustrative content. These components receive live data in later sprints;
 * this page exists to demonstrate and verify the workspace layout.
 */
export default function TripWorkspacePreviewPage() {
  return (
    <div className="space-y-8">
      <PageHeader
        eyebrow="Trip workspace"
        title="Kyoto, Japan"
        description="A preview of the trip workspace widgets with sample content."
        actions={<Badge variant="secondary">Design preview</Badge>}
      />

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <DestinationCard
          city="Kyoto"
          country="Japan"
          description="Five relaxed days of temples, food, and autumn color."
        />
        <WeatherCard location="Kyoto" temp="18°" condition="Crisp & clear" range="11° / 21°" />
        <BudgetCard estimated="2,400" spent="1,180" currency="$" percent={49} />
        <FlightCard
          airline="ANA"
          from="SFO"
          to="KIX"
          depart="10:45"
          duration="11h 30m"
          price="$820"
        />
        <HotelCard
          name="Riverside Machiya"
          area="Gion district"
          rating={4.8}
          pricePerNight="$190"
        />
        <RestaurantCard
          name="Gion Omakase"
          cuisine="Kaiseki · Japanese"
          priceLevel="$$$"
          rating={4.9}
        />
        <ActivitiesCard
          title="Day highlights"
          items={["Fushimi Inari at dawn", "Tea ceremony in Gion", "Arashiyama bamboo grove"]}
        />
        <TimelineCard
          day="Day 2 · Kyoto"
          items={[
            { time: "09:30", title: "Fushimi Inari, before the crowds" },
            { time: "13:00", title: "Omakase lunch in Gion" },
            { time: "16:30", title: "Tea ceremony + Kamo riverside" },
          ]}
        />
      </div>
    </div>
  );
}
