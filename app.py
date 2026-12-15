"""
Aplikasi GUI (Tkinter) untuk membandingkan running time Quick Sort
iteratif dan rekursif pada data nilai siswa.

Jalankan dengan:  python3 app.py
"""

import math
import sys
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ImportError as galat:
    raise SystemExit(
        "Tkinter belum terpasang.\n"
        "Ubuntu/Debian: sudo apt install python3-tk"
    ) from galat

import quicksort as qs

JUDUL = "Perbandingan Quick Sort Iteratif vs Rekursif"
SUBJUDUL = (
    "Data: Students Performance in Exams (Kaggle), 1000 siswa. "
    "Nilai akhir = rata-rata math, reading, writing. Diurutkan dari tertinggi."
)
SKENARIO = {
    "Data acak (average case)": "acak",
    "Sudah terurut (worst case)": "urut",
    "Hampir terurut, 5% diacak": "hampir",
}
UKURAN_DEFAULT = "1, 10, 100, 500, 1000, 2000, 5000, 10000"
MAKS_UKURAN = 20000


class Aplikasi:
    def __init__(self, root, base):
        self.root = root
        self.base = base

        root.title(JUDUL)
        lebar = min(960, root.winfo_screenwidth() - 80)
        tinggi = min(820, root.winfo_screenheight() - 80)
        root.geometry(f"{lebar}x{tinggi}")
        root.minsize(760, 640)

        utama = ttk.Frame(root, padding=12)
        utama.pack(fill="both", expand=True)

        ttk.Label(utama, text=JUDUL, font=("TkDefaultFont", 15, "bold")).pack(anchor="w")
        ttk.Label(utama, text=SUBJUDUL, wraplength=900).pack(anchor="w", pady=(2, 10))

        self.buat_kontrol(utama)

        self.notebook = ttk.Notebook(utama)
        self.notebook.pack(fill="both", expand=True, pady=(10, 0))
        self.buat_tab_tabel()
        self.buat_tab_grafik()
        self.buat_tab_top10()

        self.status = tk.StringVar(value="Siap.")
        ttk.Label(utama, textvariable=self.status).pack(anchor="w", pady=(8, 0))

    # ---------- Bagian antarmuka ----------

    def buat_kontrol(self, induk):
        kotak = ttk.LabelFrame(induk, text="Pengaturan", padding=10)
        kotak.pack(fill="x")

        baris = ttk.Frame(kotak)
        baris.pack(fill="x", pady=2)
        ttk.Label(baris, text="Algoritma:").pack(side="left")
        self.var_iter = tk.BooleanVar(value=True)
        self.var_rek = tk.BooleanVar(value=True)
        tk.Checkbutton(baris, text="Iteratif", variable=self.var_iter).pack(side="left", padx=(10, 4))
        tk.Checkbutton(baris, text="Rekursif", variable=self.var_rek).pack(side="left", padx=4)

        baris = ttk.Frame(kotak)
        baris.pack(fill="x", pady=4)
        ttk.Label(baris, text="Input size (pisahkan dengan koma):").pack(side="left")
        self.entri_ukuran = ttk.Entry(baris, width=48)
        self.entri_ukuran.insert(0, UKURAN_DEFAULT)
        self.entri_ukuran.pack(side="left", padx=(8, 0))

        baris = ttk.Frame(kotak)
        baris.pack(fill="x", pady=4)
        ttk.Label(baris, text="Skenario data:").pack(side="left")
        self.pilihan_skenario = ttk.Combobox(
            baris, values=list(SKENARIO), state="readonly", width=34
        )
        self.pilihan_skenario.current(0)
        self.pilihan_skenario.pack(side="left", padx=(8, 0))

        baris = ttk.Frame(kotak)
        baris.pack(fill="x", pady=(8, 0))
        self.tombol = ttk.Button(baris, text="Jalankan", command=self.jalankan)
        self.tombol.pack(side="left")
        ttk.Label(
            baris,
            text="Data uji diambil acak dari dataset; n > 1000 dilakukan resampling.",
        ).pack(side="left", padx=(10, 0))

    def buat_tab_tabel(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Tabel hasil")

        kolom = ("n", "iteratif", "rekursif")
        self.tabel = ttk.Treeview(tab, columns=kolom, show="headings", height=12)
        for kunci, judul in zip(kolom, ("n", "Iteratif (ms)", "Rekursif (ms)")):
            self.tabel.heading(kunci, text=judul)
            self.tabel.column(kunci, anchor="center", width=200)
        self.tabel.tag_configure("error", foreground="#b3261e")

        gulir = ttk.Scrollbar(tab, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

    def buat_tab_grafik(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Grafik")

        # Data terakhir disimpan supaya grafik bisa digambar ulang saat jendela di-resize.
        self.hasil = []
        self.label_terpilih = ""
        self.pakai_iter_terakhir = True
        self.pakai_rek_terakhir = True

        self.grafik = tk.Canvas(
            tab, background="white", highlightthickness=1, highlightbackground="#cccccc"
        )
        self.grafik.pack(fill="both", expand=True)
        self.grafik.bind("<Configure>", lambda _event: self.gambar_grafik())

    @staticmethod
    def batas_atas(nilai):
        """Membulatkan batas atas grafik ke angka yang mudah dibaca."""
        if nilai <= 0:
            return 1.0
        pangkat = 10 ** math.floor(math.log10(nilai))
        for faktor in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
            if nilai <= faktor * pangkat:
                return faktor * pangkat
        return 10 * pangkat

    def gambar_grafik(self):
        """Menggambar grafik garis running time memakai Canvas Tkinter."""
        kanvas = self.grafik
        kanvas.delete("all")

        lebar = kanvas.winfo_width()
        tinggi = kanvas.winfo_height()
        if lebar < 120 or tinggi < 120:
            return

        if not self.hasil:
            kanvas.create_text(
                lebar / 2, tinggi / 2,
                text="Belum ada hasil.\nAtur pilihan di atas lalu tekan Jalankan.",
                justify="center", fill="#666",
            )
            return

        kiri, kanan, atas, bawah = 72, 24, 48, 58
        x0, y0 = kiri, atas
        x1, y1 = lebar - kanan, tinggi - bawah

        seri = []
        if self.pakai_iter_terakhir:
            seri.append(("Iteratif", "#1f77b4", [b["iteratif"] for b in self.hasil]))
        if self.pakai_rek_terakhir:
            seri.append(("Rekursif", "#d62728", [b["rekursif"] for b in self.hasil]))

        semua_nilai = [nilai for _, _, data in seri for nilai in data if nilai is not None]
        nilai_maks = self.batas_atas((max(semua_nilai) if semua_nilai else 1.0) * 1.05)

        def x_ke_layar(i):
            # Jarak antar ukuran input dibuat sama (seperti grafik kategori)
            if len(self.hasil) == 1:
                return (x0 + x1) / 2
            langkah = (x1 - x0) / (len(self.hasil) - 1)
            return x0 + i * langkah

        def y_ke_layar(nilai):
            return y1 - (nilai / nilai_maks) * (y1 - y0)

        # Kisi horizontal + label sumbu Y
        for i in range(6):
            nilai_tick = nilai_maks * i / 5
            y = y1 - (y1 - y0) * i / 5
            kanvas.create_line(x0, y, x1, y, fill="#e8e8e8")
            if nilai_maks >= 100:
                teks = f"{nilai_tick:.0f}"
            elif nilai_maks >= 10:
                teks = f"{nilai_tick:.1f}"
            else:
                teks = f"{nilai_tick:.3f}"
            kanvas.create_text(
                x0 - 8, y, text=teks, anchor="e", fill="#444", font=("TkDefaultFont", 8)
            )

        # Sumbu X dan Y
        kanvas.create_line(x0, y0, x0, y1, fill="#888")
        kanvas.create_line(x0, y1, x1, y1, fill="#888")

        for i, baris in enumerate(self.hasil):
            kanvas.create_text(
                x_ke_layar(i), y1 + 16, text=str(baris["n"]),
                fill="#444", font=("TkDefaultFont", 8),
            )

        # Judul dan label sumbu
        kanvas.create_text(
            (x0 + x1) / 2, 18,
            text=f"Skenario: {self.label_terpilih}",
            font=("TkDefaultFont", 10, "bold"),
        )
        kanvas.create_text((x0 + x1) / 2, tinggi - 12, text="Ukuran input (n)")
        kanvas.create_text(16, (y0 + y1) / 2, text="Waktu (ms)", angle=90)
        kanvas.create_text(
            x0, tinggi - 12, text="SO = Stack Overflow",
            anchor="w", fill="#666", font=("TkDefaultFont", 8),
        )

        # Garis dan titik data; None (stack overflow) membuat garis terputus
        for _nama, warna, data in seri:
            titik = [
                None if nilai is None else (x_ke_layar(i), y_ke_layar(nilai))
                for i, nilai in enumerate(data)
            ]
            for a, b in zip(titik, titik[1:]):
                if a is not None and b is not None:
                    kanvas.create_line(a[0], a[1], b[0], b[1], fill=warna, width=2)
            for p in titik:
                if p is not None:
                    r = 3
                    kanvas.create_oval(
                        p[0] - r, p[1] - r, p[0] + r, p[1] + r, fill=warna, outline=warna
                    )
            # Tandai titik yang gagal diukur (RecursionError)
            for i, nilai in enumerate(data):
                if nilai is None:
                    kanvas.create_text(
                        x_ke_layar(i), y1 - 10, text="SO",
                        fill="#b3261e", font=("TkDefaultFont", 8, "bold"),
                    )

        # Legenda di kanan atas
        posisi_x = x1
        for nama, warna, _data in reversed(seri):
            teks_id = kanvas.create_text(
                posisi_x, y0 + 8, text=nama, anchor="e", fill="#333"
            )
            kotak = kanvas.bbox(teks_id)
            kanvas.create_line(kotak[0] - 30, y0 + 8, kotak[0] - 8, y0 + 8, fill=warna, width=3)
            posisi_x = kotak[0] - 45

    def buat_tab_top10(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Contoh urutan")

        ttk.Label(tab, text="10 nilai tertinggi dari 1000 data asli").pack(anchor="w", pady=(0, 6))
        kolom = ("peringkat", "gender", "math", "reading", "writing", "nilai")
        judul = ("Peringkat", "Gender", "Math", "Reading", "Writing", "Nilai akhir")
        lebar = (90, 110, 90, 90, 90, 110)

        self.tabel_top = ttk.Treeview(tab, columns=kolom, show="headings", height=10)
        for kunci, teks, w in zip(kolom, judul, lebar):
            self.tabel_top.heading(kunci, text=teks)
            self.tabel_top.column(kunci, anchor="center", width=w)
        self.tabel_top.pack(fill="both", expand=True)

    # ---------- Bagian aksi ----------

    def jalankan(self):
        pakai_iter = self.var_iter.get()
        pakai_rek = self.var_rek.get()

        if not pakai_iter and not pakai_rek:
            messagebox.showwarning("Peringatan", "Pilih minimal satu algoritma.")
            return

        try:
            ukuran = sorted({
                int(bagian) for bagian in self.entri_ukuran.get().split(",") if bagian.strip()
            })
        except ValueError:
            messagebox.showerror(
                "Input tidak valid", "Input size harus berupa angka yang dipisahkan koma."
            )
            return

        ukuran = [n for n in ukuran if n > 0]
        if not ukuran:
            messagebox.showerror(
                "Input tidak valid", "Isi minimal satu input size lebih dari 0."
            )
            return
        if max(ukuran) > MAKS_UKURAN:
            messagebox.showerror(
                "Input terlalu besar", f"Ukuran maksimal {MAKS_UKURAN} untuk aplikasi ini."
            )
            return

        skenario = SKENARIO[self.pilihan_skenario.get()]

        self.tombol.config(state="disabled")
        self.root.config(cursor="watch")
        self.status.set("Menjalankan...")
        self.root.update_idletasks()

        try:
            hasil = qs.jalankan_pengujian(
                ukuran, self.base, pakai_iter, pakai_rek, skenario, self.lapor_progres
            )
            self.isi_tabel(hasil, pakai_iter, pakai_rek)
            self.isi_grafik(hasil, pakai_iter, pakai_rek, self.pilihan_skenario.get())
            self.isi_top10(pakai_iter)
            self.status.set("Selesai.")
        except Exception as galat:  # tampilkan kesalahan agar mudah diperbaiki
            messagebox.showerror("Terjadi kesalahan", str(galat))
            self.status.set("Gagal.")
        finally:
            self.tombol.config(state="normal")
            self.root.config(cursor="")
            self.root.update_idletasks()

    def lapor_progres(self, n):
        self.status.set(f"Menghitung n = {n} ...")
        self.root.update_idletasks()

    def isi_tabel(self, hasil, pakai_iter, pakai_rek):
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        for baris in hasil:
            nilai_iter = self.format_waktu(baris["iteratif"], pakai_iter)
            nilai_rek = self.format_waktu(baris["rekursif"], pakai_rek)
            tag = ("error",) if "Stack" in nilai_iter or "Stack" in nilai_rek else ()
            self.tabel.insert(
                "", "end",
                values=(baris["n"], nilai_iter, nilai_rek),
                tags=tag,
            )

    @staticmethod
    def format_waktu(nilai, dipakai):
        if not dipakai:
            return "-"
        if nilai is None:
            return "Stack Overflow"
        return f"{nilai:.4f}"

    def isi_grafik(self, hasil, pakai_iter, pakai_rek, label_skenario):
        self.hasil = hasil
        self.pakai_iter_terakhir = pakai_iter
        self.pakai_rek_terakhir = pakai_rek
        self.label_terpilih = label_skenario
        self.gambar_grafik()

    def isi_top10(self, pakai_iter):
        data = [dict(siswa) for siswa in self.base]
        if pakai_iter:
            qs.quick_sort_iteratif(data)
        else:
            qs.quick_sort_rekursif(data)

        for item in self.tabel_top.get_children():
            self.tabel_top.delete(item)
        for peringkat, siswa in enumerate(data[:10], start=1):
            self.tabel_top.insert(
                "", "end",
                values=(
                    peringkat,
                    siswa["gender"],
                    siswa["math"],
                    siswa["reading"],
                    siswa["writing"],
                    f"{siswa['nilai']:.2f}",
                ),
            )


def main():
    # Batas rekursi Python dinaikkan agar n = 1000-2000 pada data terurut masih jalan.
    # Di atas itu RecursionError ditangkap dan ditampilkan sebagai "Stack Overflow".
    sys.setrecursionlimit(4000)

    jalur = Path(__file__).with_name("StudentsPerformance.csv")
    if not jalur.exists():
        raise SystemExit(f"Dataset tidak ditemukan: {jalur}")

    base = qs.muat_data(jalur)

    root = tk.Tk()
    try:
        ttk.Style(root).theme_use("clam")
    except tk.TclError:
        pass
    Aplikasi(root, base)
    root.mainloop()


if __name__ == "__main__":
    main()
