# Penjelasan Algoritma

Dokumen ini menjelaskan setiap teknik pengolahan citra yang digunakan, dalam bahasa yang mudah dipahami mahasiswa.

---

## 1. Grayscale Conversion

**Definisi:** Mengubah citra berwarna (BGR/RGB) menjadi citra intensitas satu kanal.

**Tujuan:** Mengurangi kompleksitas informasi warna sebelum segmentasi, sehingga pemisahan objek–latar berfokus pada kecerahan.

**Cara kerja:** OpenCV menghitung intensitas dari kanal biru, hijau, dan merah.

**Implementasi OpenCV:** `cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)`

**Parameter:** Tidak ada parameter utama.

**Pengaruh / Keterbatasan:** Informasi warna hilang; dua objek berbeda warna tetapi intensitas sama sulit dibedakan.

---

## 2. Gaussian Blur

**Definisi:** Penyaringan citra dengan kernel Gaussian untuk meredam noise frekuensi tinggi.

**Tujuan:** Menghaluskan noise agar thresholding lebih stabil.

**Cara kerja:** Setiap piksel diganti dengan rata-rata tertimbang tetangga sesuai distribusi Gaussian.

**Implementasi OpenCV:** `cv2.GaussianBlur(gray, (k, k), 0)` dengan `k` ganjil positif.

**Parameter:** `blur_kernel_size` (default 5).

**Pengaruh perubahan parameter:**
- Kernel kecil (3): detail tetap tajam, noise kurang teredam.
- Kernel besar (9–15): lebih halus, tepi objek melemah, koin berdekatan lebih mudah menyatu.

**Keterbatasan:** Over-blurring dapat mengaburkan batas koin.

---

## 3. Thresholding

**Definisi:** Mengubah citra grayscale menjadi citra biner (hitam/putih).

### 3.1 Otsu Thresholding (default)

**Tujuan:** Menentukan ambang global otomatis dengan meminimalkan ragam dalam kelas.

**Implementasi:** `cv2.threshold(..., cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)`

**Cocok untuk:** Pencahayaan relatif merata.

### 3.2 Adaptive Thresholding

**Tujuan:** Ambang lokal per-neighborhood untuk pencahayaan tidak merata.

**Implementasi:** `cv2.adaptiveThreshold(..., cv2.ADAPTIVE_THRESH_GAUSSIAN_C, ...)`

**Parameter:** `adaptive_block_size`, `adaptive_c`.

### Foreground Polarity

- `dark`: koin lebih gelap → `THRESH_BINARY_INV` agar koin menjadi putih.
- `light`: koin lebih terang → `THRESH_BINARY`.

**Syarat penting:** Foreground objek harus putih (255) sebelum contour detection.

**Keterbatasan:** Latar bertekstur menghasilkan banyak region palsu; Otsu gagal jika histogram bimodal buruk.

---

## 4. Morphological Operations

**Definisi:** Operasi berbasis structuring element pada citra biner.

### Opening

Erosi diikuti dilasi → menghapus noise kecil / speckles.

### Closing

Dilasi diikuti erosi → menutup lubang kecil dan menyambung tepi putus.

**Implementasi:** `cv2.morphologyEx` dengan `cv2.MORPH_ELLIPSE`.

**Parameter:** `morph_kernel_size`, `morph_iterations`.

**Pengaruh:** Kernel/iterasi terlalu besar dapat mengikis koin kecil atau menggabungkan objek berdekatan.

---

## 5. Contour Detection

**Definisi:** Menemukan batas objek pada mask biner.

**Implementasi:** `cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)`

**Alasan RETR_EXTERNAL:** Menghindari penghitungan kontur lubang dalam sebagai objek terpisah.

---

## 6. Circularity & Object Filtering

**Formula:**

\[
\text{Circularity} = \frac{4\pi \times \text{Area}}{\text{Perimeter}^2}
\]

Nilai mendekati 1.0 → bentuk mendekati lingkaran sempurna.

**Filter yang digunakan:**
- Minimum / maximum area
- Minimum circularity
- Aspect ratio bounding box
- Perimeter harus > 0 (aman terhadap pembagian nol)

**Keterbatasan:** Objek bulat non-koin dapat lolos filter; koin elips akibat sudut kamera dapat tertolak jika ambang circularity terlalu tinggi.

---

## 7. Coin Counting & Visualization

Setiap contour valid mendapat Coin ID, pusat, area, perimeter, circularity, dan enclosing circle. Jumlah koin = jumlah kandidat valid. Overlay digambar pada **salinan** gambar asli (hijau + nomor + total).
