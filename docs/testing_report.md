# Testing Report

**Project:** Automatic Coin Detection & Counter  
**Mahasiswa:** Moh Pidal Mudrika (241011400341)  
**Catatan:** Hasil di bawah membedakan pengujian sintetik (reproducible) dan foto nyata (PENDING).

## Test Plan

| Test ID | Scenario | Expected Result | Type | Status |
|---|---|---|---|---|
| TC-001 | Gambar satu koin | Terdeteksi 1 | Synthetic / Automated | Diuji via pytest |
| TC-002 | Lima koin terpisah | Terdeteksi 5 | Synthetic / Automated | Diuji via pytest |
| TC-003 | Tanpa koin | Terdeteksi 0 | Synthetic / Automated | Diuji via pytest |
| TC-004 | Noise kecil | Noise tidak dihitung | Synthetic / Automated | Diuji via pytest |
| TC-005 | Pencahayaan tidak merata | Evaluasi Otsu vs Adaptive | Synthetic / Automated | Diuji via pytest |
| TC-006 | Koin bersentuhan | Dokumentasikan hasil/limitasi | Synthetic / Automated | Diuji (boleh 1 atau 2) |
| TC-007 | File gambar rusak | Error informatif | Unit | Diuji via pytest |
| TC-008 | Input kosong | Ditolak aman | Unit | Diuji via pytest |
| TC-009 | Kernel tidak valid | Validasi gagal jelas | Unit | Diuji via pytest |
| TC-010 | Objek nonlingkaran | Difilter; koin valid tetap terhitung | Synthetic / Automated | Diuji via pytest |
| TC-R01 | Foto nyata #1 | Sesuai ground truth mahasiswa | Real photo | **PENDING** |
| TC-R02 | Foto nyata #2 | Sesuai ground truth mahasiswa | Real photo | **PENDING** |
| TC-R03 | Foto nyata #3 | Sesuai ground truth mahasiswa | Real photo | **PENDING** |

## Cara Menjalankan

```powershell
.\.venv\Scripts\Activate.ps1
python scripts\generate_test_images.py
pytest
```

## Hasil Automated Testing

Eksekusi aktual (Phase 4/7):

```text
platform win32 -- Python 3.12.10, pytest-8.4.2
collected 32 items
32 passed in 0.60s
```

Ringkasan status test plan:

| Test ID | Actual Result | Status |
|---|---|---|
| TC-001 | Detected 1 | PASS |
| TC-002 | Detected 5 | PASS |
| TC-003 | Detected 0 | PASS |
| TC-004 | Detected 1 (noise rejected) | PASS |
| TC-005 | Detected 3 (synthetic after contrast tune) | PASS |
| TC-006 | Detected 0 (merged blob failed aspect-ratio filter) | PASS (limitation documented) |
| TC-007 | Informative ImageValidationError | PASS |
| TC-008 | Empty input rejected | PASS |
| TC-009 | Invalid kernel rejected | PASS |
| TC-010 | Non-circular filtered; 1 coin kept | PASS |

## Evaluasi Counting (Synthetic)

Perintah:

```powershell
python scripts\run_evaluation.py --images dataset\sample_images --ground-truth dataset\sample_images\ground_truth.json
```

Hasil aktual tersimpan di `results/test_results/evaluation_results.csv` dan `.md`:

| Metric | Value |
|---|---|
| Images | 8 |
| MAE | 0.25 |
| Exact Count Accuracy | 87.5% |

Penyebab error counting: `tc006_touching_coins.png` (actual 2, predicted 0) karena dua koin menyatu menjadi contour nonlingkaran yang ditolak filter aspect ratio.

**Peringatan akademik:** metrik sintetik ≠ akurasi dunia nyata.

## Real Image Validation

Status: **PENDING**

Instruksi untuk mahasiswa:

1. Ambil minimal 3 foto koin dengan kondisi berbeda.
2. Simpan di `dataset/real_images/`.
3. Buat `ground_truth.json` berisi jumlah koin aktual.
4. Jalankan evaluation script.
5. Simpan screenshot UI di `results/screenshots/`.
6. Perbarui tabel status TC-R01..R03 di dokumen ini.

## Analisis Keterbatasan (dari desain metode)

1. Contour eksternal tidak memisahkan koin yang menyatu tanpa watershed.
2. Filter circularity dapat menolak koin yang tampak elips.
3. Adaptive threshold sensitif terhadap `block_size` dan `C`.
4. False positive mungkin muncul pada latar bulat / noda gelap.
