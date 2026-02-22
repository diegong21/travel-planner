import json
import argparse
from pathlib import Path
import pandas as pd
import numpy as np


def normalize(series, higher_is_better=True):
    min_v = series.min()
    max_v = series.max()
    if pd.isna(min_v) or pd.isna(max_v) or max_v == min_v:
        return pd.Series(1.0, index=series.index)
    if higher_is_better:
        return (series - min_v) / (max_v - min_v)
    else:
        return (max_v - series) / (max_v - min_v)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--results-dir",
        required=True,
        help="Carpeta donde están los JSON (ej: results/kmeans_grid/<trip_id>/runs)",
    )
    parser.add_argument(
        "--out-csv",
        default=None,
        help="Ruta CSV de salida (si no, se guarda dentro de results-dir)",
    )
    parser.add_argument(
        "--balance-cv-max",
        type=float,
        default=0.5,
        help="Filtro: balance_cv máximo permitido",
    )
    parser.add_argument(
        "--balance-ratio-max",
        type=float,
        default=3.0,
        help="Filtro: balance_max_min_ratio máximo permitido",
    )
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    if not results_dir.exists():
        print(f"❌ La carpeta no existe: {results_dir.resolve()}")
        return

    files = sorted(results_dir.glob("*.json"))
    print(f"📁 Buscando JSON en: {results_dir.resolve()}")
    print(f"✅ JSON encontrados: {len(files)}")

    if len(files) == 0:
        print("➡️ Solución: pásame la ruta correcta con --results-dir (mira con: dir .\\results -Recurse -Filter *.json)")
        return

    rows = []
    for file in files:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

        metrics = data.get("metrics", {}) or {}
        meta = data.get("meta", {}) or {}
        params = meta.get("params", {}) or {}

        rows.append({
            "file": file.name,
            "path": str(file),
            "run_id": data.get("run_id"),
            "init": params.get("init"),
            "n_init": params.get("n_init"),
            "max_iter": params.get("max_iter"),
            "tol": params.get("tol"),
            "random_state": params.get("random_state"),
            "n_pois": metrics.get("n_pois"),
            "k_used": metrics.get("k_used"),
            "inertia": metrics.get("inertia"),
            "silhouette": metrics.get("silhouette"),
            "calinski_harabasz": metrics.get("calinski_harabasz"),
            "davies_bouldin": metrics.get("davies_bouldin"),
            "balance_cv": metrics.get("balance_cv"),
            "balance_ratio": metrics.get("balance_max_min_ratio"),
            "counts_per_cluster": metrics.get("counts_per_cluster"),
        })

    df = pd.DataFrame(rows)

    # Convertir columnas numéricas
    for col in ["inertia","silhouette","calinski_harabasz","davies_bouldin","balance_cv","balance_ratio"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    print("\n📊 Resumen rápido (sin filtrar):")
    print(df[["silhouette","balance_cv","balance_ratio","inertia"]].describe())

    # Filtrado por balance (criterio funcional)
    df_valid = df[
        (df["balance_cv"].notna()) &
        (df["balance_ratio"].notna()) &
        (df["balance_cv"] <= args.balance_cv_max) &
        (df["balance_ratio"] <= args.balance_ratio_max)
    ].copy()

    print(f"\n✅ Válidas tras filtrar balance_cv<={args.balance_cv_max} y balance_ratio<={args.balance_ratio_max}: {len(df_valid)}")

    if len(df_valid) == 0:
        print("\n⚠️ Ninguna ejecución pasa el filtro de balance.")
        print("➡️ Recomendación: relaja los umbrales (por ejemplo --balance-cv-max 0.8 --balance-ratio-max 6)")
        return

    # Score compuesto (ajustable)
    df_valid["sil_norm"] = normalize(df_valid["silhouette"], True)
    df_valid["bal_norm"] = normalize(df_valid["balance_cv"], False)
    df_valid["inertia_norm"] = normalize(df_valid["inertia"], False)
    df_valid["davies_norm"] = normalize(df_valid["davies_bouldin"], False)

    df_valid["score"] = (
        0.45 * df_valid["sil_norm"] +
        0.35 * df_valid["bal_norm"] +
        0.10 * df_valid["inertia_norm"] +
        0.10 * df_valid["davies_norm"]
    )

    df_sorted = df_valid.sort_values("score", ascending=False)

    print("\n🏆 TOP 5 (tras filtros):")
    print(df_sorted.head(5)[[
        "run_id","init","n_init","max_iter","tol","random_state",
        "silhouette","balance_cv","balance_ratio","davies_bouldin","inertia","score","file"
    ]])

    out_csv = Path(args.out_csv) if args.out_csv else (results_dir / "summary_scored.csv")
    df_sorted.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"\n💾 Guardado: {out_csv.resolve()}")


if __name__ == "__main__":
    main()