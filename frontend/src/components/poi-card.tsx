"use client"

import { Checkbox } from "@/components/ui/checkbox"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import type { POI } from "@/lib/types"
import { RefreshCw, Star, Clock } from "lucide-react"

interface POICardProps {
  poi: POI
  isSelected: boolean
  onToggle: (id: string) => void
  onReroll: (id: string) => void
  isRerolling: boolean
}

export function POICard({
  poi,
  isSelected,
  onToggle,
  onReroll,
  isRerolling,
}: POICardProps) {
  return (
    <div className="flex items-start gap-3 p-4 rounded-lg border border-border bg-card transition-all hover:border-primary/30">
      <Checkbox
        checked={isSelected}
        onCheckedChange={() => onToggle(poi.id)}
        aria-label={`Select ${poi.name}`}
        className="mt-0.5"
      />

      <div className="flex-1 min-w-0 flex flex-col gap-1">
        <div className="flex items-center gap-2">
          <h3 className="font-semibold text-sm text-foreground truncate">
            {poi.name}
          </h3>
          <Badge variant="secondary" className="text-xs shrink-0">
            {poi.category}
          </Badge>
        </div>
        <p className="text-xs text-muted-foreground line-clamp-2">
          {poi.description}
        </p>
        <div className="flex items-center gap-3 mt-1">
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <Star className="h-3 w-3 text-chart-3" />
            {poi.rating}
          </span>
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="h-3 w-3" />
            {poi.estimatedTime}
          </span>
        </div>
      </div>

      <Button
        variant="ghost"
        size="icon"
        onClick={() => onReroll(poi.id)}
        disabled={isRerolling}
        className="shrink-0 h-8 w-8 text-muted-foreground hover:text-primary"
        aria-label={`Reroll ${poi.name}`}
      >
        <RefreshCw className={`h-4 w-4 ${isRerolling ? "animate-spin" : ""}`} />
      </Button>
    </div>
  )
}
