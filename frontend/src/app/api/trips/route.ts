import { NextResponse } from "next/server"
import { generateMockTrip } from "@/lib/mock-data"
import { saveTrip } from "@/lib/trip-store"

export async function POST(request: Request) {
  const body = await request.json()
  const { destination, days, interests } = body

  const id = crypto.randomUUID().slice(0, 8)
  const trip = generateMockTrip(id, destination, days, interests)

  saveTrip(trip)

  return NextResponse.json({ id: trip.id })
}
