"""
Implementasi Quick Sort iteratif dan rekursif untuk mengurutkan data nilai siswa
berdasarkan nilai akhir (rata-rata math, reading, writing), dari tertinggi ke terendah.

Bagian ini sengaja dipisah dari GUI agar mudah dibaca dan dijelaskan saat presentasi.
"""

import csv
import random
import sys
import time
from pathlib import Path


def muat_data(jalur):
    """Membaca StudentsPerformance.csv menjadi daftar dict siswa."""
    data = []
    with open(jalur, newline="", encoding="utf-8") as berkas:
        for baris in csv.DictReader(berkas):
            math = int(baris["math score"])
            reading = int(baris["reading score"])
            writing = int(baris["writing score"])
            data.append({
                "gender": baris["gender"],
                "math": math,
                "reading": reading,
                "writing": writing,
                "nilai": (math + reading + writing) / 3,
            })
    return data


def partisi(data, lo, hi):
    """
    Partisi Lomuto dengan pivot = elemen terakhir, urutan menurun.
    Elemen yang nilainya >= pivot dipindah ke kiri, sehingga nilai tertinggi di depan.
    """
    pivot = data[hi]["nilai"]
    i = lo - 1
    for j in range(lo, hi):
        if data[j]["nilai"] >= pivot:
            i += 1
            data[i], data[j] = data[j], data[i]
    data[i + 1], data[hi] = data[hi], data[i + 1]
    return i + 1


def quick_sort_iteratif(data):
    """
    Quick Sort tanpa rekursi: batas sub-array disimpan di stack manual (list).
    """
    stack = [(0, len(data) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo < hi:
            p = partisi(data, lo, hi)
            stack.append((lo, p - 1))   # sub-array kiri
            stack.append((p + 1, hi))   # sub-array kanan
    return data


def quick_sort_rekursif(data, lo=0, hi=None):
    """
    Quick Sort rekursif: fungsi memanggil dirinya sendiri untuk sub-array kiri
    dan kanan. Stack dikelola otomatis oleh Python.
    """
    if hi is None:
        hi = len(data) - 1
    if lo < hi:
        p = partisi(data, lo, hi)
        quick_sort_rekursif(data, lo, p - 1)
        quick_sort_rekursif(data, p + 1, hi)
    return data


def buat_data(base, n, skenario="acak"):
    """
    Membuat data uji berukuran n dari dataset base.

    - n <= 1000 : ambil acak tanpa pengulangan (random.sample)
    - n > 1000  : resampling acak (random.choices)
    - skenario "urut"   : data sudah terurut menurun (worst case untuk pivot terakhir)
    - skenario "hampir" : data terurut, lalu 5% posisi ditukar acak
    """
    if n <= len(base):
        data = random.sample(base, n)
    else:
        data = random.choices(base, k=n)

    if skenario != "acak":
        data.sort(key=lambda siswa: siswa["nilai"], reverse=True)
        if skenario == "hampir":
            jumlah_tukar = max(1, int(n * 0.05))
            for _ in range(jumlah_tukar):
                i = random.randrange(n)
                j = random.randrange(n)
                data[i], data[j] = data[j], data[i]

    return data


def ukur(fungsi, data):
    """
    Mengukur running time rata-rata (ms) dari `fungsi` pada salinan `data`.
    Mengembalikan None jika terjadi RecursionError (stack overflow).
    """
    n = len(data)
    if n <= 100:
        ulangan = 30
    elif n <= 1000:
        ulangan = 5
    else:
        ulangan = 1

    salinan = [data[:] for _ in range(ulangan)]  # salinan dibuat di luar area pengukuran
    try:
        mulai = time.perf_counter()
        for satu in salinan:
            fungsi(satu)
        selesai = time.perf_counter()
        return (selesai - mulai) * 1000 / ulangan
    except RecursionError:
        return None


def jalankan_pengujian(ukuran, base, pakai_iteratif=True, pakai_rekursif=True,
                       skenario="acak", progres=None):
    """
    Menjalankan pengujian untuk setiap ukuran input.
    `progres` adalah fungsi opsional yang dipanggil dengan n sebelum diukur
    (dipakai GUI untuk menampilkan status).
    """
    hasil = []
    for n in ukuran:
        data = buat_data(base, n, skenario)
        if progres is not None:
            progres(n)
        hasil.append({
            "n": n,
            "iteratif": ukur(quick_sort_iteratif, data) if pakai_iteratif else None,
            "rekursif": ukur(quick_sort_rekursif, data) if pakai_rekursif else None,
        })
    return hasil


def terurut_menurun(data):
    """True jika data sudah terurut menurun berdasarkan nilai akhir."""
    return all(data[i]["nilai"] >= data[i + 1]["nilai"] for i in range(len(data) - 1))


def _main_cli():
    """Mode terminal untuk mengumpulkan angka running time (opsional)."""
    jalur = Path(__file__).with_name("StudentsPerformance.csv")
    if not jalur.exists():
        raise SystemExit(f"Dataset tidak ditemukan: {jalur}")

    skenario = sys.argv[1] if len(sys.argv) > 1 else "acak"
    if skenario not in ("acak", "urut", "hampir"):
        raise SystemExit("Skenario harus salah satu dari: acak | urut | hampir")

    base = muat_data(jalur)
    ukuran = [1, 10, 100, 500, 1000, 2000, 5000, 10000]

    print(f"Skenario: {skenario}")
    print(f"{'n':>8} | {'Iteratif (ms)':>14} | {'Rekursif (ms)':>14}")
    print("-" * 46)
    for baris in jalankan_pengujian(ukuran, base, True, True, skenario):
        it = "Stack Overflow" if baris["iteratif"] is None else f"{baris['iteratif']:.4f}"
        rek = "Stack Overflow" if baris["rekursif"] is None else f"{baris['rekursif']:.4f}"
        print(f"{baris['n']:>8} | {it:>14} | {rek:>14}")


if __name__ == "__main__":
    _main_cli()
