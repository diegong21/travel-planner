import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Compass,
  ArrowLeft,
  BarChart3,
  Clock,
  MapPin,
  Wallet,
} from "lucide-react"

export default async function DashboardPage({
  params,
}: {
  params: Promise<{ tripId: string }>
}) {
  const { tripId } = await params

  return (
    <div className="min-h-screen flex flex-col">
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
            <span className="text-sm font-semibold text-foreground">Dashboard</span>
          </div>
          <Link href={`/trip/${tripId}`}>
            <Button variant="outline" size="sm" className="gap-1.5 bg-transparent">
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Trip
            </Button>
          </Link>
        </div>
      </header>

      <main className="flex-1 p-4 lg:p-8">
        <div className="max-w-5xl mx-auto flex flex-col gap-6">
          <div>
            <h1 className="text-2xl font-bold text-foreground">Trip Dashboard</h1>
            <p className="text-sm text-muted-foreground mt-1">
              Analytics and insights for your trip plan.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Total Distance
                </CardTitle>
                <MapPin className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">--</div>
                <p className="text-xs text-muted-foreground mt-1">
                  Coming soon
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Total Time
                </CardTitle>
                <Clock className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">--</div>
                <p className="text-xs text-muted-foreground mt-1">
                  Coming soon
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Budget Estimate
                </CardTitle>
                <Wallet className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">--</div>
                <p className="text-xs text-muted-foreground mt-1">
                  Coming soon
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Optimization Score
                </CardTitle>
                <BarChart3 className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">--</div>
                <p className="text-xs text-muted-foreground mt-1">
                  Coming soon
                </p>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle className="text-foreground">Trip Overview</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-center h-48 rounded-lg border border-dashed border-border bg-muted/30">
                <p className="text-sm text-muted-foreground">
                  Charts and analytics will appear here once the trip is finalized.
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
