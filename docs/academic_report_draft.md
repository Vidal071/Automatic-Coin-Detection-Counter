# DRAFT LAPORAN UAS
# Pengolahan Citra Digital

**Judul:** Implementasi Pengolahan Citra Digital untuk Deteksi dan Penghitungan Jumlah Koin Secara Otomatis Menggunakan OpenCV  

**Nama:** Moh Pidal Mudrika  
**NIM:** 241011400341  
**Program Studi:** Teknik Informatika S-1  
**Universitas:** Universitas Pamulang  

> Catatan: Draft ini disusun berdasarkan implementasi aktual.  
> Bagian yang memerlukan bukti mahasiswa (screenshot, foto nyata, angka evaluasi real) ditandai **[PENDING]**.

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang

Pengolahan citra digital memungkinkan komputer mengekstrak informasi dari gambar. Salah satu penerapan sederhana namun relevan secara akademik adalah deteksi dan penghitungan objek berbentuk koin. Proses manual rentan terhadap kesalahan dan tidak efisien jika volume gambar bertambah.

Dengan memanfaatkan OpenCV dan pendekatan classical image processing, setiap tahap — mulai dari grayscale hingga contour filtering — dapat diamati, dijelaskan, dan diuji. Transparansi tersebut penting untuk pembelajaran mata kuliah Pengolahan Citra Digital.

### 1.2 Identifikasi Masalah

1. Bagaimana memisahkan objek koin dari latar pada citra digital?
2. Bagaimana menyaring kandidat objek agar noise dan bentuk nonlingkaran tidak ikut terhitung?
3. Bagaimana menampilkan seluruh tahap pengolahan agar proses dapat diaudit secara akademik?

### 1.3 Rumusan Masalah

1. Bagaimana mengimplementasikan pipeline pengolahan citra untuk mendeteksi koin menggunakan OpenCV?
2. Bagaimana menghitung jumlah koin secara otomatis berdasarkan contour yang valid?
3. Bagaimana mengevaluasi kinerja penghitungan pada skenario pengujian yang berbeda?

### 1.4 Tujuan Penelitian

1. Membangun aplikasi deteksi dan penghitungan koin berbasis classical image processing.
2. Mengintegrasikan minimal tiga teknik pengolahan citra dalam satu pipeline.
3. Menyediakan antarmuka yang menampilkan input, proses, dan output.
4. Menyusun pengujian dan dokumentasi sesuai ketentuan UAS.

### 1.5 Manfaat Project

- Bagi mahasiswa: memahami penerapan teori pengolahan citra pada kasus nyata.
- Bagi pembelajaran: menyediakan contoh modular yang dapat dimodifikasi.
- Bagi evaluasi akademik: menyediakan bukti pengujian yang dapat diverifikasi.

### 1.6 Batasan Masalah

1. Tidak mengidentifikasi nominal / nilai mata uang.
2. Tidak menggunakan deep learning (YOLO/CNN) pada scope utama.
3. Objek utama diasumsikan relatif bulat dan kontras terhadap latar.
4. Pemisahan koin yang sangat menempel terbatas tanpa metode watershed.
5. Validasi foto nyata dilakukan oleh mahasiswa setelah dataset tersedia.

---

## BAB II — DASAR TEORI

### 2.1 Pengolahan Citra Digital

Pengolahan citra digital adalah manipulasi citra oleh komputer untuk meningkatkan kualitas atau mengekstrak informasi.

### 2.2 Computer Vision

Computer vision bertujuan membuat sistem memahami isi visual. Pada project ini, pemahaman dibatasi pada deteksi dan counting objek koin.

### 2.3 Grayscale

Konversi citra berwarna ke intensitas satu kanal untuk menyederhanakan komputasi sebelum segmentasi.

### 2.4 Gaussian Blur

Filter Gaussian meredam noise dengan rata-rata tertimbang. Kernel harus berukuran ganjil positif.

### 2.5 Thresholding

Otsu menentukan ambang global otomatis. Adaptive threshold menyesuaikan ambang secara lokal untuk pencahayaan tidak merata.

### 2.6 Morphological Operations

Opening menghilangkan noise kecil; Closing menutup lubang dan menyambung bagian objek yang terputus.

### 2.7 Contour Detection

`findContours` mengekstrak batas objek pada mask biner. Mode eksternal menghindari kontur berlapis.

### 2.8 Circularity

Circularity = 4πArea / Perimeter². Semakin mendekati 1, semakin menyerupai lingkaran.

### 2.9 OpenCV

OpenCV adalah pustaka open-source untuk computer vision yang menyediakan fungsi filtering, thresholding, morphology, dan contour analysis.

---

## BAB III — PERANCANGAN DAN IMPLEMENTASI

### 3.1 Analisis Kebutuhan

