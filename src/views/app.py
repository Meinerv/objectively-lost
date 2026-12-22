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

try:
    from views.ml.ml_view import MLView
except Exception as _ml_err:
    print(f"[SeblakApp] Modul MLView tidak dapat dimuat: {_ml_err}")
    MLView = None


# Ukuran viewport Mobile (Login, Register, Customer) & Desktop (Staff)
MOBILE_WIDTH = 390
MOBILE_HEIGHT = 800
DESKTOP_WIDTH = 1280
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
    def __init__(self, data: dict, order_service=None, nama_pelanggan_map: dict | None = None):
        self._data = data
        self._order_service = order_service
        self.id_pesanan = str(data.get("nomor") or data.get("id_pesanan") or "-")

        id_plg = str(data.get("id_pelanggan") or "").strip()
        nama_dari_map = (nama_pelanggan_map or {}).get(id_plg)
        self.pelanggan = str(
            data.get("nama_pelanggan") or nama_dari_map or id_plg or "Pelanggan"
        )

        self.status = str(data.get("status") or "Menunggu Konfirmasi")
        self.tipe = str(data.get("tipe") or "Pickup")
        self.status_bayar = str(data.get("status_bayar") or "-")
        self.jenis_kuah = str(data.get("jenis_kuah") or data.get("kuah") or "-")
        self.catatan = str(data.get("catatan") or "-")
        self._total = float(data.get("total") or data.get("total_harga") or 0)

        tgl_raw = data.get("waktu") or data.get("tanggal") or data.get("tanggal_pesanan")
        if isinstance(tgl_raw, datetime):
            self.tanggal_pesanan = tgl_raw
        else:
            self.tanggal_pesanan = self._parse_tanggal(str(tgl_raw or ""))

        self.daftar_item = []
        kuah_terdeteksi = []
        for it in data.get("items") or []:
            prod = it.get("produk") or {}
            nama_p = str(prod.get("nama") or it.get("nama_produk") or "Menu Seblak")
            harga_p = float(prod.get("harga") or it.get("harga_satuan") or 0)
            qty = int(it.get("jumlah") or it.get("qty") or 1)

            ekstra = []
            for top in it.get("topping") or []:
                nama_top = top.get("nama") if isinstance(top, dict) else str(top)
                if nama_top:
                    ekstra.append(nama_top)
            if it.get("level") is not None:
                ekstra.append(f"Level {it['level']}")
            if it.get("kuah"):
                kuah_terdeteksi.append(str(it["kuah"]))

            label_menu = f"{nama_p} (+ {', '.join(ekstra)})" if ekstra else nama_p
            subtotal_item = float(it.get("subtotal") or (harga_p * qty))
            harga_efektif = (subtotal_item / qty) if qty > 0 else harga_p

            self.daftar_item.append({
                "produk": _ProdukItemAdapter(label_menu, harga_efektif),
                "jumlah": qty,
            })

        if self.jenis_kuah == "-" and kuah_terdeteksi:
            self.jenis_kuah = ", ".join(dict.fromkeys(kuah_terdeteksi))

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
        if self._order_service:
            def _sync():
                try:
                    if hasattr(self._order_service, "ubah_status"):
                        self._order_service.ubah_status(self.id_pesanan, status_baru)
                    elif getattr(self._order_service, "pesanan_repo", None):
                        self._order_service.pesanan_repo.update(self.id_pesanan, {"status": status_baru})
                except Exception as exc:
                    print(f"[StaffDashboard] Gagal update status pesanan ke Spreadsheet: {exc}")

            threading.Thread(target=_sync, daemon=True).start()
        return True


class _TransaksiAdapter:
    def __init__(self, data: dict):
        status_raw = str(
            data.get("status_bayar") or data.get("status") or data.get("status_pembayaran") or ""
        ).strip().lower()
        self._status = "Berhasil" if status_raw in ("lunas", "berhasil", "paid", "sukses") else status_raw
        self._total = float(
            data.get("jumlah_bayar") or data.get("total_bayar") or data.get("jumlah") or data.get("total") or 0
        )

    def get_status_pembayaran(self) -> str:
        return self._status

    def get_total_bayar(self) -> float:
        return self._total


