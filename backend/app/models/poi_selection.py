from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.poi import POI


class POISelectionRequest(BaseModel):
    selected_ids: List[str] = Field(..., description="IDs de POIs seleccionados (ej: osm:node/123)")
    # opcional: permitir añadir POIs manuales no presentes en la lista original
    added_pois: Optional[List[POI]] = None


class POISelectionResponse(BaseModel):
    trip_id: str
    selected_count: int
    pois: List[POI]
    message: str
