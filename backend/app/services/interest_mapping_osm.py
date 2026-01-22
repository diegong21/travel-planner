# Cada interés se traduce a una lista de filtros (key/value) de OSM.

INTEREST_TO_TAGS = {
    # 1) Arte 
    "arte": [
        ("tourism", "museum"),      # Tag: tourism=museum (OSM Wiki)
        ("tourism", "gallery"),     # Tag: tourism=gallery
        ("amenity", "arts_centre"), # Tag: amenity=arts_centre
        ("tourism", "attraction"),  # Tag: tourism=attraction
    ],

    # 2) Naturaleza
    "naturaleza": [
        ("leisure", "park"),        # leisure=park
        ("boundary", "national_park"),
        ("natural", "wood"),
        ("natural", "beach"),
        ("natural", "water"),
    ],

    # 3) Historia
    "historia": [
        ("historic", "monument"),
        ("historic", "memorial"),
        ("historic", "castle"),
        ("historic", "archaeological_site"),
        # Nota: heritage=* existe, pero no siempre es fácil de usar sin valores concretos
    ],

    # 4) Ocio 
    "ocio": [
        ("amenity", "cinema"),
        ("amenity", "theatre"),
        ("leisure", "bowling_alley"),
        ("leisure", "amusement_arcade"),
        ("tourism", "theme_park"),
    ],

    # 5) Gastronomía
    "gastronomia": [
        ("amenity", "restaurant"),
        ("amenity", "cafe"),
        ("amenity", "bar"),
        ("amenity", "fast_food"),
        ("amenity", "food_court"),
    ],

    # 6) Arquitectura (aproximación práctica con tags comunes)
    "arquitectura": [
        ("building", "cathedral"),
        ("building", "church"),
        ("building", "palace"),
        # Nota: building=historic no es un tag estándar universal (depende de uso local),
        # por eso priorizamos valores comunes de building=*.
    ],

    # 7) Compras
    "compras": [
        ("amenity", "marketplace"),
        ("shop", "mall"),
        ("shop", "department_store"),
        # Para shop=* genérico lo haremos con un filtro especial (ver más abajo)
    ],

    # 8) Familia
    "familia": [
        ("tourism", "zoo"),
        ("tourism", "aquarium"),
        ("leisure", "playground"),
        ("leisure", "water_park"),
        ("tourism", "theme_park"),
    ],

    # 9) Miradores y paisajes
    "miradores": [
        ("tourism", "viewpoint"),   # Tag tourism=viewpoint
        ("natural", "peak"),
        ("natural", "cliff"),
        ("man_made", "observation_tower"),
    ],

    # 10) Vida nocturna
    "vida_nocturna": [
        ("amenity", "nightclub"),
        ("amenity", "pub"),
        ("amenity", "bar"),
        ("amenity", "casino"),
    ],
}

# Intereses que requieren filtros "existenciales" (key presente) además de key=value.
# Ejemplo: shop=* significa "cualquier shop", no un valor concreto.
INTEREST_TO_KEY_EXISTS = {
    "compras": ["shop"],  # shop=* (cualquier valor)
}


def normalize_interests(interests: list[str]) -> list[str]:
    return [i.strip().lower().replace(" ", "_") for i in interests if i and i.strip()]


def interests_to_overpass_filters(interests: list[str]) -> tuple[list[tuple[str, str]], list[str]]:
    """
    Devuelve:
      - lista de (key, value) para filtros key=value
      - lista de keys para filtros key existe (key=*)
    """
    interests_norm = normalize_interests(interests)
    kv_filters: list[tuple[str, str]] = []
    key_exists: list[str] = []

    for i in interests_norm:
        kv_filters.extend(INTEREST_TO_TAGS.get(i, []))
        key_exists.extend(INTEREST_TO_KEY_EXISTS.get(i, []))

    # dedup manteniendo orden
    seen_kv = set()
    kv_out = []
    for k, v in kv_filters:
        if (k, v) in seen_kv:
            continue
        seen_kv.add((k, v))
        kv_out.append((k, v))

    key_out = []
    seen_k = set()
    for k in key_exists:
        if k in seen_k:
            continue
        seen_k.add(k)
        key_out.append(k)

    return kv_out, key_out
