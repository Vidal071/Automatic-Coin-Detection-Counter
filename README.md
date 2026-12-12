# Automatic Coin Detection & Counter

**Judul:** Implementasi Pengolahan Citra Digital untuk Deteksi dan Penghitungan Jumlah Koin Secara Otomatis Menggunakan OpenCV

| Field | Value |
|---|---|
| Mahasiswa | Moh Pidal Mudrika |
| NIM | 241011400341 |
| Universitas | Universitas Pamulang |
| Program Studi | Teknik Informatika S-1 |
| Mata Kuliah | Pengolahan Citra Digital |
| Tipe | Individual Academic Project (UAS) |

## Project Overview

Aplikasi computer vision berbasis **classical image processing** (OpenCV) yang menerima gambar koin, menampilkan setiap tahapan pengolahan citra, mendeteksi objek berbentuk koin, dan menghitung jumlahnya secara otomatis.

Fokus utama: **deteksi dan penghitungan jumlah koin**, bukan identifikasi nominal mata uang.

## Project Objectives

1. Menerapkan minimal tiga teknik pengolahan citra yang terintegrasi.
2. Menampilkan input, proses, dan output secara transparan.
3. Menyediakan parameter algoritma yang dapat diubah pengguna.
4. Menyediakan pengujian otomatis dan dokumentasi akademik.

## Technology Stack

- Python 3.12 (kompatibel 3.11+)
- OpenCV (`opencv-python`)
- NumPy
- Pillow
- Streamlit
- Pandas
- Pytest

**Tidak digunakan:** YOLO, TensorFlow, PyTorch, atau model deep learning pada scope utama.

## Image Processing Pipeline

```text
Input Image
  → Grayscale
  → Gaussian Blur
  → Thresholding (Otsu / Adaptive)
  → Morphological Operations (Opening + Closing)
  → Contour Detection (External)
  → Object Filtering (area, circularity, aspect ratio)
  → Coin Counting
  → Visualization
```

## Project Structure

```text
automatic-coin-detection/
├── app.py                      # Streamlit UI
├── README.md
├── requirements.txt
├── pytest.ini
├── src/
│   ├── config.py               # Parameter terpusat
│   ├── preprocessing.py        # Grayscale + Gaussian Blur
│   ├── segmentation.py         # Threshold + Morphology
│   ├── detection.py            # Contour + filtering
│   ├── counter.py              # Penghitungan
│   ├── pipeline.py             # Integrasi end-to-end
│   ├── visualization.py        # Overlay hasil
│   └── utils.py                # Validasi & helper
├── dataset/
│   ├── sample_images/          # Gambar sintetik
│   └── real_images/            # Foto nyata (PENDING)
├── tests/                      # Pytest suite
├── scripts/
│   ├── generate_test_images.py
│   └── run_evaluation.py
├── results/
└── docs/                       # Dokumentasi akademik
```

## Installation Guide (Windows)

```powershell
cd c:\project\PCD
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Generate gambar sintetik uji:

```powershell
python scripts\generate_test_images.py
```

## How to Run the Application

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

1. Upload gambar JPG/JPEG/PNG melalui sidebar.
2. Atur parameter bila diperlukan.
3. Klik **Proses Gambar**.
4. Tinjau metric, pipeline stages, tabel detail, lalu unduh hasil.

## How to Run Automated Tests

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Evaluasi counting (dengan ground truth sintetik):

```powershell
python scripts\generate_test_images.py
python -c "import json; from scripts.generate_test_images import SYNTHETIC_GROUND_TRUTH; json.dump(SYNTHETIC_GROUND_TRUTH, open('dataset/sample_images/ground_truth.json','w'), indent=2)"
python scripts\run_evaluation.py --images dataset\sample_images --ground-truth dataset\sample_images\ground_truth.json
```

## Parameter Configuration

| Parameter | Default | Keterangan |
|---|---|---|
| `blur_kernel_size` | 5 | Kernel Gaussian (ganjil positif) |
| `threshold_method` | `otsu` | `otsu` atau `adaptive` |
| `foreground_polarity` | `dark` | `dark` / `light` |
| `morph_kernel_size` | 5 | Structuring element (ganjil) |
| `morph_iterations` | 2 | Iterasi opening/closing |
| `min_area` | 500 | Area kontur minimum |
| `max_area` | 0 | 0 = tanpa batas atas |
| `min_circularity` | 0.70 | Ambang circularity |

## Example Usage

```python
from src.config import DetectionConfig
from src.pipeline import run_pipeline
from src.utils import load_image_bgr

image = load_image_bgr("dataset/sample_images/tc002_five_coins.png")
result = run_pipeline(image, config=DetectionConfig())
print(result.coin_count)
```

## Known Limitations

1. Koin yang saling menempel dapat digabung menjadi satu contour.
2. Latar bertekstur / bayangan kuat dapat menghasilkan false positive.
3. Objek bulat non-koin (mis. tutup botol) dapat terdeteksi jika memenuhi filter geometris.
4. Metode klasik sensitif terhadap parameter; perlu penyesuaian per kondisi foto.
5. Pengujian foto nyata: **PENDING** hingga mahasiswa menyediakan minimal 3 foto.

## References

Lihat `docs/references.md`.

## AI Usage Disclosure

Lihat `docs/ai_usage.md`. Bantuan AI digunakan untuk perencanaan arsitektur, implementasi, pengujian, dan dokumentasi. Mahasiswa bertanggung jawab memahami, memodifikasi, dan mempertanggungjawabkan seluruh kode.
