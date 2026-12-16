# Perbandingan Quick Sort Iteratif vs Rekursif

Tugas Besar Analisis Kompleksitas Algoritma — Kelas IF-05-02, Kelompok VRO.

## Anggota
- 108072530013 / Muhammad Rozan Hamdani Zuhdi
- 108072500092 / Nathanza Khiardjuda Feba
- 108072500155 / Muhammad Rifqi Maulana

## Deskripsi
Aplikasi desktop Python (Tkinter) untuk membandingkan waktu eksekusi Quick Sort iteratif dan rekursif dalam mengurutkan siswa berdasarkan nilai akhir (rata-rata math, reading, writing), dari tertinggi ke terendah.

Dataset: [Students Performance in Exams (Kaggle)](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams), 1000 siswa. Untuk input size > 1000, data diambil ulang secara acak (resampling).

## Cara Menjalankan
Butuh Python 3 dan Tkinter.

```bash
python app.py
```

Mode terminal:

```bash
python quicksort.py acak   # atau: urut | hampir
```

## File
- `app.py` — aplikasi GUI Tkinter
- `quicksort.py` — algoritma Quick Sort iteratif & rekursif dan pengukuran waktu
- `StudentsPerformance.csv` — dataset
