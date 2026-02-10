import type { TripState } from "./types"

const trips = new Map<string, TripState>()

export function saveTrip(trip: TripState) {
  trips.set(trip.id, trip)
}

export function getTrip(id: string): TripState | undefined {
  return trips.get(id)
}

export function updateTrip(id: string, updater: (trip: TripState) => TripState): TripState | undefined {
  const trip = trips.get(id)
  if (!trip) return undefined
  const updated = updater(trip)
  trips.set(id, updated)
  return updated
}
