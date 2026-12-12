# Real Coin Photos (Mahasiswa)

Status validasi: **PENDING**

## Instruksi

1. Ambil minimal **3 foto** koin dengan kondisi berbeda (kamera HP cukup).
2. Simpan file di folder ini, contoh:
   - `real_01_single.jpg`
   - `real_02_multiple.jpg`
   - `real_03_challenging.jpg`
3. Salin `ground_truth.example.json` menjadi `ground_truth.json` lalu isi jumlah koin aktual.
4. Jalankan evaluasi:

```powershell
.\.venv\Scripts\python.exe scripts\run_evaluation.py --images dataset\real_images --ground-truth dataset\real_images\ground_truth.json --output results\test_results\real_evaluation.csv
```

5. Ambil screenshot UI ke `results/screenshots/`.
6. Perbarui `docs/testing_report.md` dan BAB IV laporan.
