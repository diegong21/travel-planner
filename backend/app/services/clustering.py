from typing import List, Dict, Any
from sklearn.cluster import KMeans


def cluster_pois_by_days(pois: List[Dict[str, Any]], days: int, random_state: int = 42) -> List[Dict[str, Any]]:
    """
    Asigna a cada POI un 'day' en [1..days] usando clustering KMeans por lat/lon.
    Devuelve la lista de POIs con campo extra 'day' y 'cluster'.
    """
    if days <= 0:
        raise ValueError("days debe ser >= 1")

    n = len(pois)
    if n == 0:
        return []

    k = min(days, n)  # no puedes tener más clusters que puntos

    X = [[p["lat"], p["lon"]] for p in pois]
    km = KMeans(n_clusters=k, n_init="auto", random_state=random_state)
    labels = km.fit_predict(X)

    # Convertimos labels 0..k-1 a días 1..days.
    # Si days > k, algunos días quedarán sin POIs, lo cual es aceptable.
    for p, lab in zip(pois, labels):
        p["cluster"] = int(lab)
        p["day"] = int(lab) + 1

    return pois
