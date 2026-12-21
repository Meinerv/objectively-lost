import datetime
import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors
from views.customer.widgets import (
    label, money, muted, section, card, entry, primary_button, kv_row, empty_state,
)
from controllers.forecast_controller import ForecastController

OPSI_TANGGAL_TARGET = {
    "Besok": 1,
    "Lusa": 2,
    "3 Hari Kedepan": 3,
    "5 Hari Kedepan": 5,
    "1 Minggu Kedepan": 7,
}


class ForecastView(ctk.CTkFrame):
    def __init__(self, parent, controller: ForecastController = None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller if controller else ForecastController()
        self._bangun_ui()

    def _bangun_ui(self):
        # ── Baris atas: 3 kartu KPI sejajar ──
        baris_kpi = ctk.CTkFrame(self, fg_color="transparent")
        baris_kpi.pack(fill="x", pady=(10, 6))
        baris_kpi.columnconfigure(0, weight=2, uniform="kpi")
        baris_kpi.columnconfigure(1, weight=1, uniform="kpi")
        baris_kpi.columnconfigure(2, weight=1, uniform="kpi")

        hero = card(baris_kpi, padx=20, pady=16, fg_color=Colors.PRIMARY_SOFT)
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        muted(hero.body, "Prediksi Pendapatan").pack(anchor="w")
        self.lbl_pendapatan = label(hero.body, "Rp 0", 30, True, Colors.PRIMARY)
        self.lbl_pendapatan.pack(anchor="w", pady=(2, 0))
        self.lbl_porsi = label(hero.body, "Estimasi ~0 porsi pelanggan", 12, False, Colors.TEXT_BODY)
        self.lbl_porsi.pack(anchor="w", pady=(2, 0))

        k_keluar = card(baris_kpi, padx=18, pady=16)
        k_keluar.grid(row=0, column=1, sticky="nsew", padx=8)
        muted(k_keluar.body, "Pengeluaran").pack(anchor="w")
        self.lbl_pengeluaran = label(k_keluar.body, "Rp 0", 22, True, Colors.DANGER)
        self.lbl_pengeluaran.pack(anchor="w", pady=(8, 0))

        k_laba = card(baris_kpi, padx=18, pady=16)
        k_laba.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        muted(k_laba.body, "Laba Bersih").pack(anchor="w")
        self.lbl_laba = label(k_laba.body, "Rp 0", 22, True, Colors.SUCCESS)
        self.lbl_laba.pack(anchor="w", pady=(8, 0))

        # ── Area konten 2 kolom: Form (kiri) & Estimasi Bahan (kanan) ──
        area_konten = ctk.CTkFrame(self, fg_color="transparent")
        area_konten.pack(fill="both", expand=True, pady=(6, 12))
        area_konten.columnconfigure(0, weight=0, minsize=350)
        area_konten.columnconfigure(1, weight=1)

        # Kolom Kiri: Parameter Prediksi
        kolom_kiri = ctk.CTkFrame(area_konten, fg_color="transparent")
        kolom_kiri.grid(row=0, column=0, sticky="new", padx=(0, 12))

        section(kolom_kiri, "Parameter Prediksi", "Kosongkan nominal jika otomatis dari data terakhir")
        form = card(kolom_kiri, padx=18, pady=18)
        form.pack(fill="x")

        label(form.body, "Tanggal Target", 12, True, Colors.TEXT_BODY).pack(anchor="w", pady=(0, 4))

        self.var_tanggal_target = ctk.StringVar(value="Besok")

        bungkus_tgl = ctk.CTkFrame(
            form.body,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#D9CFC7",
            corner_radius=14,
        )
        bungkus_tgl.pack(fill="x", pady=(0, 4))

        self.combo_tanggal_target = ctk.CTkOptionMenu(
            bungkus_tgl,
            values=list(OPSI_TANGGAL_TARGET.keys()),
            variable=self.var_tanggal_target,
            command=self._on_pilih_tanggal,
            height=38,
            corner_radius=12,
            fg_color="#FFFFFF",
            button_color=Colors.PRIMARY_SOFT,
            button_hover_color="#EED8D2",
            text_color=Colors.TEXT_DARK,
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=Colors.TEXT_DARK,
            dropdown_hover_color=Colors.PRIMARY_SOFT,
            font=ctk.CTkFont(size=12),
            dropdown_font=ctk.CTkFont(size=12),
        )
        self.combo_tanggal_target.pack(fill="x", padx=2, pady=2)

        self.lbl_preview_tanggal = muted(
            form.body,
            f"Tanggal terpilih: {self._hitung_tanggal_target()}",
        )
        self.lbl_preview_tanggal.pack(anchor="w", pady=(0, 12))

        label(form.body, "Pendapatan Kemarin (Rp)", 12, True, Colors.TEXT_BODY).pack(anchor="w")
        self.entry_kemarin = entry(form.body, "Opsional (otomatis)", height=40)
        self.entry_kemarin.pack(fill="x", pady=(4, 12))

        label(form.body, "Rata-rata 3 Hari (Rp)", 12, True, Colors.TEXT_BODY).pack(anchor="w")
        self.entry_ma3 = entry(form.body, "Opsional (otomatis)", height=40)
        self.entry_ma3.pack(fill="x", pady=(4, 16))

        primary_button(form.body, "Hitung Prediksi", self._proses_prediksi, 46).pack(fill="x")

        # Kolom Kanan: Estimasi Belanja Bahan (2 kolom item)
        kolom_kanan = ctk.CTkFrame(area_konten, fg_color="transparent")
        kolom_kanan.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        section(kolom_kanan, "Estimasi Belanja Bahan", "Minimal anggaran bahan baku sesuai tanggal target")
        self.bahan_box = ctk.CTkFrame(kolom_kanan, fg_color="transparent")
        self.bahan_box.pack(fill="both", expand=True)
        empty_state(self.bahan_box, "Tekan Hitung Prediksi untuk melihat estimasi belanja bahan baku.")

    def _proses_prediksi(self):
        try:
            hasil = self.controller.jalankan_prediksi(
                tanggal_str=self._hitung_tanggal_target(),
                pendapatan_kemarin_str=self.entry_kemarin.get(),
                ma_3_str=self.entry_ma3.get(),
            )

            self.lbl_pendapatan.configure(text=money(hasil["prediksi_pendapatan_rp"]))
            self.lbl_pengeluaran.configure(text=money(hasil["prediksi_pengeluaran_rp"]))
            self.lbl_laba.configure(text=money(hasil["prediksi_laba_bersih_rp"]))
            self.lbl_porsi.configure(text=f"Estimasi ~{hasil['estimasi_pelanggan_porsi']} porsi pelanggan")

            for widget in self.bahan_box.winfo_children():
                widget.destroy()

            daftar = card(self.bahan_box, padx=16, pady=14)
            daftar.pack(fill="x")

            grid_bahan = ctk.CTkFrame(daftar.body, fg_color="transparent")
            grid_bahan.pack(fill="x")
            grid_bahan.columnconfigure((0, 1), weight=1, uniform="bahan")

            for idx, (nama_bahan, nominal) in enumerate(hasil["kebutuhan_bahan_rp"].items()):
                baris, kolom = divmod(idx, 2)
                sel = ctk.CTkFrame(grid_bahan, fg_color=Colors.BG_CREAM, corner_radius=10)
                sel.grid(
                    row=baris,
                    column=kolom,
                    sticky="ew",
                    padx=(0, 6) if kolom == 0 else (6, 0),
                    pady=4,
                )
                isi_sel = ctk.CTkFrame(sel, fg_color="transparent")
                isi_sel.pack(fill="x", padx=12, pady=4)
                kv_row(isi_sel, nama_bahan, money(nominal), right_color=Colors.PRIMARY)

        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Pastikan nominal yang dimasukkan berupa angka.")
        except Exception as e:
            messagebox.showerror("Error Prediksi", f"Terjadi kesalahan: {e}")

    def _hitung_tanggal_target(self, pilihan: str | None = None) -> str:
        """Mengonversi pilihan dropdown menjadi string tanggal YYYY-MM-DD."""
        label_pilihan = pilihan or self.var_tanggal_target.get()
        tambahan_hari = OPSI_TANGGAL_TARGET.get(label_pilihan, 1)
        tanggal = datetime.date.today() + datetime.timedelta(days=tambahan_hari)
        return tanggal.isoformat()

    def _on_pilih_tanggal(self, pilihan: str):
        """Memperbarui preview tanggal saat pilihan dropdown diganti."""
        self.lbl_preview_tanggal.configure(
            text=f"Tanggal terpilih: {self._hitung_tanggal_target(pilihan)}"
        )


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    root = ctk.CTk(fg_color=Colors.BG_CREAM)
    root.title("Seblakin - Prediksi Desktop")
    root.geometry("1120x700")
    root.minsize(920, 620)
    scroll = ctk.CTkScrollableFrame(root, fg_color="transparent")
    scroll.pack(fill="both", expand=True)
    app = ForecastView(scroll)
    app.pack(fill="both", expand=True, padx=24, pady=20)
    root.mainloop()