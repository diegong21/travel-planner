INTEREST_TO_KINDS = {
    "arte": "museums,galleries,architecture,monuments",
    "naturaleza": "natural,parks,gardens,view_points",
    "gastronomia": "foods,restaurants,cafes,fast_food",
    "ocio": "amusements,nightclubs,theatres,cinemas",
    "historia": "historic,archaeology,monuments",
}

def interests_to_kinds(interests: list[str]) -> str:
    """
    Convierte lista de intereses a una cadena 'kinds' para OpenTripMap.
    Si no hay intereses o no se reconocen, devuelve una selección amplia.
    """
    kinds_set = set()
    for i in interests:
        k = INTEREST_TO_KINDS.get(i.strip().lower())
        if k:
            for part in k.split(","):
                kinds_set.add(part.strip())

    if not kinds_set:
        # fallback: categorías generales
        kinds_set = {"interesting_places"}

    return ",".join(sorted(kinds_set))
