from typing import Dict, Any, Set, Tuple


def tags_to_set(tags: Dict[str, Any]) -> Set[Tuple[str, str]]:
    """
    Convierte tags a un set de (k,v) (solo strings) para comparar.
    """
    out = set()
    for k, v in (tags or {}).items():
        if isinstance(v, str):
            out.add((k, v))
    return out


def jaccard(a: Set[Tuple[str, str]], b: Set[Tuple[str, str]]) -> float:
    if not a and not b:
        return 0.0
    inter = len(a.intersection(b))
    union = len(a.union(b))
    return inter / union if union else 0.0
