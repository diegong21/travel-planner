from typing import List, Dict, Any


def normalize_overpass_elements(elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Convier elementos Overpass (node/way/relation)
    en POIs normalizados del sistema.
    """
    pois: List[Dict[str, Any]] = []

    for el in elements:
        el_type = el.get("type")
        el_id = el.get("id")
        tags = el.get("tags", {})

        name = tags.get("name")
        if not name:
            # Sin nombre no es útil para un itinerario
            continue

        # Obtener lat/lon
        if el_type == "node":
            lat = el.get("lat")
            lon = el.get("lon")
        else:
            center = el.get("center") or {}
            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        poi = {
            "id": f"osm:{el_type}/{el_id}",
            "name": name,
            "lat": float(lat),
            "lon": float(lon),
            "tags": tags,
        }

        pois.append(poi)

    # Deduplicar por id
    unique = {}
    for p in pois:
        unique[p["id"]] = p

    return list(unique.values())
