import customtkinter as ctk

from views.components.icon_loader import muat_ikon
from views.components.theme import Colors, Fonts, Radius


class BottomNavBar(ctk.CTkFrame):
    """
    Bottom navigation bar untuk 4 tab utama (Home, Menu, Pesanan, Profile)
    dan tombol QR di tengah. Ikon dibaca dari src/assets/icons/ (home.png,
    menu.png, orders.png, profile.png, qr.png); kalau file tidak ada,
    tab tampil hanya dengan teks.
    """

    TABS = [
        ("home", "Home"),
        ("menu", "Menu"),
        ("orders", "Pesanan"),
        ("profile", "Profile"),
    ]

    def __init__(
        self,
        master,
        active_tab: str = "home",
        on_select_tab=None,
        on_qr_click=None,
        width: int = 410,
        height: int = 72,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color="transparent",
            corner_radius=Radius.NONE,
            **kwargs,
        )
        self.pack_propagate(False)

        self.bar_width = width
        self.bar_height = height
        self.active_tab = active_tab
        self.on_select_tab = on_select_tab
        self.on_qr_click = on_qr_click

        self._tab_buttons: dict[str, ctk.CTkButton] = {}
        self._tab_indicators: dict[str, ctk.CTkFrame] = {}

        self._build_bar()

    @staticmethod
    def _ikon_tab(key: str, aktif: bool):
        warna = Colors.PRIMARY if aktif else Colors.TEXT_MUTED
        return muat_ikon(key, 22, warna)

    def _build_bar(self) -> None:
        bar_bg = ctk.CTkFrame(
            self,
            width=self.bar_width,
            height=self.bar_height,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.NONE,
        )
        bar_bg.place(x=0, y=0)

        # Garis pemisah tipis di bagian atas navbar
        ctk.CTkFrame(
            self,
            width=self.bar_width,
            height=1,
            fg_color="#EAE4DC",
            corner_radius=Radius.NONE,
        ).place(x=0, y=0)

        slot_positions = [
            int(self.bar_width * 0.12),
            int(self.bar_width * 0.29),
            int(self.bar_width * 0.71),
            int(self.bar_width * 0.88),
        ]

        for (key, label_text), center_x in zip(self.TABS, slot_positions):
            is_active = key == self.active_tab
            text_col = Colors.PRIMARY if is_active else Colors.TEXT_MUTED

            btn = ctk.CTkButton(
                bar_bg,
                text=label_text,
                image=self._ikon_tab(key, is_active),
                compound="top",
                font=Fonts.get(11, "bold" if is_active else "normal"),
                text_color=text_col,
                fg_color="transparent",
                hover_color=Colors.BG_CREAM,
                width=64,
                height=52,
                corner_radius=Radius.SM,
                command=lambda k=key: self.set_active_tab(k, trigger_callback=True),
            )
            btn.place(x=center_x, y=30, anchor="center")

            # Indikator garis kecil di bawah tab aktif
            indicator = ctk.CTkFrame(
                bar_bg,
                width=18,
                height=3,
                corner_radius=2,
                fg_color=Colors.PRIMARY if is_active else "transparent",
            )
            indicator.place(x=center_x, y=64, anchor="center")

            self._tab_buttons[key] = btn
            self._tab_indicators[key] = indicator

        # Tombol aksi tengah "QR"
        qr_size = 50
        ikon_qr = muat_ikon("qr", 26, Colors.TEXT_ON_PRIMARY)
        self.qr_holder = ctk.CTkFrame(
            bar_bg, width=qr_size, height=qr_size, fg_color="transparent", corner_radius=0)
        self.qr_holder.pack_propagate(False)
        self.qr_button = ctk.CTkButton(
            self.qr_holder,
            text="" if ikon_qr else "QR",
            font=Fonts.get(12, "bold"),
            text_color=Colors.TEXT_ON_PRIMARY,
            width=qr_size,
            height=qr_size,
            corner_radius=qr_size // 2,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_HOVER,
            border_width=0,
            command=self._handle_qr_click,
        )
        # Dibungkus bingkai berukuran tetap supaya tombol tetap bulat
        self.qr_holder.place(x=self.bar_width // 2, y=self.bar_height // 2, anchor="center")
        self.qr_button.pack(fill="both", expand=True)

        # Tombol bulat penuh: sudutnya memakai seluruh lebar tombol sehingga gambar di dalam
        # CTkButton tidak mendapat ruang. Jadi ikon dipasang sebagai label di atas tombol.
        if ikon_qr:
            ikon_label = ctk.CTkLabel(self.qr_button, text="", image=ikon_qr, cursor="hand2")
            ikon_label.place(relx=0.5, rely=0.5, anchor="center")
            ikon_label.bind("<Button-1>", lambda _e: self._handle_qr_click())
            ikon_label.bind("<Enter>", lambda _e: self.qr_button._on_enter())

    def set_active_tab(self, tab_key: str, trigger_callback: bool = False) -> None:
        if tab_key not in self._tab_buttons:
            return
        self.active_tab = tab_key

        for key, _label in self.TABS:
            is_active = key == self.active_tab
            self._tab_buttons[key].configure(
                text_color=Colors.PRIMARY if is_active else Colors.TEXT_MUTED,
                font=Fonts.get(11, "bold" if is_active else "normal"),
                image=self._ikon_tab(key, is_active),
            )
            self._tab_indicators[key].configure(
                fg_color=Colors.PRIMARY if is_active else "transparent"
            )

        if trigger_callback and callable(self.on_select_tab):
            self.on_select_tab(tab_key)

    def _handle_qr_click(self) -> None:
        if callable(self.on_qr_click):
            self.on_qr_click()