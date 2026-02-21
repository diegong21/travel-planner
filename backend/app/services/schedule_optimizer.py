from typing import Dict, List, Any, Tuple, Optional
from math import inf
import time
import random
import logging

from app.services.scoring_geo import haversine_km

logger = logging.getLogger("schedule_optimizer")

def _centroid(pois: List[Dict[str, Any]]) -> Tuple[float, float]:
    if not pois:
        return (0.0, 0.0)
    lat = sum(p["lat"] for p in pois) / len(pois)
    lon = sum(p["lon"] for p in pois) / len(pois)
    return (lat, lon)


def reorder_days_by_proximity_to_center(by_day: Dict[str, List[Dict[str, Any]]],
                                       center_lat: float,
                                       center_lon: float) -> Dict[str, List[Dict[str, Any]]]:
    """
    Reordena los días (clusters) por cercanía al centro del destino.
    Devuelve un nuevo dict by_day con claves "1","2",... ya reordenadas.
    """
    # Convertimos a lista: (old_day_key, pois, dist)
    day_info = []
    for day_key, pois in by_day.items():
        if not pois:
            # días vacíos al final
            day_info.append((day_key, pois, inf))
            continue
        c_lat, c_lon = _centroid(pois)
        d = haversine_km(center_lat, center_lon, c_lat, c_lon)
        day_info.append((day_key, pois, d))

    # Ordenar por distancia (vacíos al final por inf)
    day_info.sort(key=lambda x: x[2])

    # Reasignar a días 1..N (strings)
    new_by_day: Dict[str, List[Dict[str, Any]]] = {}
    for i, (_, pois, _) in enumerate(day_info, start=1):
        new_by_day[str(i)] = pois
        # actualizar campo day dentro de cada POI
        for p in pois:
            p["day"] = i

    return new_by_day


# -----------------------------
# Distancias / utilidades
# -----------------------------
def _route_distance_km(route: List[Dict[str, Any]], start_lat: float, start_lon: float) -> float:
    """Distancia de ruta ABIERTA: start -> p1 -> p2 -> ... (sin retorno al start)."""
    if not route:
        return 0.0
    total = 0.0
    cur_lat, cur_lon = start_lat, start_lon
    for p in route:
        total += haversine_km(cur_lat, cur_lon, p["lat"], p["lon"])
        cur_lat, cur_lon = p["lat"], p["lon"]
    return total


def _build_distance_matrix_km(pois: List[Dict[str, Any]], start_lat: float, start_lon: float) -> List[List[float]]:
    """
    Matriz (n+1)x(n+1) donde 0 es el 'start' (center_lat/lon) y 1..n son los POIs.
    """
    pts = [{"lat": start_lat, "lon": start_lon}] + pois
    n = len(pts)
    D = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            D[i][j] = haversine_km(pts[i]["lat"], pts[i]["lon"], pts[j]["lat"], pts[j]["lon"])
    return D



