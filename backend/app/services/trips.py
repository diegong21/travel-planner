from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4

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
