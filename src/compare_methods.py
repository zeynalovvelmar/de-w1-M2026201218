"""Həftə 1 — Tapşırıq 5: Generator, pandas chunksize və DuckDB aqreqasiya müqayisəsi."""

from collections import defaultdict
from pathlib import Path
import time
import tracemalloc
import duckdb
import pandas as pd

from aggregate_generator import aggregate_with_generator

CSV_PATH = Path("sales_2026201218.csv")
CHUNK_SIZE = 100_000
RUNS = 3


def agg_generator(csv_path: Path) -> dict[tuple[str, str], float]:
    return aggregate_with_generator(csv_path)["totals"]


def agg_pandas_chunks(csv_path: Path, chunksize: int = CHUNK_SIZE) -> dict[tuple[str, str], float]:
    totals: dict[tuple[str, str], float] = defaultdict(float)
    reader = pd.read_csv(
        csv_path,
        usecols=["category", "store", "amount"],
        dtype={"amount": "string"},
        chunksize=chunksize,
    )
    for chunk in reader:
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype("float64")
        grouped = chunk.groupby(["category", "store"], sort=False)["amount"].sum()
        for key, val in grouped.items():
            totals[key] += float(val)
    return dict(totals)


def agg_duckdb(csv_path: Path) -> dict[tuple[str, str], float]:
    query = """
        SELECT
            category,
            store,
            SUM(CAST(REPLACE(CAST(amount AS VARCHAR), ',', '.') AS DOUBLE)) AS total
        FROM read_csv(?, header=true, all_varchar=false)
        GROUP BY category, store
    """
    rows = duckdb.execute(query, [str(csv_path)]).fetchall()
    return {(cat, store): float(total) for cat, store, total in rows}


def benchmark(fn, runs: int = RUNS) -> tuple[dict, float, float]:
    """Orta icra müddətini (tracemalloc-suz) və pik Python yaddaşını ölçür."""
    times = []
    result = {}
    for _ in range(runs):
        t0 = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - t0)

    tracemalloc.start()
    fn()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return result, sum(times) / runs, peak_bytes / 1024**2


def main() -> None:
    methods = [
        ("Python generator", lambda: agg_generator(CSV_PATH)),
        (f"pandas chunksize ({CHUNK_SIZE:,})", lambda: agg_pandas_chunks(CSV_PATH)),
        ("DuckDB SQL", lambda: agg_duckdb(CSV_PATH)),
    ]

    results = {}
    print(f"Müqayisə ({RUNS} ölçmənin ortası; pik yaddaş = tracemalloc Python heap):\n")
    print(f"{'Üsul':<28} {'Orta vaxt (s)':>14} {'Pik yaddaş (MB)':>16} {'Ümumi cəm':>18}")
    print("-" * 80)

    for name, fn in methods:
        res, avg_s, peak_mb = benchmark(fn)
        results[name] = res
        print(f"{name:<28} {avg_s:>14.3f} {peak_mb:>16.2f} {sum(res.values()):>18,.2f}")

    # Nəticələrin dəqiq eynilik yoxlaması
    base_name = methods[0][0]
    base = results[base_name]
    print("\n--- Nəticələrin eynilik yoxlaması ---")
    for name, _ in methods[1:]:
        other = results[name]
        same_keys = set(base.keys()) == set(other.keys())
        max_diff = max(abs(base[k] - other[k]) for k in base)
        exact_cents = all(round(base[k], 2) == round(other[k], 2) for k in base)
        print(
            f"{base_name} vs {name}: eyni açarlar={same_keys}, "
            f"maks fərq={max_diff:.2e}, qəpik dəqiqliyi ilə eyni={exact_cents}"
        )

    # Maraqlı məsləhət: DuckDB DESCRIBE vs pandas dtypes
    print("\n--- Tip təxmini: DuckDB DESCRIBE vs pandas ---")
    duck_desc = duckdb.sql(f"DESCRIBE SELECT * FROM '{CSV_PATH}'").fetchall()
    pd_dtypes = pd.read_csv(CSV_PATH, low_memory=False).dtypes
    print(f"{'Sütun':<12} {'DuckDB tipi':<14} {'pandas tipi':<14}")
    print("-" * 42)
    for col_name, duck_type, *_ in duck_desc:
        print(f"{col_name:<12} {duck_type:<14} {str(pd_dtypes[col_name]):<14}")


if __name__ == "__main__":
    main()
