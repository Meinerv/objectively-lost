import inspect
import threading
import tkinter as tk
from datetime import datetime
import customtkinter as ctk

from controllers.auth_controller import AuthController
from models.staf import Staf
from services.app_services import AppServices
from views.components.theme import Colors
from views.customer.dashboard_view import CustomerDashboard
from views.login_view import LoginView
from views.register_view import RegisterView
from views.staff.dashboard_view import DashboardView


# Ukuran viewport Mobile (Login, Register, Customer) & Desktop (Staff)
MOBILE_WIDTH = 390
MOBILE_HEIGHT = 800
DESKTOP_WIDTH = 1250
DESKTOP_HEIGHT = 780


# =========================================================
# ADAPTER DATA SPREADSHEET -> OBJEK UNTUK STAFF DASHBOARD
# =========================================================

class _ProdukItemAdapter:
    def __init__(self, nama: str, harga: float):
        self.nama = nama
        self._harga = float(harga or 0)

    def hitung_harga(self) -> float:
        return self._harga


class _PesananAdapter:
    def __init__(self, data: dict, order_service=None):
        self._data = data
        self._order_service = order_service
        self.id_pesanan = str(data.get("nomor") or data.get("id_pesanan") or "-")
        self.pelanggan = str(data.get("nama_pelanggan") or data.get("pelanggan") or "Pelanggan")
        self.status = str(data.get("status") or "Menunggu Konfirmasi")
        self.jenis_kuah = str(data.get("jenis_kuah") or data.get("kuah") or "-")
        self.catatan = str(data.get("catatan") or "-")
        self._total = float(data.get("total") or data.get("total_harga") or 0)

        tgl_raw = data.get("tanggal") or data.get("tanggal_pesanan")
        if isinstance(tgl_raw, datetime):
            self.tanggal_pesanan = tgl_raw
        else:
            self.tanggal_pesanan = self._parse_tanggal(str(tgl_raw or ""))

        self.daftar_item = []
        for it in data.get("items") or []:
            prod = it.get("produk") or {}
            nama_p = str(prod.get("nama") or it.get("nama_produk") or "Menu Seblak")
            harga_p = float(prod.get("harga") or it.get("harga_satuan") or 0)
            qty = int(it.get("jumlah") or it.get("qty") or 1)
            self.daftar_item.append({
                "produk": _ProdukItemAdapter(nama_p, harga_p),
                "jumlah": qty,
            })

    @staticmethod
    def _parse_tanggal(teks: str):
        for fmt in ("%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
            try:
                return datetime.strptime(teks.strip(), fmt)
            except ValueError:
                continue
        return teks or "-"

    def hitung_total(self) -> float:
        return self._total

    def ubah_status(self, status_baru: str) -> bool:
        self.status = status_baru
        self._data["status"] = status_baru
        if self._order_service and getattr(self._order_service, "pesanan_repo", None):
            def _sync():
                try:
                    self._order_service.pesanan_repo.update(self.id_pesanan, {"status": status_baru})
                except Exception as exc:
                    print(f"[StaffDashboard] Gagal update status pesanan ke Spreadsheet: {exc}")

            threading.Thread(target=_sync, daemon=True).start()
        return True


class _TransaksiAdapter:
    def __init__(self, data: dict):
        self._status = str(
            data.get("status_bayar")
            or data.get("status")
            or data.get("status_pembayaran")
            or "Berhasil"
        )
        self._total = float(
            data.get("jumlah_bayar")
            or data.get("total_bayar")
            or data.get("jumlah")
            or data.get("total")
            or 0
        )

    def get_status_pembayaran(self) -> str:
        return self._status

    def get_total_bayar(self) -> float:
        return self._total


class _StokProdukAdapter:
    def __init__(self, data: dict, inventory_service=None):
        self.id_bahan = str(data.get("id_produk") or data.get("id_bahan") or "-")
        self.id_produk = self.id_bahan
        self.kode = self.id_bahan
        self.nama = str(data.get("nama") or data.get("nama_bahan") or "-")
        self.nama_bahan = self.nama
        self.kategori = str(data.get("kategori") or "-")
        self.satuan = str(data.get("satuan") or "porsi")
        self.stok = float(data.get("stok") or 0)
        self.stok_minimum = float(data.get("stok_minimum") or 5)
        self._inventory_service = inventory_service

    def tambah_stok(self, jumlah: float) -> bool:
        if jumlah <= 0:
            return False
        self.stok += float(jumlah)
        self._sync_stok()
        return True

    def kurangi_stok(self, jumlah: float) -> bool:
        if jumlah <= 0 or self.stok < jumlah:
            return False
        self.stok -= float(jumlah)
        self._sync_stok()
        return True

    def _sync_stok(self) -> None:
        if self._inventory_service and getattr(self._inventory_service, "produk_repo", None):
            stok_int = int(self.stok)
            tersedia = 1 if stok_int > 0 else 0

            def _sync():
                try:
                    self._inventory_service.produk_repo.update(
                        self.id_produk, {"stok": stok_int, "tersedia": tersedia}
                    )
                except Exception as exc:
                    print(f"[StaffDashboard] Gagal update stok ke Spreadsheet: {exc}")

            threading.Thread(target=_sync, daemon=True).start()


# =========================================================
# APLIKASI UTAMA SEBLAKIN
# =========================================================

class SeblakApp(ctk.CTk):
    """Root application window: Mobile untuk Auth & Customer, Desktop untuk Staff."""

    def __init__(self):
        super().__init__()

        self.title("Seblakin")
        self._bg_default = getattr(
            Colors, "BG_PRIMARY", getattr(Colors, "BG", getattr(Colors, "BACKGROUND", "#F8FAFC"))
        )
        self.configure(fg_color=self._bg_default)

        self.services = AppServices()
        self.auth_controller = AuthController(self.services.auth)
        self.current_user = None
        self._staff_dashboard = None
        self._staff_sync_aktif = False

        self._container = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self._container.pack(fill="both", expand=True)

        self._current_view = None
        self._atur_mode_layar("mobile")
        self.show_login()

    def _atur_mode_layar(self, mode: str) -> None:
        """Mengubah ukuran jendela antara mode 'mobile' (Auth & Customer) dan 'desktop' (Staff)."""
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        if mode == "desktop":
            w = min(DESKTOP_WIDTH, screen_w - 40)
            h = min(DESKTOP_HEIGHT, screen_h - 60)
            self.minsize(1050, 650)
        else:
            w = MOBILE_WIDTH
            h = min(MOBILE_HEIGHT, screen_h - 70)
            # Reset minsize terlebih dahulu agar jendela bisa mengecil kembali setelah staf logout
            self.minsize(360, 620)
            self.configure(fg_color=self._bg_default)

        pos_x = max(0, (screen_w - w) // 2)
        pos_y = max(0, (screen_h - h) // 2 - 15)
        self.geometry(f"{w}x{h}+{pos_x}+{pos_y}")

    @staticmethod
    def _bangun_view(view_cls, master, aturan_param: list[tuple[tuple[str, ...], object]]):
        """Mencocokkan argumen __init__ view secara otomatis agar tidak bocor ke CTkFrame **kwargs."""
        sig = inspect.signature(view_cls.__init__)
        kwargs_cocok = {}
        for nama_param, param in sig.parameters.items():
            if nama_param in ("self", "master"):
                continue
            if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            nama_lower = nama_param.lower()
            for kata_kunci, nilai in aturan_param:
                if any(k in nama_lower for k in kata_kunci):
                    kwargs_cocok[nama_param] = nilai
                    break
        return view_cls(master, **kwargs_cocok)

    def _bersihkan_staff_dashboard(self) -> None:
        self._staff_sync_aktif = False
        if self._staff_dashboard is not None:
            self._staff_dashboard.pembaruan_aktif = False
            for attr in ("sidebar", "konten"):
                widget = getattr(self._staff_dashboard, attr, None)
                if widget is not None:
                    try:
                        widget.destroy()
                    except Exception:
                        pass
            self._staff_dashboard = None

        if not self._container.winfo_ismapped():
            self._container.pack(fill="both", expand=True)

    def _swap_view(self, new_view: ctk.CTkFrame) -> None:
        self._bersihkan_staff_dashboard()
        if self._current_view is not None:
            self._current_view.destroy()
        self._current_view = new_view
        self._current_view.pack(fill="both", expand=True)

    # ================= AUTH ROUTES (MOBILE) =================
    def show_login(self) -> None:
        self.title("Seblakin")
        self._atur_mode_layar("mobile")
        view = self._bangun_view(
            LoginView,
            self._container,
            [
                (("controller",), self.auth_controller),
                (("login", "success"), self._on_login_success),
                (("register", "daftar", "signup"), self.show_register),
            ],
        )
        self._swap_view(view)

    def show_register(self) -> None:
        self._atur_mode_layar("mobile")
        view = self._bangun_view(
            RegisterView,
            self._container,
            [
                (("controller",), self.auth_controller),
                (("success",), lambda _user=None: self.show_login()),
                (("login", "masuk", "signin"), self.show_login),
                (("register",), lambda _user=None: self.show_login()),
            ],
        )
        self._swap_view(view)

    def _on_login_success(self, result) -> None:
        if isinstance(result, tuple) and len(result) >= 3:
            self.current_user = result[2]
        else:
            self.current_user = result

        if isinstance(self.current_user, Staf) or getattr(self.current_user, "role", "").lower() == "staf":
            self.show_staff_home()
        else:
            self.show_home()

    def logout(self) -> None:
        self.auth_controller.logout()
        self.current_user = None
        self.show_login()

    # ================= CUSTOMER ROUTES (MOBILE) =================
    def show_home(self) -> None:
        self._atur_mode_layar("mobile")
        view = self._bangun_view(
            CustomerDashboard,
            self._container,
            [
                (("user", "pelanggan"), self.current_user),
                (("service",), self.services),
                (("controller",), self.auth_controller),
                (("logout", "keluar"), self.logout),
            ],
        )
        self._swap_view(view)

    # ================= STAFF ROUTES (DESKTOP) =================
    def _ambil_data_staff(self):
        orders_raw = getattr(self.services.order, "orders", [])
        daftar_pesanan = [_PesananAdapter(o, self.services.order) for o in orders_raw]

        transaksi_raw = []
        if getattr(self.services.order, "transaksi_repo", None):
            try:
                transaksi_raw = self.services.order.transaksi_repo.get_all()
            except Exception:
                pass
        daftar_transaksi = [_TransaksiAdapter(t) for t in transaksi_raw]
        if not daftar_transaksi and daftar_pesanan:
            daftar_transaksi = [
                _TransaksiAdapter({"status": "Berhasil", "total_bayar": p.hitung_total()})
                for p in daftar_pesanan
                if p.status.lower() != "dibatalkan"
            ]

        produk_raw = []
        if hasattr(self.services, "inventory"):
            try:
                produk_raw = self.services.inventory.get_semua_stok()
            except Exception:
                pass
        daftar_bahan = [_StokProdukAdapter(p, self.services.inventory) for p in produk_raw]

        return daftar_pesanan, daftar_transaksi, daftar_bahan

    def show_staff_home(self) -> None:
        if self._current_view is not None:
            self._current_view.destroy()
            self._current_view = None
        self._container.pack_forget()

        daftar_pesanan, daftar_transaksi, daftar_bahan = self._ambil_data_staff()
        self._staff_dashboard = DashboardView(
            self,
            daftar_pesanan=daftar_pesanan,
            daftar_transaksi=daftar_transaksi,
            daftar_bahan=daftar_bahan,
        )
        self._atur_mode_layar("desktop")

        # Tambahkan tombol Logout di bagian bawah sidebar DashboardView
        tk.Button(
            self._staff_dashboard.sidebar,
            text="⏻  Keluar (Logout)",
            command=self.logout,
            font=("Segoe UI", 10, "bold"),
            fg="white",
            bg="#D64545",
            activebackground="#B93838",
            activeforeground="white",
            anchor="w",
            padx=22,
            pady=12,
            relief="flat",
            cursor="hand2",
            bd=0,
        ).pack(side="bottom", fill="x", pady=18, padx=14)

        self._staff_sync_aktif = True
        self._jadwalkan_sinkron_spreadsheet()

    def _jadwalkan_sinkron_spreadsheet(self) -> None:
        if not self._staff_sync_aktif or self._staff_dashboard is None:
            return

        def _worker():
            try:
                if hasattr(self.services.order, "_muat_dari_spreadsheet"):
                    self.services.order._muat_dari_spreadsheet()
                if getattr(self.services.order, "transaksi_repo", None):
                    self.services.order.transaksi_repo.get_all(force_refresh=True)
                if hasattr(self.services, "inventory"):
                    self.services.inventory.get_semua_stok(force_refresh=True)

                pesanan, transaksi, bahan = self._ambil_data_staff()

                def _apply():
                    if self._staff_dashboard is not None and self._staff_sync_aktif:
                        self._staff_dashboard.daftar_pesanan = pesanan
                        self._staff_dashboard.daftar_transaksi = transaksi
                        self._staff_dashboard.daftar_bahan = bahan

                self.after(0, _apply)
            except Exception as exc:
                print(f"[StaffSync] Gagal menyegarkan data dari Spreadsheet: {exc}")

        threading.Thread(target=_worker, daemon=True).start()
        self.after(10000, self._jadwalkan_sinkron_spreadsheet)