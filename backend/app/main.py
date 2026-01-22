from fastapi import FastAPI, HTTPException
from app.db.mongo import db

from app.models.trip import TripCreateRequest, TripCreateResponse, TripResponse
from app.services.geocoding import geocode_destination, GeocodingError
from app.services.trips import create_trip_doc, save_trip, get_trip_by_id

from app.models.poi import POIListResponse
from app.services.trips import get_trip_pois, save_trip_pois, set_trip_status, get_pois_cache, save_pois_cache
from app.services.interest_mapping_osm import interests_to_overpass_filters
from app.services.opentripmap import get_pois_radius, OpenTripMapError
from app.services.poi_processing import normalize_pois, rank_and_limit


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

@app.get("/trip/{trip_id}/pois", response_model=POIListResponse)
def get_trip_pois_endpoint(trip_id: str, radius_m: int = 7000, limit: int = 60):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    # 1) Si ya hay POIs asociados al viaje, devolverlos (más adelante serán editables)
    existing = get_trip_pois(trip_id)
    if existing and "pois" in existing and existing["pois"]:
        return {
            "trip_id": trip_id,
            "destination": trip["destination"],
            "radius_m": radius_m,
            "pois": existing["pois"],
            "source": "trip_store",
        }

    # 2) Construir cache_key (destino/intereses/radio)
    kinds = interests_to_kinds(trip.get("interests", []))
    cache_key = f"{round(trip['lat'],4)}_{round(trip['lon'],4)}_{radius_m}_{kinds}"

    cached = get_pois_cache(cache_key)
    if cached and "pois" in cached:
        # Guardar también asociado al viaje
        save_trip_pois(trip_id, cached["pois"])
        set_trip_status(trip_id, "pois_loaded")
        return {
            "trip_id": trip_id,
            "destination": trip["destination"],
            "radius_m": radius_m,
            "pois": cached["pois"],
            "source": "cache",
        }

    # 3) Llamada a OpenTripMap
    try:
        raw = get_pois_radius(trip["lat"], trip["lon"], radius_m=radius_m, kinds=kinds, limit=200)
    except OpenTripMapError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception:
        raise HTTPException(status_code=502, detail="Error consultando OpenTripMap")

    # 4) Normalizar + rank + limitar
    pois = normalize_pois(raw)
    pois = rank_and_limit(pois, limit=limit)

    # 5) Guardar cache y asociar al viaje
    save_pois_cache(cache_key, {"pois": pois})
    save_trip_pois(trip_id, pois)
    set_trip_status(trip_id, "pois_loaded")

    return {
        "trip_id": trip_id,
        "destination": trip["destination"],
        "radius_m": radius_m,
        "pois": pois,
        "source": "api",
    }
