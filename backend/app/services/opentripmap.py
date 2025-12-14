import os
import requests
from dotenv import load_dotenv

load_dotenv()

OTM_API_KEY = os.getenv("OPENTRIPMAP_API_KEY", "")
BASE_URL = "https://api.opentripmap.com/0.1/en/places"


class OpenTripMapError(Exception):
    pass


def _require_key():
    if not OTM_API_KEY or OTM_API_KEY == "RELLENAR_MAS_TARDE":
        raise OpenTripMapError("Falta OPENTRIPMAP_API_KEY en el archivo .env")


def get_pois_radius(lat: float, lon: float, radius_m: int, kinds: str, limit: int = 200) -> list[dict]:
    """
    Devuelve lista de POIs (resumen) desde OpenTripMap /places/radius
    """
    _require_key()

    url = f"{BASE_URL}/radius"
    params = {
        "radius": radius_m,
        "lon": lon,
        "lat": lat,
        "kinds": kinds,
        "limit": limit,
        "apikey": OTM_API_KEY,
        "format": "json",
    }

    r = requests.get(url, params=params, timeout=20)
    if r.status_code != 200:
        raise OpenTripMapError(f"Error OpenTripMap: {r.status_code} - {r.text}")

    return r.json()
