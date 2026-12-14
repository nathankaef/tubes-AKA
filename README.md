# Perbandingan Quick Sort Iteratif vs Rekursif

Tugas Besar Analisis Kompleksitas Algoritma, Semester Ganjil 2026/2027 (Kelas IF-05-02, Kelompok VRO).

## Anggota
- 108072530013 / Muhammad Rozan Hamdani Zuhdi
- 108072500092 / Nathanza Khiardjuda Feba
- 108072500155 / Muhammad Rifqi Maulana

## Deskripsi
Aplikasi web sederhana untuk membandingkan running time Quick Sort versi iteratif (stack eksplisit) dan rekursif dalam mengurutkan data nilai siswa berdasarkan nilai akhir (rata-rata math, reading, writing), dari tertinggi ke terendah.

Dataset: [Students Performance in Exams (Kaggle)](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams), 1000 siswa. Untuk input size > 1000, data diambil ulang secara acak (resampling) dari dataset.

## Fitur
1. Antarmuka utama satu halaman
2. Pilihan algoritma: iteratif, rekursif, atau keduanya
3. Input size dapat ditentukan pengguna
4. Tabel perbandingan running time iteratif vs rekursif
5. Grafik running time (sumbu X = n, sumbu Y = waktu ms)

Skenario pengujian: data acak (average case), sudah terurut (worst case), dan hampir terurut (5% diacak). Pivot yang digunakan adalah elemen terakhir (partisi Lomuto).

## Kompleksitas
| Kasus | Kompleksitas |
|---|---|
| Rata-rata (data acak) | O(n log n) |
| Terburuk (data terurut) | O(n²) |

## Cara menjalankan
Buka file `index.html` di browser (butuh koneksi internet untuk memuat Chart.js).

## File
- `index.html`: aplikasi (kode algoritma ada di bagian `<script>`, dataset sudah tertanam di dalamnya)
- `StudentsPerformance.csv`: dataset asli dari Kaggle
