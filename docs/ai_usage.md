# AI Usage Disclosure

**Project:** Automatic Coin Detection & Counter  
**Mahasiswa:** Moh Pidal Mudrika (NIM 241011400341)  
**Mata Kuliah:** Pengolahan Citra Digital — Universitas Pamulang

## Pernyataan Integritas

Project ini dikembangkan dengan bantuan Artificial Intelligence (AI assistant / coding agent).  
Mahasiswa **tidak** mengklaim bahwa seluruh source code ditulis tanpa bantuan AI.

Mahasiswa bertanggung jawab untuk:

- Memahami alur algoritma classical image processing yang digunakan.
- Mampu menjelaskan setiap tahap pipeline saat presentasi/ujian.
- Memodifikasi parameter dan kode secara mandiri.
- Melakukan pengujian foto nyata dan merekam video demonstrasi.
- Memastikan laporan dan klaim hasil sesuai bukti aktual.

## Kontribusi AI

| Area | Peran AI | Peran Mahasiswa |
|---|---|---|
| Perencanaan arsitektur | Menyusun struktur folder modular `src/`, pemisahan UI vs engine | Menyetujui scope UAS, memastikan tidak overengineering |
| Implementasi kode | Menulis modul OpenCV, Streamlit UI, scripts, tests | Review, pelajari, uji ulang, sesuaikan parameter |
| Debugging | Perbaikan error validasi, konfigurasi, pipeline | Reproduksi bug, validasi perbaikan |
| Penyusunan pengujian | Test case TC-001..TC-010, generator gambar sintetik | Menjalankan pytest, menambah foto nyata |
| Dokumentasi | README, arsitektur, penjelasan algoritma, draft laporan, skrip presentasi | Edit sesuai gaya penulisan sendiri, lengkapi screenshot & hasil nyata |

## Yang Tidak Dilakukan AI

- Mengambil foto koin nyata milik mahasiswa.
- Merekam video presentasi.
- Mengunggah video ke platform publik.
- Membuat klaim akurasi fiktif terhadap data yang belum diuji.
- Menggunakan model deep learning pada scope utama.

## Cara Mahasiswa Mempertanggungjawabkan

1. Baca `docs/algorithm_explanation.md` dan jelaskan circularity dengan rumus sendiri.
2. Ubah `min_circularity` / `blur_kernel_size` di aplikasi dan amati dampaknya.
3. Baca `src/pipeline.py` lalu tunjukkan pemanggilan tiap tahap.
4. Jalankan `pytest` dan evaluation script, simpan bukti.
5. Lengkapi BAB IV laporan dengan hasil foto nyata + screenshot.

## Catatan

Pengungkapan ini dibuat agar penggunaan AI transparan sesuai etika akademik.  
Jika kebijakan kelas mensyaratkan format disclosure berbeda, sesuaikan dokumen ini tanpa menghapus substansi transparansi.
