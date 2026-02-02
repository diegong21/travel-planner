from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4
from typing import Optional
from pymongo.collection import Collection
from app.db.mongo import db


def create_trip_doc(destination: str, lat: float, lon: float, days: int, interests: list[str]) -> Dict[str, Any]:
    trip_id = str(uuid4())
    now = datetime.now(timezone.utc)

    doc = {
        "trip_id": trip_id,
        "destination": destination,
        "lat": lat,
        "lon": lon,
        "days": days,
        "interests": interests,
        "status": "created",  # futuro: "pois_selected", "optimized", etc.
        "created_at": now,
        "updated_at": now,
    }
    return doc


def save_trip(doc: Dict[str, Any]) -> None:
    db["trips"].insert_one(doc)


def get_trip_by_id(trip_id: str) -> Optional[dict]:
    return db["trips"].find_one({"trip_id": trip_id}, {"_id": 0})

def set_trip_status(trip_id: str, status: str) -> None:
    db["trips"].update_one(
        {"trip_id": trip_id},
        {"$set": {"status": status, "updated_at": datetime.now(timezone.utc)}},
    )


def get_pois_cache(cache_key: str) -> Optional[dict]:
    return db["pois_cache"].find_one({"cache_key": cache_key}, {"_id": 0})


def save_pois_cache(cache_key: str, payload: dict) -> None:
    payload["cache_key"] = cache_key
    payload["cached_at"] = datetime.now(timezone.utc)
    db["pois_cache"].replace_one({"cache_key": cache_key}, payload, upsert=True)


def save_trip_pois(trip_id: str, pois: list[dict]) -> None:
    doc = {
        "trip_id": trip_id,
        "pois": pois,
        "updated_at": datetime.now(timezone.utc),
    }
    db["trip_pois"].replace_one({"trip_id": trip_id}, doc, upsert=True)


def get_trip_pois(trip_id: str) -> Optional[dict]:
    return db["trip_pois"].find_one({"trip_id": trip_id}, {"_id": 0})

def save_trip_pois_all(trip_id: str, pois: list[dict]) -> None:
    db["trip_pois"].update_one(
        {"trip_id": trip_id},
        {"$set": {"pois_all": pois, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


def save_trip_pois_selected(trip_id: str, pois_selected: list[dict]) -> None:
    """
    Guarda la selección final.
    Por compatibilidad, también guardamos 'pois' = pois_selected
    para que el resto del flujo use el campo estándar 'pois'.
    """
    db["trip_pois"].update_one(
        {"trip_id": trip_id},
        {"$set": {"pois_selected": pois_selected, "pois": pois_selected, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )

def add_seen_ids(trip_id: str, ids: list[str]) -> None:
    db["trip_pois"].update_one(
        {"trip_id": trip_id},
        {"$addToSet": {"seen_ids": {"$each": ids}}},
        upsert=True,
    )

def replace_selected_poi(trip_id: str, discard_id: str, new_poi: dict) -> None:
    doc = db["trip_pois"].find_one({"trip_id": trip_id}, {"_id": 0}) or {}
    selected = doc.get("pois_selected") or doc.get("pois") or []
    # reemplazar si existe
    replaced = False
    for i, p in enumerate(selected):
        if p.get("id") == discard_id:
            selected[i] = new_poi
            replaced = True
            break
    if not replaced:
        selected.append(new_poi)

    db["trip_pois"].update_one(
        {"trip_id": trip_id},
        {"$set": {"pois_selected": selected, "pois": selected}},
        upsert=True,
    )

def save_trip_schedule(trip_id: str, schedule: dict) -> None:
    db["trip_schedule"].update_one(
        {"trip_id": trip_id},
        {"$set": {**schedule, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


def get_trip_schedule(trip_id: str) -> dict | None:
    return db["trip_schedule"].find_one({"trip_id": trip_id}, {"_id": 0})
