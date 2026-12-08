import datetime
import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors, Fonts, Radius
from controllers.forecast_controller import ForecastController


class ForecastView(ctk.CTkFrame):
    def __init__(self, parent, controller: ForecastController = None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller if controller else ForecastController()
        self._bangun_ui()

    def _bangun_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(16, 10))

        ctk.CTkLabel(
            header,
            text="Prediksi Penjualan",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=Colors.TEXT_DARK,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Estimasi pendapatan, laba bersih, dan kebutuhan belanja bahan baku esok hari.",
            font=Fonts.get(12),
            text_color=Colors.TEXT_MUTED,
        ).pack(anchor="w", pady=(2, 0))

        frame_input = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.MD,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
        )
        frame_input.pack(fill="x", padx=20, pady=6)
        frame_input.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(
            frame_input, text="Tanggal Target", font=Fonts.get(12), text_color=Colors.TEXT_BODY
        ).grid(row=0, column=0, sticky="w", padx=(14, 8), pady=(12, 6))

        self.entry_tanggal = ctk.CTkEntry(
            frame_input,
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.BG_CREAM,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_DARK,
            font=Fonts.get(12),
        )
        besok = datetime.date.today() + datetime.timedelta(days=1)
        self.entry_tanggal.insert(0, str(besok))
        self.entry_tanggal.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=(12, 6))

        ctk.CTkLabel(
            frame_input, text="Pendapatan Kemarin (Rp)", font=Fonts.get(12), text_color=Colors.TEXT_BODY
        ).grid(row=0, column=2, sticky="w", padx=(6, 8), pady=(12, 6))

        self.entry_kemarin = ctk.CTkEntry(
            frame_input,
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.BG_CREAM,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_DARK,
            placeholder_text="Opsional (otomatis)",
            font=Fonts.get(12),
        )
        self.entry_kemarin.grid(row=0, column=3, sticky="ew", padx=(0, 14), pady=(12, 6))

        ctk.CTkLabel(
            frame_input, text="Rata-rata 3 Hari (Rp)", font=Fonts.get(12), text_color=Colors.TEXT_BODY
        ).grid(row=1, column=0, sticky="w", padx=(14, 8), pady=(6, 12))

        self.entry_ma3 = ctk.CTkEntry(
            frame_input,
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.BG_CREAM,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_DARK,
            placeholder_text="Opsional (otomatis)",
            font=Fonts.get(12),
        )
        self.entry_ma3.grid(row=1, column=1, sticky="ew", padx=(0, 14), pady=(6, 12))

        btn_prediksi = ctk.CTkButton(
            frame_input,
            text="Hitung Prediksi",
            height=36,
            corner_radius=Radius.MD,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_HOVER,
            text_color=Colors.TEXT_ON_PRIMARY,
            font=ctk.CTkFont(size=13, weight="bold"),
            cursor="hand2",
            command=self._proses_prediksi,
        )
        btn_prediksi.grid(row=1, column=2, columnspan=2, sticky="e", padx=(6, 14), pady=(6, 12))

        frame_kartu = ctk.CTkFrame(self, fg_color="transparent")
        frame_kartu.pack(fill="x", padx=20, pady=10)

        self.lbl_pendapatan = self._buat_kartu(frame_kartu, "Prediksi Pendapatan", "Rp 0", Colors.PRIMARY, 0, soft=True)
        self.lbl_pengeluaran = self._buat_kartu(frame_kartu, "Prediksi Pengeluaran", "Rp 0", Colors.DANGER, 1)
        self.lbl_laba = self._buat_kartu(frame_kartu, "Prediksi Laba Bersih", "Rp 0", Colors.SUCCESS, 2)
        self.lbl_porsi = self._buat_kartu(frame_kartu, "Estimasi Pelanggan", "0 porsi", Colors.TEXT_DARK, 3)

        ctk.CTkLabel(
            self,
            text="Estimasi Minimal Belanja Bahan Baku Besok",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=Colors.TEXT_DARK,
        ).pack(anchor="w", padx=20, pady=(6, 6))

        self.frame_bahan = ctk.CTkScrollableFrame(
            self,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.MD,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
        )
        self.frame_bahan.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.frame_bahan.grid_columnconfigure(0, weight=1)
        self.frame_bahan.grid_columnconfigure(1, weight=1)

    def _buat_kartu(self, parent, judul: str, nilai_awal: str, warna: str, kolom: int, soft: bool = False) -> ctk.CTkLabel:
        kartu = ctk.CTkFrame(
            parent,
            fg_color=Colors.PRIMARY_SOFT if soft else Colors.BG_SURFACE,
            corner_radius=Radius.MD,
            border_width=1,
            border_color=Colors.PRIMARY if soft else Colors.BORDER_LIGHT,
        )
        kartu.grid(row=0, column=kolom, sticky="nsew", padx=(0, 8) if kolom < 3 else 0)
        parent.grid_columnconfigure(kolom, weight=1)

        ctk.CTkLabel(
            kartu, text=judul, font=Fonts.get(11), text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", padx=14, pady=(12, 2))

        lbl_nilai = ctk.CTkLabel(
            kartu, text=nilai_awal, font=ctk.CTkFont(size=16, weight="bold"), text_color=warna
        )
        lbl_nilai.pack(anchor="w", padx=14, pady=(0, 12))
        return lbl_nilai

    def _proses_prediksi(self):
        try:
            hasil = self.controller.jalankan_prediksi(
                tanggal_str=self.entry_tanggal.get(),
                pendapatan_kemarin_str=self.entry_kemarin.get(),
                ma_3_str=self.entry_ma3.get(),
            )

            self.lbl_pendapatan.configure(text=f"Rp {hasil['prediksi_pendapatan_rp']:,}")
            self.lbl_pengeluaran.configure(text=f"Rp {hasil['prediksi_pengeluaran_rp']:,}")
            self.lbl_laba.configure(text=f"Rp {hasil['prediksi_laba_bersih_rp']:,}")
            self.lbl_porsi.configure(text=f"~{hasil['estimasi_pelanggan_porsi']} porsi")

            for widget in self.frame_bahan.winfo_children():
                widget.destroy()

            ctk.CTkLabel(
                self.frame_bahan,
                text="Nama Bahan Baku",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=Colors.TEXT_MUTED,
            ).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 6))

            ctk.CTkLabel(
                self.frame_bahan,
                text="Estimasi Anggaran",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=Colors.TEXT_MUTED,
            ).grid(row=0, column=1, sticky="e", padx=12, pady=(8, 6))

            for idx, (nama_bahan, nominal) in enumerate(hasil["kebutuhan_bahan_rp"].items(), start=1):
                ctk.CTkLabel(
                    self.frame_bahan, text=nama_bahan, font=Fonts.get(13), text_color=Colors.TEXT_DARK
                ).grid(row=idx, column=0, sticky="w", padx=12, pady=4)

                ctk.CTkLabel(
                    self.frame_bahan,
                    text=f"Rp {nominal:,}",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    text_color=Colors.PRIMARY,
                ).grid(row=idx, column=1, sticky="e", padx=12, pady=4)

        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Pastikan format tanggal YYYY-MM-DD dan nominal berupa angka.")
        except Exception as e:
            messagebox.showerror("Error Prediksi", f"Terjadi kesalahan: {e}")


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - Prediksi Penjualan")
    root.geometry("880x600")
    app = ForecastView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()