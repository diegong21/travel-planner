from typing import List, Dict, Any, Optional

from .interest_mapping_osm import (
    normalize_interests,
    INTEREST_TO_TAGS,
    INTEREST_TO_KEY_EXISTS,
)

# Guarda solo los tags útiles (y los que afectan a intereses/scoring)
IMPORTANT_OSM_TAGS = {
    # Clasificación principal + keys usadas por intereses
    "tourism", "amenity", "leisure", "historic", "natural", "shop",
    "sport", "craft", "man_made", "waterway", "building",

    # Info útil para UI
    "cuisine", "opening_hours",
    "website", "url", "phone",
    "contact:website", "contact:phone",

    # IDs/Enlaces útiles
    "wikipedia", "wikidata",
}

def _extract_important_tags(tags: Dict[str, Any]) -> Dict[str, Any]:
    """Guarda solo los tags que realmente aportan valor."""
    out = {}
    for k, v in tags.items():
        if k in IMPORTANT_OSM_TAGS:
            out[k] = v
    return out

def _match_interests(
    tags: Dict[str, Any],
    requested_interests: List[str],
) -> tuple[List[str], List[Dict[str, str]]]:
    """
    Devuelve:
      - matched_interests: lista de intereses del usuario que encajan con el POI
      - matched_osm_filters: evidencia del match (opcional, para trazabilidad TFM)
    """
    matched = []
    evidence: List[Dict[str, str]] = []

    for interest in requested_interests:
        hit = False

        # key=value
        for k, v in INTEREST_TO_TAGS.get(interest, []):
            if tags.get(k) == v:
                hit = True
                evidence.append({"interest": interest, "key": k, "value": v})

        # key=*
        for k in INTEREST_TO_KEY_EXISTS.get(interest, []):
            if k in tags:
                hit = True
                evidence.append({"interest": interest, "key": k, "value": "*"})

        if hit:
            matched.append(interest)

    return matched, evidence

def normalize_overpass_elements(
    elements: List[Dict[str, Any]],
    requested_interests: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Convierte elementos Overpass (node/way/relation) en POIs normalizados.
    Añade:
      - osm_type, osm_id
      - matched_interests, matched_osm_filters
    Y filtra tags a un subset importante.
    """
    pois: List[Dict[str, Any]] = []

    interests_norm: List[str] = []
    if requested_interests:
        interests_norm = normalize_interests(requested_interests)

    for el in elements:
        el_type = el.get("type")
        el_id = el.get("id")
        tags = el.get("tags", {}) or {}

        name = tags.get("name")
        if not name:
            continue

        # lat/lon
        if el_type == "node":
            lat = el.get("lat")
            lon = el.get("lon")
        else:
            center = el.get("center") or {}
            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        matched_interests: List[str] = []
        matched_osm_filters: List[Dict[str, str]] = []
        if interests_norm:
            matched_interests, matched_osm_filters = _match_interests(tags, interests_norm)

        poi = {
            "id": f"osm:{el_type}/{el_id}",
            "osm_type": el_type,
            "osm_id": str(el_id),
            "name": name,
            "lat": float(lat),
            "lon": float(lon),

            # NUEVO
            "matched_interests": matched_interests,
            "matched_osm_filters": matched_osm_filters,

            # tags filtrados (esto hará que en Mongo ya no veas 40 'name:xx')
            "tags": _extract_important_tags(tags),
        }

        pois.append(poi)

    # dedupe
    unique = {p["id"]: p for p in pois}
    return list(unique.values())