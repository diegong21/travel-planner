from typing import Dict


# Campos típicos que indican un POI "bien descrito" en OSM
WEIGHTS = {
    "wikidata": 3.0,
    "wikipedia": 3.0,
    "website": 1.5,
    "opening_hours": 1.0,
    "phone": 0.5,
    "contact:phone": 0.5,
    "contact:website": 1.0,
    "email": 0.5,
    "contact:email": 0.5,
    "addr:street": 0.5,
    "addr:housenumber": 0.3,
    "description": 0.8,
    "image": 0.8,
}


def completeness_score(tags: Dict[str, str]) -> float:
    """
    Score [0..1] en base a la completitud del POI.
    """
    if not tags:
        return 0.0

    score = 0.0
    max_score = sum(WEIGHTS.values())

    for k, w in WEIGHTS.items():
        if k in tags and tags.get(k):
            score += w

    # Normalización 0..1
    return min(score / max_score, 1.0)
