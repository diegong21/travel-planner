import { TripClient } from "@/components/trip-client"

export default async function TripPage({
  params,
}: {
  params: Promise<{ tripId: string }>
}) {
  const { tripId } = await params

  return <TripClient tripId={tripId} />
}
