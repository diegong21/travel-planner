"use client"

import type { TripState } from "@/lib/types"
import { MapPin } from "lucide-react"

const DAY_DOT_COLORS = [
  "bg-chart-1",
  "bg-chart-2",
  "bg-chart-3",
  "bg-chart-4",
  "bg-chart-5",
]

const DAY_LINE_COLORS = [
  "stroke-chart-1",
  "stroke-chart-2",
  "stroke-chart-3",
  "stroke-chart-4",
  "stroke-chart-5",
]

interface MapViewProps {
  trip: TripState
}

function normalizeCoords(
  lat: number,
  lng: number,
  allLats: number[],
  allLngs: number[]
) {
  const minLat = Math.min(...allLats)
  const maxLat = Math.max(...allLats)
  const minLng = Math.min(...allLngs)
  const maxLng = Math.max(...allLngs)
  const latRange = maxLat - minLat || 1
  const lngRange = maxLng - minLng || 1
  const padding = 0.12
  const x = padding + ((lng - minLng) / lngRange) * (1 - 2 * padding)
  const y = padding + ((maxLat - lat) / latRange) * (1 - 2 * padding)
  return { x: x * 100, y: y * 100 }
}

export function MapView({ trip }: MapViewProps) {
  const isRouteMode = trip.ui.can_show_route && trip.schedule.by_day.length > 0

  if (isRouteMode) {
    const allEntries = trip.schedule.by_day.flatMap((d) => d.entries)
    const allLats = allEntries.map((e) => e.poi.lat)
    const allLngs = allEntries.map((e) => e.poi.lng)

    return (
      <div className="h-full rounded-xl border border-border bg-card overflow-hidden relative">
        <div className="absolute inset-0 bg-muted/30" />

        {/* Grid lines */}
        <svg
          className="absolute inset-0 w-full h-full"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
        >
          {[20, 40, 60, 80].map((v) => (
            <line
              key={`h-${v}`}
              x1="0"
              y1={v}
              x2="100"
              y2={v}
              className="stroke-border"
              strokeWidth="0.15"
            />
          ))}
          {[20, 40, 60, 80].map((v) => (
            <line
              key={`v-${v}`}
              x1={v}
              y1="0"
              x2={v}
              y2="100"
              className="stroke-border"
              strokeWidth="0.15"
            />
          ))}
        </svg>

        {/* Polylines per day */}
        <svg
          className="absolute inset-0 w-full h-full"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
        >
          {trip.schedule.by_day.map((day) => {
            const points = day.entries.map((e) =>
              normalizeCoords(e.poi.lat, e.poi.lng, allLats, allLngs)
            )
            if (points.length < 2) return null
            const pathData = points
              .map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`)
              .join(" ")
            return (
              <path
                key={`line-day-${day.day}`}
                d={pathData}
                fill="none"
                className={DAY_LINE_COLORS[(day.day - 1) % DAY_LINE_COLORS.length]}
                strokeWidth="0.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray="1.5 0.8"
              />
            )
          })}
        </svg>

        {/* Markers per day */}
        {trip.schedule.by_day.map((day) =>
          day.entries.map((entry) => {
            const pos = normalizeCoords(
              entry.poi.lat,
              entry.poi.lng,
              allLats,
              allLngs
            )
            return (
              <div
                key={entry.poi.id}
                className="absolute flex flex-col items-center -translate-x-1/2 -translate-y-full"
                style={{ left: `${pos.x}%`, top: `${pos.y}%` }}
              >
                <div className="relative">
                  <div
                    className={`flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold text-primary-foreground whitespace-nowrap ${DAY_DOT_COLORS[(day.day - 1) % DAY_DOT_COLORS.length]}`}
                  >
                    <span>D{day.day}</span>
                    <span className="opacity-80">{entry.poi.name}</span>
                  </div>
                  <div
                    className={`absolute -bottom-1 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full border-2 border-card ${DAY_DOT_COLORS[(day.day - 1) % DAY_DOT_COLORS.length]}`}
                  />
                </div>
              </div>
            )
          })
        )}

        <div className="absolute bottom-3 left-3 flex items-center gap-2 rounded-lg bg-card/80 backdrop-blur-sm border border-border px-3 py-1.5">
          <MapPin className="h-3.5 w-3.5 text-primary" />
          <span className="text-xs font-medium text-foreground">
            Route Map - {trip.destination}
          </span>
        </div>
      </div>
    )
  }

  // Selection mode: show all candidates
  const pois = trip.pois_candidates
  const allLats = pois.map((p) => p.lat)
  const allLngs = pois.map((p) => p.lng)

  return (
    <div className="h-full rounded-xl border border-border bg-card overflow-hidden relative">
      <div className="absolute inset-0 bg-muted/30" />

      <svg
        className="absolute inset-0 w-full h-full"
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
      >
        {[20, 40, 60, 80].map((v) => (
          <line
            key={`h-${v}`}
            x1="0"
            y1={v}
            x2="100"
            y2={v}
            className="stroke-border"
            strokeWidth="0.15"
          />
        ))}
        {[20, 40, 60, 80].map((v) => (
          <line
            key={`v-${v}`}
            x1={v}
            y1="0"
            x2={v}
            y2="100"
            className="stroke-border"
            strokeWidth="0.15"
          />
        ))}
      </svg>

      {pois.map((poi) => {
        const pos = normalizeCoords(poi.lat, poi.lng, allLats, allLngs)
        const isSelected = trip.selected_poi_ids.includes(poi.id)
        return (
          <div
            key={poi.id}
            className="absolute flex flex-col items-center -translate-x-1/2 -translate-y-full"
            style={{ left: `${pos.x}%`, top: `${pos.y}%` }}
          >
            <div className="relative">
              <div
                className={`rounded-full px-2 py-0.5 text-[10px] font-semibold whitespace-nowrap ${
                  isSelected
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted text-muted-foreground"
                }`}
              >
                {poi.name}
              </div>
              <div
                className={`absolute -bottom-1 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full border-2 border-card ${
                  isSelected ? "bg-primary" : "bg-muted-foreground"
                }`}
              />
            </div>
          </div>
        )
      })}

      <div className="absolute bottom-3 left-3 flex items-center gap-2 rounded-lg bg-card/80 backdrop-blur-sm border border-border px-3 py-1.5">
        <MapPin className="h-3.5 w-3.5 text-primary" />
        <span className="text-xs font-medium text-foreground">
          {trip.destination} - {pois.length} POIs
        </span>
      </div>
    </div>
  )
}
