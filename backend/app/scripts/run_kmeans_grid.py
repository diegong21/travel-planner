from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def make_grid() -> List[Dict[str, Any]]:
    grid: List[Dict[str, Any]] = []

    # Bloque A: calidad (semilla fija)
    for init in ["k-means++", "random"]:
        for n_init in [10, 20, 50]:
            for max_iter in [300, 500]:
                for tol in [1e-4, 1e-3]:
                    grid.append(
                        {
                            "init": init,
                            "n_init": n_init,
                            "max_iter": max_iter,
                            "tol": tol,
                            "random_state": 42,
                        }
                    )

    # Bloque B: estabilidad (subconjunto fijo + varias semillas)
    base = {"init": "k-means++", "n_init": 20, "max_iter": 300, "tol": 1e-4}
    for seed in [0, 1, 2, 3, 4, 42, 99]:
        grid.append({**base, "random_state": seed})

    return grid


def post_cluster(base_url: str, trip_id: str, payload: Dict[str, Any], timeout_s: int = 120) -> Dict[str, Any]:
    url = f"{base_url.rstrip('/')}/trip/{trip_id}/schedule/cluster"
    r = requests.post(url, json=payload, timeout=timeout_s)
    r.raise_for_status()
    return r.json()


def safe_float(x: Any) -> Optional[float]:
    try:
        if x is None:
            return None
        return float(x)
    except Exception:
        return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True, help="Ej: http://localhost:8000")
    parser.add_argument("--trip-id", required=True)
    parser.add_argument("--out-dir", default="results/kmeans_grid", help="Carpeta salida")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    base_url: str = args.base_url
    trip_id: str = args.trip_id

    out_root = Path(args.out_dir) / trip_id
    out_root.mkdir(parents=True, exist_ok=True)

    runs_dir = out_root / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    summary_path = out_root / "summary.csv"

    grid = make_grid()
    print(f"Trip {trip_id}: ejecutando {len(grid)} combinaciones...")

    summary_fields = [
        "timestamp",
        "run_id",
        "init",
        "n_init",
        "max_iter",
        "tol",
        "random_state",
        "k_used",
        "n_pois",
        "inertia",
        "silhouette",
        "calinski_harabasz",
        "davies_bouldin",
        "balance_std",
        "balance_cv",
        "balance_max_min_ratio",
        "counts_per_cluster",
        "json_path",
        "error",
    ]

    with summary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fields)
        writer.writeheader()

        for i, params in enumerate(grid, start=1):
            run_id = f"run_{i:03d}"
            payload = {**params, "run_id": run_id}

            ts = utc_stamp()
            row: Dict[str, Any] = {
                "timestamp": ts,
                "run_id": run_id,
                "init": params.get("init"),
                "n_init": params.get("n_init"),
                "max_iter": params.get("max_iter"),
                "tol": params.get("tol"),
                "random_state": params.get("random_state"),
                "json_path": "",
                "error": "",
            }

            try:
                resp = post_cluster(base_url, trip_id, payload, timeout_s=args.timeout)

                out_json = runs_dir / f"{ts}__{run_id}.json"
                out_json.write_text(json.dumps(resp, ensure_ascii=False, indent=2), encoding="utf-8")
                row["json_path"] = str(out_json)

                metrics = resp.get("metrics", {}) or {}
                row["k_used"] = metrics.get("k_used")
                row["n_pois"] = metrics.get("n_pois")
                row["inertia"] = safe_float(metrics.get("inertia"))
                row["silhouette"] = safe_float(metrics.get("silhouette"))
                row["calinski_harabasz"] = safe_float(metrics.get("calinski_harabasz"))
                row["davies_bouldin"] = safe_float(metrics.get("davies_bouldin"))
                row["balance_std"] = safe_float(metrics.get("balance_std"))
                row["balance_cv"] = safe_float(metrics.get("balance_cv"))
                row["balance_max_min_ratio"] = safe_float(metrics.get("balance_max_min_ratio"))
                row["counts_per_cluster"] = json.dumps(metrics.get("counts_per_cluster"), ensure_ascii=False)

                print(f"[{i}/{len(grid)}] OK {run_id} -> {out_json.name}")

            except Exception as e:
                row["error"] = repr(e)
                print(f"[{i}/{len(grid)}] ERROR {run_id}: {e}")

            writer.writerow(row)

    print("\n✅ Terminado")
    print(f"- Carpeta runs: {runs_dir}")
    print(f"- CSV resumen: {summary_path}")


if __name__ == "__main__":
    main()