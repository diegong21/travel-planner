import { apiFetch } from "./api";

export type TripCreateRequest = {
  destination: string;
  days: number;
  interests: string[];
};

export type TripCreateResponse = {
  trip_id: string;
  destination: string;
  lat: number;
  lon: number;
  days: number;
  interests: string[];
};

export function createTrip(payload: TripCreateRequest) {
  return apiFetch<TripCreateResponse>("/trip/create", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
