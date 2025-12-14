def normalize_pois(raw_pois: list[dict]) -> list[dict]:
    """
    Convierte respuesta de OpenTripMap (radius) a una lista limpia.
    """
    normalized = []
    for p in raw_pois:
        name = (p.get("name") or "").strip()
        if not name:
            continue

        point = p.get("point") or {}
        lat = point.get("lat")
        lon = point.get("lon")
        if lat is None or lon is None:
            continue

        kinds = (p.get("kinds") or "")
        kinds_list = [k.strip() for k in kinds.split(",") if k.strip()]

        normalized.append({
            "xid": p.get("xid"),
            "name": name,
            "lat": float(lat),
            "lon": float(lon),
            "kinds": kinds_list,
            "rate": p.get("rate"),
        })

    # eliminar duplicados por xid
    seen = set()
    dedup = []
    for p in normalized:
        xid = p.get("xid")
        if not xid or xid in seen:
            continue
        seen.add(xid)
        dedup.append(p)

    return dedup


def rank_and_limit(pois: list[dict], limit: int = 60) -> list[dict]:
    """
    Ordena POIs por 'rate' (si existe) y deja un número máximo.
    """
    def score(p):
        r = p.get("rate")
        return -int(r) if r is not None else 999  # menor mejor por el signo negativo

    pois_sorted = sorted(pois, key=score)
    return pois_sorted[:limit]
