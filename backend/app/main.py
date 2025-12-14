from fastapi import FastAPI, HTTPException
from app.db.mongo import db

from app.models.trip import TripCreateRequest, TripCreateResponse, TripResponse
from app.services.geocoding import geocode_destination, GeocodingError
from app.services.trips import create_trip_doc, save_trip, get_trip_by_id

app = FastAPI(title="Travel Planner TFM", version="0.1.0")


@app.get("/health")
def health():
    db.command("ping")
    return {"status": "ok", "mongo": "ok"}


@app.post("/trip/create", response_model=TripCreateResponse)
def create_trip(payload: TripCreateRequest):
    # 1) Geocodificar
    try:
        lat, lon = geocode_destination(payload.destination)
    except GeocodingError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=502, detail="Error al geocodificar el destino")

    # 2) Construir documento y guardar
    doc = create_trip_doc(
        destination=payload.destination,
        lat=lat,
        lon=lon,
        days=payload.days,
        interests=payload.interests,
    )
    save_trip(doc)

    # 3) Respuesta
    return TripCreateResponse(
        trip_id=doc["trip_id"],
        destination=doc["destination"],
        lat=doc["lat"],
        lon=doc["lon"],
        days=doc["days"],
        interests=doc["interests"],
    )

@app.get("/trip/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: str):
    trip = get_trip_by_id(trip_id)

    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    return trip