class _StokProdukAdapter:
    def __init__(self, data: dict, inventory_service=None):
        kode_val = str(data.get("id_produk") or data.get("kode_bahan") or data.get("id_bahan") or "-").strip()
        self.id_bahan = kode_val
        self.id_produk = kode_val
        self.kode = kode_val
        self.kode_bahan = kode_val
        self.nama = str(data.get("nama") or data.get("nama_bahan") or "-").strip()
        self.nama_bahan = self.nama
        self.kategori = str(data.get("kategori") or "-").strip()
        self.harga = float(data.get("harga") or 0)
        self.satuan = str(data.get("satuan") or "porsi").strip()
        self.stok = float(data.get("stok") or 0)
        self.stok_minimum = float(data.get("stok_minimum") or 5)
        self.tanggal_kedaluwarsa = str(data.get("tanggal_kedaluwarsa") or "-").strip()
        self._inventory_service = inventory_service

    def tambah_stok(self, jumlah: float) -> bool:
        if jumlah <= 0:
            return False
        self.stok += float(jumlah)
        self.simpan_ke_spreadsheet()
        return True

    def kurangi_stok(self, jumlah: float) -> bool:
        if jumlah <= 0 or self.stok < jumlah:
            return False
        self.stok -= float(jumlah)
        self.simpan_ke_spreadsheet()
        return True

    def simpan_ke_spreadsheet(self) -> None:
        if self._inventory_service and getattr(self._inventory_service, "produk_repo", None):
            stok_int = int(self.stok)
            tersedia = 1 if stok_int > 0 else 0
            payload = {
                "nama": self.nama_bahan,
                "stok": stok_int,
                "tersedia": tersedia,
            }

            def _sync():
                try:
                    self._inventory_service.produk_repo.update(self.id_produk, payload)
                except Exception as exc:
                    print(f"[StaffDashboard] Gagal update stok ke Spreadsheet: {exc}")

            threading.Thread(target=_sync, daemon=True).start()

    def hapus_dari_spreadsheet(self) -> None:
        if self._inventory_service and getattr(self._inventory_service, "produk_repo", None):
            def _sync():
                try:
                    if hasattr(self._inventory_service.produk_repo, "delete"):
                        self._inventory_service.produk_repo.delete(self.id_produk)
                except Exception as exc:
                    print(f"[StaffDashboard] Gagal menghapus item di Spreadsheet: {exc}")

            threading.Thread(target=_sync, daemon=True).start()

    def tampilkan_info(self) -> dict:
        return {
            "Kode Bahan": self.kode_bahan,
            "Nama Bahan": self.nama_bahan,
            "Stok": self.stok,
            "Stok Minimum": self.stok_minimum,
            "Satuan": self.satuan,
            "Tanggal Kedaluwarsa": self.tanggal_kedaluwarsa,
        }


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
        if hasattr(self.services, "loyalty") and getattr(self.services.loyalty, "order_service", None) is None:
            self.services.loyalty.order_service = self.services.order

        self.auth_controller = AuthController(self.services.auth)
        self.current_user = None
        self._staff_dashboard = None
        self._ml_view = None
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
        self._ml_view = None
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
        nama_map = {}
        if hasattr(self.services, "auth"):
            for plg in getattr(self.services.auth, "daftar_pelanggan", []):
                try:
                    profil = plg.tampilkan_profil()
                    nama_map[str(profil.get("ID Pengguna", "")).strip()] = profil.get("Nama", "")
                except Exception:
                    pass

        orders_raw = getattr(self.services.order, "orders", [])
        daftar_pesanan = [_PesananAdapter(o, self.services.order, nama_map) for o in orders_raw]

        transaksi_raw = []
        if getattr(self.services.order, "transaksi_repo", None):
            try:
                transaksi_raw = self.services.order.transaksi_repo.get_all()
            except Exception:
                pass

        status_pesanan_map = {
            str(o.get("nomor") or o.get("id_pesanan") or "").strip(): (
                str(o.get("status") or "").strip(),
                str(o.get("status_bayar") or "").strip(),
            )
            for o in orders_raw
        }

        daftar_transaksi = []
        nomor_tercatat = set()
        for t in transaksi_raw:
            t_salin = dict(t)
            no_pesanan = str(t_salin.get("nomor_pesanan") or "").strip()
            if no_pesanan:
                nomor_tercatat.add(no_pesanan)
                st_order, st_bayar_order = status_pesanan_map.get(no_pesanan, ("", ""))
                if st_order == "Selesai" or st_bayar_order.lower() == "lunas":
                    t_salin["status_bayar"] = "Lunas"
            daftar_transaksi.append(_TransaksiAdapter(t_salin))

        for o in orders_raw:
            no_pesanan = str(o.get("nomor") or o.get("id_pesanan") or "").strip()
            if no_pesanan not in nomor_tercatat and (
                str(o.get("status") or "") == "Selesai"
                or str(o.get("status_bayar") or "").lower() == "lunas"
            ):
                daftar_transaksi.append(
                    _TransaksiAdapter({"status_bayar": "Lunas", "jumlah_bayar": o.get("total") or 0})
                )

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
        self._staff_dashboard.inventory_service = getattr(self.services, "inventory", None)
        self._atur_mode_layar("desktop")

        # Pasang halaman Prediksi & ML ke dalam sidebar Dashboard Staf
        if MLView is not None:
            self._ml_view = MLView(self._staff_dashboard.area_halaman)
            self._staff_dashboard.semua_halaman["Prediksi & ML"] = self._ml_view
            self._staff_dashboard.buat_menu_sidebar("Prediksi & ML", "◈")
            self._staff_dashboard.tombol_menu["Prediksi & ML"].pack(
                fill="x",
                pady=2,
                after=self._staff_dashboard.tombol_menu["Persediaan"],
            )

        # Tombol Logout di bagian bawah sidebar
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