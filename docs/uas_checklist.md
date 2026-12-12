# UAS Rubric Checklist

**Mahasiswa:** Moh Pidal Mudrika (241011400341)  
**Project:** Automatic Coin Detection & Counter  

Legenda status: `PASS` | `FAIL` | `PENDING` | `NOT APPLICABLE`

## A. Source Code & Implementation (45)

| Kriteria | Poin | Status | Bukti / Alasan |
|---|---:|---|---|
| Aplikasi dapat dijalankan | 8 | PASS | Modul import OK; jalankan `streamlit run app.py` |
| Ketepatan implementasi algoritma | 8 | PASS | Pipeline grayscale→blur→threshold→morph→contour→filter→count di `src/` |
| Penerapan konsep pengolahan citra | 7 | PASS | ≥3 teknik terintegrasi (blur, threshold, morphology, contour) |
| Struktur dan modularitas | 5 | PASS | Logika CV terpisah dari `app.py` |
| Kerapihan source code | 5 | PASS | PEP8-oriented, tanpa dead dependency disengaja |
| Penamaan variabel/fungsi | 2 | PASS | Nama deskriptif (`apply_gaussian_blur`, `min_circularity`, dll.) |
| Komentar dan dokumentasi | 2 | PASS | Docstring + docs/ |
| Kualitas antarmuka dan output | 3 | PASS | Dashboard Streamlit dengan stages + tabel + download |
| Pengujian beberapa input | 3 | PASS | pytest 32 passed; evaluasi sintetik MAE 0.25 |
| Kreativitas fitur | 2 | PASS | Export CSV, reset parameter, processing time, adaptive vs otsu |

## B. Academic Report (30)

| Kriteria | Status | Bukti / Alasan |
|---|---|---|
| BAB I Pendahuluan | PASS | `docs/academic_report_draft.md` |
| BAB II Dasar Teori | PASS | Draft tersedia |
| BAB III Perancangan & Implementasi | PASS | Termasuk flowchart Mermaid |
| BAB IV Hasil & Pengujian | PENDING | Screenshot & hasil foto nyata belum dilengkapi mahasiswa |
| BAB V Kesimpulan & Saran | PASS | Berdasarkan batasan aktual |
| Daftar Pustaka | PASS | `docs/references.md` (sumber terverifikasi) |

## C. Presentation & Demonstration (25)

| Kriteria | Status | Bukti / Alasan |
|---|---|---|
| Skrip presentasi 7–9 menit | PASS | `docs/presentation_script.md` |
| Penjelasan algoritma | PASS | Skrip + `algorithm_explanation.md` |
| Demonstrasi aplikasi berjalan | PENDING | Harus direkam mahasiswa |
| Pengujian ≥3 kondisi nyata | PENDING | Dataset real_images belum ada |
| Penjelasan source code & parameter | PASS | Panduan demo parameter tersedia |
| Video Public | PENDING | Upload oleh mahasiswa |

## D. Kelengkapan Wajib Lain

| Item | Status | Catatan |
|---|---|---|
| README.md | PASS | |
| requirements.txt | PASS | |
| Contoh gambar input (synthetic) | PENDING | Dihasilkan script generator |
| AI disclosure | PASS | `docs/ai_usage.md` |
| Automated tests | PASS | 32 passed (pytest 8.4.2 / Python 3.12.10) |
| Real photo validation | PENDING | Mahasiswa menyediakan foto |
| Klaim akurasi fiktif | NOT APPLICABLE | Tidak dibuat |

## Catatan Kepatuhan

Project **belum** dinyatakan siap dikumpulkan sampai item PENDING mahasiswa selesai: foto nyata, screenshot, review laporan final, dan video Public.
