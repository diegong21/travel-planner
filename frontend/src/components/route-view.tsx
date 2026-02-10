"use client"

import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import type { TripState } from "@/lib/types"
import { ArrowLeft, Clock, MapPin } from "lucide-react"

const DAY_COLORS = [
  "bg-chart-1 text-primary-foreground",
  "bg-chart-2 text-primary-foreground",
  "bg-chart-3 text-primary-foreground",
  "bg-chart-4 text-primary-foreground",
  "bg-chart-5 text-primary-foreground",
]

const DAY_BORDER_COLORS = [
  "border-l-chart-1",
  "border-l-chart-2",
  "border-l-chart-3",
  "border-l-chart-4",
  "border-l-chart-5",
]

interface RouteViewProps {
  trip: TripState
  onBack: () => void
}

export function RouteView({ trip, onBack }: RouteViewProps) {
  return (
    <div className="flex flex-col gap-4 h-full">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-foreground">
            Optimized Route
          </h2>
          <p className="text-sm text-muted-foreground">
            {trip.destination} - {trip.days} day{trip.days > 1 ? "s" : ""}
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={onBack} className="gap-1.5 bg-transparent">
          <ArrowLeft className="h-3.5 w-3.5" />
          Edit POIs
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto flex flex-col gap-5 pr-1">
        {trip.schedule.by_day.map((day) => (
          <div key={day.day} className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <Badge className={DAY_COLORS[(day.day - 1) % DAY_COLORS.length]}>
                Day {day.day}
              </Badge>
              <span className="text-xs text-muted-foreground">
                {day.entries.length} stop{day.entries.length !== 1 ? "s" : ""}
              </span>
            </div>

            <div className="flex flex-col gap-1">
              {day.entries.map((entry, idx) => (
                <div
                  key={entry.poi.id}
                  className={`flex items-start gap-3 p-3 rounded-lg border border-border bg-card border-l-4 ${DAY_BORDER_COLORS[(day.day - 1) % DAY_BORDER_COLORS.length]}`}
                >
                  <div className="flex items-center justify-center h-6 w-6 rounded-full bg-muted text-xs font-bold text-foreground shrink-0 mt-0.5">
                    {idx + 1}
                  </div>
                  <div className="flex-1 min-w-0 flex flex-col gap-0.5">
                    <h4 className="font-semibold text-sm text-foreground truncate">
                      {entry.poi.name}
                    </h4>
                    <p className="text-xs text-muted-foreground line-clamp-1">
                      {entry.poi.description}
                    </p>
                    <div className="flex items-center gap-3 mt-0.5">
                      <span className="flex items-center gap-1 text-xs text-muted-foreground">
                        <Clock className="h-3 w-3" />
                        {entry.startTime} - {entry.endTime}
                      </span>
                      <span className="flex items-center gap-1 text-xs text-muted-foreground">
                        <MapPin className="h-3 w-3" />
                        {entry.poi.category}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
