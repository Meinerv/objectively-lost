import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import customtkinter as ctk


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

SUBJUDUL_HALAMAN = {
    "Dashboard": "Pantau aktivitas dan operasional Seblakin",
    "Pesanan": "Kelola status dan detail pesanan pelanggan",
    "Persediaan": "Pantau dan perbarui stok bahan dasar",
    "Prediksi": "Estimasi pendapatan, porsi, dan belanja bahan berbasis Machine Learning",
    "Stok Makanan": "Monitoring stok gudang, kadaluarsa, diskon otomatis, dan restock",
}


# =========================================================
# FUNGSI BANTU
# =========================================================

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


# =========================================================
# IMPORT HALAMAN MODULAR
# =========================================================

try:
    from .order_view import OrderView
    from .stock_view import StockView
except ImportError:
    from order_view import OrderView
    from stock_view import StockView


# =========================================================
# DASHBOARD STAF
# =========================================================

class DashboardView(OrderView, StockView):

    def __init__(
        self,
        root,
        daftar_pesanan=None,
        daftar_transaksi=None,
        daftar_bahan=None
    ):
        self.root = root

        # Data menggunakan list kosong jika belum tersedia.
        self.daftar_pesanan = (
            daftar_pesanan if daftar_pesanan is not None else []
        )

        self.daftar_transaksi = (
            daftar_transaksi if daftar_transaksi is not None else []
        )

        self.daftar_bahan = (
            daftar_bahan if daftar_bahan is not None else []
        )

        self.riwayat_stok = []
        self.id_pesanan_terpilih = None

        self.id_pesanan_sebelumnya = {
            str(getattr(p, "id_pesanan", ""))
            for p in self.daftar_pesanan
        }

        self.pembaruan_aktif = True
        self.halaman_aktif = "Dashboard"

        # State lazy-load untuk modul ML (Prediksi & Stok Makanan)
        self.forecast_controller = None
        self.forecast_view = None
        self.food_waste_view = None
        self.wadah_prediksi = None
        self.wadah_stok_makanan = None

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

        style.configure(
            "TCombobox",
            padding=5
        )

    # =====================================================
    # TAMPILAN UTAMA
    # =====================================================

    def buat_tampilan(self):

        # SIDEBAR
        self.sidebar = tk.Frame(
            self.root,
            bg=WARNA_SIDEBAR,
            width=210
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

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
        self.buat_menu_sidebar("Prediksi", "▦")
        self.buat_menu_sidebar("Stok Makanan", "▧")

        tk.Frame(
            self.sidebar,
            bg="#435064",
            height=1
        ).pack(
            fill="x",
            padx=18,
            pady=25
        )

        tk.Label(
            self.sidebar,
            text="Sistem Manajemen\nSeblak",
            font=("Segoe UI", 9),
            fg="#AAB5C3",
            bg=WARNA_SIDEBAR,
            justify="left"
        ).pack(
            anchor="w",
            padx=22
        )

        # KONTEN UTAMA
        self.konten = tk.Frame(
            self.root,
            bg=WARNA_BG
        )

        self.konten.pack(
            side="left",
            fill="both",
            expand=True
        )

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

        # Menyimpan seluruh halaman.
        self.semua_halaman = {}

        self.buat_halaman_dashboard()
        self.buat_halaman_pesanan()
        self.buat_halaman_persediaan()
        self.buat_halaman_prediksi()
        self.buat_halaman_stok_makanan()

        self.ganti_halaman("Dashboard")

    # =====================================================
    # MENU SIDEBAR
    # =====================================================

    def buat_menu_sidebar(self, nama, ikon):

        tombol = tk.Button(
            self.sidebar,
            text=f"{ikon}  {nama}",
            command=lambda n=nama: self.ganti_halaman(n),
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

        tombol.pack(
            fill="x",
            pady=2
        )

        self.tombol_menu[nama] = tombol

    def ganti_halaman(self, nama):

        self.halaman_aktif = nama

        for halaman in self.semua_halaman.values():
            halaman.pack_forget()

        halaman_dipilih = self.semua_halaman.get(nama)

        if halaman_dipilih is None:
            return

        halaman_dipilih.pack(
            fill="both",
            expand=True
        )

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
        self.label_subjudul.config(
            text=SUBJUDUL_HALAMAN.get(
                nama,
                "Pantau aktivitas dan operasional Seblakin"
            )
        )

        if nama == "Persediaan":
            self.tampilkan_stok()

        elif nama == "Pesanan":
            self.tampilkan_pesanan()

        elif nama == "Prediksi":
            self._muat_halaman_prediksi()
            self._reset_scroll(self.wadah_prediksi)

        elif nama == "Stok Makanan":
            self._muat_halaman_stok_makanan()
            self._reset_scroll(self.wadah_stok_makanan)

    # =====================================================
    # HEADER
    # =====================================================

    def buat_header(self):

        header = tk.Frame(
            self.konten,
            bg=WARNA_BG
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(22, 12)
        )

        bagian_kiri = tk.Frame(
            header,
            bg=WARNA_BG
        )

        bagian_kiri.pack(side="left")

        self.label_judul = tk.Label(
            bagian_kiri,
            text="Dashboard",
            font=("Segoe UI", 22, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        )

        self.label_judul.pack(anchor="w")

        self.label_subjudul = tk.Label(
            bagian_kiri,
            text=SUBJUDUL_HALAMAN["Dashboard"],
            font=("Segoe UI", 9),
            fg=WARNA_ABU,
            bg=WARNA_BG
        )

        self.label_subjudul.pack(
            anchor="w",
            pady=(3, 0)
        )

        bagian_kanan = tk.Frame(
            header,
            bg=WARNA_BG
        )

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
            command=self.tombol_perbarui_data,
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

        self.semua_halaman["Dashboard"] = halaman

        area_kartu = tk.Frame(
            halaman,
            bg=WARNA_BG
        )

        area_kartu.pack(
            fill="x",
            pady=10
        )

        self.nilai_total = self.buat_kartu(
            area_kartu,
            "TOTAL PESANAN",
            "0",
            "#3478C8"
        )

        self.nilai_menunggu = self.buat_kartu(
            area_kartu,
            "MENUNGGU KONFIRMASI",
            "0",
            WARNA_KUNING
        )

        self.nilai_selesai = self.buat_kartu(
            area_kartu,
            "PESANAN SELESAI",
            "0",
            WARNA_HIJAU
        )

        self.nilai_pendapatan = self.buat_kartu(
            area_kartu,
            "TOTAL PENDAPATAN",
            "Rp 0",
            WARNA_UTAMA
        )

        tk.Label(
            halaman,
            text="Ringkasan Operasional",
            font=("Segoe UI", 14, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        ).pack(
            anchor="w",
            pady=(25, 10)
        )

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

        self.label_ringkasan_pesanan.pack(
            anchor="w",
            padx=20,
            pady=12
        )

        self.label_ringkasan_stok = tk.Label(
            ringkasan,
            text="Bahan menipis atau habis: 0",
            font=("Segoe UI", 11),
            bg="white",
            fg=WARNA_TEKS
        )

        self.label_ringkasan_stok.pack(
            anchor="w",
            padx=20,
            pady=12
        )

        tk.Label(
            halaman,
            text="Akses Cepat",
            font=("Segoe UI", 14, "bold"),
            fg=WARNA_TEKS,
            bg=WARNA_BG
        ).pack(
            anchor="w",
            pady=(25, 10)
        )

        area_tombol = tk.Frame(
            halaman,
            bg=WARNA_BG
        )

        area_tombol.pack(fill="x")

        for teks, target, warna in [
            ("Kelola Pesanan", "Pesanan", "#3478C8"),
            ("Kelola Persediaan", "Persediaan", WARNA_UTAMA),
            ("Prediksi Penjualan", "Prediksi", WARNA_HIJAU),
            ("Stok Makanan", "Stok Makanan", WARNA_KUNING),
        ]:
            tk.Button(
                area_tombol,
                text=teks,
                command=lambda t=target: self.ganti_halaman(t),
                bg=warna,
                fg="white",
                activebackground=warna,
                activeforeground="white",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                cursor="hand2",
                padx=18,
                pady=12
            ).pack(
                side="left",
                padx=(0, 10)
            )

    # =====================================================
    # HALAMAN ML: PREDIKSI & STOK MAKANAN
    # =====================================================

    def buat_halaman_prediksi(self):
        halaman = tk.Frame(
            self.area_halaman,
            bg=WARNA_BG
        )
        self.semua_halaman["Prediksi"] = halaman

        self.wadah_prediksi = ctk.CTkScrollableFrame(
            halaman,
            fg_color=WARNA_BG,
            bg_color=WARNA_BG,
            corner_radius=0,
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color=WARNA_UTAMA,
        )
        self.wadah_prediksi.pack(fill="both", expand=True)

    def buat_halaman_stok_makanan(self):
        halaman = tk.Frame(
            self.area_halaman,
            bg=WARNA_BG
        )
        self.semua_halaman["Stok Makanan"] = halaman

        self.wadah_stok_makanan = ctk.CTkScrollableFrame(
            halaman,
            fg_color=WARNA_BG,
            bg_color=WARNA_BG,
            corner_radius=0,
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color=WARNA_UTAMA,
        )
        self.wadah_stok_makanan.pack(fill="both", expand=True)

    def _ambil_forecast_controller(self):
        if self.forecast_controller is None:
            from controllers.forecast_controller import ForecastController
            self.forecast_controller = ForecastController()
        return self.forecast_controller

    def _muat_halaman_prediksi(self):
        if self.forecast_view is not None:
            return

        for widget in self.wadah_prediksi.winfo_children():
            widget.destroy()

        try:
            self.root.config(cursor="watch")
            self.root.update_idletasks()
            from views.ml.forecast_view import ForecastView
            controller = self._ambil_forecast_controller()
            self.forecast_view = ForecastView(
                self.wadah_prediksi,
                controller=controller
            )
            self.forecast_view.pack(fill="both", expand=True, padx=4, pady=4)
        except Exception as exc:
            self.forecast_view = None
            tk.Label(
                self.wadah_prediksi,
                text=f"Gagal memuat halaman Prediksi:\n{exc}",
                font=("Segoe UI", 10),
                fg=WARNA_MERAH,
                bg=WARNA_BG,
                justify="left",
                wraplength=760,
            ).pack(anchor="w", padx=16, pady=20)
        finally:
            self.root.config(cursor="")

    def _muat_halaman_stok_makanan(self):
        if self.food_waste_view is not None:
            return

        for widget in self.wadah_stok_makanan.winfo_children():
            widget.destroy()

        try:
            self.root.config(cursor="watch")
            self.root.update_idletasks()
            from views.ml.food_waste_view import FoodWasteView

            controller = None
            try:
                controller = self._ambil_forecast_controller()
            except Exception:
                controller = None

            self.food_waste_view = FoodWasteView(
                self.wadah_stok_makanan,
                controller=controller
            )
            self.food_waste_view.pack(fill="both", expand=True, padx=4, pady=4)
        except Exception as exc:
            self.food_waste_view = None
            tk.Label(
                self.wadah_stok_makanan,
                text=f"Gagal memuat halaman Stok Makanan:\n{exc}",
                font=("Segoe UI", 10),
                fg=WARNA_MERAH,
                bg=WARNA_BG,
                justify="left",
                wraplength=760,
            ).pack(anchor="w", padx=16, pady=20)
        finally:
            self.root.config(cursor="")

    @staticmethod
    def _reset_scroll(scrollable_frame):
        if scrollable_frame is None:
            return
        try:
            scrollable_frame._parent_canvas.yview_moveto(0)
        except Exception:
            pass

    # =====================================================
    # KARTU DASHBOARD
    # =====================================================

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
        ).pack(
            anchor="w",
            padx=15,
            pady=(12, 5)
        )

        label = tk.Label(
            kartu,
            text=nilai,
            font=("Segoe UI", 17, "bold"),
            fg=WARNA_TEKS,
            bg="white"
        )

        label.pack(
            anchor="w",
            padx=15
        )

        return label

    # =====================================================
    # PERHITUNGAN DASHBOARD
    # =====================================================

    def hitung_pendapatan(self):

        total = 0

        for transaksi in self.daftar_transaksi:
            try:
                status = transaksi.get_status_pembayaran()

                if str(status).strip().lower() in ("berhasil", "lunas"):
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

    def tombol_perbarui_data(self):
        """Dipanggil saat staf menekan tombol 'Perbarui Data' secara manual."""
        self.perbarui_dashboard()
        if self.halaman_aktif == "Stok Makanan":
            if self.food_waste_view is None:
                self._muat_halaman_stok_makanan()
            else:
                try:
                    self.food_waste_view._muat_ulang_data()
                except Exception as exc:
                    messagebox.showerror(
                        "Gagal Memuat Stok",
                        f"Terjadi kesalahan saat menyegarkan data:\n{exc}"
                    )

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
            text=(
                "Terakhir diperbarui: "
                + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            )
        )

        self.label_ringkasan_pesanan.config(
            text=f"Total pesanan: {self.hitung_total_pesanan()}"
        )

        self.label_ringkasan_stok.config(
            text=(
                "Bahan menipis atau habis: "
                f"{self.hitung_stok_menipis()}"
            )
        )

        # Perbarui tabel jika halaman pesanan dan stok sudah dibuat.
        if hasattr(self, "tabel_pesanan"):
            self.tampilkan_pesanan()

        if hasattr(self, "tabel_stok"):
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
# PENGUJIAN
# =========================================================

if __name__ == "__main__":

    root = ctk.CTk()

    aplikasi = DashboardView(root)

    root.mainloop()