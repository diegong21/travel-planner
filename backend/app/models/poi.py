from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any


class POI(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    tags: Dict[str, Any] = Field(default_factory=dict)

    # campos de scoring (opcionales)
    distance_km: Optional[float] = None
    distance_score: Optional[float] = None
    interest_score: Optional[float] = None
    completeness_score: Optional[float] = None
    final_score: Optional[float] = None


class POIListResponse(BaseModel):
    trip_id: str
    destination: str
    radius_m: int
    pois: List[POI]
    source: str  # "trip_store" | "cache" | "overpass"

