import math


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Distancia aproximada (km) entre dos puntos en la Tierra.
    """
    r = 6371.0  # radio medio Tierra (km)
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def normalize_inverse_distance(dist_km: float, max_dist_km: float) -> float:
    """
    Convierte distancia a score [0..1], donde 1 es más cerca.
    Si dist>=max => 0.
    """
    if max_dist_km <= 0:
        return 1.0
    x = min(max(dist_km / max_dist_km, 0.0), 1.0)
    return 1.0 - x
