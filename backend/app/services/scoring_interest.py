from typing import Dict, List, Tuple, Any, Set
import math

from app.services.interest_mapping_osm import interests_to_overpass_filters, normalize_interests


def build_interest_tagsets(interests: List[str]) -> tuple[Set[Tuple[str, str]], Set[str]]:
    """
    Devuelve:
      - kv_filters: set[(key,value)]
      - key_exists: set[key] donde basta con que exista (k=*)
    """
    kv_filters, key_exists = interests_to_overpass_filters(interests)
    return set(kv_filters), set(key_exists)


def interest_match_score(
    tags: Dict[str, Any],
    interests: List[str],
    matched_interests: List[str] | None = None,
    kv_filters: Set[Tuple[str, str]] | None = None,
    key_exists: Set[str] | None = None,
) -> float:
    """
    Score [0..1] de relevancia por interés.

    Prioridad:
      1) Si existe matched_interests (calculado en normalizer), usamos cobertura de intereses.
      2) Fallback: coincidencias por tags (key=value y key=*)
    """
    interests_norm = normalize_interests(interests)
    if not interests_norm:
        return 0.0

    # 1) Principal: cobertura de intereses
    if matched_interests is not None:
        mi = set(normalize_interests(matched_interests))
        # cobertura: cuantos intereses del usuario cubre este POI
        coverage = len(mi.intersection(set(interests_norm))) / len(set(interests_norm))
        # suavizamos un poco para distinguir mejor (opcional)
        return max(0.0, min(1.0, coverage))

    # 2) Fallback: matching por tags
    if not tags:
        return 0.0

    if kv_filters is None or key_exists is None:
        kv_filters, key_exists = build_interest_tagsets(interests_norm)

    matches = 0
    # key=value
    for k, v in kv_filters:
        if tags.get(k) == v:
            matches += 1
    # key=*
    for k in key_exists:
        if k in tags and tags.get(k):
            matches += 1

    # Convertimos matches a [0..1] con saturación suave para más resolución
    # Con ~3 aciertos ya está "bien"; más aciertos suma poco.
    score = 1.0 - math.exp(-matches / 2.5)
    return max(0.0, min(1.0, score))