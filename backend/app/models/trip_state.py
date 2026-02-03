from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional

from app.models.poi import POI


class TripStateResponse(BaseModel):
    trip_id: str
    trip: Dict[str, Any]

    pois_candidates: List[POI] = Field(default_factory=list)
    pois_selected: List[POI] = Field(default_factory=list)

    schedule: Optional[Dict[str, Any]] = None

    ui: Dict[str, Any]
