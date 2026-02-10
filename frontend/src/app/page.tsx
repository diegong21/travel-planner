import { TripForm } from "@/components/trip-form"
import { Compass } from "lucide-react"

export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-6">
      <div className="w-full max-w-lg flex flex-col gap-8">
        <div className="flex flex-col gap-3 text-center">
          <div className="flex items-center justify-center gap-3">
            <div className="flex items-center justify-center h-10 w-10 rounded-lg bg-primary">
              <Compass className="h-5 w-5 text-primary-foreground" />
            </div>
            <h1 className="text-3xl font-bold tracking-tight text-foreground font-serif">
              Voyager
            </h1>
          </div>
          <p className="text-muted-foreground text-balance">
            Plan your perfect trip with AI-powered itinerary generation and
            smart route optimization.
          </p>
        </div>

        <div className="bg-card rounded-xl border border-border p-6 shadow-sm">
          <TripForm />
        </div>
      </div>
    </main>
  )
}
