
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from models.bahan_baku import BahanBaku
from models.pesanan import Pesanan
from models.menu_seblak import MenuSeblak
from models.transaksi import Transaksi


# =========================================================
# WARNA
# =========================================================

WARNA_BG = "#F4F6F9"
WARNA_SIDEBAR = "#202B3C"
WARNA_UTAMA = "#E85D3F"
WARNA_KARTU = "#FFFFFF"
WARNA_TEKS = "#263445"
WARNA_ABU = "#7B8794"
WARNA_HIJAU = "#218838"
WARNA_KUNING = "#D99A16"
WARNA_MERAH = "#D64545"


def format_rupiah(angka):
    try:
        return "Rp {:,.0f}".format(float(angka)).replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"


def ambil_nama_pelanggan(pesanan):
    pelanggan = getattr(pesanan, "pelanggan", None)

    if pelanggan is None:
        return "Tidak diketahui"

    for atribut in ("nama", "nama_pelanggan"):
        if hasattr(pelanggan, atribut):
            return str(getattr(pelanggan, atribut))

    if hasattr(pelanggan, "tampilkan_profil"):
        try:
            profil = pelanggan.tampilkan_profil()
            if isinstance(profil, dict):
                return profil.get("Nama", profil.get("nama", "Tidak diketahui"))
        except Exception:
            pass

    return str(pelanggan)


def ambil_waktu(pesanan):
    waktu = getattr(pesanan, "tanggal_pesanan", None)

    if isinstance(waktu, datetime):
        return waktu.strftime("%d-%m-%Y %H:%M")

    return str(waktu) if waktu else "-"


# =========================================================
# DASHBOARD STAF
# =========================================================

