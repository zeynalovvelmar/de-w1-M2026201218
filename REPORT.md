# Həftə 1 Hesabatı — Mühit, Formatlar və Böyük Fayllar

**Tələbə:** Elmar Zeynalov · **Tələbə ID:** `M2026201218` (generator ID: `2026201218`) · **Qrup:** M656a  
**Mühit:** Python 3.12.7 (`pandas 3.1.2`, `pyarrow 26.0.1`, `duckdb 2.0.1`)

## 1. Fərdi Dataset
`python gen_w1.py 2026201218` əmri ilə yaradılan `sales_2026201218.csv` faylının göstəriciləri:
- **Sətir sayı:** `1,045,342` data sətri (başlıqla birlikdə `1,045,343` sətir)
- **Fayl ölçüsü:** `42.44 MB` (`44,496,337` bayt)
- **Kateqoriyalar (6):** `avto`, `idman`, `kitab`, `kosmetika`, `mebel`, `ərzaq` · **Mağazalar (4):** `Bakı, Nərimanov`, `Gəncə`, `Sumqayıt`, `Şəki`
- **Ümumi gəlir (24 kateqoriya × mağaza qrupu):** `34,630,058.32`

## 2. Formatların Müqayisəsi (3 ölçmənin ortası)

| Format | Ölçü (MB) | Yazma (s) | Tam oxu (s) | Yalnız `amount` oxu (s) |
|---|---:|---:|---:|---:|
| CSV | 42.44 | 3.100 | 0.254 | 0.226 |
| JSON Lines | 91.78 | 3.685 | 8.103 | 6.738 |
| Parquet (`snappy`) | 8.00 | 0.652 | 0.382 | 0.027 |
| **Parquet (`zstd`)** | **4.92** | **0.469** | **0.105** | **0.021** |

**(a) Ən səmərəli format:** Datanızda bütün göstəricilər üzrə ən səmərəli format **Parquet (`zstd`)** oldu. CSV ilə müqayisədə **8.63× kiçikdir** (`4.92 MB` vs `42.44 MB`), tam oxunuşda **2.42×**, yalnız `amount` sütununun oxunuşunda isə **10.76× sürətlidir** (`0.021 s` vs `0.226 s`). JSON Lines isə hər sətirdə 5 açar adını (`"id"`, `"category"`, `"store"`, `"amount"`, `"sold_at"`) və sintaksis simvollarını təkrarladığı üçün CSV-dən **2.16× böyük** (`91.78 MB`), Parquet (`zstd`)-dən isə **18.65× böyük** çıxdı; Parquet sütun-əsaslı (columnar) saxlama, lüğət kodlaması (6 kateqoriya, 4 mağaza) və ZSTD sıxışdırması hesabına həm ölçünü kəskin azaldır, həm də sütun proyeksiyası ilə yalnız `amount` sütununu oxuyur.

## 3. CSV-də Vergüllü Dəyərlər və Ədədə Çevrilməyən Sətirlər
**(b) `store` sütunundakı vergül:** `"Bakı, Nərimanov"` dəyəri CSV-də RFC 4180 standartına uyğun olaraq **qoşa dırnaq işarəsi içində** saxlanılır (məs. `2,mebel,"Bakı, Nərimanov",17.01,2026-02-25`). Standart `csv.reader`, `pandas.read_csv` və DuckDB parseri dırnaq daxilindəki vergülü sütun ayırıcısı deyil, mətnin hissəsi kimi oxuduğu üçün sütunlar sürüşmür.

**(c) Ədədə çevrilməyən sətirlər:** Generator emalında **`3,046` sətir** (`0.2914%`) birbaşa `float()` çevrilməsində `ValueError` verdi; səbəb onluq ayırıcı kimi nöqtə əvəzinə vergül istifadə edilməsidir (nümunələr: `id=16 -> '31,0'`, `id=488 -> '20,32'`, `id=501 -> '108,83'`). Tam yararsız sətir sayı `0`-dır. Bu sətirlər atılmadı, `replace(",", ".")` ilə normallaşdırılaraq hesablamaya daxil edildi. Həmin `3,046` sətrin ümumi gəlirə payı **`100,857.34`** (`0.2912%`) təşkil edir — atılsaydı ümumi gəlir `34,529,200.98` olaraq yanlış azaldılacaqdı.

## 4. Üç Aqreqasiya Üsulunun Müqayisəsi (3 ölçmənin ortası)

| Üsul | Orta vaxt (s) | Pik Python yaddaşı (`tracemalloc`, MB) | Ümumi cəm |
|---|---:|---:|---:|
| Python generator (`csv.reader`) | 2.700 | 0.07 (`71.14 KB`) | `34,630,058.32` |
| `pandas chunksize` (`100,000`) | 1.029 | 6.19 | `34,630,058.32` |
| **DuckDB SQL** | **0.386** | **0.00\*** | `34,630,058.32` |

\*`tracemalloc` yalnız Python heap yaddaşını ölçür; DuckDB əsas emalı yerli C++ yaddaşında aparır.

Bütün 24 `(category, store)` qrupu üzrə nəticələr **qəpik dəqiqliyi ilə 100% eynidir**. Xam `float64` fərqi maksimum `2.40e-08`-dir və bu yalnız IEEE-754 üzən nöqtəli toplama ardıcıllığının (ardıcıl vs bloklu vs paralel vektorlaşdırılmış) təbii fərqidir. DuckDB Python generatorundan **7.0×**, `pandas chunksize`-dan isə **2.67×** sürətli işlədi.

## 5. Sınanılmış Maraqlı Məsləhətlər
- **`cProfile`:** Generator skriptinin ümumi `3.080 s` vaxtının `1.461 s`-i (`47.4%`) `read_sales_rows` CSV oxuma hissəsinə, `0.583 s`-i (`18.9%`) isə `parse_amount` çağırışlarına sərf olunur.
- **`ParquetFile.metadata`:** `sales_2026201218_zstd.parquet` faylı `1` row group-dan ibarətdir və `amount` sütunu üçün `ZSTD` sıxışdırması ilə birlikdə `min=0.13`, `max=2570.6` statistikasını metadatalarda hazır saxlayır.
- **`DuckDB DESCRIBE` vs `pandas`:** Vergüllü sətirlərə görə hər iki alət `amount` sütununu mətn (`VARCHAR`/`str`) kimi təxmin etdi, lakin DuckDB `sold_at` sütununu avtomatik `DATE`, pandas isə `str` kimi oxudu.