**Fungsional:** upload gambar, preprocessing, segmentasi, deteksi, counting, visualisasi tahap, pengaturan parameter, unduhan hasil.  
**Nonfungsional:** modular, dapat diuji, mudah dipahami, berjalan di Windows.

### 3.2 Arsitektur Sistem

Lihat `docs/architecture.md`. UI Streamlit memanggil `run_pipeline()`; seluruh algoritma berada di paket `src/`.

### 3.3 Flowchart

```mermaid
flowchart LR
    A[Input] --> B[Grayscale]
    B --> C[Blur]
    C --> D[Threshold]
    D --> E[Morphology]
    E --> F[Contours]
    F --> G[Filter]
    G --> H[Count]
    H --> I[Visualize]
```

### 3.4 Dataset dan Sumber Gambar

1. **Synthetic** — dibuat dengan OpenCV (`scripts/generate_test_images.py`) untuk pengujian reproducible.  
2. **Real photos** — diambil mahasiswa; status awal **[PENDING]**.

Synthetic images tidak diklaim sebagai bukti akurasi dunia nyata.

### 3.5 Preprocessing

Implementasi di `src/preprocessing.py`: grayscale dan Gaussian blur berparameter.

### 3.6 Segmentasi

Implementasi di `src/segmentation.py`: Otsu/Adaptive + polarity + morphology opening/closing.

### 3.7 Algoritma Deteksi

Implementasi di `src/detection.py`: external contours + filter area/circularity/aspect ratio.

### 3.8 Penghitungan Koin

Implementasi di `src/counter.py`: jumlah kandidat valid = jumlah koin.

### 3.9 Implementasi Antarmuka

`app.py` menampilkan metric cards, perbandingan gambar, pipeline stages, tabel detail, export CSV, dan download PNG.

### 3.10 Library

Python, OpenCV, NumPy, Pillow, Streamlit, Pandas, Pytest.

---

## BAB IV — HASIL DAN PENGUJIAN

### 4.1 Hasil Implementasi Aplikasi

Aplikasi Streamlit berhasil menjalankan pipeline end-to-end dan menampilkan seluruh tahap pengolahan.

**Screenshot aplikasi:** **[PENDING — sisipkan hasil tangkapan layar ke `results/screenshots/`]**

| ID | Deskripsi Screenshot | File | Status |
|---|---|---|---|
| SS-01 | Halaman awal + sidebar | `results/screenshots/ss01_home.png` | PENDING |
| SS-02 | Original vs Detection | `results/screenshots/ss02_comparison.png` | PENDING |
| SS-03 | Pipeline stages | `results/screenshots/ss03_pipeline.png` | PENDING |
| SS-04 | Tabel detail deteksi | `results/screenshots/ss04_table.png` | PENDING |

### 4.2 Skenario Pengujian

Lihat `docs/testing_report.md` untuk tabel TC-001 s.d. TC-010 dan TC-R01 s.d. TC-R03.

### 4.3 Hasil Automated Testing (Synthetic)

```text
pytest: 32 passed in 0.60s (Python 3.12.10)
```

Evaluasi counting sintetik (`results/test_results/evaluation_results.md`):

- MAE = 0.25
- Exact Count Accuracy = 87.5%
- Kegagalan utama: TC-006 (koin bersentuhan) → predicted 0, actual 2

Metrik ini **tidak** diklaim sebagai akurasi foto dunia nyata.

### 4.4 Evaluasi Performa Counting

Metrik: Absolute Counting Error, MAE, Exact Count Accuracy, Processing Time.  
Hanya dihitung jika ground truth tersedia.

Hasil foto nyata: **[PENDING]**

### 4.5 Analisis Keterbatasan

1. Koin menempel dapat terhitung sebagai satu objek.  
2. Parameter sensitif terhadap kondisi pencahayaan.  
3. Objek bulat non-koin dapat lolos filter geometris.  
4. Tanpa ground truth lokasi objek, precision/recall spasial tidak dihitung.

---

## BAB V — KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

Project mengimplementasikan pipeline classical image processing untuk deteksi dan penghitungan koin menggunakan OpenCV, dilengkapi antarmuka Streamlit, pengujian otomatis pada data sintetik, serta dokumentasi akademik. Validasi akhir pada foto nyata masih memerlukan kelengkapan dataset mahasiswa.

### 5.2 Keterbatasan Aplikasi

Pemisahan objek bersentuhan terbatas; performa bergantung pada parameter dan kualitas citra.

### 5.3 Saran Pengembangan

1. Menambahkan distance transform + watershed untuk koin menempel.  
2. Menyediakan profil parameter per jenis latar.  
3. Memperluas evaluasi dengan anotasi bounding box jika diminta metrik spasial.  
4. Melengkapi pengujian foto nyata minimal tiga kondisi.

---

## DAFTAR PUSTAKA

Lihat `docs/references.md`.
