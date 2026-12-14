"""Həftə 1 — Tapşırıq 4: CSV, JSON Lines, Parquet (snappy/zstd) format müqayisəsi."""

from pathlib import Path
import time
import pandas as pd
import pyarrow.parquet as pq

CSV_PATH = Path("sales_2026201218.csv")
JSONL_PATH = Path("sales_2026201218.jsonl")
PARQUET_SNAPPY_PATH = Path("sales_2026201218_snappy.parquet")
PARQUET_ZSTD_PATH = Path("sales_2026201218_zstd.parquet")
TMP_CSV_PATH = Path("sales_2026201218_tmp.csv")
RUNS = 3


def avg_time(fn, runs: int = RUNS) -> float:
    """Funksiyanı `runs` dəfə icra edib orta müddəti (saniyə) qaytarır."""
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return sum(times) / runs


def load_cleaned_df(csv_path: Path) -> pd.DataFrame:
    """CSV-ni oxuyur və vergüllü amount dəyərlərini float64 tipinə çevirir."""
    df = pd.read_csv(csv_path, dtype={"amount": "string"})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype("float64")
    return df


def main() -> None:
    df = load_cleaned_df(CSV_PATH)

    # 1. Yazma müddətləri (3 ölçmənin ortası)
    csv_write = avg_time(lambda: df.to_csv(TMP_CSV_PATH, index=False))
    TMP_CSV_PATH.unlink(missing_ok=True)
    jsonl_write = avg_time(lambda: df.to_json(JSONL_PATH, orient="records", lines=True, force_ascii=False))
    snappy_write = avg_time(lambda: df.to_parquet(PARQUET_SNAPPY_PATH, index=False, compression="snappy"))
    zstd_write = avg_time(lambda: df.to_parquet(PARQUET_ZSTD_PATH, index=False, compression="zstd"))

    # 2. Tam oxunma müddətləri (3 ölçmənin ortası)
    csv_read_full = avg_time(lambda: pd.read_csv(CSV_PATH))
    jsonl_read_full = avg_time(lambda: pd.read_json(JSONL_PATH, lines=True))
    snappy_read_full = avg_time(lambda: pd.read_parquet(PARQUET_SNAPPY_PATH))
    zstd_read_full = avg_time(lambda: pd.read_parquet(PARQUET_ZSTD_PATH))

    # 3. Yalnız `amount` sütununun oxunma müddətləri (3 ölçmənin ortası)
    csv_read_amt = avg_time(lambda: pd.read_csv(CSV_PATH, usecols=["amount"]))
    jsonl_read_amt = avg_time(lambda: pd.read_json(JSONL_PATH, lines=True)["amount"])
    snappy_read_amt = avg_time(lambda: pd.read_parquet(PARQUET_SNAPPY_PATH, columns=["amount"]))
    zstd_read_amt = avg_time(lambda: pd.read_parquet(PARQUET_ZSTD_PATH, columns=["amount"]))

    rows = [
        ("CSV", CSV_PATH.stat().st_size / 1024**2, csv_write, csv_read_full, csv_read_amt),
        ("JSON Lines", JSONL_PATH.stat().st_size / 1024**2, jsonl_write, jsonl_read_full, jsonl_read_amt),
        ("Parquet (snappy)", PARQUET_SNAPPY_PATH.stat().st_size / 1024**2, snappy_write, snappy_read_full, snappy_read_amt),
        ("Parquet (zstd)", PARQUET_ZSTD_PATH.stat().st_size / 1024**2, zstd_write, zstd_read_full, zstd_read_amt),
    ]

    print(f"Hər müddət {RUNS} ölçmənin ortasıdır (saniyə):\n")
    print(f"{'Format':<18} {'Ölçü (MB)':>10} {'Yazma (s)':>11} {'Tam oxu (s)':>13} {'amount oxu (s)':>16}")
    print("-" * 72)
    for fmt, size_mb, wt, rf, ra in rows:
        print(f"{fmt:<18} {size_mb:>10.2f} {wt:>11.3f} {rf:>13.3f} {ra:>16.3f}")

    # Maraqlı məsləhət: Parquet metadata təhlili
    pf = pq.ParquetFile(PARQUET_ZSTD_PATH)
    meta = pf.metadata
    rg0 = meta.row_group(0)
    amt_col = rg0.column(3)
    print("\n--- Parquet (zstd) Metadata ---")
    print(f"Row group sayı: {meta.num_row_groups}, Ümumi sətir: {meta.num_rows:,}")
    print(f"amount sütunu — sıxışdırma: {amt_col.compression}, "
          f"min: {amt_col.statistics.min}, max: {amt_col.statistics.max}")


if __name__ == "__main__":
    main()
