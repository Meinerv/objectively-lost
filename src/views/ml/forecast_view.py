import datetime
import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors
from views.customer.widgets import (
    label, money, muted, section, card, entry, primary_button, kv_row, empty_state,
)
from controllers.forecast_controller import ForecastController


class ForecastView(ctk.CTkFrame):
    def __init__(self, parent, controller: ForecastController = None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller if controller else ForecastController()
        self._bangun_ui()

    def _bangun_ui(self):
        hero = card(self, pady=16, fg_color=Colors.PRIMARY_SOFT)
        hero.pack(fill="x", pady=(10, 0))
        muted(hero.body, "Prediksi Pendapatan").pack(anchor="w")
        self.lbl_pendapatan = label(hero.body, "Rp 0", 28, True, Colors.PRIMARY)
        self.lbl_pendapatan.pack(anchor="w")
        self.lbl_porsi = label(hero.body, "Estimasi ~0 porsi pelanggan", 12, False, Colors.TEXT_BODY)
        self.lbl_porsi.pack(anchor="w", pady=(2, 0))

        baris_stat = ctk.CTkFrame(self, fg_color="transparent")
        baris_stat.pack(fill="x", pady=(10, 0))
        baris_stat.columnconfigure((0, 1), weight=1, uniform="stat")

        k_keluar = card(baris_stat, padx=12, pady=12)
        k_keluar.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        muted(k_keluar.body, "Pengeluaran").pack(anchor="w")
        self.lbl_pengeluaran = label(k_keluar.body, "Rp 0", 15, True, Colors.DANGER)
        self.lbl_pengeluaran.pack(anchor="w", pady=(2, 0))

        k_laba = card(baris_stat, padx=12, pady=12)
        k_laba.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        muted(k_laba.body, "Laba Bersih").pack(anchor="w")
        self.lbl_laba = label(k_laba.body, "Rp 0", 15, True, Colors.SUCCESS)
        self.lbl_laba.pack(anchor="w", pady=(2, 0))

        section(self, "Parameter Prediksi", "Kosongkan nominal jika ingin otomatis dari data terakhir")
        form = card(self, padx=14, pady=14)
        form.pack(fill="x")

        label(form.body, "Tanggal Target (YYYY-MM-DD)", 12, True, Colors.TEXT_BODY).pack(anchor="w")
        self.entry_tanggal = entry(form.body, "YYYY-MM-DD", height=40)
        besok = datetime.date.today() + datetime.timedelta(days=1)
        self.entry_tanggal.insert(0, str(besok))
        self.entry_tanggal.pack(fill="x", pady=(4, 10))

        label(form.body, "Pendapatan Kemarin (Rp)", 12, True, Colors.TEXT_BODY).pack(anchor="w")
        self.entry_kemarin = entry(form.body, "Opsional (otomatis)", height=40)
        self.entry_kemarin.pack(fill="x", pady=(4, 10))

        label(form.body, "Rata-rata 3 Hari (Rp)", 12, True, Colors.TEXT_BODY).pack(anchor="w")
        self.entry_ma3 = entry(form.body, "Opsional (otomatis)", height=40)
        self.entry_ma3.pack(fill="x", pady=(4, 14))

        primary_button(form.body, "Hitung Prediksi", self._proses_prediksi, 46).pack(fill="x")

        section(self, "Estimasi Belanja Bahan", "Minimal anggaran bahan baku untuk esok hari")
        self.bahan_box = ctk.CTkFrame(self, fg_color="transparent")
        self.bahan_box.pack(fill="x")
        empty_state(self.bahan_box, "Tekan Hitung Prediksi untuk melihat estimasi belanja bahan baku.")

    def _proses_prediksi(self):
        try:
            hasil = self.controller.jalankan_prediksi(
                tanggal_str=self.entry_tanggal.get(),
                pendapatan_kemarin_str=self.entry_kemarin.get(),
                ma_3_str=self.entry_ma3.get(),
            )

            self.lbl_pendapatan.configure(text=money(hasil["prediksi_pendapatan_rp"]))
            self.lbl_pengeluaran.configure(text=money(hasil["prediksi_pengeluaran_rp"]))
            self.lbl_laba.configure(text=money(hasil["prediksi_laba_bersih_rp"]))
            self.lbl_porsi.configure(text=f"Estimasi ~{hasil['estimasi_pelanggan_porsi']} porsi pelanggan")

            for widget in self.bahan_box.winfo_children():
                widget.destroy()

            daftar = card(self.bahan_box, padx=14, pady=12)
            daftar.pack(fill="x")
            for nama_bahan, nominal in hasil["kebutuhan_bahan_rp"].items():
                kv_row(daftar.body, nama_bahan, money(nominal), right_color=Colors.PRIMARY)

        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Pastikan format tanggal YYYY-MM-DD dan nominal berupa angka.")
        except Exception as e:
            messagebox.showerror("Error Prediksi", f"Terjadi kesalahan: {e}")


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - Prediksi Mobile")
    root.geometry("410x760")
    scroll = ctk.CTkScrollableFrame(root, fg_color="transparent")
    scroll.pack(fill="both", expand=True)
    app = ForecastView(scroll)
    app.pack(fill="x", padx=16, pady=16)
    root.mainloop()