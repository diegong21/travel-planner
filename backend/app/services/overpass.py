import requests
from typing import List, Tuple

OVERPASS_URL = "https://overpass-api.de/api/interpreter"


class OverpassError(Exception):
    pass


def build_overpass_query(lat: float, lon: float, radius_m: int,
                         kv_filters: List[Tuple[str, str]],
                         key_exists: List[str],
                         timeout_s: int = 25) -> str:
    """
    Construye una consulta Overpass QL que busca:
      - node/way/relation con tags específicos key=value
      - node/way/relation donde exista la key (key=*)
    dentro de un radio alrededor de (lat, lon).
    """
    parts = []
    # key=value
    for k, v in kv_filters:
        parts.append(f'node["{k}"="{v}"](around:{radius_m},{lat},{lon});')
        parts.append(f'way["{k}"="{v}"](around:{radius_m},{lat},{lon});')
        parts.append(f'relation["{k}"="{v}"](around:{radius_m},{lat},{lon});')

    # key=*
    for k in key_exists:
        parts.append(f'node["{k}"](around:{radius_m},{lat},{lon});')
        parts.append(f'way["{k}"](around:{radius_m},{lat},{lon});')
        parts.append(f'relation["{k}"](around:{radius_m},{lat},{lon});')

    union_block = "\n  ".join(parts) if parts else f'node["tourism"](around:{radius_m},{lat},{lon});'

    query = f"""
[out:json][timeout:{timeout_s}];
(
  {union_block}
);
out center tags;
"""
    return query.strip()


def run_overpass_query(query: str) -> dict:
    try:
        r = requests.post(OVERPASS_URL, data=query.encode("utf-8"), timeout=60)
        if r.status_code != 200:
            raise OverpassError(f"Overpass HTTP {r.status_code}: {r.text[:200]}")
        return r.json()
    except requests.RequestException as e:
        raise OverpassError(f"Error de red consultando Overpass: {e}")
