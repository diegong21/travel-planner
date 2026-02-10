import type { POI, TripState } from "./types"

const MOCK_POIS: POI[] = [
  {
    id: "poi-1",
    name: "Sagrada Familia",
    description: "Iconic basilica designed by Antoni Gaudi, under construction since 1882.",
    category: "Architecture",
    lat: 41.4036,
    lng: 2.1744,
    rating: 4.8,
    estimatedTime: "2h",
  },
  {
    id: "poi-2",
    name: "Park Guell",
    description: "Public park with gardens and architectural elements by Gaudi.",
    category: "Parks",
    lat: 41.4145,
    lng: 2.1527,
    rating: 4.6,
    estimatedTime: "1.5h",
  },
  {
    id: "poi-3",
    name: "La Boqueria",
    description: "Famous public market with fresh produce and local delicacies.",
    category: "Food",
    lat: 41.3816,
    lng: 2.1719,
    rating: 4.5,
    estimatedTime: "1h",
  },
  {
    id: "poi-4",
    name: "Casa Batllo",
    description: "Stunning modernist building redesigned by Gaudi in 1904.",
    category: "Architecture",
    lat: 41.3916,
    lng: 2.165,
    rating: 4.7,
    estimatedTime: "1.5h",
  },
  {
    id: "poi-5",
    name: "Barceloneta Beach",
    description: "Popular sandy beach in the heart of the city.",
    category: "Nature",
    lat: 41.3784,
    lng: 2.1925,
    rating: 4.3,
    estimatedTime: "2h",
  },
  {
    id: "poi-6",
    name: "Gothic Quarter",
    description: "Historic neighborhood with medieval streets and plazas.",
    category: "History",
    lat: 41.3833,
    lng: 2.1761,
    rating: 4.6,
    estimatedTime: "2h",
  },
  {
    id: "poi-7",
    name: "Montjuic Castle",
    description: "17th-century military fortress with panoramic city views.",
    category: "History",
    lat: 41.3633,
    lng: 2.1658,
    rating: 4.4,
    estimatedTime: "1.5h",
  },
  {
    id: "poi-8",
    name: "Camp Nou",
    description: "Legendary football stadium, home of FC Barcelona.",
    category: "Sports",
    lat: 41.3809,
    lng: 2.1228,
    rating: 4.5,
    estimatedTime: "2h",
  },
]

export function generateMockTrip(
  id: string,
  destination: string,
  days: number,
  interests: string[]
): TripState {
  const shuffled = [...MOCK_POIS].sort(() => Math.random() - 0.5)
  const candidates = shuffled.slice(0, Math.min(6, shuffled.length))

  return {
    id,
    destination,
    days,
    interests,
    pois_candidates: candidates,
    selected_poi_ids: candidates.map((p) => p.id),
    schedule: { by_day: [] },
    ui: { can_show_route: false },
  }
}

export function generateMockSchedule(
  pois: POI[],
  days: number
): { by_day: { day: number; entries: { poi: POI; order: number; startTime: string; endTime: string }[] }[] } {
  const selected = [...pois]
  const perDay = Math.ceil(selected.length / days)
  const byDay = []

  for (let d = 1; d <= days; d++) {
    const dayPois = selected.splice(0, perDay)
    const entries = dayPois.map((poi, i) => {
      const startHour = 9 + i * 2
      return {
        poi,
        order: i + 1,
        startTime: `${startHour.toString().padStart(2, "0")}:00`,
        endTime: `${(startHour + 1).toString().padStart(2, "0")}:30`,
      }
    })
    byDay.push({ day: d, entries })
  }

  return { by_day: byDay }
}

export function rerollPOI(currentPoi: POI): POI {
  const alternatives = MOCK_POIS.filter((p) => p.id !== currentPoi.id)
  return alternatives[Math.floor(Math.random() * alternatives.length)]
}

export const AVAILABLE_INTERESTS = [
  "Architecture",
  "Food",
  "History",
  "Nature",
  "Art",
  "Nightlife",
  "Sports",
  "Shopping",
  "Photography",
  "Music",
]
