"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { POICard } from "@/components/poi-card"
import type { TripState } from "@/lib/types"
import { Save, Route } from "lucide-react"

interface SelectionPanelProps {
  trip: TripState
  onUpdate: (trip: TripState) => void
}

export function SelectionPanel({ trip, onUpdate }: SelectionPanelProps) {
  const [localSelected, setLocalSelected] = useState<string[]>(
    trip.selected_poi_ids
  )
  const [rerollingId, setRerollingId] = useState<string | null>(null)
  const [isSaving, setIsSaving] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)

  function togglePoi(id: string) {
    setLocalSelected((prev) =>
      prev.includes(id) ? prev.filter((s) => s !== id) : [...prev, id]
    )
  }

  async function handleReroll(poiId: string) {
    setRerollingId(poiId)
    const res = await fetch(`/api/trips/${trip.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "reroll", poiId }),
    })
    const updated = await res.json()
    onUpdate(updated)

    const oldPoi = trip.pois_candidates.find((p) => p.id === poiId)
    if (oldPoi) {
      setLocalSelected((prev) => {
        const newSelected = prev.filter((id) => id !== poiId)
        const newPoi = updated.pois_candidates.find(
          (p: { id: string }) =>
            !trip.pois_candidates.some((tp) => tp.id === p.id)
        )
        if (newPoi && prev.includes(poiId)) {
          newSelected.push(newPoi.id)
        }
        return newSelected
      })
    }
    setRerollingId(null)
  }

  async function handleSaveSelection() {
    setIsSaving(true)
    const res = await fetch(`/api/trips/${trip.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "save_selection", selectedIds: localSelected }),
    })
    const updated = await res.json()
    onUpdate(updated)
    setIsSaving(false)
  }

  async function handleGenerateRoute() {
    await handleSaveSelection()
    setIsGenerating(true)
    const res = await fetch(`/api/trips/${trip.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "generate_route" }),
    })
    const updated = await res.json()
    onUpdate(updated)
    setIsGenerating(false)
  }

  const selectedCount = localSelected.length

  return (
    <div className="flex flex-col gap-4 h-full">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-foreground">
            Points of Interest
          </h2>
          <p className="text-sm text-muted-foreground">
            {selectedCount} of {trip.pois_candidates.length} selected
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={handleSaveSelection}
          disabled={isSaving}
          className="gap-1.5 bg-transparent"
        >
          <Save className="h-3.5 w-3.5" />
          {isSaving ? "Saving..." : "Save Selection"}
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto flex flex-col gap-2 pr-1">
        {trip.pois_candidates.map((poi) => (
          <POICard
            key={poi.id}
            poi={poi}
            isSelected={localSelected.includes(poi.id)}
            onToggle={togglePoi}
            onReroll={handleReroll}
            isRerolling={rerollingId === poi.id}
          />
        ))}
      </div>

      <Button
        size="lg"
        onClick={handleGenerateRoute}
        disabled={selectedCount === 0 || isGenerating}
        className="w-full gap-2 font-semibold"
      >
        <Route className="h-4 w-4" />
        {isGenerating ? "Optimizing route..." : "Generate Optimized Route"}
      </Button>
    </div>
  )
}
