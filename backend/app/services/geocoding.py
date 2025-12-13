import requests


class GeocodingError(Exception):
    pass


def geocode_destination(destination: str) -> tuple[float, float]:
    """
    Geocodifica un texto (destino) usando Nominatim (OpenStreetMap).
    Devuelve (lat, lon).
    """
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": destination,
        "format": "json",
        "limit": 1,
    }
    headers = {
        # Nominatim recomienda identificar el cliente con un User-Agent claro
        "User-Agent": "travel-planner-tfm/0.1 (contact: diego.ng421@gmail.com)"
    }

    r = requests.get(url, params=params, headers=headers, timeout=15)
    r.raise_for_status()
    data = r.json()

    if not data:
        raise GeocodingError(f"No se encontraron coordenadas para: {destination}")

    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    return lat, lon
