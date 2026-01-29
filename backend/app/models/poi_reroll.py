from pydantic import BaseModel, Field
from typing import Optional
from app.models.poi import POI


class POIRerollRequest(BaseModel):
    discard_id: str = Field(..., description="ID del POI a descartar, ej: osm:node/123")
    radius_m: int = 7000
    limit_candidates: int = 150
    apply: bool = False  # si true, reemplaza en pois_selected


class POIRerollResponse(BaseModel):
    trip_id: str
    discarded_id: str
    suggested_poi: POI
    excluded_count: int
    source: str  # "overpass"
