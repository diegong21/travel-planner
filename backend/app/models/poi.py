from pydantic import BaseModel, Field
from typing import List, Optional


class POI(BaseModel):
    xid: str = Field(..., description="Identificador del POI en OpenTripMap")
    name: str
    lat: float
    lon: float
    kinds: List[str] = Field(default_factory=list)
    rate: Optional[int] = None  # OpenTripMap suele devolver rate (0..3), puede variar
    category: Optional[str] = None  # categoría principal según intereses (opcional)


class POIListResponse(BaseModel):
    trip_id: str
    destination: str
    radius_m: int
    pois: List[POI]
    source: str  # "cache" o "api"
