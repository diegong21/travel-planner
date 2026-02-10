import { NextResponse } from "next/server"
import { getTrip, updateTrip } from "@/lib/trip-store"
import { generateMockSchedule, rerollPOI } from "@/lib/mock-data"

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ tripId: string }> }
) {
  const { tripId } = await params
  const trip = getTrip(tripId)
  if (!trip) {
    return NextResponse.json({ error: "Trip not found" }, { status: 404 })
  }
  return NextResponse.json(trip)
}

export async function PATCH(
  request: Request,
  { params }: { params: Promise<{ tripId: string }> }
) {
  const { tripId } = await params
  const body = await request.json()
  const { action, poiId, selectedIds } = body

  if (action === "reroll") {
    const trip = updateTrip(tripId, (t) => {
      const idx = t.pois_candidates.findIndex((p) => p.id === poiId)
      if (idx === -1) return t
      const newPoi = rerollPOI(t.pois_candidates[idx])
      const newCandidates = [...t.pois_candidates]
      newCandidates[idx] = newPoi
      return {
        ...t,
        pois_candidates: newCandidates,
        selected_poi_ids: t.selected_poi_ids.map((id) =>
          id === poiId ? newPoi.id : id
        ),
      }
    })
    return NextResponse.json(trip)
  }

  if (action === "save_selection") {
    const trip = updateTrip(tripId, (t) => ({
      ...t,
      selected_poi_ids: selectedIds,
    }))
    return NextResponse.json(trip)
  }

  if (action === "generate_route") {
    const trip = updateTrip(tripId, (t) => {
      const selectedPois = t.pois_candidates.filter((p) =>
        t.selected_poi_ids.includes(p.id)
      )
      const schedule = generateMockSchedule(selectedPois, t.days)
      return {
        ...t,
        schedule,
        ui: { can_show_route: true },
      }
    })
    return NextResponse.json(trip)
  }

  if (action === "back_to_selection") {
    const trip = updateTrip(tripId, (t) => ({
      ...t,
      ui: { can_show_route: false },
    }))
    return NextResponse.json(trip)
  }

  return NextResponse.json({ error: "Unknown action" }, { status: 400 })
}
