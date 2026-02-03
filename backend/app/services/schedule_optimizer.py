from typing import Dict, List, Any, Tuple
from math import inf

from app.services.scoring_geo import haversine_km


def _centroid(pois: List[Dict[str, Any]]) -> Tuple[float, float]:
    if not pois:
        return (0.0, 0.0)
    lat = sum(p["lat"] for p in pois) / len(pois)
    lon = sum(p["lon"] for p in pois) / len(pois)
    return (lat, lon)


def reorder_days_by_proximity_to_center(by_day: Dict[str, List[Dict[str, Any]]],
                                       center_lat: float,
                                       center_lon: float) -> Dict[str, List[Dict[str, Any]]]:
    """
    Reordena los días (clusters) por cercanía al centro del destino.
    Devuelve un nuevo dict by_day con claves "1","2",... ya reordenadas.
    """
    # Convertimos a lista: (old_day_key, pois, dist)
    day_info = []
    for day_key, pois in by_day.items():
        if not pois:
            # días vacíos al final
            day_info.append((day_key, pois, inf))
            continue
        c_lat, c_lon = _centroid(pois)
        d = haversine_km(center_lat, center_lon, c_lat, c_lon)
        day_info.append((day_key, pois, d))

    # Ordenar por distancia (vacíos al final por inf)
    day_info.sort(key=lambda x: x[2])

    # Reasignar a días 1..N (strings)
    new_by_day: Dict[str, List[Dict[str, Any]]] = {}
    for i, (_, pois, _) in enumerate(day_info, start=1):
        new_by_day[str(i)] = pois
        # actualizar campo day dentro de cada POI
        for p in pois:
            p["day"] = i

    return new_by_day


def nearest_neighbor_route(pois: List[Dict[str, Any]],
                           start_lat: float,
                           start_lon: float) -> List[Dict[str, Any]]:
    """
    Ordena POIs con heurística nearest neighbor comenzando desde (start_lat, start_lon).
    Devuelve la lista ordenada.
    """
    if len(pois) <= 2:
        return pois

    remaining = pois[:]
    route = []

    cur_lat, cur_lon = start_lat, start_lon

    while remaining:
        best_i = None
        best_d = inf
        for i, p in enumerate(remaining):
            d = haversine_km(cur_lat, cur_lon, p["lat"], p["lon"])
            if d < best_d:
                best_d = d
                best_i = i

        nxt = remaining.pop(best_i)
        route.append(nxt)
        cur_lat, cur_lon = nxt["lat"], nxt["lon"]

    return route


def optimize_routes_within_days(by_day: Dict[str, List[Dict[str, Any]]],
                                center_lat: float,
                                center_lon: float) -> Dict[str, List[Dict[str, Any]]]:
    """
    Aplica orden de visita dentro de cada día.
    Además añade 'visit_order' a cada POI.
    """
    optimized: Dict[str, List[Dict[str, Any]]] = {}

    for day_key, pois in by_day.items():
        ordered = nearest_neighbor_route(pois, center_lat, center_lon)
        for idx, p in enumerate(ordered, start=1):
            p["visit_order"] = idx
        optimized[day_key] = ordered

    return optimized


def build_schedule_summary(by_day: Dict[str, List[Dict[str, Any]]],
                           center_lat: float,
                           center_lon: float) -> Dict[str, Any]:
    """
    Resumen con distancias aproximadas por día (útil para dashboard).
    """
    day_dist = {}
    for day_key, pois in by_day.items():
        if not pois:
            day_dist[day_key] = 0.0
            continue

        total = 0.0
        cur_lat, cur_lon = center_lat, center_lon
        for p in pois:
            total += haversine_km(cur_lat, cur_lon, p["lat"], p["lon"])
            cur_lat, cur_lon = p["lat"], p["lon"]
        day_dist[day_key] = round(total, 3)

    return {"distance_km_by_day": day_dist}
