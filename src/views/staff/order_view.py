
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# Konstanta warna
WARNA_BG = "#F4F6F9"
WARNA_UTAMA = "#E85D3F"
WARNA_TEKS = "#263445"
WARNA_ABU = "#7B8794"
WARNA_HIJAU = "#218838"


# Fungsi bantuan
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
                return profil.get(
                    "Nama",
                    profil.get("nama", "Tidak diketahui")
                )
        except Exception:
            pass

    return str(pelanggan)


def ambil_waktu(pesanan):
    waktu = getattr(pesanan, "tanggal_pesanan", None)

    if isinstance(waktu, datetime):
        return waktu.strftime("%d-%m-%Y %H:%M")

    return str(waktu) if waktu else "-"


class OrderView:

    # HALAMAN PESANAN
  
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

        self.tabel_pesanan.pack(
            side="left",
            fill="both",
            expand=True
        )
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

    # MENYIMPAN PESANAN TERPILIH

    def simpan_pilihan_pesanan(self, event=None):
        pilihan = self.tabel_pesanan.selection()

        if pilihan:
            self.id_pesanan_terpilih = str(pilihan[0])

    # MENAMPILKAN PESANAN
 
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
                if isinstance(
                    getattr(p, "tanggal_pesanan", None),
                    datetime
                )
                else datetime.min
            ),
            reverse=True
        )

        jumlah = 0

        for pesanan in daftar_tampil:
            id_pesanan = str(
                getattr(pesanan, "id_pesanan", "-")
            )

            nama = ambil_nama_pelanggan(pesanan)
            status = getattr(
                pesanan,
                "status",
                "Tidak diketahui"
            )

            if kata_kunci and (
                kata_kunci not in id_pesanan.lower()
                and kata_kunci not in nama.lower()
            ):
                continue

            if (
                filter_status != "Semua Status"
                and status != filter_status
            ):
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

    # MENGAMBIL PESANAN TERPILIH
  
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
            if (
                str(getattr(pesanan, "id_pesanan", ""))
                == id_terpilih
            ):
                return pesanan

        messagebox.showwarning(
            "Peringatan",
            "Pesanan tidak ditemukan."
        )
        return None

    # MENGUBAH STATUS PESANAN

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

    # DETAIL PESANAN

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
            text="Catatan: " + (
                str(catatan) if catatan else "-"
            ),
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