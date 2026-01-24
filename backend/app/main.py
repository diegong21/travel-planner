from fastapi import FastAPI, HTTPException
from app.db.mongo import db

from app.models.trip import TripCreateRequest, TripCreateResponse, TripResponse
from app.services.geocoding import geocode_destination, GeocodingError
from app.services.trips import create_trip_doc, save_trip, get_trip_by_id

from app.models.poi import POIListResponse
from app.services.trips import (
    get_trip_by_id,
    get_trip_pois,
    save_trip_pois,
    set_trip_status,
    get_pois_cache,
    save_pois_cache,
)
from app.services.interest_mapping_osm import interests_to_overpass_filters
from app.services.opentripmap import get_pois_radius, OpenTripMapError
from app.services.poi_processing import normalize_pois, rank_and_limit
from app.services.overpass import build_overpass_query, run_overpass_query, OverpassError
from app.services.overpass_normalizer import normalize_overpass_elements
from app.services.scoring_final import score_pois, sort_and_limit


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
    # 0) Validar viaje
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    # 1) Si ya existen POIs asociados al viaje, devolverlos (persistencia)
    existing = get_trip_pois(trip_id)
    if existing and existing.get("pois"):
        return {
            "trip_id": trip_id,
            "destination": trip["destination"],
            "radius_m": radius_m,
            "pois": existing["pois"],
            "source": "trip_store",
        }

    # 2) Construir cache_key a partir de coords + radius + intereses
    interests = trip.get("interests", [])
    kv_filters, key_exists = interests_to_overpass_filters(interests)

    # Para cache_key, usamos una firma estable:
    interests_key = "_".join(sorted([i.strip().lower().replace(" ", "_") for i in interests])) or "none"
    cache_key = f"{round(trip['lat'],4)}_{round(trip['lon'],4)}_{radius_m}_{interests_key}"

    cached = get_pois_cache(cache_key)
    if cached and cached.get("pois"):
        # Asociar al viaje para próximas llamadas
        save_trip_pois(trip_id, cached["pois"])
        set_trip_status(trip_id, "pois_loaded")
        return {
            "trip_id": trip_id,
            "destination": trip["destination"],
            "radius_m": radius_m,
            "pois": cached["pois"],
            "source": "cache",
        }

    # 3) Overpass: construir query y ejecutar
    query = build_overpass_query(
        lat=trip["lat"],
        lon=trip["lon"],
        radius_m=radius_m,
        kv_filters=kv_filters,
        key_exists=key_exists,
    )

    try:
        data = run_overpass_query(query)
    except OverpassError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception:
        raise HTTPException(status_code=502, detail="Error consultando Overpass")

    # 4) Normalizar + scoring + ordenar
    elements = data.get("elements", [])
    pois = normalize_overpass_elements(elements)

    # Si Overpass devuelve poco, seguimos devolviendo lo que haya (no es error)
    pois = score_pois(
        pois=pois,
        center_lat=trip["lat"],
        center_lon=trip["lon"],
        interests=interests,
        radius_m=radius_m,
    )

    pois = sort_and_limit(pois, limit=limit)

    # 5) Guardar cache + asociar al viaje
    save_pois_cache(cache_key, {"pois": pois})
    save_trip_pois(trip_id, pois)
    set_trip_status(trip_id, "pois_loaded")

    return {
        "trip_id": trip_id,
        "destination": trip["destination"],
        "radius_m": radius_m,
        "pois": pois,
        "source": "overpass",
    }
