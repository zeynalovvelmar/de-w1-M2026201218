"""Həftə 1 — Tapşırıq 3: Python generatoru ilə sətir-sətir CSV aqreqasiyası."""

from collections import defaultdict
import csv
from pathlib import Path
import time
import tracemalloc

DEFAULT_CSV = Path("sales_2026201218.csv")


def read_sales_rows(csv_path: Path):
    """CSV faylını yaddaşa tam yükləmədən sətir-sətir oxuyan generator."""
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)  # başlıq sətrini ötür
        for row in reader:
            yield row


def parse_amount(raw: str) -> tuple[float, bool]:
    """Məbləği float-a çevirir; onluq vergül olarsa düzəldib qeyd edir."""
    try:
        return float(raw), False
    except ValueError:
        return float(raw.replace(",", ".")), True


def aggregate_with_generator(csv_path: Path) -> dict:
    """Kateqoriya x mağaza üzrə cəm məbləği generatorla hesablayır."""
    totals: dict[tuple[str, str], float] = defaultdict(float)
    total_rows = 0
    comma_rows = 0
    comma_sum = 0.0
    unparseable_rows = 0
    samples: list[tuple[str, str]] = []

    for row_id, category, store, raw_amount, _ in read_sales_rows(csv_path):
        total_rows += 1
        try:
            amount, had_comma = parse_amount(raw_amount)
        except ValueError:
            unparseable_rows += 1
            continue

        if had_comma:
            comma_rows += 1
            comma_sum += amount
            if len(samples) < 3:
                samples.append((row_id, raw_amount))

        totals[(category, store)] += amount

    return {
        "totals": dict(totals),
        "total_rows": total_rows,
        "comma_rows": comma_rows,
        "comma_sum": comma_sum,
        "unparseable_rows": unparseable_rows,
        "samples": samples,
    }


def main() -> None:
    tracemalloc.start()
    t0 = time.perf_counter()
    res = aggregate_with_generator(DEFAULT_CSV)
    elapsed = time.perf_counter() - t0
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    grand_total = sum(res["totals"].values())
    comma_pct_rows = res["comma_rows"] / res["total_rows"] * 100
    comma_pct_rev = res["comma_sum"] / grand_total * 100

    print(f"Fayl: {DEFAULT_CSV.name}")
    print(f"Ümumi sətir sayı: {res['total_rows']:,}")
    print(f"Ədədə birbaşa çevrilməyən (vergüllü) sətir: {res['comma_rows']:,} ({comma_pct_rows:.4f}%)")
    print(f"Tam yararsız sətir: {res['unparseable_rows']}")
    print(f"Nümunə vergüllü sətirlər (id, raw_amount): {res['samples']}")
    print(f"Ümumi gəlir (düzəldilmiş): {grand_total:,.2f}")
    print(f"Vergüllü sətirlərin gəlir payı: {res['comma_sum']:,.2f} ({comma_pct_rev:.4f}%)")
    print(f"İcra müddəti: {elapsed:.3f} s")
    print(f"Yaddaş (cari / pik): {current_mem / 1024:.2f} KB / {peak_mem / 1024:.2f} KB\n")

    print(f"{'Kateqoriya':<14} {'Mağaza':<18} {'Ümumi məbləğ':>16}")
    print("-" * 50)
    for (cat, store), total in sorted(res["totals"].items()):
        print(f"{cat:<14} {store:<18} {total:>16,.2f}")


if __name__ == "__main__":
    main()
