from typing import List, Dict, Any, Tuple, Optional
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
import numpy as np
import json
from datetime import datetime, timezone
from pathlib import Path


KMEANS_DEFAULT_PARAMS = {
    "init": "k-means++",
    "n_init": 20,
    "max_iter": 300,
    "tol": 1e-4,
    "random_state": 4,
}


def cluster_pois_by_days(
    pois: List[Dict[str, Any]], 
    days: int, 
    **overrides
) -> List[Dict[str, Any]]:
    """
    KMeans sobre lat/lon.
    Devuelve:
      - pois: lista con 'day' y 'cluster'
      - metrics: métricas de clustering + balance
      - meta: k y params
    """
    params = {**KMEANS_DEFAULT_PARAMS, **{k:v for k,v in overrides.items() if v is not None}}
    if days <= 0:
        raise ValueError("days debe ser >= 1")

    n = len(pois)
    if n == 0:
        return []

    k = min(days, n)  # no puedes tener más clusters que puntos
    X = [[p["lat"], p["lon"]] for p in pois]


    km = KMeans(
        n_clusters=min(days, len(pois)),
        init=params["init"],
        n_init=params["n_init"],
        max_iter=params["max_iter"],
        tol=params["tol"],
        random_state=params["random_state"],
    )
    labels = km.fit_predict(X)

    # Asignación
    for p, lab in zip(pois, labels):
        p["cluster"] = int(lab)
        p["day"] = int(lab) + 1

    # Métricas
    metrics: Dict[str, Any] = {
        "n_pois": n,
        "days_requested": days,
        "k_used": k,
        "inertia": float(km.inertia_),
    }

    # Balance
    counts = np.bincount(labels, minlength=k).astype(int)
    metrics["counts_per_cluster"] = counts.tolist()
    metrics["balance_std"] = float(np.std(counts)) if k > 1 else 0.0
    metrics["balance_cv"] = float(np.std(counts) / np.mean(counts)) if np.mean(counts) > 0 else 0.0
    metrics["balance_max_min_ratio"] = float(counts.max() / counts.min()) if counts.min() > 0 else None

    # Métricas válidas solo si k>=2 y n>k (silhouette requiere al menos 2 clusters y no todo singleton)
    if k >= 2 and n > k:
        metrics["silhouette"] = float(silhouette_score(X, labels))
        metrics["calinski_harabasz"] = float(calinski_harabasz_score(X, labels))
        metrics["davies_bouldin"] = float(davies_bouldin_score(X, labels))
    else:
        metrics["silhouette"] = None
        metrics["calinski_harabasz"] = None
        metrics["davies_bouldin"] = None

    meta = {
        "k": k,
        "centers": km.cluster_centers_.tolist(),
        "params": params,
    }

    return {"pois": pois, "metrics": metrics, "meta": meta}


def save_clustering_experiment_file(
    *,
    trip_id: str,
    algorithm: str,
    run_id: Optional[str],
    metrics: Dict[str, Any],
    meta: Dict[str, Any],
    base_dir: str = "results/clustering_experiments",
) -> str:
    """
    Guarda un experimento en un archivo JSON (uno por ejecución).
    Devuelve la ruta del archivo creado.
    """
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_run_id = run_id or "run"
    out_dir = Path(base_dir) / trip_id
    out_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "trip_id": trip_id,
        "created_at": ts,
        "algorithm": algorithm,
        "run_id": safe_run_id,
        "metrics": metrics,
        "meta": meta,
    }

    out_path = out_dir / f"{ts}__{algorithm}__{safe_run_id}.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(out_path)
