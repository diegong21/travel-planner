"use client"

import useSWR from "swr"
import { SelectionPanel } from "@/components/selection-panel"
import { RouteView } from "@/components/route-view"
import { MapView } from "@/components/map-view"
import type { TripState } from "@/lib/types"
import { Compass, ArrowLeft, LayoutDashboard } from "lucide-react"
import Link from "next/link"
import { Button } from "@/components/ui/button"

const fetcher = (url: string) => fetch(url).then((r) => r.json())

interface TripClientProps {
  tripId: string
}

export function TripClient({ tripId }: TripClientProps) {
  const { data: trip, error, mutate } = useSWR<TripState>(
    `/api/trips/${tripId}`,
    fetcher
  )

  function handleUpdate(updated: TripState) {
    mutate(updated, false)
  }

  async function handleBackToSelection() {
    const res = await fetch(`/api/trips/${tripId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "back_to_selection" }),
    })
    const updated = await res.json()
    mutate(updated, false)
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center flex flex-col gap-3">
          <p className="text-lg font-semibold text-foreground">Trip not found</p>
          <p className="text-sm text-muted-foreground">
            This trip may have expired or does not exist.
          </p>
          <Link href="/">
            <Button variant="outline" className="gap-2 bg-transparent">
              <ArrowLeft className="h-4 w-4" />
              Back to Home
            </Button>
          </Link>
        </div>
      </div>
    )
  }

  if (!trip) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex items-center gap-2 text-muted-foreground">
          <div className="h-5 w-5 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          <span className="text-sm">Loading trip...</span>
        </div>
      </div>
    )
  }

  const isRouteMode = trip.ui.can_show_route

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="flex items-center justify-between px-4 py-3 lg:px-6">
          <div className="flex items-center gap-3">
            <Link href="/" className="flex items-center gap-2">
              <div className="flex items-center justify-center h-8 w-8 rounded-lg bg-primary">
                <Compass className="h-4 w-4 text-primary-foreground" />
              </div>
              <span className="font-bold text-foreground font-serif hidden sm:inline">
                Voyager
              </span>
            </Link>
            <span className="text-border">/</span>
            <div className="flex flex-col">
              <span className="text-sm font-semibold text-foreground">
                {trip.destination}
              </span>
              <span className="text-xs text-muted-foreground">
                {trip.days} day{trip.days > 1 ? "s" : ""} -{" "}
                {trip.interests.length > 0
                  ? trip.interests.join(", ")
                  : "All interests"}
              </span>
            </div>
          </div>
          <Link href={`/trip/${tripId}/dashboard`}>
            <Button variant="outline" size="sm" className="gap-1.5 bg-transparent">
              <LayoutDashboard className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Dashboard</span>
            </Button>
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex flex-col lg:flex-row">
        {/* Left Panel */}
        <div className="w-full lg:w-[420px] xl:w-[480px] border-b lg:border-b-0 lg:border-r border-border p-4 lg:p-5 overflow-y-auto lg:max-h-[calc(100vh-57px)]">
          {isRouteMode ? (
            <RouteView trip={trip} onBack={handleBackToSelection} />
          ) : (
            <SelectionPanel trip={trip} onUpdate={handleUpdate} />
          )}
        </div>

        {/* Right Panel - Map */}
        <div className="flex-1 p-4 lg:p-5 min-h-[400px] lg:min-h-0 lg:max-h-[calc(100vh-57px)]">
          <MapView trip={trip} />
        </div>
      </main>
    </div>
  )
}
