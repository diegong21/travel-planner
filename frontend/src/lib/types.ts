export interface POI {
  id: string
  name: string
  description: string
  category: string
  lat: number
  lng: number
  rating: number
  estimatedTime: string
}

export interface ScheduleEntry {
  poi: POI
  order: number
  startTime: string
  endTime: string
}

export interface DaySchedule {
  day: number
  entries: ScheduleEntry[]
}

export interface TripUI {
  can_show_route: boolean
}

export interface TripState {
  id: string
  destination: string
  days: number
  interests: string[]
  pois_candidates: POI[]
  selected_poi_ids: string[]
  schedule: {
    by_day: DaySchedule[]
  }
  ui: TripUI
}

export interface TripFormData {
  destination: string
  days: number
  interests: string[]
}
