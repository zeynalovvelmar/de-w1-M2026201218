# Qərar Jurnalı (DECISIONS.md) — Həftə 1

**Tələbə:** Elmar Zeynalov (`M2026201218`)

## Qərar 1: Onluq vergüllü `amount` sətirlərinin silinməməsi və normallaşdırılması
- **Seçilən yanaşma:** `ValueError` verən sətirlərdə vergülü nöqtə ilə əvəzləyib (`raw.replace(",", ".")`) `float`-a çevirmək.
- **Rədd edilən alternativ:** Ədədə birbaşa çevrilməyən sətirləri `dropna()` / `continue` ilə atmaq.
- **Səbəb (öz datamıza istinadla):** `sales_2026201218.csv` faylında bu cür `3,046` sətir (`0.2914%`) var və hamısı etibarlı rəqəmlərdir (məs. `'31,0'`, `'20,32'`, `'108,83'`; tam yararsız sətir `0`-dır). Onları atmaq ümumi gəliri `100,857.34` (`0.2912%`) qədər süni şəkildə azaltmaqla maliyyə aqreqasiyasını pozardı.

## Qərar 2: Analitik saxlama formatı kimi Parquet (`zstd`) seçilməsi
- **Seçilən yanaşma:** Təmizlənmiş datanı `Parquet (zstd)` formatında saxlamaq.
- **Rədd edilən alternativlər:** `CSV`, `JSON Lines`, `Parquet (snappy)`.
- **Səbəb (öz datamıza istinadla):** Ölçmələrimizdə `Parquet (zstd)` həm disk ölçüsündə (`4.92 MB` vs `8.00 MB` snappy, `42.44 MB` CSV, `91.78 MB` JSONL), həm yazma müddətində (`0.469 s` vs `0.652 s` snappy), həm tam oxunuşda (`0.105 s` vs `0.382 s` snappy), həm də yalnız `amount` sütununun oxunuşunda (`0.021 s` vs `0.226 s` CSV və `6.738 s` JSONL) bütün alternativləri üstələdi.

## Qərar 3: Böyük CSV aqreqasiyası üçün əsas mühərrik kimi DuckDB seçilməsi
- **Seçilən yanaşma:** Sürətli lokal analitik aqreqasiyalar üçün `DuckDB`, sırf sıfır-asılılıq və minimal Python heap tələb olunan axın (streaming) ssenariləri üçün Python generatoru.
- **Rədd edilən alternativ:** Yalnız `pandas chunksize` istifadə etmək.
- **Səbəb (öz datamıza istinadla):** Eyni `1,045,342` sətrin aqreqasiyasında `DuckDB` `0.386 s` ilə `pandas chunksize`-dan (`1.029 s`, `6.19 MB` pik Python heap) `2.67×`, Python generatorundan (`2.700 s`, `0.07 MB` pik Python heap) isə `7.0×` sürətli oldu və nəticələr qəpik dəqiqliyi ilə 100% üst-üstə düşdü (`maks fərq = 2.40e-08`).