# -----------------------------
# Algoritmos
# -----------------------------
def nearest_neighbor_route(pois: List[Dict[str, Any]],
                           start_lat: float,
                           start_lon: float,
                           seed: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    NN con desempates pseudo-aleatorios (para robustez).
    """
    if len(pois) <= 2:
        return pois

    rng = random.Random(seed)
    remaining = pois[:]
    route = []
    cur_lat, cur_lon = start_lat, start_lon

    while remaining:
        # encontrar distancia mínima
        best_d = inf
        candidates_idx = []
        for i, p in enumerate(remaining):
            d = haversine_km(cur_lat, cur_lon, p["lat"], p["lon"])
            if d < best_d - 1e-12:
                best_d = d
                candidates_idx = [i]
            elif abs(d - best_d) <= 1e-12:
                candidates_idx.append(i)

        # desempate aleatorio si hay empates (importante para medir robustez)
        best_i = rng.choice(candidates_idx)
        nxt = remaining.pop(best_i)
        route.append(nxt)
        cur_lat, cur_lon = nxt["lat"], nxt["lon"]

    return route


def two_opt_open_route(route: List[Dict[str, Any]], start_lat: float, start_lon: float) -> List[Dict[str, Any]]:
    """
    2-opt para ruta ABIERTA con start fijo externo.
    Optimiza segmentos entre POIs, considerando el edge start->first.
    """
    if len(route) < 4:
        return route

    improved = True
    best = route[:]
    best_dist = _route_distance_km(best, start_lat, start_lon)

    def dist_at(i: int, j: int) -> float:
        return haversine_km(i_lat[i], i_lon[i], i_lat[j], i_lon[j])

    while improved:
        improved = False

        # construimos lista de puntos incluyendo start como índice 0
        pts = [{"lat": start_lat, "lon": start_lon}] + best
        i_lat = [p["lat"] for p in pts]
        i_lon = [p["lon"] for p in pts]
        n = len(pts)  # = len(best)+1

        # i y k son índices en pts; NO permitimos mover el start (0)
        for i in range(1, n - 2):
            for k in range(i + 1, n - 1):
                # edges actuales: (i-1,i) y (k,k+1)
                a, b = i - 1, i
                c, d = k, k + 1

                delta = (dist_at(a, c) + dist_at(b, d)) - (dist_at(a, b) + dist_at(c, d))
                if delta < -1e-9:
                    # aplicar reversión del segmento [i..k] en best (ojo: best index = pts index -1)
                    new_route = best[:]
                    new_route[i - 1:k] = reversed(new_route[i - 1:k])
                    new_dist = _route_distance_km(new_route, start_lat, start_lon)
                    if new_dist < best_dist - 1e-9:
                        best = new_route
                        best_dist = new_dist
                        improved = True
                        break
            if improved:
                break

    return best

def nn_two_opt(pois: List[Dict[str, Any]], start_lat: float, start_lon: float, seed: Optional[int] = None) -> List[Dict[str, Any]]:
    route = nearest_neighbor_route(pois, start_lat, start_lon, seed=seed)
    return two_opt_open_route(route, start_lat, start_lon)


def held_karp_open_path(pois: List[Dict[str, Any]], start_lat: float, start_lon: float) -> Tuple[List[Dict[str, Any]], float]:
    """
    Held-Karp exacto para RUTA ABIERTA:
      start(0) -> ... -> end  (end libre)
    Devuelve (route_pois, optimal_cost_km).
    Complejidad ~ O(n^2 2^n) con n=len(pois). Usar solo para n pequeño.
    """
    n_pois = len(pois)
    if n_pois == 0:
        return ([], 0.0)
    if n_pois == 1:
        return (pois[:], _route_distance_km(pois, start_lat, start_lon))

    D = _build_distance_matrix_km(pois, start_lat, start_lon)
    n = n_pois + 1  # incluye start

    # DP[mask][j] = coste mínimo desde start(0) visitando subconjunto mask (sobre nodos 1..n-1) y terminando en j
    # mask es bitmask sobre POIs (1..n-1) -> usamos bits 0..n_pois-1
    size = 1 << n_pois
    DP = [dict() for _ in range(size)]
    parent = [dict() for _ in range(size)]

    # inicialización: visitar solo j
    for j in range(1, n):
        m = 1 << (j - 1)
        DP[m][j] = D[0][j]
        parent[m][j] = 0

    for mask in range(size):
        for j, cost in DP[mask].items():
            # intentar añadir un nodo k no visitado
            for k in range(1, n):
                bit = 1 << (k - 1)
                if mask & bit:
                    continue
                nm = mask | bit
                nc = cost + D[j][k]
                prev = DP[nm].get(k, inf)
                if nc < prev:
                    DP[nm][k] = nc
                    parent[nm][k] = j

    full = size - 1
    # ruta abierta: elegimos el mejor final j
    best_end = min(DP[full], key=lambda j: DP[full][j])
    best_cost = DP[full][best_end]

    # reconstrucción
    route_idx = []
    mask = full
    j = best_end
    while True:
        route_idx.append(j)
        pj = parent[mask][j]
        if pj == 0:
            break
        # quitar bit de j
        mask = mask & ~(1 << (j - 1))
        j = pj
    route_idx.reverse()  # ahora es [first, ..., end] con índices en 1..n-1

    route = [pois[i - 1] for i in route_idx]
    return route, best_cost


def optimize_day_route(
    pois: List[Dict[str, Any]],
    center_lat: float,
    center_lon: float,
    algorithm: str = "nn",
    held_karp_threshold: int = 18,
    robustness_runs: int = 10,
    base_seed: int = 42,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Devuelve (ordered_pois, metrics_dict)
    """
    t0 = time.perf_counter()

    algo = algorithm.lower().strip()
    n = len(pois)

    # --- Robustez: corremos múltiples seeds para heurísticos y medimos dispersión ---
    def run_heuristic_once(seed: int) -> Tuple[List[Dict[str, Any]], float]:
        if algo == "nn":
            r = nearest_neighbor_route(pois, center_lat, center_lon, seed=seed)
        elif algo == "nn_2opt":
            r = nn_two_opt(pois, center_lat, center_lon, seed=seed)
        elif algo == "hybrid":
            if n <= held_karp_threshold:
                r, _ = held_karp_open_path(pois, center_lat, center_lon)
            else:
                r = nn_two_opt(pois, center_lat, center_lon, seed=seed)
        elif algo == "held_karp":
            r, _ = held_karp_open_path(pois, center_lat, center_lon)
        else:
            raise ValueError(f"Algoritmo no soportado: {algorithm}")

        return r, _route_distance_km(r, center_lat, center_lon)

    # Si es Held-Karp puro, no tiene sentido random restarts (determinista)
    runs = 1 if algo == "held_karp" else max(1, int(robustness_runs))
    distances = []
    best_route = None
    best_dist = inf

    for i in range(runs):
        seed = base_seed + i
        r, d = run_heuristic_once(seed)
        distances.append(d)
        if d < best_dist:
            best_dist = d
            best_route = r

    # Optimalidad: si podemos calcular óptimo (held-karp) porque n es pequeño, calculamos gap
    optimal_cost = None
    gap = None
    if n <= held_karp_threshold:
        opt_route, opt_cost = held_karp_open_path(pois, center_lat, center_lon)
        optimal_cost = opt_cost
        if optimal_cost > 1e-12:
            gap = (best_dist - optimal_cost) / optimal_cost  # relativo

    t1 = time.perf_counter()

    # Métricas de robustez (dispersión)
    mean_d = sum(distances) / len(distances)
    var = sum((x - mean_d) ** 2 for x in distances) / len(distances)
    std = var ** 0.5

    metrics = {
        "algorithm": algo,
        "n_pois": n,
        "exec_time_ms": round((t1 - t0) * 1000, 3),
        "distance_km": round(best_dist, 3),
        "optimal_cost_km": None if optimal_cost is None else round(optimal_cost, 3),
        "optimality_gap": None if gap is None else round(gap, 6),
        "robustness_runs": runs,
        "robustness_mean_km": round(mean_d, 3),
        "robustness_std_km": round(std, 3),
        "robustness_min_km": round(min(distances), 3),
        "robustness_max_km": round(max(distances), 3),
    }
    return best_route or [], metrics

def optimize_routes_within_days(
    by_day: Dict[str, List[Dict[str, Any]]],
    center_lat: float,
    center_lon: float,
    algorithm: str = "nn",
    held_karp_threshold: int = 18,
    robustness_runs: int = 10,
    log_metrics: bool = True,
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Optimiza por día con el algoritmo elegido.
    Añade visit_order.
    Además (si log_metrics=True) loggea métricas por día.
    """
    optimized: Dict[str, List[Dict[str, Any]]] = {}
    total_time = 0.0

    for day_key, pois in by_day.items():
        route, metrics = optimize_day_route(
            pois=pois,
            center_lat=center_lat,
            center_lon=center_lon,
            algorithm=algorithm,
            held_karp_threshold=held_karp_threshold,
            robustness_runs=robustness_runs,
        )

        # persistimos orden de visita
        for idx, p in enumerate(route, start=1):
            p["visit_order"] = idx
        optimized[day_key] = route

        total_time += metrics["exec_time_ms"]

        if log_metrics:
            logger.info(
                "[schedule][day=%s][algo=%s] n=%s dist=%.3fkm time=%.3fms gap=%s std=%.3fkm",
                day_key,
                metrics["algorithm"],
                metrics["n_pois"],
                metrics["distance_km"],
                metrics["exec_time_ms"],
                metrics["optimality_gap"],
                metrics["robustness_std_km"],
            )

    if log_metrics:
        logger.info("[schedule][total] algo=%s total_time=%.3fms", algorithm, total_time)

    return optimized


def build_schedule_summary(by_day: Dict[str, List[Dict[str, Any]]],
                           center_lat: float,
                           center_lon: float) -> Dict[str, Any]:
    day_dist = {}
    for day_key, pois in by_day.items():
        day_dist[day_key] = round(_route_distance_km(pois, center_lat, center_lon), 3)
    return {"distance_km_by_day": day_dist}
