from fastapi import FastAPI, HTTPException
from app.db.mongo import db

from app.models.trip import TripCreateRequest, TripCreateResponse, TripResponse
from app.services.geocoding import geocode_destination, GeocodingError

from app.models.poi import POIListResponse
from app.services.trips import (
    create_trip_doc,
    save_trip,
    get_trip_by_id,
    get_trip_pois,
    save_trip_pois,
    save_trip_pois_selected,
    add_seen_ids,
    replace_selected_poi,
    set_trip_status,
    get_pois_cache,
    save_pois_cache,
    save_trip_schedule,
    get_trip_schedule,
)

from app.services.interest_mapping_osm import interests_to_overpass_filters
from app.services.overpass import build_overpass_query, run_overpass_query, OverpassError
from app.services.overpass_normalizer import normalize_overpass_elements
from app.services.scoring_final import score_pois, sort_and_limit
from app.models.poi_selection import POISelectionRequest, POISelectionResponse
from app.services.trips import get_trip_pois, save_trip_pois_all, save_trip_pois_selected
from app.models.poi_reroll import POIRerollRequest, POIRerollResponse
from app.services.trips import add_seen_ids, replace_selected_poi
from app.services.similarity import tags_to_set, jaccard
from app.services.clustering import cluster_pois_by_days
from app.services.schedule_optimizer import (
    reorder_days_by_proximity_to_center,
    optimize_routes_within_days,
    build_schedule_summary,
)
from app.models.trip_state import TripStateResponse
from fastapi.middleware.cors import CORSMiddleware


import logging
logging.basicConfig(level=logging.INFO)




app = FastAPI(title="Travel Planner TFM", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
    save_trip_pois_all(trip_id, pois)       # <-- nuevos "candidatos"
    save_trip_pois(trip_id, pois)           # <-- si quieres mantener compatibilidad actual
    set_trip_status(trip_id, "pois_loaded")

    return {
        "trip_id": trip_id,
        "destination": trip["destination"],
        "radius_m": radius_m,
        "pois": pois,
        "source": "overpass",
    }

@app.put("/trip/{trip_id}/pois", response_model=POISelectionResponse)
def put_trip_pois_selection(trip_id: str, payload: POISelectionRequest):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    doc = get_trip_pois(trip_id)
    if not doc or (not doc.get("pois") and not doc.get("pois_all")):
        # El usuario debe haber llamado antes a GET /pois
        raise HTTPException(
            status_code=409,
            detail="No hay POIs candidatos guardados. Llama primero a GET /trip/{trip_id}/pois",
        )

    # POIs candidatos: preferimos pois_all si existe; si no, usamos pois
    candidate_pois = doc.get("pois_all") or doc.get("pois") or []
    candidate_by_id = {p.get("id"): p for p in candidate_pois if p.get("id")}

    # Permitir añadir POIs manuales (opcional)
    if payload.added_pois:
        for p in payload.added_pois:
            candidate_by_id[p.id] = p.model_dump()

    # Validar selected_ids
    selected = []
    missing = []
    for pid in payload.selected_ids:
        if pid in candidate_by_id:
            selected.append(candidate_by_id[pid])
        else:
            missing.append(pid)

    if missing:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Hay IDs seleccionados que no existen en los POIs candidatos",
                "missing_ids": missing[:20],  # limitamos para no devolver una lista enorme
            },
        )

    # Asegurar que quedan guardados los candidatos (pois_all) para futuras ediciones
    if not doc.get("pois_all"):
        save_trip_pois_all(trip_id, candidate_pois)

    # Guardar selección final
    save_trip_pois_selected(trip_id, selected)
    set_trip_status(trip_id, "pois_selected")

    return {
        "trip_id": trip_id,
        "selected_count": len(selected),
        "pois": selected,
        "message": "Selección de POIs guardada correctamente",
    }


