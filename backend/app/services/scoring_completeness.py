# scoring_completeness.py
from __future__ import annotations

from typing import Dict, Any
import math

# Pesos: alineados con los tags que realmente tiene sentido guardar (whitelist).
# Ajustados para que:
# - Wikidata/Wikipedia/UNESCO/Heritage indiquen "notoriedad"
# - Website/opening_hours indiquen "utilidad"
COMPLETENESS_WEIGHTS: Dict[str, float] = {
    # utilidad / información práctica
    "opening_hours": 1.3,
    "website": 1.2,
    "contact:website": 1.2,
    "url": 1.0,
    "phone": 0.6,
    "contact:phone": 0.6,

    # info adicional útil (si la guardas)
    "addr:street": 0.4,
    "addr:housenumber": 0.2,
    "addr:city": 0.2,
    "addr:postcode": 0.2,
}

# Señales de "importancia/notoriedad".
# No las metemos en completeness para no sesgarlo demasiado.
IMPORTANCE_WEIGHTS: Dict[str, float] = {
    "wikidata": 2.0,
    "wikipedia": 2.0,
    "heritage": 1.5,
    "ref:whc": 2.0,  # UNESCO World Heritage (cuando aparece)
}

# Algunos valores de tags que suelen asociarse a POIs turísticos relevantes.
# Esto no es una "verdad absoluta", pero funciona como proxy práctico.
IMPORTANT_TYPE_BONUS = {
    ("tourism", "museum"): 1.0,
    ("tourism", "attraction"): 0.8,
    ("tourism", "gallery"): 0.7,
    ("historic", "*"): 0.8,     # cualquier historic=*
}


def _has_value(tags: Dict[str, Any], key: str) -> bool:
    v = tags.get(key)
    if v is None:
        return False
    if isinstance(v, str):
        return v.strip() != ""
    return True


def _saturating(score: float, scale: float) -> float:
    """
    Convierte un score >=0 a [0..1] con rendimientos decrecientes.
    scale controla cuán rápido se acerca a 1.
    """
    if score <= 0:
        return 0.0
    return 1.0 - math.exp(-score / max(scale, 1e-9))


def completeness_score(tags: Dict[str, Any]) -> float:
    """
    Score [0..1] de "completitud/riqueza" del POI:
    premia que el POI tenga info práctica y verificable.
    No pretende medir notoriedad.
    """
    if not tags:
        return 0.0

    s = 0.0
    for k, w in COMPLETENESS_WEIGHTS.items():
        if _has_value(tags, k):
            s += w

    # Saturación: con ~3-4 puntos ya es bastante "completo"
    return max(0.0, min(1.0, _saturating(s, scale=3.5)))


def importance_score(tags: Dict[str, Any]) -> float:
    """
    Score [0..1] de "notoriedad/importancia" del POI:
    usa proxies enciclopédicos/patrimoniales y tipos turísticos/históricos.
    """
    if not tags:
        return 0.0

    s = 0.0

    # Señales fuertes
    for k, w in IMPORTANCE_WEIGHTS.items():
        if _has_value(tags, k):
            s += w

    # Bonus por tipo (proxy de relevancia turística)
    for (k, v), bonus in IMPORTANT_TYPE_BONUS.items():
        if v == "*":
            if _has_value(tags, k):
                s += bonus
        else:
            if tags.get(k) == v:
                s += bonus

    # Saturación: con ~3 puntos ya es "bastante importante"
    return max(0.0, min(1.0, _saturating(s, scale=3.0)))


def quality_score(tags: Dict[str, Any], w_complete: float = 0.6, w_important: float = 0.4) -> float:
    """
    Score [0..1] combinado (opcional).
    Útil si quieres un único indicador de "calidad del POI" para el final_score.
    """
    c = completeness_score(tags)
    i = importance_score(tags)
    return max(0.0, min(1.0, w_complete * c + w_important * i))