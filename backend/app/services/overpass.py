import requests
from typing import List, Tuple

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
]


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
    last_error = None

    for url in OVERPASS_URLS:
        try:
            r = requests.post(url, data=query.encode("utf-8"), timeout=90)
            if r.status_code == 200:
                return r.json()

            # 504/429 suelen ser sobrecarga
            last_error = f"{url} -> HTTP {r.status_code}: {r.text[:200]}"

        except requests.RequestException as e:
            last_error = f"{url} -> {e}"

    raise OverpassError(f"Overpass fallo en todos los servidores. Último error: {last_error}")