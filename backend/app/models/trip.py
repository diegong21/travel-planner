from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class TripCreateRequest(BaseModel):
    destination: str = Field(..., min_length=2, description="Destino en texto, ej. 'Madrid, España'")
    days: int = Field(..., ge=1, le=30, description="Número de días del viaje")
    interests: List[str] = Field(default_factory=list, description="Lista de intereses (arte, naturaleza, etc.)")


class TripCreateResponse(BaseModel):
    trip_id: str
    destination: str
    lat: float
    lon: float
    days: int
    interests: List[str]


class TripResponse(BaseModel):
    trip_id: str
    destination: str
    lat: float
    lon: float
    days: int
    interests: List[str]
    status: str
    created_at: datetime
    updated_at: datetime
