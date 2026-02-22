from typing import Dict, List, Any

from app.services.scoring_geo import haversine_km, normalize_distance_plateau
from app.services.scoring_interest import build_interest_tagsets, interest_match_score
from app.services.scoring_completeness import completeness_score, importance_score


# Pesos (ajustables)
# Recomendación: interés manda, calidad refina, distancia suaviza
W_INTEREST = 0.25
W_COMPLETENESS = 0.20
W_IMPORTANCE = 0.45
W_DISTANCE = 0.10

# Para evitar sesgo al centro: meseta donde no penalizamos (km)
DIST_PLATEAU_KM = 2.0


def score_pois(
    pois: List[Dict[str, Any]],
    center_lat: float,
    center_lon: float,
    interests: List[str],
    radius_m: int,
) -> List[Dict[str, Any]]:
    """
    Añade campos de scoring a cada POI:
      - distance_km
      - distance_score
      - interest_score
      - completeness_score
      - importance_score
      - final_score
    Devuelve la lista con esos campos añadidos (in-place).
    """
    max_dist_km = max(radius_m / 1000.0, 0.1)

    # Precomputamos sets de matching para eficiencia
    kv_filters, key_exists = build_interest_tagsets(interests)

    for p in pois:
        lat, lon = p["lat"], p["lon"]
        tags = p.get("tags", {}) or {}

        # --- Distancia ---
        dist_km = haversine_km(center_lat, center_lon, lat, lon)
        d_score = normalize_distance_plateau(dist_km, max_dist_km, plateau_km=DIST_PLATEAU_KM)

        # --- Interés (usa matched_interests si existe, fallback a tags) ---
        i_score = interest_match_score(
            tags=tags,
            interests=interests,
            matched_interests=p.get("matched_interests"),
            kv_filters=kv_filters,
            key_exists=key_exists,
        )

        # --- Calidad: completitud + importancia ---
        c_score = completeness_score(tags)
        imp_score = importance_score(tags)

        # --- Score final ---
        final = (
            W_INTEREST * i_score
            + W_COMPLETENESS * c_score
            + W_IMPORTANCE * imp_score
            + W_DISTANCE * d_score
        )

        # Guardamos redondeado para UI/DB
        p["distance_km"] = round(dist_km, 3)
        p["distance_score"] = round(d_score, 4)
        p["interest_score"] = round(i_score, 4)
        p["completeness_score"] = round(c_score, 4)
        p["importance_score"] = round(imp_score, 4)
        p["final_score"] = round(final, 4)

    return pois


def sort_and_limit(pois: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    return sorted(pois, key=lambda x: x.get("final_score", 0.0), reverse=True)[:limit]