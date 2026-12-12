# Architecture Documentation

## Ringkasan

Aplikasi memisahkan **business logic computer vision** (`src/`) dari **antarmuka Streamlit** (`app.py`). Pipeline dijalankan secara berurutan melalui `src/pipeline.py`.

## Flowchart Pipeline

```mermaid
flowchart TD
    A[Input Image JPG/PNG] --> B[Validasi & Normalisasi BGR]
    B --> C[Grayscale Conversion]
    C --> D[Gaussian Blur]
    D --> E{Threshold Method}
    E -->|Otsu| F[Otsu Thresholding]
    E -->|Adaptive| G[Adaptive Thresholding]
    F --> H[Foreground Polarity → Mask Putih]
    G --> H
    H --> I[Morphological Opening]
    I --> J[Morphological Closing]
    J --> K[findContours RETR_EXTERNAL]
    K --> L[Filter: Area / Circularity / Aspect Ratio]
    L --> M[Coin Counting]
    M --> N[Visualization Overlay]
    N --> O[UI Metrics + Tabel + Download]
```

## Tanggung Jawab Modul

| Modul | Tanggung Jawab |
|---|---|
| `src/config.py` | Parameter default, validasi konfigurasi, metadata project |
| `src/utils.py` | Load/validasi gambar, konversi warna, circularity aman |
| `src/preprocessing.py` | Grayscale, Gaussian Blur |
| `src/segmentation.py` | Thresholding, morphology |
| `src/detection.py` | Contour detection, filtering geometris, `CoinCandidate` |
| `src/counter.py` | Penghitungan dan rata-rata circularity |
| `src/visualization.py` | Overlay lingkaran/contour/label pada salinan gambar |
| `src/pipeline.py` | Orkestrasi end-to-end + `PipelineResult` |
| `app.py` | UI Streamlit saja; memanggil pipeline |
| `scripts/generate_test_images.py` | Dataset sintetik reproducible |
| `scripts/run_evaluation.py` | Evaluasi counting vs ground truth |
| `tests/` | Unit, integration, functional tests |

## Alur Data UI

1. Pengguna mengunggah gambar di sidebar.
2. Parameter dibaca menjadi `DetectionConfig`.
3. `load_image_from_bytes` memvalidasi dan menormalisasi ke BGR.
4. `run_pipeline` menghasilkan intermediate images + kandidat + metrik.
5. UI menampilkan metric cards, comparison, pipeline stages, dan tabel.

## Keputusan Desain

- Classical CV agar setiap tahap dapat dijelaskan secara akademik.
- External contours untuk mengurangi penghitungan ganda.
- Filtering multi-kriteria agar tidak semua contour dihitung sebagai koin.
- Gambar asli tidak dimodifikasi in-place.
