import customtkinter as ctk
from views.components.theme import Colors
from views.customer.widgets import label, badge, small_button, segmented, divider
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
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(scroll, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=20)

        # Header desktop: judul & badge di kiri, tab utama di kanan
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 6))
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=0, minsize=310)

        kiri_header = ctk.CTkFrame(header, fg_color="transparent")
        kiri_header.grid(row=0, column=0, sticky="w", padx=(0, 16))

        meta = ctk.CTkFrame(kiri_header, fg_color="transparent")
        meta.pack(anchor="w", pady=(0, 4))
        if self.on_back:
            small_button(meta, "Kembali", self.on_back, primary=False, width=82, height=28).pack(side="left")
        else:
            label(meta, "Analisis Staf", 12, True, Colors.TEXT_MUTED).pack(side="left")
        badge(meta, "SEBLAKIN ML").pack(side="left", padx=(10, 0))

        line = ctk.CTkFrame(kiri_header, fg_color="transparent")
        line.pack(anchor="w")
        label(line, "Smart ", 26, True).pack(side="left")
        label(line, "Forecast, ", 26, True, Colors.PRIMARY).pack(side="left")
        label(line, "Zero Food Waste!", 26, True).pack(side="left")

        kanan_header = ctk.CTkFrame(header, fg_color="transparent")
        kanan_header.grid(row=0, column=1, sticky="se")

        self.tab_selector = segmented(
            kanan_header,
            ["Prediksi", "Food Waste"],
            awal="Prediksi",
            command=self._ganti_tab,
        )
        self.tab_selector.pack(fill="x")

        divider(inner, pady=10)

        self.konten = ctk.CTkFrame(inner, fg_color="transparent")
        self.konten.pack(fill="both", expand=True)

        self._ganti_tab("Prediksi")

    def _ganti_tab(self, pilihan):
        if self.halaman_aktif is not None:
            self.halaman_aktif.destroy()

        if pilihan == "Prediksi":
            self.halaman_aktif = ForecastView(self.konten, controller=self.controller)
        else:
            self.halaman_aktif = FoodWasteView(self.konten, controller=self.controller)

        self.halaman_aktif.pack(fill="both", expand=True)


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - ML Desktop")
    root.geometry("1220x780")
    root.minsize(1000, 680)
    app = MLView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()