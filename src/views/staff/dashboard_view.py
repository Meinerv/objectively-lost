
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


def format_rupiah(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")


def buat_dashboard(parent, daftar_pesanan=None,
                   daftar_transaksi=None, daftar_bahan_baku=None):

    # Gunakan list asli agar perubahan data dapat terdeteksi.
    if daftar_pesanan is None:
        daftar_pesanan = []

    if daftar_transaksi is None:
        daftar_transaksi = []

    if daftar_bahan_baku is None:
        daftar_bahan_baku = []

    # ==========================================
    # TEMA DASHBOARD
    # ==========================================

    style = ttk.Style()

    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "Treeview",
        rowheight=30,
        font=("Segoe UI", 9)
    )

    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 9, "bold")
    )

    frame = tk.Frame(parent, bg="#f1f5f9", padx=20, pady=20)

    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(4, weight=1)

    # ==========================================
    # HEADER
    # ==========================================

    header = tk.Frame(frame, bg="#f1f5f9")
    header.grid(row=0, column=0, sticky="ew", pady=(0, 15))

    header.columnconfigure(0, weight=1)

    tk.Label(
        header,
        text="Dashboard Staf",
        font=("Segoe UI", 23, "bold"),
        bg="#f1f5f9",
        fg="#1e293b"
    ).grid(row=0, column=0, sticky="w")

    tk.Label(
        header,
        text="Ringkasan aktivitas operasional",
        font=("Segoe UI", 10),
        bg="#f1f5f9",
        fg="#64748b"
    ).grid(row=1, column=0, sticky="w")

    waktu_label = tk.Label(
        header,
        text="",
        font=("Segoe UI", 9),
        bg="#f1f5f9",
        fg="#64748b"
    )
    waktu_label.grid(row=0, column=1, sticky="e")

    # ==========================================
    # NOTIFIKASI
    # ==========================================

    notifikasi_var = tk.StringVar(
        value="Belum ada pesanan baru."
    )

    notifikasi = tk.Label(
        frame,
        textvariable=notifikasi_var,
        bg="#dbeafe",
        fg="#1d4ed8",
        font=("Segoe UI", 10, "bold"),
        padx=12,
        pady=10,
        anchor="w"
    )

    notifikasi.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 15)
    )

    # ==========================================
    # KARTU RINGKASAN
    # ==========================================

    kartu_frame = tk.Frame(frame, bg="#f1f5f9")

    kartu_frame.grid(
        row=2,
        column=0,
        sticky="ew",
        pady=(0, 20)
    )

    for i in range(4):
        kartu_frame.columnconfigure(i, weight=1)

    def buat_kartu(kolom, judul, warna):

        kartu = tk.Frame(
            kartu_frame,
            bg=warna,
            padx=15,
            pady=15
        )

        kartu.grid(
            row=0,
            column=kolom,
            sticky="nsew",
            padx=5
        )

        tk.Label(
            kartu,
            text=judul,
            bg=warna,
            fg="#e2e8f0",
            font=("Segoe UI", 9)
        ).pack(anchor="w")

        nilai = tk.Label(
            kartu,
            text="0",
            bg=warna,
            fg="white",
            font=("Segoe UI", 20, "bold")
        )

        nilai.pack(anchor="w", pady=(8, 0))

        return nilai

    nilai_total = buat_kartu(
        0, "TOTAL PESANAN", "#2563eb"
    )

    nilai_menunggu = buat_kartu(
        1, "MENUNGGU", "#d97706"
    )

    nilai_selesai = buat_kartu(
        2, "SELESAI", "#16a34a"
    )

    nilai_pendapatan = buat_kartu(
        3, "PENDAPATAN", "#7c3aed"
    )

    # ==========================================
    # DAFTAR PESANAN
    # ==========================================

    tk.Label(
        frame,
        text="Daftar Pesanan Terbaru",
        bg="#f1f5f9",
        fg="#1e293b",
        font=("Segoe UI", 14, "bold")
    ).grid(
        row=3,
        column=0,
        sticky="w",
        pady=(0, 8)
    )

    tabel_frame = tk.Frame(frame)

    tabel_frame.grid(
        row=4,
        column=0,
        sticky="nsew"
    )

    tabel_frame.columnconfigure(0, weight=1)
    tabel_frame.rowconfigure(0, weight=1)

    kolom_pesanan = (
        "id",
        "pelanggan",
        "tanggal",
        "total",
        "status"
    )

    tabel_pesanan = ttk.Treeview(
        tabel_frame,
        columns=kolom_pesanan,
        show="headings",
        height=7
    )

    judul_kolom = {
        "id": "ID Pesanan",
        "pelanggan": "Pelanggan",
        "tanggal": "Waktu Pesanan",
        "total": "Total Harga",
        "status": "Status"
    }

    for kolom, judul in judul_kolom.items():

        tabel_pesanan.heading(
            kolom,
            text=judul
        )

        tabel_pesanan.column(
            kolom,
            width=140,
            anchor="center"
        )

    tabel_pesanan.column(
        "pelanggan",
        width=180
    )

    scrollbar = ttk.Scrollbar(
        tabel_frame,
        orient="vertical",
        command=tabel_pesanan.yview
    )

    tabel_pesanan.configure(
        yscrollcommand=scrollbar.set
    )

    tabel_pesanan.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    scrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    tabel_pesanan.tag_configure(
        "menunggu",
        foreground="#d97706"
    )

    tabel_pesanan.tag_configure(
        "proses",
        foreground="#2563eb"
    )

    tabel_pesanan.tag_configure(
        "selesai",
        foreground="#16a34a"
    )

    tabel_pesanan.tag_configure(
        "batal",
        foreground="#dc2626"
    )

    # ==========================================
    # UBAH STATUS PESANAN
    # ==========================================

    kontrol_frame = tk.Frame(
        frame,
        bg="#f1f5f9"
    )

    kontrol_frame.grid(
        row=5,
        column=0,
        sticky="ew",
        pady=12
    )

    tk.Label(
        kontrol_frame,
        text="Ubah status pesanan:",
        bg="#f1f5f9",
        fg="#334155",
        font=("Segoe UI", 9)
    ).pack(side="left", padx=(0, 8))

    status_var = tk.StringVar()

    pilihan_status = ttk.Combobox(
        kontrol_frame,
        textvariable=status_var,
        values=[
            "Menunggu Konfirmasi",
            "Diproses",
            "Sedang Dimasak",
            "Selesai",
            "Dibatalkan"
        ],
        state="readonly",
        width=23
    )

    pilihan_status.pack(
        side="left",
        padx=5
    )

    # ==========================================
    # INFORMASI STOK
    # ==========================================

    tk.Label(
        frame,
        text="Informasi Stok Bahan Baku",
        bg="#f1f5f9",
        fg="#1e293b",
        font=("Segoe UI", 14, "bold")
    ).grid(
        row=6,
        column=0,
        sticky="w",
        pady=(12, 8)
    )

    kolom_stok = (
        "kode",
        "nama",
        "stok",
        "satuan",
        "minimum",
        "status"
    )

    tabel_stok = ttk.Treeview(
        frame,
        columns=kolom_stok,
        show="headings",
        height=5
    )

    judul_stok = {
        "kode": "Kode Bahan",
        "nama": "Nama Bahan",
        "stok": "Stok",
        "satuan": "Satuan",
        "minimum": "Stok Minimum",
        "status": "Keterangan"
    }

    for kolom, judul in judul_stok.items():

        tabel_stok.heading(
            kolom,
            text=judul
        )

        tabel_stok.column(
            kolom,
            width=130,
            anchor="center"
        )

    tabel_stok.tag_configure(
        "menipis",
        foreground="#dc2626"
    )

    tabel_stok.tag_configure(
        "aman",
        foreground="#16a34a"
    )

    tabel_stok.grid(
        row=7,
        column=0,
        sticky="ew"
    )

    stok_info_var = tk.StringVar()

    tk.Label(
        frame,
        textvariable=stok_info_var,
        bg="#f1f5f9",
        fg="#475569",
        font=("Segoe UI", 9, "bold")
    ).grid(
        row=8,
        column=0,
        sticky="w",
        pady=8
    )

    # ==========================================
    # FUNGSI NAMA PELANGGAN
    # ==========================================

    def ambil_nama_pelanggan(pesanan):

        pelanggan = pesanan.pelanggan

        if isinstance(pelanggan, str):
            return pelanggan

        if hasattr(pelanggan, "tampilkan_profil"):

            profil = pelanggan.tampilkan_profil()

            return profil.get(
                "Nama",
                "Pelanggan"
            )

        return str(pelanggan)

    # ==========================================
    # DETEKSI PESANAN BARU
    # ==========================================

    id_pesanan_sebelumnya = {
        str(p.id_pesanan)
        for p in daftar_pesanan
    }

    def perbarui_dashboard():

        # Memeriksa ID pesanan terbaru.
        id_sekarang = {
            str(p.id_pesanan)
            for p in daftar_pesanan
        }

        pesanan_baru = (
            id_sekarang - id_pesanan_sebelumnya
        )

        if pesanan_baru:

            id_baru = ", ".join(
                sorted(pesanan_baru)
            )

            notifikasi_var.set(
                f"Pesanan baru masuk: {id_baru}"
            )

            frame.bell()

        id_pesanan_sebelumnya.update(
            id_sekarang
        )

        # Menghitung jumlah pesanan.
        total_pesanan = len(daftar_pesanan)

        menunggu = sum(
            1 for p in daftar_pesanan
            if p.status == "Menunggu Konfirmasi"
        )

        selesai = sum(
            1 for p in daftar_pesanan
            if p.status == "Selesai"
        )

        # Menghitung pendapatan.
        pendapatan = sum(
            transaksi.get_total_bayar()
            for transaksi in daftar_transaksi
            if transaksi.get_status_pembayaran() == "Berhasil"
        )

        # Memperbarui kartu.
        nilai_total.config(
            text=str(total_pesanan)
        )

        nilai_menunggu.config(
            text=str(menunggu)
        )

        nilai_selesai.config(
            text=str(selesai)
        )

        nilai_pendapatan.config(
            text=format_rupiah(pendapatan)
        )

        # Memperbarui tabel pesanan.
        tabel_pesanan.delete(
            *tabel_pesanan.get_children()
        )

        pesanan_urut = sorted(
            daftar_pesanan,
            key=lambda p: p.tanggal_pesanan,
            reverse=True
        )

        for p in pesanan_urut:

            if p.status == "Menunggu Konfirmasi":
                tag = "menunggu"

            elif p.status in (
                "Diproses",
                "Sedang Dimasak"
            ):
                tag = "proses"

            elif p.status == "Selesai":
                tag = "selesai"

            else:
                tag = "batal"

            tabel_pesanan.insert(
                "",
                "end",
                values=(
                    p.id_pesanan,
                    ambil_nama_pelanggan(p),
                    p.tanggal_pesanan.strftime(
                        "%d-%m-%Y %H:%M"
                    ),
                    format_rupiah(
                        p.hitung_total()
                    ),
                    p.status
                ),
                tags=(tag,)
            )

        # Memperbarui tabel stok.
        tabel_stok.delete(
            *tabel_stok.get_children()
        )

        jumlah_menipis = 0

        for bahan in daftar_bahan_baku:

            info = bahan.tampilkan_info()

            if bahan.cek_stok_minimum():

                status = "Stok Menipis"
                tag = "menipis"
                jumlah_menipis += 1

            else:

                status = "Aman"
                tag = "aman"

            tabel_stok.insert(
                "",
                "end",
                values=(
                    info["Kode Bahan"],
                    info["Nama Bahan"],
                    bahan.cek_stok(),
                    info["Satuan"],
                    info["Stok Minimum"],
                    status
                ),
                tags=(tag,)
            )

        stok_info_var.set(
            f"{jumlah_menipis} bahan baku perlu diperiksa."
        )

        waktu_label.config(
            text="Diperbarui: " +
            datetime.now().strftime("%H:%M:%S")
        )

    # ==========================================
    # FUNGSI MENGUBAH STATUS
    # ==========================================

    def ubah_status():

        pilihan = tabel_pesanan.selection()

        if not pilihan:

            messagebox.showwarning(
                "Peringatan",
                "Pilih pesanan terlebih dahulu."
            )

            return

        status_baru = status_var.get()

        if not status_baru:

            messagebox.showwarning(
                "Peringatan",
                "Pilih status baru."
            )

            return

        data = tabel_pesanan.item(
            pilihan[0],
            "values"
        )

        id_pesanan = data[0]

        pesanan = next(
            (
                p for p in daftar_pesanan
                if str(p.id_pesanan) == str(id_pesanan)
            ),
            None
        )

        if pesanan is None:
            return

        berhasil = pesanan.ubah_status(
            status_baru
        )

        if berhasil:

            perbarui_dashboard()

            notifikasi_var.set(
                f"Status {id_pesanan} berhasil diubah."
            )

        else:

            messagebox.showwarning(
                "Gagal",
                "Status pesanan tidak dapat diubah."
            )

    ttk.Button(
        kontrol_frame,
        text="Simpan Status",
        command=ubah_status
    ).pack(
        side="left",
        padx=5
    )

    ttk.Button(
        kontrol_frame,
        text="Refresh",
        command=perbarui_dashboard
    ).pack(
        side="left",
        padx=5
    )

    # ==========================================
    # PEMBARUAN OTOMATIS
    # ==========================================

    def pembaruan_otomatis():

        if not frame.winfo_exists():
            return

        perbarui_dashboard()

        frame.after(
            2000,
            pembaruan_otomatis
        )

    perbarui_dashboard()

    frame.after(
        2000,
        pembaruan_otomatis
    )

    return frame


