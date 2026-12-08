import customtkinter as ctk
from views.components.theme import Colors
from views.customer.widgets import label, badge, small_button, segmented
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
        inner.pack(fill="x", padx=16, pady=16)

        # Header atas
        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x", pady=(0, 8))
        if self.on_back:
            small_button(top, "Kembali", self.on_back, primary=False, width=76, height=28).pack(side="left")
        else:
            label(top, "Analisis Staf", 12, True, Colors.TEXT_MUTED).pack(side="left")
        badge(top, "SEBLAKIN ML").pack(side="right")

        line = ctk.CTkFrame(inner, fg_color="transparent")
        line.pack(anchor="w")
        label(line, "Smart ", 24, True).pack(side="left")
        label(line, "Forecast,", 24, True, Colors.PRIMARY).pack(side="left")
        label(inner, "Zero Food Waste!", 24, True).pack(anchor="w")

        # 2 tab utama: Prediksi (tetap) & Food Waste (baru)
        self.tab_selector = segmented(
            inner,
            ["Prediksi", "Food Waste"],
            awal="Prediksi",
            command=self._ganti_tab,
        )
        self.tab_selector.pack(fill="x", pady=(14, 4))

        self.konten = ctk.CTkFrame(inner, fg_color="transparent")
        self.konten.pack(fill="x")

        self._ganti_tab("Prediksi")

    def _ganti_tab(self, pilihan):
        if self.halaman_aktif is not None:
            self.halaman_aktif.destroy()

        if pilihan == "Prediksi":
            self.halaman_aktif = ForecastView(self.konten, controller=self.controller)
        else:
            self.halaman_aktif = FoodWasteView(self.konten, controller=self.controller)

        self.halaman_aktif.pack(fill="x")


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - ML Mobile")
    root.geometry("410x760")
    root.minsize(380, 680)
    app = MLView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()