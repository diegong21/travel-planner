"use client"

import React from "react"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { InterestTags } from "@/components/interest-tags"
import { AVAILABLE_INTERESTS } from "@/lib/mock-data"
import { MapPin, Calendar, Compass } from "lucide-react"

export function TripForm() {
  const router = useRouter()
  const [destination, setDestination] = useState("")
  const [days, setDays] = useState(3)
  const [interests, setInterests] = useState<string[]>([])
  const [isLoading, setIsLoading] = useState(false)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!destination.trim()) return

    setIsLoading(true)

    const res = await fetch("/api/trips", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ destination, days, interests }),
    })
    const data = await res.json()

    router.push(`/trip/${data.id}`)
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <Label htmlFor="destination" className="text-sm font-medium text-foreground">
          <span className="flex items-center gap-2">
            <MapPin className="h-4 w-4 text-primary" />
            Destination
          </span>
        </Label>
        <Input
          id="destination"
          type="text"
          placeholder="Barcelona, Tokyo, New York..."
          value={destination}
          onChange={(e) => setDestination(e.target.value)}
          required
          className="h-12 bg-card text-foreground"
        />
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="days" className="text-sm font-medium text-foreground">
          <span className="flex items-center gap-2">
            <Calendar className="h-4 w-4 text-primary" />
            Number of Days
          </span>
        </Label>
        <Input
          id="days"
          type="number"
          min={1}
          max={14}
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          required
          className="h-12 bg-card text-foreground"
        />
      </div>

      <div className="flex flex-col gap-2">
        <Label className="text-sm font-medium text-foreground">
          <span className="flex items-center gap-2">
            <Compass className="h-4 w-4 text-primary" />
            Interests
          </span>
        </Label>
        <InterestTags
          available={AVAILABLE_INTERESTS}
          selected={interests}
          onChange={setInterests}
        />
      </div>

      <Button
        type="submit"
        size="lg"
        disabled={!destination.trim() || isLoading}
        className="h-12 mt-2 text-base font-semibold"
      >
        {isLoading ? "Generating trip..." : "Generate Trip"}
      </Button>
    </form>
  )
}
