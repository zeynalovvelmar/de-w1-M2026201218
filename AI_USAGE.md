# Süni İntellektdən İstifadə (AI_USAGE.md) — Həftə 1

**Tələbə:** Elmar Zeynalov (`M2026201218`)

- **İstifadə olunan alət:** Antigravity AI köməkçisi.
- **Harada istifadə olundu:**
  - `src/` qovluğundakı 3 Python skriptinin (`aggregate_generator.py`, `benchmark_formats.py`, `compare_methods.py`) strukturunun qurulması və artıq kodsuz, oxunaqlı yazılması.
  - `REPORT.md` və `DECISIONS.md` fayllarının ölçmə nəticələrinə uyğun strukturlaşdırılması.
- **Necə yoxlanıldı və təsdiqləndi:**
  - Bütün kodlar yerli maşında öz fərdi `sales_2026201218.csv` datam üzərində icra olunub.
  - Hesabatdakı bütün rəqəmlər (`1,045,342` sətir, `42.44 MB`, `3,046` vergüllü sətir, `34,630,058.32` cəm, 3-ölçməli benchmark vaxtları) birbaşa icra çıxışlarından götürülüb və 3 aqreqasiya üsulunun eyniliyi yoxlanılıb.
  - Bütün kod blokları (generator, `tracemalloc`, `chunksize`, DuckDB SQL sorğusu) şifahi müdafiə zamanı dəyişiklik edib izah edə biləcəyim səviyyədə mənimsənilib.
