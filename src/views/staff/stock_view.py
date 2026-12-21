
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from models.bahan_baku import BahanBaku


# Konstanta warna
WARNA_BG = "#F4F6F9"
WARNA_UTAMA = "#E85D3F"
WARNA_TEKS = "#263445"
WARNA_ABU = "#7B8794"
WARNA_HIJAU = "#218838"
WARNA_MERAH = "#D64545"


class StockView:

    # HALAMAN PERSEDIAAN
 
    def buat_halaman_persediaan(self):
        halaman = tk.Frame(
            self.area_halaman,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1
        )

        self.semua_halaman["Persediaan"] = halaman

        bagian_atas = tk.Frame(halaman, bg="white")
        bagian_atas.pack(fill="x", padx=15, pady=12)

        tk.Label(
            bagian_atas,
            text="Pengelolaan Bahan Baku",
            font=("Segoe UI", 13, "bold"),
            fg=WARNA_TEKS,
            bg="white"
        ).pack(side="left")

        self.label_peringatan_stok = tk.Label(
            bagian_atas,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=WARNA_MERAH,
            bg="white"
        )
        self.label_peringatan_stok.pack(side="right")

        # Pencarian dan filter

        bagian_filter = tk.Frame(halaman, bg="white")
        bagian_filter.pack(fill="x", padx=15, pady=(0, 10))

        self.var_cari_stok = tk.StringVar()

        self.input_cari_stok = tk.Entry(
            bagian_filter,
            textvariable=self.var_cari_stok,
            width=25
        )
        self.input_cari_stok.pack(side="left", ipady=5)

        self.input_cari_stok.bind(
            "<KeyRelease>",
            lambda event: self.tampilkan_stok()
        )

        self.var_filter_stok = tk.StringVar(value="Semua Stok")

        self.filter_stok = ttk.Combobox(
            bagian_filter,
            textvariable=self.var_filter_stok,
            values=[
                "Semua Stok",
                "Stok Aman",
                "Stok Menipis",
                "Stok Habis"
            ],
            state="readonly",
            width=18
        )
        self.filter_stok.pack(side="left", padx=10)

        self.filter_stok.bind(
            "<<ComboboxSelected>>",
            lambda event: self.tampilkan_stok()
        )

        # Tombol pengelolaan

        frame_tombol = tk.Frame(halaman, bg="white")
        frame_tombol.pack(fill="x", padx=15, pady=(0, 12))

        tk.Button(
            frame_tombol,
            text="+ Tambah Bahan",
            command=self.tambah_bahan,
            bg=WARNA_UTAMA,
            fg="white",
            relief="flat",
            padx=12,
            pady=8
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            frame_tombol,
            text="Edit Bahan",
            command=self.edit_bahan,
            bg="#3478C8",
            fg="white",
            relief="flat",
            padx=12,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            frame_tombol,
            text="Hapus Bahan",
            command=self.hapus_bahan,
            bg=WARNA_MERAH,
            fg="white",
            relief="flat",
            padx=12,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            frame_tombol,
            text="Riwayat Stok",
            command=self.lihat_riwayat_stok,
            bg="#596579",
            fg="white",
            relief="flat",
            padx=12,
            pady=8
        ).pack(side="left", padx=5)

        # Tabel stok

        frame_tabel = tk.Frame(halaman, bg="white")
        frame_tabel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        kolom = (
            "kode",
            "nama",
            "stok",
            "minimum",
            "kedaluwarsa",
            "keterangan"
        )

        self.tabel_stok = ttk.Treeview(
            frame_tabel,
            columns=kolom,
            show="headings"
        )

        judul = {
            "kode": "Kode",
            "nama": "Nama Bahan",
            "stok": "Stok",
            "minimum": "Stok Minimum",
            "kedaluwarsa": "Kedaluwarsa",
            "keterangan": "Keterangan"
        }

        for key, teks in judul.items():
            self.tabel_stok.heading(key, text=teks)

        self.tabel_stok.column(
            "kode", width=90, anchor="center"
        )
        self.tabel_stok.column("nama", width=150)
        self.tabel_stok.column(
            "stok", width=100, anchor="center"
        )
        self.tabel_stok.column(
            "minimum", width=110, anchor="center"
        )
        self.tabel_stok.column(
            "kedaluwarsa", width=130, anchor="center"
        )
        self.tabel_stok.column(
            "keterangan", width=130, anchor="center"
        )

        scrollbar = ttk.Scrollbar(
            frame_tabel,
            orient="vertical",
            command=self.tabel_stok.yview
        )

        self.tabel_stok.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabel_stok.pack(
            side="left",
            fill="both",
            expand=True
        )
        scrollbar.pack(side="right", fill="y")

        self.tabel_stok.tag_configure(
            "menipis",
            foreground=WARNA_MERAH
        )

        self.tabel_stok.tag_configure(
            "aman",
            foreground=WARNA_HIJAU
        )

        self.tabel_stok.tag_configure(
            "habis",
            foreground="#8B0000"
        )

    # MENGAMBIL BAHAN TERPILIH
  
    def ambil_bahan_terpilih(self):
        pilihan = self.tabel_stok.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih bahan terlebih dahulu."
            )
            return None

        kode = str(
            self.tabel_stok.item(
                pilihan[0],
                "values"
            )[0]
        )

        for bahan in self.daftar_bahan:
            if (
                str(getattr(bahan, "kode_bahan", ""))
                == kode
            ):
                return bahan

        messagebox.showwarning(
            "Peringatan",
            "Data bahan tidak ditemukan."
        )
        return None

    # TAMBAH BAHAN

    def tambah_bahan(self):
        jendela = tk.Toplevel(self.root)
        jendela.title("Tambah Bahan")
        jendela.geometry("400x460")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.grab_set()
        jendela.configure(bg="white")

        tk.Label(
            jendela,
            text="Tambah Bahan Baku",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg=WARNA_TEKS
        ).pack(pady=15)

        input_data = {}

        daftar_field = [
            ("Kode Bahan", "kode"),
            ("Nama Bahan", "nama"),
            ("Jumlah Stok", "stok"),
            ("Satuan", "satuan"),
            ("Stok Minimum", "minimum"),
            ("Tanggal Kedaluwarsa (YYYY-MM-DD)", "tanggal")
        ]

        for label, key in daftar_field:
            tk.Label(
                jendela,
                text=label,
                bg="white",
                fg=WARNA_TEKS
            ).pack(anchor="w", padx=25)

            entry = tk.Entry(jendela, width=38)
            entry.pack(
                padx=25,
                pady=(3, 8),
                ipady=4
            )

            input_data[key] = entry

        def simpan():
            kode = input_data["kode"].get().strip()
            nama = input_data["nama"].get().strip()
            stok = input_data["stok"].get().strip()
            satuan = input_data["satuan"].get().strip()
            minimum = input_data["minimum"].get().strip()
            tanggal = input_data["tanggal"].get().strip()

            if not all([
                kode,
                nama,
                stok,
                satuan,
                minimum,
                tanggal
            ]):
                messagebox.showwarning(
                    "Peringatan",
                    "Semua kolom harus diisi.",
                    parent=jendela
                )
                return

            if any(
                str(getattr(b, "kode_bahan", "")).lower()
                == kode.lower()
                for b in self.daftar_bahan
            ):
                messagebox.showerror(
                    "Gagal",
                    "Kode bahan sudah digunakan.",
                    parent=jendela
                )
                return

            try:
                stok_angka = float(stok)
                minimum_angka = float(minimum)

                if stok_angka < 0 or minimum_angka < 0:
                    raise ValueError

                datetime.strptime(
                    tanggal,
                    "%Y-%m-%d"
                )

            except ValueError:
                messagebox.showerror(
                    "Input Tidak Valid",
                    (
                        "Stok harus angka positif dan "
                        "tanggal harus YYYY-MM-DD."
                    ),
                    parent=jendela
                )
                return

            try:
                bahan = BahanBaku(
                    kode,
                    nama,
                    stok_angka,
                    satuan,
                    minimum_angka,
                    tanggal
                )
            except (TypeError, ValueError) as error:
                messagebox.showerror(
                    "Gagal",
                    f"Data bahan tidak dapat dibuat:\n{error}",
                    parent=jendela
                )
                return

            self.daftar_bahan.append(bahan)

            self.catat_riwayat(
                bahan,
                "Penambahan bahan",
                f"Stok awal: {stok_angka} {satuan}"
            )

            self.perbarui_dashboard()
            jendela.destroy()

            messagebox.showinfo(
                "Berhasil",
                "Bahan berhasil ditambahkan."
            )

        tk.Button(
            jendela,
            text="Simpan Bahan",
            command=simpan,
            bg=WARNA_UTAMA,
            fg="white",
            relief="flat",
            padx=20,
            pady=8
        ).pack(pady=12)

    # EDIT BAHAN

    def edit_bahan(self):
        bahan = self.ambil_bahan_terpilih()

        if bahan is None:
            return

        jendela = tk.Toplevel(self.root)
        jendela.title("Edit Bahan")
        jendela.geometry("400x370")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.grab_set()
        jendela.configure(bg="white")

        tk.Label(
            jendela,
            text="Edit Informasi Bahan",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg=WARNA_TEKS
        ).pack(pady=15)

        input_data = {}

        daftar_field = [
            ("Nama Bahan", "nama_bahan"),
            ("Jumlah Stok", "stok"),
            ("Satuan", "satuan"),
            ("Stok Minimum", "stok_minimum")
        ]

        for label, atribut in daftar_field:
            tk.Label(
                jendela,
                text=label,
                bg="white",
                fg=WARNA_TEKS
            ).pack(anchor="w", padx=25)

            entry = tk.Entry(jendela, width=38)
            entry.pack(
                padx=25,
                pady=(3, 9),
                ipady=4
            )

            entry.insert(
                0,
                str(getattr(bahan, atribut, ""))
            )

            input_data[atribut] = entry

        def simpan():
            nama = input_data["nama_bahan"].get().strip()
            satuan = input_data["satuan"].get().strip()

            try:
                stok_baru = float(
                    input_data["stok"].get()
                )

                minimum_baru = float(
                    input_data["stok_minimum"].get()
                )

                if stok_baru < 0 or minimum_baru < 0:
                    raise ValueError

                if not nama or not satuan:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Input Tidak Valid",
                    "Periksa nama, satuan, dan jumlah stok.",
                    parent=jendela
                )
                return

            stok_lama = float(
                getattr(bahan, "stok", 0)
            )

            nama_lama = getattr(
                bahan,
                "nama_bahan",
                ""
            )

            bahan.nama_bahan = nama
            bahan.stok = stok_baru
            bahan.satuan = satuan
            bahan.stok_minimum = minimum_baru

            if stok_baru != stok_lama:
                self.catat_riwayat(
                    bahan,
                    "Perubahan stok",
                    f"{stok_lama} menjadi {stok_baru} {satuan}"
                )

            elif nama != nama_lama:
                self.catat_riwayat(
                    bahan,
                    "Perubahan informasi",
                    f"Nama bahan: {nama_lama} menjadi {nama}"
                )

            self.perbarui_dashboard()
            jendela.destroy()

            messagebox.showinfo(
                "Berhasil",
                "Informasi bahan berhasil diperbarui."
            )

        tk.Button(
            jendela,
            text="Simpan Perubahan",
            command=simpan,
            bg=WARNA_UTAMA,
            fg="white",
            relief="flat",
            padx=20,
            pady=8
        ).pack(pady=12)

    # HAPUS BAHAN

    def hapus_bahan(self):
        bahan = self.ambil_bahan_terpilih()

        if bahan is None:
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            f"Yakin ingin menghapus {bahan.nama_bahan}?"
        )

        if not konfirmasi:
            return

        self.catat_riwayat(
            bahan,
            "Penghapusan bahan",
            "Bahan dihapus dari persediaan"
        )

        self.daftar_bahan.remove(bahan)

        self.perbarui_dashboard()

        messagebox.showinfo(
            "Berhasil",
            "Bahan berhasil dihapus."
        )

    # RIWAYAT STOK

    def catat_riwayat(self, bahan, aksi, perubahan):
        self.riwayat_stok.append({
            "kode": getattr(bahan, "kode_bahan", "-"),
            "nama": getattr(bahan, "nama_bahan", "-"),
            "aksi": aksi,
            "perubahan": perubahan,
            "waktu": datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        })

    def lihat_riwayat_stok(self):
        jendela = tk.Toplevel(self.root)
        jendela.title("Riwayat Perubahan Stok")
        jendela.geometry("850x450")
        jendela.configure(bg="white")
        jendela.transient(self.root)

        tk.Label(
            jendela,
            text="Riwayat Perubahan Stok",
            font=("Segoe UI", 17, "bold"),
            bg="white",
            fg=WARNA_TEKS
        ).pack(anchor="w", padx=20, pady=15)

        tabel = ttk.Treeview(
            jendela,
            columns=(
                "kode",
                "nama",
                "aksi",
                "perubahan",
                "waktu"
            ),
            show="headings"
        )

        kolom = {
            "kode": ("Kode", 100),
            "nama": ("Nama Bahan", 150),
            "aksi": ("Aktivitas", 150),
            "perubahan": ("Perubahan", 210),
            "waktu": ("Waktu", 170)
        }

        for key, (judul, lebar) in kolom.items():
            tabel.heading(key, text=judul)
            tabel.column(key, width=lebar)

        tabel.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        for data in reversed(self.riwayat_stok):
            tabel.insert(
                "",
                "end",
                values=(
                    data["kode"],
                    data["nama"],
                    data["aksi"],
                    data["perubahan"],
                    data["waktu"]
                )
            )

        if not self.riwayat_stok:
            tabel.insert(
                "",
                "end",
                values=(
                    "-",
                    "-",
                    "Belum ada aktivitas",
                    "-",
                    "-"
                )
            )

    # MENAMPILKAN STOK

    def tampilkan_stok(self):
        if not hasattr(self, "tabel_stok"):
            return

        for item in self.tabel_stok.get_children():
            self.tabel_stok.delete(item)

        jumlah_menipis = 0
        kata_kunci = self.var_cari_stok.get().lower().strip()
        filter_stok = self.var_filter_stok.get()

        for bahan in self.daftar_bahan:
            try:
                info = bahan.tampilkan_info()
            except (AttributeError, TypeError):
                info = {}

            kode = getattr(bahan, "kode_bahan", "-")
            nama = getattr(bahan, "nama_bahan", "-")
            stok = getattr(bahan, "stok", 0)
            minimum = getattr(bahan, "stok_minimum", 0)
            satuan = getattr(bahan, "satuan", "")
            tanggal = getattr(
                bahan,
                "tanggal_kedaluwarsa",
                "-"
            )

            if isinstance(info, dict):
                kode = info.get("Kode Bahan", kode)
                nama = info.get("Nama Bahan", nama)
                stok = info.get("Stok", stok)
                minimum = info.get("Stok Minimum", minimum)
                satuan = info.get("Satuan", satuan)
                tanggal = info.get(
                    "Tanggal Kedaluwarsa",
                    tanggal
                )

            try:
                stok_angka = float(stok)
                minimum_angka = float(minimum)
            except (ValueError, TypeError):
                stok_angka = 0
                minimum_angka = 0

            if stok_angka <= 0:
                keterangan = "Stok Habis"
                tag = "habis"
                jumlah_menipis += 1

            elif stok_angka < minimum_angka:
                keterangan = "Stok Menipis"
                tag = "menipis"
                jumlah_menipis += 1

            else:
                keterangan = "Stok Aman"
                tag = "aman"

            # Pencarian nama atau kode

            if kata_kunci and (
                kata_kunci not in str(nama).lower()
                and kata_kunci not in str(kode).lower()
            ):
                continue

            # Filter kondisi stok

            if (
                filter_stok != "Semua Stok"
                and keterangan != filter_stok
            ):
                continue

            self.tabel_stok.insert(
                "",
                "end",
                values=(
                    kode,
                    nama,
                    f"{stok_angka:g} {satuan}",
                    f"{minimum_angka:g} {satuan}",
                    tanggal,
                    keterangan
                ),
                tags=(tag,)
            )

        if jumlah_menipis > 0:
            self.label_peringatan_stok.config(
                text=f"⚠ {jumlah_menipis} bahan perlu diperiksa",
                fg=WARNA_MERAH
            )
        else:
            self.label_peringatan_stok.config(
                text="✓ Semua stok aman",
                fg=WARNA_HIJAU
            )