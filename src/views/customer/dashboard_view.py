import customtkinter as ctk

from controllers.cart_controller import CartController
from controllers.customer_controller import CustomerController
from controllers.menu_controller import MenuController
from controllers.order_controller import OrderController
from controllers.payment_controller import PaymentController
from services.cart_service import CartService
from services.customer_service import CustomerService
from views.components.navbar import BottomNavBar
from views.components.icon_loader import muat_ikon
from views.components.theme import Colors, Fonts, Radius

from . import (
    cart_view, checkout_view, customize_view, detail_view, favorite_view,
    history_view, home_view, loyalty_view, menu_view, orders_view, payment_view,
    profile_view, racik_view, review_view, struk_view, tracking_view,
)

# Halaman -> fungsi pembuat halaman: fungsi(parent, ctx, data) -> frame
HALAMAN = {
    "home": home_view.build,
    "menu": menu_view.build,
    "detail": detail_view.build,
    "customize": customize_view.build,
    "racik": racik_view.build,
    "cart": cart_view.build,
    "checkout": checkout_view.build,
    "payment": payment_view.build,
    "qr_kosong": payment_view.build_kosong,
    "orders": orders_view.build,
    "history": history_view.build,
    "tracking": tracking_view.build,
    "struk": struk_view.build,
    "review": review_view.build,
    "favorite": favorite_view.build,
    "loyalty": loyalty_view.build,
    "profile": profile_view.build,
    "info": profile_view.build_info,
}

# Halaman yang wajib membawa data (kalau kosong kembali ke Home).
BUTUH_DATA = {"detail", "customize", "racik", "payment", "tracking", "struk", "review", "info"}

# Halaman -> tab navigasi bawah yang ditandai aktif.
TAB_AKTIF = {
    "home": "home",
    "menu": "menu", "detail": "menu", "customize": "menu", "racik": "menu",
    "cart": "menu", "checkout": "menu",
    "orders": "orders", "history": "orders", "tracking": "orders",
    "struk": "orders", "review": "orders", "payment": "orders", "qr_kosong": "orders",
    "profile": "profile", "favorite": "profile", "loyalty": "profile", "info": "profile",
}


class CustomerDashboard(ctk.CTkFrame):
    """Kerangka customer: header, area konten yang bisa di-scroll, dan navigasi bawah.

    Instance ini juga menjadi `ctx` untuk semua halaman (controller + navigasi `go`).
    Frame ini TIDAK memanggil pack() sendiri; pemanggil (SeblakApp) yang menempatkannya.
    """

    def __init__(self, parent, user, services, on_logout, tipe: str = "Pickup"):
        super().__init__(parent, fg_color=Colors.BG_CREAM, corner_radius=Radius.NONE)
        self.on_logout = on_logout
        self.tipe = tipe if tipe in ("Pickup", "Delivery") else "Pickup"

        # Service bersama (dari AppServices) + keranjang milik sesi ini.
        customer_service = CustomerService(user)
        self.menu = MenuController(services.menu)
        self.customer = CustomerController(customer_service, services.favorite, services.loyalty)
        self.cart = CartController(CartService())
        self.payment = PaymentController(services.payment, services.order)
        self.order = OrderController(
            services.order, self.cart, customer_service, services.promo,
            services.loyalty, services.payment, services.review, services.receipt)
        self.promo = services.promo

        self.current_page = "home"
        self._build_shell()
        self.go("home")

    # ---------------------------------------------------------- kerangka
    def _build_shell(self) -> None:
        self.header = ctk.CTkFrame(self, fg_color=Colors.BG_SURFACE, height=56,
                                   corner_radius=Radius.NONE)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)
        ctk.CTkLabel(self.header, text="seblakin.", text_color=Colors.PRIMARY,
                     font=Fonts.get(20, "bold")).pack(side="left", padx=(18, 0))
        self.tombol_keranjang = ctk.CTkButton(
            self.header, text="Keranjang", width=132, height=32, corner_radius=Radius.PILL,
            image=muat_ikon("cart", 16, Colors.PRIMARY), compound="left",
            fg_color=Colors.PRIMARY_SOFT, hover_color=Colors.BG_HOVER,
            text_color=Colors.PRIMARY, font=Fonts.get(12, "bold"), cursor="hand2",
            command=lambda: self.go("cart"))

        self.navbar = BottomNavBar(
            self, active_tab="home", width=410, height=72,
            on_select_tab=self.go, on_qr_click=lambda: self.go("qr"))
        self.navbar.pack(side="bottom", fill="x")

        self.body = ctk.CTkScrollableFrame(
            self, fg_color=Colors.BG_CREAM, corner_radius=Radius.NONE,
            scrollbar_button_color=Colors.BORDER_LIGHT,
            scrollbar_button_hover_color=Colors.BORDER)
        self.body.pack(fill="both", expand=True)

    def _perbarui_chrome(self, page: str) -> None:
        jumlah = self.cart.jumlah_item()
        self.tombol_keranjang.configure(text=f"Keranjang ({jumlah})" if jumlah else "Keranjang")
        self.navbar.set_active_tab(TAB_AKTIF.get(page, "home"))

    # ---------------------------------------------------------- navigasi
    def go(self, page: str, data=None) -> None:
        if page == "qr":
            # Tombol QR: buka pembayaran QRIS yang masih tertunda.
            tertunda = [o for o in self.order.semua_pesanan()
                        if o["status_bayar"] == "Belum Dibayar" and o["status"] != "Dibatalkan"]
            page, data = ("payment", tertunda[0]["nomor"]) if tertunda else ("qr_kosong", None)

        if page not in HALAMAN or (page in BUTUH_DATA and data is None):
            page = "home"

        if isinstance(data, dict) and data.get("tipe") in ("Pickup", "Delivery"):
            self.tipe = data["tipe"]

        self.current_page = page
        for child in self.body.winfo_children():
            child.destroy()

        view = HALAMAN[page](self.body, self, data)
        if view is None:
            raise RuntimeError(
                f"Halaman '{page}' tidak mengembalikan frame. "
                "Pastikan fungsi build() berakhir dengan 'return frame'.")
        view.pack(fill="x", anchor="n")
        try:
            self.body._parent_canvas.yview_moveto(0)
        except Exception:
            pass
        self._perbarui_chrome(page)

        if page in ("orders", "history"):
            def _refresh_orders():
                try:
                    if hasattr(self.order.service, "segarkan_dari_spreadsheet"):
                        self.order.service.segarkan_dari_spreadsheet()
                    if self.current_page == page and self.winfo_exists():
                        self.after(0, lambda: self.go(page, data) if False else None)
                except Exception:
                    pass

            import threading
            threading.Thread(target=_refresh_orders, daemon=True).start()