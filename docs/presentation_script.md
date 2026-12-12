# Presentation Script (7–9 menit)

**Judul:** Automatic Coin Detection & Counter  
**Mahasiswa:** Moh Pidal Mudrika — NIM 241011400341  
**Bahasa:** Indonesia, natural, siap dibacakan.

> **Wajib:** Video direkam dengan aplikasi yang benar-benar berjalan.  
> **Wajib:** Upload video dengan visibilitas **Public** (bukan Private / Unlisted).

---

## 00:00–00:40 — Identitas & Judul

Assalamu’alaikum / Selamat pagi.  
Perkenalkan, saya **Moh Pidal Mudrika**, NIM **241011400341**, mahasiswa Teknik Informatika Universitas Pamulang.  

Project UAS Pengolahan Citra Digital saya berjudul:  
**Implementasi Pengolahan Citra Digital untuk Deteksi dan Penghitungan Jumlah Koin Secara Otomatis Menggunakan OpenCV.**

---

## 00:40–01:30 — Latar Belakang & Tujuan

Menghitung koin secara manual pada banyak gambar memakan waktu dan rawan salah.  
Project ini membangun aplikasi yang menerima gambar, menampilkan setiap tahap pengolahan citra, mendeteksi objek berbentuk koin, lalu menghitung jumlahnya secara otomatis.

Fokus saya **bukan** mengenali nominal uang, melainkan **deteksi dan counting**.  
Metode yang digunakan adalah classical image processing dengan OpenCV, tanpa deep learning, agar setiap algoritma dapat dijelaskan secara akademik.

---

## 01:30–03:00 — Flowchart & Algoritma

Pipeline aplikasi:

1. **Grayscale** — menyederhanakan informasi warna.  
2. **Gaussian Blur** — meredam noise.  
3. **Thresholding** — memisahkan objek dari latar (Otsu default, Adaptive alternatif).  
4. **Morphology** — Opening menghapus noise kecil, Closing menutup lubang.  
5. **Contour Detection** — mencari batas objek eksternal.  
6. **Filtering** — area, circularity, dan aspect ratio.  
7. **Counting & Visualization** — menampilkan lingkaran hijau dan nomor koin.

Rumus circularity:

`Circularity = 4 × π × Area / Perimeter²`

Nilai mendekati 1 berarti bentuk semakin bulat.

---

## 03:00–05:00 — Demonstrasi Aplikasi

*(Layar: jalankan `streamlit run app.py`)*

1. Tunjukkan header dan sidebar.  
2. Upload `dataset/sample_images/tc002_five_coins.png`.  
3. Klik **Proses Gambar**.  
4. Tunjukkan metric: Total Coins, Resolution, Processing Time, Average Circularity.  
5. Bandingkan Original vs Detection Result.  
6. Scroll pipeline stages: grayscale → blur → binary → morph → final.  
7. Tunjukkan tabel detail Coin ID, Area, Perimeter, Circularity, Center.

---

## 05:00–06:30 — Minimal Tiga Kondisi Pengujian Nyata

*(Ganti dengan foto nyata setelah tersedia)*

1. **Satu koin** — tunjukkan hasil count = 1.  
2. **Beberapa koin terpisah** — tunjukkan count sesuai ground truth.  
3. **Kondisi sulit** (bayangan / berdekatan / noise) — jelaskan berhasil atau keterbatasan.

Jika foto nyata belum siap saat latihan, gunakan sintetik TC-001, TC-002, TC-004, tetapi pada video final **wajib** menampilkan foto nyata.

---

## 06:30–07:30 — Source Code & Perubahan Parameter

Buka `src/pipeline.py` dan jelaskan bahwa UI hanya memanggil `run_pipeline`.  
Tunjukkan `src/detection.py` untuk filter circularity.

**Demo parameter (wajib):**

1. Naikkan **Gaussian Blur kernel** (mis. 5 → 15): noise berkurang, detail tepi melemah.  
2. Ganti threshold **Otsu → Adaptive** pada gambar pencahayaan tidak merata.  
3. Turunkan / naikkan **minimum circularity**: terlalu tinggi menolak koin elips; terlalu rendah menerima objek non-koin.

Jelaskan dampaknya terhadap jumlah deteksi.

---

## 07:30–08:30 — Keterbatasan & Kesimpulan

Keterbatasan:

- Koin menempel bisa terdeteksi sebagai satu objek.  
- Latar bertekstur dapat memunculkan false positive.  
- Parameter perlu disesuaikan per kondisi foto.

Kesimpulan: classical image processing cukup untuk membangun sistem deteksi dan penghitungan koin yang transparan tahapannya, mudah dijelaskan, dan dapat diuji.  

Terima kasih.

---

## Checklist Rekaman

- [ ] Aplikasi berjalan tanpa error
- [ ] Wajah/suara jelas; kode dan UI terbaca
- [ ] Minimal 3 kondisi pengujian nyata
- [ ] Demo ubah parameter + dampaknya
- [ ] Upload **Public**