# ==================================================
# PENGUJIAN DASHBOARD SECARA LANGSUNG
# ==================================================

if __name__ == "__main__":

    from models.pesanan import Pesanan
    from models.menu_seblak import MenuSeblak
    from models.transaksi import Transaksi
    from models.bahan_baku import BahanBaku

    # ------------------------------------------
    # DATA PRODUK
    # ------------------------------------------

    produk1 = MenuSeblak(
        "SBL-001",
        "Seblak Original",
        15000,
        2
    )

    produk2 = MenuSeblak(
        "SBL-002",
        "Seblak Seafood",
        25000,
        3
    )

    # ------------------------------------------
    # DATA PESANAN
    # ------------------------------------------

    pesanan1 = Pesanan(
        "PSN-001",
        "Andi"
    )

    pesanan1.tambah_item(
        produk1,
        2
    )

    pesanan2 = Pesanan(
        "PSN-002",
        "Budi"
    )

    pesanan2.tambah_item(
        produk2,
        1
    )

    pesanan2.ubah_status(
        "Diproses"
    )

    pesanan3 = Pesanan(
        "PSN-003",
        "Citra"
    )

    pesanan3.tambah_item(
        produk1,
        1
    )

    pesanan3.ubah_status(
        "Selesai"
    )

    daftar_pesanan = [
        pesanan1,
        pesanan2,
        pesanan3
    ]

    # ------------------------------------------
    # DATA TRANSAKSI
    # ------------------------------------------

    transaksi1 = Transaksi(
        "TRX-001",
        pesanan3,
        "Tunai"
    )

    transaksi1.proses_pembayaran()
    transaksi1.konfirmasi_pembayaran()

    daftar_transaksi = [
        transaksi1
    ]

    # ------------------------------------------
    # DATA STOK
    # ------------------------------------------

    daftar_bahan_baku = [

        BahanBaku(
            "BB-001",
            "Kerupuk",
            5,
            "Kg",
            10,
            None
        ),

        BahanBaku(
            "BB-002",
            "Cabai",
            20,
            "Kg",
            5,
            None
        ),

        BahanBaku(
            "BB-003",
            "Makaroni",
            3,
            "Kg",
            5,
            None
        )

    ]

    # ------------------------------------------
    # MEMBUKA DASHBOARD
    # ------------------------------------------

    root = tk.Tk()

    root.title(
        "Dashboard Staf - Seblakin"
    )

    root.geometry(
        "1150x780"
    )

    root.minsize(
        900,
        650
    )

    dashboard = buat_dashboard(
        root,
        daftar_pesanan,
        daftar_transaksi,
        daftar_bahan_baku
    )

    dashboard.pack(
        fill="both",
        expand=True
    )

    # ------------------------------------------
    # SIMULASI PESANAN BARU
    # ------------------------------------------

    def simulasi_pesanan_baru():

        pesanan_baru = Pesanan(
            "PSN-004",
            "Dina"
        )

        pesanan_baru.tambah_item(
            produk2,
            2
        )

        # Menggunakan list yang sama dengan dashboard.
        daftar_pesanan.append(
            pesanan_baru
        )

        print(
            "Pesanan baru masuk:",
            pesanan_baru.id_pesanan
        )

    root.after(
        5000,
        simulasi_pesanan_baru
    )

    root.mainloop()
