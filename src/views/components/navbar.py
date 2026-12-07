import customtkinter as ctk
from views.components.theme import Colors, Fonts, Radius


class BottomNavBar(ctk.CTkFrame):
    """
    Bottom navigation bar minimalis tanpa ikon untuk 4 tab utama
    (Home, Menu, Pesanan, Profile) dan tombol QR di tengah.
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

    def _build_bar(self) -> None:
        top_offset = 0

        bar_bg = ctk.CTkFrame(
            self,
            width=self.bar_width,
            height=self.bar_height,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.NONE,
        )
        bar_bg.place(x=0, y=top_offset)

        # Garis pemisah tipis di bagian atas navbar
        ctk.CTkFrame(
            self,
            width=self.bar_width,
            height=1,
            fg_color="#EAE4DC",
            corner_radius=Radius.NONE,
        ).place(x=0, y=top_offset)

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
                font=Fonts.get(12, "bold" if is_active else "normal"),
                text_color=text_col,
                fg_color="transparent",
                hover_color=Colors.BG_CREAM,
                width=64,
                height=34,
                corner_radius=Radius.SM,
                command=lambda k=key: self.set_active_tab(k, trigger_callback=True),
            )
            btn.place(x=center_x, y=28, anchor="center")

            # Indikator titik/garis kecil di bawah label tab aktif
            indicator = ctk.CTkFrame(
                bar_bg,
                width=18,
                height=3,
                corner_radius=2,
                fg_color=Colors.PRIMARY if is_active else "transparent",
            )
            indicator.place(x=center_x, y=52, anchor="center")

            self._tab_buttons[key] = btn
            self._tab_indicators[key] = indicator

        # Tombol aksi tengah "QR" tanpa ikon
        qr_size = 48
        self.qr_button = ctk.CTkButton(
            bar_bg,
            text="QR",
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
        self.qr_button.place(x=self.bar_width // 2, y=self.bar_height // 2, anchor="center")

    def set_active_tab(self, tab_key: str, trigger_callback: bool = False) -> None:
        if tab_key not in self._tab_buttons:
            return
        self.active_tab = tab_key

        for key, _label in self.TABS:
            is_active = key == self.active_tab
            self._tab_buttons[key].configure(
                text_color=Colors.PRIMARY if is_active else Colors.TEXT_MUTED,
                font=Fonts.get(12, "bold" if is_active else "normal"),
            )
            self._tab_indicators[key].configure(
                fg_color=Colors.PRIMARY if is_active else "transparent"
            )

        if trigger_callback and callable(self.on_select_tab):
            self.on_select_tab(tab_key)

    def _handle_qr_click(self) -> None:
        if callable(self.on_qr_click):
            self.on_qr_click()