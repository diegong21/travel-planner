import math


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Distancia aproximada (km) entre dos puntos en la Tierra.
    """
    r = 6371.0  # radio medio Tierra (km)
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def normalize_distance_plateau(dist_km: float, max_dist_km: float, plateau_km: float = 2.0) -> float:
    """
    Score [0..1] con meseta:
      - dist <= plateau_km => 1.0 (no penaliza)
      - dist -> max_dist_km => cae suavemente hasta 0.0
    """
    if max_dist_km <= 0:
        return 1.0

    # Clamp
    d = max(0.0, dist_km)
    m = max_dist_km

    # Plateau no puede ser mayor que el máximo
    p = min(max(0.0, plateau_km), m)

    if d <= p:
        return 1.0
    if d >= m:
        return 0.0

    # Normalizamos tramo [p..m] a [0..1]
    x = (d - p) / (m - p)

    # Caída cuadrática: al inicio penaliza poco, al final mucho
    score = 1.0 - (x * x)
    return max(0.0, min(1.0, score))