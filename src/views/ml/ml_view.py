import customtkinter as ctk
from views.components.theme import Colors, Fonts, Radius
from controllers.forecast_controller import ForecastController
from views.ml.forecast_view import ForecastView
from views.ml.food_waste_view import FoodWasteView


class MLView(ctk.CTkFrame):
    def __init__(self, parent, on_back=None):
        super().__init__(parent, fg_color=Colors.BG_CREAM)
        self.controller = ForecastController()
        self.on_back = on_back
        self.halaman_aktif = None
        self._bangun_ui()

    def _bangun_ui(self):
        topbar = ctk.CTkFrame(self, fg_color="transparent")
        topbar.pack(fill="x", padx=20, pady=(16, 4))

        if self.on_back:
            ctk.CTkButton(
                topbar,
                text="← Kembali",
                width=96,
                height=34,
                corner_radius=Radius.MD,
                fg_color=Colors.BG_SURFACE,
                hover_color=Colors.PRIMARY_SOFT,
                text_color=Colors.TEXT_DARK,
                border_width=1,
                border_color=Colors.BORDER_LIGHT,
                font=Fonts.get(12),
                cursor="hand2",
                command=self.on_back,
            ).pack(side="left", padx=(0, 12))

        self.tab_selector = ctk.CTkSegmentedButton(
            topbar,
            values=["Prediksi Penjualan", "Pencegahan Food Waste"],
            command=self._ganti_tab,
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.BG_SURFACE,
            selected_color=Colors.PRIMARY,
            selected_hover_color=Colors.PRIMARY_HOVER,
            unselected_color=Colors.BG_SURFACE,
            unselected_hover_color=Colors.PRIMARY_SOFT,
            text_color=Colors.TEXT_DARK,
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.tab_selector.pack(side="left")

        self.konten = ctk.CTkFrame(self, fg_color="transparent")
        self.konten.pack(fill="both", expand=True)

        self.tab_selector.set("Prediksi Penjualan")
        self._ganti_tab("Prediksi Penjualan")

    def _ganti_tab(self, pilihan):
        if self.halaman_aktif is not None:
            self.halaman_aktif.destroy()

        if pilihan == "Prediksi Penjualan":
            self.halaman_aktif = ForecastView(self.konten, controller=self.controller)
        else:
            self.halaman_aktif = FoodWasteView(self.konten, controller=self.controller)

        self.halaman_aktif.pack(fill="both", expand=True)