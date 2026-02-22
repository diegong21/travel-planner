from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any


class POI(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    tags: Dict[str, Any] = Field(default_factory=dict)

    # nuevo: identidad OSM desglosada (útil para depurar)
    osm_type: Optional[str] = None  # node|way|relation
    osm_id: Optional[str] = None

    # nuevo: intereses del usuario que han mapeado a este POI
    matched_interests: List[str] = Field(default_factory=list)

    # opcional pero muy útil para trazabilidad TFM
    matched_osm_filters: List[Dict[str, str]] = Field(default_factory=list)

    # ahora tags será "subset importante"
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