@app.post("/trip/{trip_id}/pois/reroll", response_model=POIRerollResponse)
def reroll_poi(trip_id: str, payload: POIRerollRequest):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    doc = get_trip_pois(trip_id)
    if not doc or (not doc.get("pois_all") and not doc.get("pois")):
        raise HTTPException(status_code=409, detail="No hay POIs candidatos. Llama primero a GET /trip/{trip_id}/pois")

    candidates = doc.get("pois_all") or doc.get("pois") or []
    selected = doc.get("pois_selected") or doc.get("pois") or []
    seen_ids = set(doc.get("seen_ids") or [])

    discard_id = payload.discard_id
    discard_poi = next((p for p in candidates if p.get("id") == discard_id), None) \
                  or next((p for p in selected if p.get("id") == discard_id), None)

    if not discard_poi:
        raise HTTPException(status_code=400, detail="discard_id no encontrado en candidatos/seleccionados")

    # --- 1) Construir conjunto de IDs a excluir (ya vistos/seleccionados/candidatos actuales) ---
    exclude_ids = set(seen_ids)
    exclude_ids.update([p.get("id") for p in candidates if p.get("id")])
    exclude_ids.update([p.get("id") for p in selected if p.get("id")])
    exclude_ids.add(discard_id)

    # --- 2) Consultar Overpass para un pool amplio de alternativas ---
    interests = trip.get("interests", [])
    kv_filters, key_exists = interests_to_overpass_filters(interests)

    query = build_overpass_query(
        lat=trip["lat"],
        lon=trip["lon"],
        radius_m=payload.radius_m,
        kv_filters=kv_filters,
        key_exists=key_exists,
        timeout_s=30,
    )

    try:
        data = run_overpass_query(query)
    except OverpassError as e:
        raise HTTPException(status_code=502, detail=str(e))

    pois = normalize_overpass_elements(data.get("elements", []))
    pois = score_pois(pois, trip["lat"], trip["lon"], interests, payload.radius_m)
    pois = sort_and_limit(pois, limit=max(payload.limit_candidates, 50))

    # --- 3) Filtrar "no repetir" ---
    filtered = [p for p in pois if p.get("id") and p["id"] not in exclude_ids]

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail="No se han encontrado POIs alternativos nuevos (prueba a ampliar radius_m)",
        )

    # --- 4) Elegir el más similar al descartado (Jaccard tags + score final) ---
    disc_set = tags_to_set(discard_poi.get("tags", {}))

    def reroll_rank(p):
        sim = jaccard(disc_set, tags_to_set(p.get("tags", {})))
        base = p.get("final_score", 0.0)
        return (0.7 * sim) + (0.3 * base)

    suggested = sorted(filtered, key=reroll_rank, reverse=True)[0]

    # --- 5) Persistir que ya se sugirió este POI (para no repetir) ---
    add_seen_ids(trip_id, [suggested["id"]])

    # (Opcional) Aplicar reemplazo automático en selección
    if payload.apply:
        replace_selected_poi(trip_id, discard_id, suggested)

    return {
        "trip_id": trip_id,
        "discarded_id": discard_id,
        "suggested_poi": suggested,
        "excluded_count": len(exclude_ids),
        "source": "overpass",
    }


@app.post("/trip/{trip_id}/schedule/cluster")
def cluster_schedule_endpoint(trip_id: str):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    doc = get_trip_pois(trip_id)
    if not doc:
        raise HTTPException(status_code=409, detail="No hay POIs guardados. Llama primero a /trip/{trip_id}/pois")

    # Preferimos la selección final si existe
    pois = doc.get("pois_selected") or doc.get("pois") or []
    if not pois:
        raise HTTPException(status_code=409, detail="No hay POIs para agrupar")

    days = int(trip.get("days", 1))
    clustered = cluster_pois_by_days(pois, days=days)

    # Construir estructura por días
    by_day = {str(d): [] for d in range(1, days + 1)}
    for p in clustered:
        by_day[str(p["day"])].append(p)

    schedule = {
        "trip_id": trip_id,
        "days": days,
        "by_day": by_day,
    }
    save_trip_schedule(trip_id, schedule)
    set_trip_status(trip_id, "clustered")

    return {
        "trip_id": trip_id,
        "days": days,
        "counts": {str(d): len(by_day[str(d)]) for d in range(1, days + 1)},
        "by_day": by_day,
        "source": "kmeans",
    }

