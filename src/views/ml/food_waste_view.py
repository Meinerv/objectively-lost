import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors, Fonts, Radius
from ml.food_waste import AnalisisLimbah
from controllers.forecast_controller import ForecastController


class FoodWasteView(ctk.CTkFrame):
    def __init__(self, parent, controller: ForecastController = None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller if controller else ForecastController()
        self.entries_stok = {}
        self._bangun_ui()

    def _bangun_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(16, 10))

        ctk.CTkLabel(
            header,
            text="Pencegahan Food Waste",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=Colors.TEXT_DARK,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Deteksi potensi stok mudah basi berlebih dan rekomendasi promo diskon harian.",
            font=Fonts.get(12),
            text_color=Colors.TEXT_MUTED,
        ).pack(anchor="w", pady=(2, 0))

        frame_stok = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.MD,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
        )
        frame_stok.pack(fill="x", padx=20, pady=6)

        ctk.CTkLabel(
            frame_stok,
            text="Sisa Stok Bahan Mudah Basi di Dapur (pcs/butir)",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=Colors.TEXT_DARK,
        ).grid(row=0, column=0, columnspan=6, sticky="w", padx=14, pady=(12, 8))

        daftar_bahan = list(AnalisisLimbah.HARGA_SATUAN_BAHAN.keys())
        for idx, bahan in enumerate(daftar_bahan):
            baris = (idx // 3) + 1
            kolom = (idx % 3) * 2

            ctk.CTkLabel(
                frame_stok, text=f"{bahan}", font=Fonts.get(12), text_color=Colors.TEXT_BODY
            ).grid(row=baris, column=kolom, sticky="w", padx=(14, 6), pady=5)

            entry = ctk.CTkEntry(
                frame_stok,
                width=90,
                height=34,
                corner_radius=Radius.MD,
                fg_color=Colors.BG_CREAM,
                border_color=Colors.BORDER,
                text_color=Colors.TEXT_DARK,
                font=Fonts.get(12),
            )
            entry.insert(0, "0")
            entry.grid(row=baris, column=kolom + 1, sticky="w", padx=(0, 14), pady=5)
            self.entries_stok[bahan] = entry

        btn_analisis = ctk.CTkButton(
            frame_stok,
            text="Cek Potensi Food Waste",
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_HOVER,
            text_color=Colors.TEXT_ON_PRIMARY,
            font=ctk.CTkFont(size=13, weight="bold"),
            cursor="hand2",
            command=self._proses_analisis,
        )
        btn_analisis.grid(row=4, column=0, columnspan=6, sticky="e", padx=14, pady=(10, 14))

        ctk.CTkLabel(
            self,
            text="Peringatan Stok Berlebih & Rekomendasi Promo",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=Colors.TEXT_DARK,
        ).pack(anchor="w", padx=20, pady=(10, 6))

        self.frame_hasil = ctk.CTkScrollableFrame(
            self,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.MD,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
        )
        self.frame_hasil.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    def _proses_analisis(self):
        try:
            stok_dapur = {}
            for bahan, entry in self.entries_stok.items():
                nilai = entry.get().strip()
                stok_dapur[bahan] = int(nilai) if nilai else 0

            _, peringatan = self.controller.jalankan_analisis_limbah(stok_dapur)

            for widget in self.frame_hasil.winfo_children():
                widget.destroy()

            if not peringatan:
                ctk.CTkLabel(
                    self.frame_hasil,
                    text="Stok dapur aman, tidak ada potensi bahan berlebih untuk besok.",
                    text_color=Colors.SUCCESS,
                    font=ctk.CTkFont(size=13, weight="bold"),
                ).pack(anchor="w", padx=12, pady=12)
                return

            for item in peringatan:
                kartu = ctk.CTkFrame(
                    self.frame_hasil,
                    fg_color=Colors.PRIMARY_SOFT,
                    corner_radius=Radius.MD,
                    border_width=1,
                    border_color=Colors.PRIMARY,
                )
                kartu.pack(fill="x", padx=8, pady=6)

                ctk.CTkLabel(
                    kartu,
                    text=item["pesan"],
                    font=ctk.CTkFont(size=13, weight="bold"),
                    text_color=Colors.DANGER,
                    wraplength=740,
                    justify="left",
                ).pack(anchor="w", padx=14, pady=(10, 2))

                ctk.CTkLabel(
                    kartu,
                    text=f"Rekomendasi: {item['rekomendasi_diskon']}",
                    font=Fonts.get(12),
                    text_color=Colors.TEXT_DARK,
                    wraplength=740,
                    justify="left",
                ).pack(anchor="w", padx=14, pady=(0, 10))

        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Semua jumlah stok harus berupa angka bulat (contoh: 50).")
        except Exception as e:
            messagebox.showerror("Error Analisis", f"Terjadi kesalahan: {e}")


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - Pencegahan Food Waste")
    root.geometry("880x560")
    app = FoodWasteView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()