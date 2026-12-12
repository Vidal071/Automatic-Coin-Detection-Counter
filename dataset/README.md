# Dataset

## sample_images/

Gambar sintetik yang dihasilkan oleh `scripts/generate_test_images.py`.

Tujuan: pengujian algoritma yang *reproducible* (TC-001 s.d. TC-010).

**Penting:** hasil pada gambar sintetik **bukan** bukti akurasi terhadap foto koin dunia nyata.

| File | Deskripsi | Expected Count |
|---|---|---:|
| `tc001_one_coin.png` | Satu koin | 1 |
| `tc002_five_coins.png` | Lima koin terpisah | 5 |
| `tc003_no_coins.png` | Tanpa koin | 0 |
| `tc004_noise.png` | Satu koin + noise kecil | 1 |
| `tc005_uneven_lighting.png` | Tiga koin, pencahayaan tidak merata | 3 |
| `tc006_touching_coins.png` | Dua koin saling bersentuhan | 2 (dapat menyatu) |
| `tc010_non_circular.png` | Objek nonlingkaran + 1 koin | 1 |
| `demo_three_coins.png` | Demo tiga koin | 3 |

## real_images/

Folder untuk **foto koin nyata** yang diambil mahasiswa.

Letakkan minimal tiga foto dengan kondisi berbeda, misalnya:

1. `real_01_single.jpg` — satu koin, pencahayaan merata.
2. `real_02_multiple.jpg` — beberapa koin terpisah.
3. `real_03_challenging.jpg` — tantangan (bayangan / koin berdekatan / latar bertekstur).

Status validasi foto nyata saat inisialisasi project: **PENDING** (belum tersedia).

Setelah foto tersedia, jalankan:

```bash
.\.venv\Scripts\python.exe scripts\run_evaluation.py --images dataset\real_images --ground-truth dataset\real_images\ground_truth.json
```

Contoh `ground_truth.json`:

```json
{
  "real_01_single.jpg": 1,
  "real_02_multiple.jpg": 5,
  "real_03_challenging.jpg": 3
}
```