@app.post("/trip/{trip_id}/schedule/optimize")
def optimize_schedule_endpoint(
    trip_id: str,
    algorithm: str = "nn",
    held_karp_threshold: int = 18,
    robustness_runs: int = 10,
    log_metrics: bool = True,
):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    schedule = get_trip_schedule(trip_id)
    if not schedule or not schedule.get("by_day"):
        raise HTTPException(status_code=409, detail="No hay schedule. Ejecuta primero /schedule/cluster")

    by_day = schedule["by_day"]

    # 1) Reordenar días para que el día 1 sea el más céntrico
    by_day = reorder_days_by_proximity_to_center(by_day, trip["lat"], trip["lon"])

    # 2) Optimizar orden de visita dentro de cada día (con algoritmo)
    by_day = optimize_routes_within_days(
        by_day,
        trip["lat"],
        trip["lon"],
        algorithm=algorithm,
        held_karp_threshold=held_karp_threshold,
        robustness_runs=robustness_runs,
        log_metrics=log_metrics,
    )

    # 3) Resumen (distancias por día)
    summary = build_schedule_summary(by_day, trip["lat"], trip["lon"])

    new_schedule = {
        "trip_id": trip_id,
        "days": schedule.get("days", trip.get("days", 1)),
        "by_day": by_day,
        "summary": summary,
        "optimized": True,
        "optimizer": {
            "algorithm": algorithm,
            "held_karp_threshold": held_karp_threshold,
            "robustness_runs": robustness_runs,
        },
    }

    save_trip_schedule(trip_id, new_schedule)
    set_trip_status(trip_id, "scheduled")

    return {
        "trip_id": trip_id,
        "days": new_schedule["days"],
        "by_day": by_day,
        "summary": summary,
        "optimized": True,
        "source": f"reorder+{algorithm}",
        "optimizer": new_schedule["optimizer"],
    }

@app.get("/trip/{trip_id}/state", response_model=TripStateResponse)
def get_trip_state(trip_id: str):
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Viaje no encontrado")

    pois_doc = get_trip_pois(trip_id) or {}
    schedule = get_trip_schedule(trip_id)

    # Candidatos: priorizamos pois_all si existe; si no, pois
    pois_candidates = pois_doc.get("pois_all") or pois_doc.get("pois") or []

    # Seleccionados: si existe pois_selected, si no (aún) vacío
    pois_selected = pois_doc.get("pois_selected") or []
    if not pois_selected and pois_doc.get("selection_locked"):
        # opcional si tienes un flag; si no, ignora
        pois_selected = pois_doc.get("pois") or []

    # UI flags para el frontend
    has_candidates = len(pois_candidates) > 0
    has_selected = len(pois_selected) > 0
    has_schedule = bool(schedule and schedule.get("by_day"))
    is_optimized = bool(schedule and schedule.get("optimized") is True)

    ui = {
        "has_candidates": has_candidates,
        "has_selected": has_selected,
        "has_schedule": has_schedule,
        "is_optimized": is_optimized,

        # botones / acciones
        "can_generate_pois": True,                 # siempre (GET /pois)
        "can_reroll": has_candidates,              # reroll requiere pool
        "can_save_selection": has_candidates,      # PUT /pois
        "can_cluster": has_selected,               # cluster tras seleccionar
        "can_optimize": has_schedule and not is_optimized,  # optimize tras cluster
        "can_show_route": is_optimized,            # mostrar rutas ya optimizadas
    }

    # Devuelve un trip "limpio" (sin _id)
    trip_public = {k: v for k, v in trip.items() if k != "_id"}

    return {
        "trip_id": trip_id,
        "trip": trip_public,
        "pois_candidates": pois_candidates,
        "pois_selected": pois_selected,
        "schedule": schedule,
        "ui": ui,
    }
