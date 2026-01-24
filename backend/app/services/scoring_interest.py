from typing import Dict, List, Tuple

from app.services.interest_mapping_osm import interests_to_overpass_filters, normalize_interests


def build_interest_tagset(interests: List[str]) -> set[Tuple[str, str]]:
    """
    Conjunto de tags (key,value) que definen los intereses del usuario.
    """
    kv_filters, _ = interests_to_overpass_filters(interests)
    return set(kv_filters)


def interest_match_score(tags: Dict[str, str], interest_kv: set[Tuple[str, str]]) -> float:
    """
    Score [0..1] en base al nº de coincidencias de (key,value) del POI
    con el set de intereses.

    - 0 si no coincide nada
    - 1 si coincide al menos X coincidencias (capado)
    """
    if not tags or not interest_kv:
        return 0.0

    matches = 0
    for k, v in interest_kv:
        if tags.get(k) == v:
            matches += 1

    # Capamos a 3 para que no se dispare el score
    capped = min(matches, 3)
    return capped / 3.0
