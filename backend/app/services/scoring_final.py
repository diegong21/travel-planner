from typing import Dict, List, Any
from app.services.scoring_geo import haversine_km, normalize_inverse_distance
from app.services.scoring_interest import build_interest_tagset, interest_match_score
from app.services.scoring_completeness import completeness_score


def score_pois(pois: List[Dict[str, Any]], center_lat: float, center_lon: float,
              interests: List[str], radius_m: int) -> List[Dict[str, Any]]:
    """
    Añade campos de scoring a cada POI:
      - distance_km
      - distance_score
      - interest_score
      - completeness_score
      - final_score
    Devuelve la lista con esos campos añadidos.
    """
    max_dist_km = max(radius_m / 1000.0, 0.1)
    interest_kv = build_interest_tagset(interests)

    for p in pois:
        lat, lon = p["lat"], p["lon"]
        tags = p.get("tags", {})

        dist_km = haversine_km(center_lat, center_lon, lat, lon)
        d_score = normalize_inverse_distance(dist_km, max_dist_km)
        i_score = interest_match_score(tags, interest_kv)
        c_score = completeness_score(tags)

        # Ponderación (ajustable):
        # - Relevancia a intereses (0.5)
        # - Completitud del POI (0.3)
        # - Cercanía (0.2)
        final = 0.5 * i_score + 0.3 * c_score + 0.2 * d_score

        p["distance_km"] = round(dist_km, 3)
        p["distance_score"] = round(d_score, 4)
        p["interest_score"] = round(i_score, 4)
        p["completeness_score"] = round(c_score, 4)
        p["final_score"] = round(final, 4)

    return pois


def sort_and_limit(pois: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    return sorted(pois, key=lambda x: x.get("final_score", 0), reverse=True)[:limit]