class DashboardView:

    def __init__(
        self,
        root,
        daftar_pesanan=None,
        daftar_transaksi=None,
        daftar_bahan=None
    ):
        self.root = root

        self.daftar_pesanan = (
            daftar_pesanan if daftar_pesanan is not None else []
        )

        self.daftar_transaksi = (
            daftar_transaksi if daftar_transaksi is not None else []
        )

        self.daftar_bahan = (
            daftar_bahan if daftar_bahan is not None else []
        )

        # Riwayat perubahan stok
        self.riwayat_stok = []

        # Penyimpanan ID pesanan agar pilihan tidak hilang saat refresh
        self.id_pesanan_terpilih = None

        self.id_pesanan_sebelumnya = {
            str(getattr(p, "id_pesanan", ""))
            for p in self.daftar_pesanan
        }

        self.pembaruan_aktif = True
        self.halaman_aktif = "Dashboard"

        self.root.title("Seblakin - Dashboard Staf")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 650)
        self.root.configure(bg=WARNA_BG)

        self.buat_style()
        self.buat_tampilan()
        self.perbarui_dashboard()

        self.root.after(2000, self.pembaruan_otomatis)

    # =====================================================
    # STYLE
    # =====================================================

    def buat_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground=WARNA_TEKS,
            rowheight=32,
            fieldbackground="white",
            font=("Segoe UI", 9)
        )

        style.configure(
            "Treeview.Heading",
            background="#E9EDF2",
            foreground=WARNA_TEKS,
            font=("Segoe UI", 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#FCE5DF")],
            foreground=[("selected", WARNA_TEKS)]
        )

        style.configure("TCombobox", padding=5)

    # =====================================================
    # TAMPILAN UTAMA
    # =====================================================

    def buat_tampilan(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=WARNA_SIDEBAR,
            width=210
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="SEBLAKIN",
            font=("Segoe UI", 21, "bold"),
            fg="white",
            bg=WARNA_SIDEBAR
        ).pack(pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="STAFF DASHBOARD",
            font=("Segoe UI", 9),
            fg="#AAB5C3",
            bg=WARNA_SIDEBAR
        ).pack(pady=(0, 35))

        self.tombol_menu = {}

        self.buat_menu_sidebar("Dashboard", "▣")
        self.buat_menu_sidebar("Pesanan", "▤")
        self.buat_menu_sidebar("Persediaan", "▥")

        tk.Frame(
            self.sidebar,
            bg="#435064",
            height=1
        ).pack(fill="x", padx=18, pady=25)

        tk.Label(
            self.sidebar,
            text="Sistem Manajemen\nSeblak",
            font=("Segoe UI", 9),
            fg="#AAB5C3",
            bg=WARNA_SIDEBAR,
            justify="left"
        ).pack(anchor="w", padx=22)

        self.konten = tk.Frame(self.root, bg=WARNA_BG)
        self.konten.pack(side="left", fill="both", expand=True)

        self.buat_header()

        self.area_halaman = tk.Frame(
            self.konten,
            bg=WARNA_BG
        )
        self.area_halaman.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 20)
        )

        self.buat_halaman_dashboard()
        self.buat_halaman_pesanan()
        self.buat_halaman_persediaan()

        self.ganti_halaman("Dashboard")

    def buat_menu_sidebar(self, nama, ikon):
        tombol = tk.Button(
            self.sidebar,
            text=f"{ikon}  {nama}",
            command=lambda: self.ganti_halaman(nama),
            font=("Segoe UI", 10),
            fg="#E7EBF0",
            bg=WARNA_SIDEBAR,
            activebackground="#34445A",
            activeforeground="white",
            anchor="w",
            padx=22,
            pady=13,
            relief="flat",
            cursor="hand2",
            bd=0
        )

        tombol.pack(fill="x", pady=2)
        self.tombol_menu[nama] = tombol

    def ganti_halaman(self, nama):
        self.halaman_aktif = nama

        # Sembunyikan semua halaman menggunakan objek Frame,
        # bukan nama halaman yang berupa string.
        for halaman in self.semua_halaman.values():
            halaman.pack_forget()

        # Tampilkan halaman yang dipilih.
        halaman_dipilih = self.semua_halaman.get(nama)
        if halaman_dipilih is None:
            return

        halaman_dipilih.pack(
            fill="both",
            expand=True
        )

        # Tandai menu sidebar yang sedang aktif.
        for nama_menu, tombol in self.tombol_menu.items():
            if nama_menu == nama:
                tombol.config(
                    bg=WARNA_UTAMA,
                    fg="white"
                )
            else:
                tombol.config(
                    bg=WARNA_SIDEBAR,
                    fg="#E7EBF0"
                )

        self.label_judul.config(text=nama)

        if nama == "Persediaan":
            self.tampilkan_stok()
        elif nama == "Pesanan":
            self.tampilkan_pesanan()

    # =====================================================
    # HEADER
    # =====================================================

    def buat_header(self):

        header = tk.Frame(self.konten, bg=WARNA_BG)
        header.pack(fill="x", padx=25, pady=(22, 12))

        bagian_kiri = tk.Frame(header, bg=WARNA_BG)
        bagian_kiri.pack(side="left")

        self.label_judul = tk.Label(
            bagian_kiri,
            text="Dashboard",
            font=("Segoe UI", 22, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        )
        self.label_judul.pack(anchor="w")

        tk.Label(
            bagian_kiri,
            text="Pantau aktivitas dan operasional Seblakin",
            font=("Segoe UI", 9),
            fg=WARNA_ABU,
            bg=WARNA_BG
        ).pack(anchor="w", pady=(3, 0))

        bagian_kanan = tk.Frame(header, bg=WARNA_BG)
        bagian_kanan.pack(side="right")

        self.label_waktu = tk.Label(
            bagian_kanan,
            text="",
            font=("Segoe UI", 9),
            fg=WARNA_ABU,
            bg=WARNA_BG
        )
        self.label_waktu.pack(pady=(0, 7))

        tk.Button(
            bagian_kanan,
            text="⟳  Perbarui Data",
            command=self.perbarui_dashboard,
            bg=WARNA_UTAMA,
            fg="white",
            activebackground="#CE4C32",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=13,
            pady=8
        ).pack(anchor="e")

    # =====================================================
    # HALAMAN DASHBOARD
    # =====================================================

    def buat_halaman_dashboard(self):

        halaman = tk.Frame(
            self.area_halaman,
            bg=WARNA_BG
        )

        self.semua_halaman = {"Dashboard": halaman}

        area_kartu = tk.Frame(halaman, bg=WARNA_BG)
        area_kartu.pack(fill="x", pady=10)

        self.nilai_total = self.buat_kartu(
            area_kartu, "TOTAL PESANAN", "0", "#3478C8"
        )

        self.nilai_menunggu = self.buat_kartu(
            area_kartu, "MENUNGGU KONFIRMASI", "0", WARNA_KUNING
        )

        self.nilai_selesai = self.buat_kartu(
            area_kartu, "PESANAN SELESAI", "0", WARNA_HIJAU
        )

        self.nilai_pendapatan = self.buat_kartu(
            area_kartu, "TOTAL PENDAPATAN", "Rp 0", WARNA_UTAMA
        )

        tk.Label(
            halaman,
            text="Ringkasan Operasional",
            font=("Segoe UI", 14, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        ).pack(anchor="w", pady=(25, 10))

        ringkasan = tk.Frame(
            halaman,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1
        )
        ringkasan.pack(fill="x")

        self.label_ringkasan_pesanan = tk.Label(
            ringkasan,
            text="Total pesanan: 0",
            font=("Segoe UI", 11),
            bg="white",
            fg=WARNA_TEKS
        )
        self.label_ringkasan_pesanan.pack(anchor="w", padx=20, pady=12)

        self.label_ringkasan_stok = tk.Label(
            ringkasan,
            text="Bahan menipis: 0",
            font=("Segoe UI", 11),
            bg="white",
            fg=WARNA_TEKS
        )
        self.label_ringkasan_stok.pack(anchor="w", padx=20, pady=12)

        tk.Label(
            halaman,
            text="Akses Cepat",
            font=("Segoe UI", 14, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        ).pack(anchor="w", pady=(25, 10))

        area_tombol = tk.Frame(halaman, bg=WARNA_BG)
        area_tombol.pack(fill="x")

        tk.Button(
            area_tombol,
            text="Kelola Pesanan",
            command=lambda: self.ganti_halaman("Pesanan"),
            bg="#3478C8",
            fg="white",
            relief="flat",
            padx=20,
            pady=12
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            area_tombol,
            text="Kelola Persediaan",
            command=lambda: self.ganti_halaman("Persediaan"),
            bg=WARNA_UTAMA,
            fg="white",
            relief="flat",
            padx=20,
            pady=12
        ).pack(side="left")

    def buat_kartu(self, parent, judul, nilai, warna):

        kartu = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1
        )

        kartu.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10),
            ipady=12
        )

        tk.Frame(
            kartu,
            bg=warna,
            height=4
        ).pack(fill="x")

        tk.Label(
            kartu,
            text=judul,
            font=("Segoe UI", 8, "bold"),
            fg=WARNA_ABU,
            bg="white"
        ).pack(anchor="w", padx=15, pady=(12, 5))

        label = tk.Label(
            kartu,
            text=nilai,
            font=("Segoe UI", 17, "bold"),
            fg=WARNA_TEKS,
            bg="white"
        )
        label.pack(anchor="w", padx=15)

        return label

    # =====================================================
    # HALAMAN PESANAN
    # =====================================================

    def buat_halaman_pesanan(self):

        halaman = tk.Frame(
            self.area_halaman,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1
        )

        self.semua_halaman["Pesanan"] = halaman

        bagian_atas = tk.Frame(halaman, bg="white")
        bagian_atas.pack(fill="x", padx=15, pady=12)

        tk.Label(
            bagian_atas,
            text="Daftar Pesanan",
            font=("Segoe UI", 13, "bold"),
            fg=WARNA_TEKS,
            bg="white"
        ).pack(side="left")

        self.var_cari = tk.StringVar()

        self.input_cari = tk.Entry(
            bagian_atas,
            textvariable=self.var_cari,
            font=("Segoe UI", 9),
            width=22
        )
        self.input_cari.pack(side="right", padx=(8, 0), ipady=5)

        self.input_cari.bind(
            "<KeyRelease>",
            lambda event: self.tampilkan_pesanan()
        )

        self.var_filter = tk.StringVar(value="Semua Status")

        self.filter_status = ttk.Combobox(
            bagian_atas,
            textvariable=self.var_filter,
            values=[
                "Semua Status",
                "Menunggu Konfirmasi",
                "Diproses",
                "Sedang Dimasak",
                "Selesai",
                "Dibatalkan"
            ],
            state="readonly",
            width=22
        )
        self.filter_status.pack(side="right", padx=10)

        self.filter_status.bind(
            "<<ComboboxSelected>>",
            lambda event: self.tampilkan_pesanan()
        )

        frame_tabel = tk.Frame(halaman, bg="white")
        frame_tabel.pack(fill="both", expand=True, padx=15, pady=10)

        kolom = ("id", "pelanggan", "waktu", "total", "status")

        self.tabel_pesanan = ttk.Treeview(
            frame_tabel,
            columns=kolom,
            show="headings"
        )

        judul = {
            "id": "ID Pesanan",
            "pelanggan": "Pelanggan",
            "waktu": "Waktu",
            "total": "Total",
            "status": "Status"
        }

        for key, teks in judul.items():
            self.tabel_pesanan.heading(key, text=teks)

        self.tabel_pesanan.column("id", width=110, anchor="center")
        self.tabel_pesanan.column("pelanggan", width=160)
        self.tabel_pesanan.column("waktu", width=150, anchor="center")
        self.tabel_pesanan.column("total", width=130, anchor="e")
        self.tabel_pesanan.column("status", width=170, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame_tabel,
            orient="vertical",
            command=self.tabel_pesanan.yview
        )

        self.tabel_pesanan.configure(yscrollcommand=scrollbar.set)

        self.tabel_pesanan.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabel_pesanan.bind(
            "<<TreeviewSelect>>",
            self.simpan_pilihan_pesanan
        )

        self.tabel_pesanan.bind(
            "<Double-1>",
            lambda event: self.lihat_detail_pesanan()
        )

        bagian_bawah = tk.Frame(halaman, bg="white")
        bagian_bawah.pack(fill="x", padx=15, pady=12)

        tk.Label(
            bagian_bawah,
            text="Ubah status:",
            bg="white",
            fg=WARNA_TEKS
        ).pack(side="left")

        self.var_status_baru = tk.StringVar()

        self.pilih_status = ttk.Combobox(
            bagian_bawah,
            textvariable=self.var_status_baru,
            values=[
                "Menunggu Konfirmasi",
                "Diproses",
                "Sedang Dimasak",
                "Selesai",
                "Dibatalkan"
            ],
            state="readonly",
            width=22
        )
        self.pilih_status.pack(side="left", padx=8)

        tk.Button(
            bagian_bawah,
            text="Simpan Status",
            command=self.ubah_status_pesanan,
            bg=WARNA_HIJAU,
            fg="white",
            relief="flat",
            padx=12,
            pady=7
        ).pack(side="left", padx=5)

        tk.Button(
            bagian_bawah,
            text="Lihat Detail",
            command=self.lihat_detail_pesanan,
            bg="#3478C8",
            fg="white",
            relief="flat",
            padx=12,
            pady=7
        ).pack(side="left", padx=5)

        self.label_jumlah_pesanan = tk.Label(
            bagian_bawah,
            text="0 pesanan ditampilkan",
            bg="white",
            fg=WARNA_ABU
        )
        self.label_jumlah_pesanan.pack(side="right")

    def simpan_pilihan_pesanan(self, event=None):
        pilihan = self.tabel_pesanan.selection()

        if pilihan:
            self.id_pesanan_terpilih = str(pilihan[0])

    def tampilkan_pesanan(self):

        id_sebelumnya = self.id_pesanan_terpilih

        for item in self.tabel_pesanan.get_children():
            self.tabel_pesanan.delete(item)

        kata_kunci = self.var_cari.get().lower().strip()
        filter_status = self.var_filter.get()

        daftar_tampil = sorted(
            self.daftar_pesanan,
            key=lambda p: (
                getattr(p, "tanggal_pesanan", datetime.min)
                if isinstance(getattr(p, "tanggal_pesanan", None), datetime)
                else datetime.min
            ),
            reverse=True
        )

        jumlah = 0

        for pesanan in daftar_tampil:

            id_pesanan = str(getattr(pesanan, "id_pesanan", "-"))
            nama = ambil_nama_pelanggan(pesanan)
            status = getattr(pesanan, "status", "Tidak diketahui")

            if kata_kunci and (
                kata_kunci not in id_pesanan.lower()
                and kata_kunci not in nama.lower()
            ):
                continue

            if filter_status != "Semua Status" and status != filter_status:
                continue

            try:
                total = pesanan.hitung_total()
            except (AttributeError, TypeError, ValueError):
                total = 0

            self.tabel_pesanan.insert(
                "",
                "end",
                iid=id_pesanan,
                values=(
                    id_pesanan,
                    nama,
                    ambil_waktu(pesanan),
                    format_rupiah(total),
                    status
                )
            )

            jumlah += 1

        if (
            id_sebelumnya
            and self.tabel_pesanan.exists(id_sebelumnya)
        ):
            self.tabel_pesanan.selection_set(id_sebelumnya)
            self.tabel_pesanan.focus(id_sebelumnya)

        self.label_jumlah_pesanan.config(
            text=f"{jumlah} pesanan ditampilkan"
        )

    def ambil_pesanan_terpilih(self):

        pilihan = self.tabel_pesanan.selection()

        if pilihan:
            id_terpilih = str(pilihan[0])
            self.id_pesanan_terpilih = id_terpilih
        else:
            id_terpilih = self.id_pesanan_terpilih

        if not id_terpilih:
            messagebox.showwarning(
                "Peringatan",
                "Pilih pesanan terlebih dahulu."
            )
            return None

        for pesanan in self.daftar_pesanan:
            if str(getattr(pesanan, "id_pesanan", "")) == id_terpilih:
                return pesanan

        messagebox.showwarning(
            "Peringatan",
            "Pesanan tidak ditemukan."
        )
        return None

    def ubah_status_pesanan(self):

        pesanan = self.ambil_pesanan_terpilih()

        if pesanan is None:
            return

        status_baru = self.var_status_baru.get()

        if not status_baru:
            messagebox.showwarning(
                "Peringatan",
                "Pilih status baru terlebih dahulu."
            )
            return

        if not messagebox.askyesno(
            "Konfirmasi",
            f"Ubah status pesanan menjadi {status_baru}?"
        ):
            return

        berhasil = pesanan.ubah_status(status_baru)

        if berhasil:
            self.perbarui_dashboard()
            messagebox.showinfo(
                "Berhasil",
                "Status pesanan berhasil diperbarui."
            )
        else:
            messagebox.showerror(
                "Gagal",
                "Status pesanan tidak dapat diperbarui."
            )

    def lihat_detail_pesanan(self):

        pesanan = self.ambil_pesanan_terpilih()

        if pesanan is None:
            return

        jendela = tk.Toplevel(self.root)
        jendela.title("Detail Pesanan")
        jendela.geometry("470x530")
        jendela.configure(bg="white")
        jendela.transient(self.root)

        tk.Label(
            jendela,
            text="Detail Pesanan",
            font=("Segoe UI", 17, "bold"),
            fg=WARNA_TEKS,
            bg="white"
        ).pack(anchor="w", padx=22, pady=(20, 15))

        informasi = tk.Frame(jendela, bg=WARNA_BG)
        informasi.pack(fill="x", padx=22)

        data = [
            ("ID Pesanan", getattr(pesanan, "id_pesanan", "-")),
            ("Pelanggan", ambil_nama_pelanggan(pesanan)),
            ("Waktu", ambil_waktu(pesanan)),
            ("Jenis Kuah", getattr(pesanan, "jenis_kuah", "-")),
            ("Status", getattr(pesanan, "status", "-"))
        ]

        for judul, nilai in data:
            baris = tk.Frame(informasi, bg=WARNA_BG)
            baris.pack(fill="x", padx=12, pady=4)

            tk.Label(
                baris,
                text=judul,
                width=13,
                anchor="w",
                bg=WARNA_BG,
                fg=WARNA_ABU
            ).pack(side="left")

            tk.Label(
                baris,
                text=str(nilai),
                bg=WARNA_BG,
                fg=WARNA_TEKS,
                font=("Segoe UI", 9, "bold")
            ).pack(side="left")

        tk.Label(
            jendela,
            text="Daftar Menu",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg=WARNA_TEKS
        ).pack(anchor="w", padx=22, pady=(17, 7))

        daftar_item = tk.Frame(jendela, bg="white")
        daftar_item.pack(fill="x", padx=22)

        for item in getattr(pesanan, "daftar_item", []):

            produk = item.get("produk")
            jumlah = item.get("jumlah", 0)

            if produk is None:
                continue

            nama_produk = getattr(produk, "nama", "Produk")

            try:
                harga = produk.hitung_harga()
            except (AttributeError, TypeError, ValueError):
                harga = 0

            tk.Label(
                daftar_item,
                text=f"{nama_produk}  x{jumlah}",
                bg="white",
                fg=WARNA_TEKS
            ).pack(anchor="w", pady=3)

            tk.Label(
                daftar_item,
                text=format_rupiah(harga * jumlah),
                bg="white",
                fg=WARNA_ABU
            ).pack(anchor="e")

        catatan = getattr(pesanan, "catatan", "")

        tk.Label(
            jendela,
            text="Catatan: " + (str(catatan) if catatan else "-"),
            bg="white",
            fg=WARNA_ABU,
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=22, pady=(15, 5))

        try:
            total = pesanan.hitung_total()
        except (AttributeError, TypeError, ValueError):
            total = 0

        tk.Label(
            jendela,
            text="TOTAL PESANAN",
            font=("Segoe UI", 9, "bold"),
            fg=WARNA_ABU,
            bg="white"
        ).pack(pady=(12, 3))

        tk.Label(
            jendela,
            text=format_rupiah(total),
            font=("Segoe UI", 17, "bold"),
            fg=WARNA_UTAMA,
            bg="white"
        ).pack()

    # =====================================================
    # HALAMAN PERSEDIAAN
    # =====================================================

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

        self.tabel_stok.column("kode", width=90, anchor="center")
        self.tabel_stok.column("nama", width=150)
        self.tabel_stok.column("stok", width=100, anchor="center")
        self.tabel_stok.column("minimum", width=110, anchor="center")
        self.tabel_stok.column("kedaluwarsa", width=130, anchor="center")
        self.tabel_stok.column("keterangan", width=130, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame_tabel,
            orient="vertical",
            command=self.tabel_stok.yview
        )

        self.tabel_stok.configure(yscrollcommand=scrollbar.set)

        self.tabel_stok.pack(side="left", fill="both", expand=True)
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

    # =====================================================
    # MENGAMBIL BAHAN TERPILIH
    # =====================================================

    def ambil_bahan_terpilih(self):

        pilihan = self.tabel_stok.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih bahan terlebih dahulu."
            )
            return None

        kode = str(
            self.tabel_stok.item(pilihan[0], "values")[0]
        )

        for bahan in self.daftar_bahan:
            if str(getattr(bahan, "kode_bahan", "")) == kode:
                return bahan

        messagebox.showwarning(
            "Peringatan",
            "Data bahan tidak ditemukan."
        )
        return None

    # =====================================================
    # TAMBAH BAHAN
    # =====================================================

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
            entry.pack(padx=25, pady=(3, 8), ipady=4)

            input_data[key] = entry

        def simpan():

            kode = input_data["kode"].get().strip()
            nama = input_data["nama"].get().strip()
            stok = input_data["stok"].get().strip()
            satuan = input_data["satuan"].get().strip()
            minimum = input_data["minimum"].get().strip()
            tanggal = input_data["tanggal"].get().strip()

            if not all([kode, nama, stok, satuan, minimum, tanggal]):
                messagebox.showwarning(
                    "Peringatan",
                    "Semua kolom harus diisi.",
                    parent=jendela
                )
                return

            if any(
                str(getattr(b, "kode_bahan", "")).lower() == kode.lower()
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

                datetime.strptime(tanggal, "%Y-%m-%d")

            except ValueError:
                messagebox.showerror(
                    "Input Tidak Valid",
                    "Stok harus angka positif dan tanggal harus YYYY-MM-DD.",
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

    # =====================================================
    # EDIT BAHAN
    # =====================================================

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
            entry.pack(padx=25, pady=(3, 9), ipady=4)
            entry.insert(0, str(getattr(bahan, atribut, "")))

            input_data[atribut] = entry

        def simpan():

            nama = input_data["nama_bahan"].get().strip()
            satuan = input_data["satuan"].get().strip()

            try:
                stok_baru = float(input_data["stok"].get())
                minimum_baru = float(input_data["stok_minimum"].get())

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

            stok_lama = float(getattr(bahan, "stok", 0))
            nama_lama = getattr(bahan, "nama_bahan", "")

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

    # =====================================================
    # HAPUS BAHAN
    # =====================================================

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

    # =====================================================
    # RIWAYAT STOK
    # =====================================================

    def catat_riwayat(self, bahan, aksi, perubahan):

        self.riwayat_stok.append({
            "kode": getattr(bahan, "kode_bahan", "-"),
            "nama": getattr(bahan, "nama_bahan", "-"),
            "aksi": aksi,
            "perubahan": perubahan,
            "waktu": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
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
            columns=("kode", "nama", "aksi", "perubahan", "waktu"),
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
                values=("-", "-", "Belum ada aktivitas", "-", "-")
            )

    # =====================================================
    # MENAMPILKAN STOK
    # =====================================================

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
            tanggal = getattr(bahan, "tanggal_kedaluwarsa", "-")

            if isinstance(info, dict):
                kode = info.get("Kode Bahan", kode)
                nama = info.get("Nama Bahan", nama)
                stok = info.get("Stok", stok)
                minimum = info.get("Stok Minimum", minimum)
                satuan = info.get("Satuan", satuan)
                tanggal = info.get("Tanggal Kedaluwarsa", tanggal)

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
            if filter_stok != "Semua Stok" and keterangan != filter_stok:
                continue

            self.tabel_stok.insert(
                "",
                "end",
                values=(
                    kode,
                    nama,
                    f"{float(stok):g} {satuan}",
                    f"{float(minimum):g} {satuan}",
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

    # =====================================================
    # PERHITUNGAN DASHBOARD
    # =====================================================

    def hitung_pendapatan(self):

        total = 0

        for transaksi in self.daftar_transaksi:
            try:
                status = transaksi.get_status_pembayaran()

                if str(status).lower() == "berhasil":
                    total += transaksi.get_total_bayar()

            except (AttributeError, TypeError, ValueError):
                continue

        return total

    def hitung_total_pesanan(self):
        return len(self.daftar_pesanan)

    def hitung_menunggu(self):
        return sum(
            1 for p in self.daftar_pesanan
            if getattr(p, "status", "") == "Menunggu Konfirmasi"
        )

    def hitung_selesai(self):
        return sum(
            1 for p in self.daftar_pesanan
            if getattr(p, "status", "") == "Selesai"
        )

    def hitung_stok_menipis(self):

        jumlah = 0

        for bahan in self.daftar_bahan:
            try:
                stok = float(getattr(bahan, "stok", 0))
                minimum = float(getattr(bahan, "stok_minimum", 0))

                if stok < minimum or stok <= 0:
                    jumlah += 1

            except (ValueError, TypeError):
                continue

        return jumlah

    # =====================================================
    # MEMPERBARUI DASHBOARD
    # =====================================================

    def perbarui_dashboard(self):

        self.nilai_total.config(
            text=str(self.hitung_total_pesanan())
        )

        self.nilai_menunggu.config(
            text=str(self.hitung_menunggu())
        )

        self.nilai_selesai.config(
            text=str(self.hitung_selesai())
        )

        self.nilai_pendapatan.config(
            text=format_rupiah(self.hitung_pendapatan())
        )

        self.label_waktu.config(
            text="Terakhir diperbarui: "
            + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        )

        self.label_ringkasan_pesanan.config(
            text=f"Total pesanan: {self.hitung_total_pesanan()}"
        )

        self.label_ringkasan_stok.config(
            text=f"Bahan menipis atau habis: {self.hitung_stok_menipis()}"
        )

        self.tampilkan_pesanan()
        self.tampilkan_stok()

    # =====================================================
    # PEMBARUAN OTOMATIS
    # =====================================================

    def pembaruan_otomatis(self):

        if not self.pembaruan_aktif:
            return

        id_sekarang = {
            str(getattr(p, "id_pesanan", ""))
            for p in self.daftar_pesanan
        }

        id_baru = id_sekarang - self.id_pesanan_sebelumnya

        if id_baru:
            messagebox.showinfo(
                "Pesanan Baru",
                f"Ada {len(id_baru)} pesanan baru masuk!"
            )

        self.id_pesanan_sebelumnya = id_sekarang

        self.perbarui_dashboard()

        self.root.after(
            2000,
            self.pembaruan_otomatis
        )


# =========================================================
# MENJALANKAN DASHBOARD SECARA LANGSUNG
# =========================================================

# =========================================================
# DATA DUMMY UNTUK PENGUJIAN DASHBOARD
# =========================================================

class PelangganDummy:
    def __init__(self, nama):
        self.nama = nama

    def __str__(self):
        return self.nama


def buat_data_dummy():
    """Membuat contoh pesanan, transaksi, dan stok untuk pengujian."""

    # Produk contoh
    seblak_original = MenuSeblak("M001", "Seblak Original", 15000, 2)
    seblak_cumi = MenuSeblak("M002", "Seblak Cumi", 22000, 3)
    seblak_special = MenuSeblak("M003", "Seblak Special", 25000, 4)

    # Pesanan 1: menunggu konfirmasi
    pesanan_1 = Pesanan("PSN001", PelangganDummy("Andi Pratama"), "Berkuah", "Tidak terlalu pedas")
    pesanan_1.tambah_item(seblak_original, 2)

    # Pesanan 2: sedang diproses
    pesanan_2 = Pesanan("PSN002", PelangganDummy("Siti Rahma"), "Berkuah", "Pedas sedang")
    pesanan_2.tambah_item(seblak_cumi, 1)
    pesanan_2.tambah_item(seblak_original, 1)
    pesanan_2.ubah_status("Diproses")

    # Pesanan 3: sedang dimasak
    pesanan_3 = Pesanan("PSN003", PelangganDummy("Budi Santoso"), "Nyemek", "Tambah kerupuk")
    pesanan_3.tambah_item(seblak_special, 1)
    pesanan_3.ubah_status("Diproses")
    pesanan_3.ubah_status("Sedang Dimasak")

    # Pesanan 4: selesai
    pesanan_4 = Pesanan("PSN004", PelangganDummy("Dewi Lestari"), "Berkuah", "")
    pesanan_4.tambah_item(seblak_cumi, 2)
    pesanan_4.ubah_status("Selesai")

    # Pesanan 5: dibatalkan
    pesanan_5 = Pesanan("PSN005", PelangganDummy("Rizky Maulana"), "Berkuah", "")
    pesanan_5.tambah_item(seblak_original, 1)
    pesanan_5.ubah_status("Dibatalkan")

    daftar_pesanan = [pesanan_1, pesanan_2, pesanan_3, pesanan_4, pesanan_5]

    # Transaksi contoh untuk mengisi ringkasan pendapatan.
    # Transaksi berhasil dibuat tanpa mengubah status pesanan yang ditampilkan.
    daftar_transaksi = []
    transaksi_1 = Transaksi("TRX001", pesanan_4, "QRIS")
    transaksi_1.proses_pembayaran()
    transaksi_1.konfirmasi_pembayaran()
    daftar_transaksi.append(transaksi_1)

    # Stok contoh: ada stok aman, menipis, dan habis.
    daftar_bahan = [
        BahanBaku("BB001", "Kerupuk", 25, "bungkus", 10, "2027-03-15"),
        BahanBaku("BB002", "Mie", 8, "bungkus", 10, "2027-02-20"),
        BahanBaku("BB003", "Sosis", 0, "pcs", 5, "2027-01-30"),
        BahanBaku("BB004", "Telur", 18, "butir", 8, "2026-12-20"),
        BahanBaku("BB005", "Cumi", 4, "porsi", 6, "2027-01-10"),
    ]

    return daftar_pesanan, daftar_transaksi, daftar_bahan


# =========================================================
# MENJALANKAN DASHBOARD SECARA LANGSUNG
# =========================================================

if __name__ == "__main__":
    root = tk.Tk()

    data_pesanan, data_transaksi, data_bahan = buat_data_dummy()

    aplikasi = DashboardView(
        root,
        daftar_pesanan=data_pesanan,
        daftar_transaksi=data_transaksi,
        daftar_bahan=data_bahan
    )

    root.mainloop()
