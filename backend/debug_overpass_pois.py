from pprint import pprint

from app.services.trips import get_trip_by_id
from app.services.interest_mapping_osm import interests_to_overpass_filters
from app.services.overpass import build_overpass_query, run_overpass_query, OverpassError
from app.services.overpass_normalizer import normalize_overpass_elements
from app.services.scoring_final import score_pois, sort_and_limit


def main():
    # 👇 Pega aquí un trip_id que ya exista en Mongo (de /trip/create)
    trip_id = "1c1c34fe-fead-449a-8578-a334d0dea284"

    radius_m = 7000
    limit = 30

    print("1) Cargando viaje desde MongoDB...")
    trip = get_trip_by_id(trip_id)
    if not trip:
        raise RuntimeError(f"No existe trip_id={trip_id} en MongoDB")

    print("Trip OK:")
    pprint({k: trip[k] for k in ["trip_id", "destination", "lat", "lon", "days", "interests"] if k in trip})

    print("\n2) Generando filtros Overpass a partir de intereses...")
    interests = trip.get("interests", [])
    kv_filters, key_exists = interests_to_overpass_filters(interests)
    print(f"Interests: {interests}")
    print(f"kv_filters (n={len(kv_filters)}): {kv_filters[:10]}")
    print(f"key_exists (n={len(key_exists)}): {key_exists}")

    print("\n3) Construyendo query Overpass...")
    query = build_overpass_query(
        lat=trip["lat"],
        lon=trip["lon"],
        radius_m=radius_m,
        kv_filters=kv_filters,
        key_exists=key_exists,
        timeout_s=25,
    )
    print("Query (primeras 40 líneas aprox):")
    q_lines = query.splitlines()
    print("\n".join(q_lines[:40]))
    if len(q_lines) > 40:
        print("... (truncado) ...")

    print("\n4) Ejecutando Overpass...")
    try:
        data = run_overpass_query(query)
    except OverpassError as e:
        print("ERROR OverpassError:")
        print(e)
        return

    print("Overpass OK.")
    elements = data.get("elements", [])
    print(f"Elements recibidos: {len(elements)}")
    if elements:
        print("Ejemplo de elemento (1):")
        pprint(elements[0])

    print("\n5) Normalizando elementos -> POIs...")
    pois = normalize_overpass_elements(elements)
    print(f"POIs normalizados: {len(pois)}")
    if pois:
        print("Ejemplo de POI normalizado (1):")
        pprint(pois[0])

    print("\n6) Scoring + ordenación...")
    pois = score_pois(
        pois=pois,
        center_lat=trip["lat"],
        center_lon=trip["lon"],
        interests=interests,
        radius_m=radius_m,
    )
    top = sort_and_limit(pois, limit=limit)
    print(f"Top {min(limit, len(top))} POIs:")
    for p in top[:10]:
        print(
            f"- {p.get('name')} | final={p.get('final_score')} "
            f"(interest={p.get('interest_score')}, complete={p.get('completeness_score')}, dist_km={p.get('distance_km')})"
        )

    print("\n✅ Pipeline Overpass -> normalización -> scoring OK.")


if __name__ == "__main__":
    main()
