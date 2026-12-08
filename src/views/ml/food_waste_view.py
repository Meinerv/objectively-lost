import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors, Fonts, Radius
from views.customer.widgets import (
    label, badge, card, muted, section, small_button, primary_button,
    chip, divider, empty_state,
)
from ml.gudang_service import GudangService
from ml.food_assets import ambil_gambar_produk


class FoodWasteView(ctk.CTkFrame):
    """Tab Food Waste: Monitoring Stok Gudang, Diskon Kadaluarsa, & Restock Cepat."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.service = GudangService()
        self.daftar_produk = []
        self.sub_tab = "Stok Gudang"
        self.filter_aktif = "Semua"
        self.keranjang_restock = {}  # {nomor_baris: qty_tambahan}
        self._bangun_ui()
        self._muat_ulang_data()

    def _bangun_ui(self):
        # Baris status koneksi & tombol refresh
        baris_info = ctk.CTkFrame(self, fg_color="transparent")
        baris_info.pack(fill="x", pady=(8, 6))
        muted(baris_info, f"Sumber: {self.service.mode}").pack(side="left")
        small_button(baris_info, "Refresh", self._muat_ulang_data, primary=False, width=72, height=26).pack(side="right")

        # Sub-navigasi: Stok Gudang | Restock Barang
        self.baris_subtab = ctk.CTkFrame(self, fg_color="transparent")
        self.baris_subtab.pack(fill="x", pady=(0, 8))
        self.baris_subtab.columnconfigure((0, 1), weight=1, uniform="subtab")

        self.konten = ctk.CTkFrame(self, fg_color="transparent")
        self.konten.pack(fill="x")

    def _muat_ulang_data(self):
        self.daftar_produk = self.service.muat_semua_produk()
        self._render_subtab_nav()
        self._render_konten()

    def _render_subtab_nav(self):
        for w in self.baris_subtab.winfo_children():
            w.destroy()
        for idx, nama in enumerate(["Stok Gudang", "Restock Barang"]):
            chip(
                self.baris_subtab,
                nama,
                self.sub_tab == nama,
                lambda n=nama: self._ganti_subtab(n),
                height=34,
            ).grid(row=0, column=idx, sticky="ew", padx=3)

    def _ganti_subtab(self, nama: str):
        self.sub_tab = nama
        self._render_subtab_nav()
        self._render_konten()

    def _render_konten(self):
        for w in self.konten.winfo_children():
            w.destroy()

        if self.sub_tab == "Stok Gudang":
            self._render_stok_gudang()
        else:
            self._render_restock()

    # ==========================================================
    # SUB-TAB 1: STOK GUDANG, KADALUARSA, & DISKON OTOMATIS
    # ==========================================================
    def _render_stok_gudang(self):
        perlu_restock = [p for p in self.daftar_produk if p["perlu_restock"]]
        perlu_diskon = [
            p for p in self.daftar_produk
            if p["diskon_persen"] > 0 or (p["sisa_hari"] is not None and p["sisa_hari"] <= 0)
        ]

        # Notifikasi otomatis jika ada stok lama <= 25% & belum ada stok baru
        if perlu_restock:
            notif = card(self.konten, padx=14, pady=12, fg_color=Colors.WARNING_BG)
            notif.pack(fill="x", pady=(2, 8))
            badge(notif.body, f"PERLU RESTOCK ({len(perlu_restock)} BAHAN)", Colors.WARNING, Colors.BG_SURFACE).pack(anchor="w")
            nama_list = ", ".join(p["nama"] for p in perlu_restock[:5])
            if len(perlu_restock) > 5:
                nama_list += f" +{len(perlu_restock) - 5} lainnya"
            label(
                notif.body,
                f"Stok lama <= 25% dan belum dipesan: {nama_list}",
                11, False, Colors.TEXT_DARK, wrap=320,
            ).pack(anchor="w", pady=(4, 6))
            small_button(
                notif.body, "Catat Restock", lambda: self._ganti_subtab("Restock Barang"),
                primary=True, width=120, height=28,
            ).pack(anchor="w")

        # Filter daftar produk
        baris_filter = ctk.CTkFrame(self.konten, fg_color="transparent")
        baris_filter.pack(fill="x", pady=(2, 8))
        baris_filter.columnconfigure((0, 1, 2), weight=1, uniform="flt")
        opsi = [
            ("Semua", f"Semua ({len(self.daftar_produk)})"),
            ("Restock", f"Restock ({len(perlu_restock)})"),
            ("Diskon", f"Promo ({len(perlu_diskon)})"),
        ]
        for idx, (kode, teks) in enumerate(opsi):
            chip(
                baris_filter, teks, self.filter_aktif == kode,
                lambda k=kode: self._set_filter(k), height=30,
            ).grid(row=0, column=idx, sticky="ew", padx=2)

        if self.filter_aktif == "Restock":
            tampil = perlu_restock
        elif self.filter_aktif == "Diskon":
            tampil = perlu_diskon
        else:
            tampil = self.daftar_produk

        if not tampil:
            empty_state(
                self.konten,
                "Data kosong. Pastikan Google Sheets terhubung atau Dataset_Stok_Seblak.xlsx ada di src/ml/.",
            )
            return

        for item in tampil:
            self._kartu_produk(item)

    def _set_filter(self, kode: str):
        self.filter_aktif = kode
        self._render_konten()

    def _kartu_produk(self, item: dict):
        kartu = card(self.konten, padx=14, pady=12)
        kartu.pack(fill="x", pady=5)

        # Baris utama: Gambar produk di kiri + Detail informasi di kanan
        utama = ctk.CTkFrame(kartu.body, fg_color="transparent")
        utama.pack(fill="x")

        gbr = ambil_gambar_produk(item["nama"], ukuran=48)
        ctk.CTkLabel(utama, text="", image=gbr, width=48, height=48).pack(side="left", anchor="n", pady=(2, 0))

        kanan = ctk.CTkFrame(utama, fg_color="transparent")
        kanan.pack(side="left", fill="x", expand=True, padx=(10, 0))

        atas = ctk.CTkFrame(kanan, fg_color="transparent")
        atas.pack(fill="x")
        label(atas, item["nama"], 14, True, Colors.TEXT_DARK).pack(side="left")

        if item["sisa_hari"] is not None and item["sisa_hari"] <= 0:
            badge(atas, "KADALUARSA", Colors.DANGER, Colors.DANGER_BG).pack(side="right")
        elif item["perlu_restock"]:
            badge(atas, "PERLU RESTOCK", Colors.WARNING, Colors.WARNING_BG).pack(side="right")
        elif item["stok_baru"] > 0:
            badge(atas, f"BARU +{item['stok_baru']}", Colors.SUCCESS, Colors.SUCCESS_BG).pack(side="right")
        else:
            badge(atas, item["kategori"]).pack(side="right")

        persen_txt = int(item["persen_stok"] * 100)
        if item["sisa_hari"] is None:
            teks_hari = "Belum ada tanggal"
        elif item["sisa_hari"] < 0:
            teks_hari = f"Lewat {abs(item['sisa_hari'])} hari"
        elif item["sisa_hari"] == 0:
            teks_hari = "Kadaluarsa hari ini!"
        else:
            teks_hari = f"Sisa {item['sisa_hari']} hari lagi"

        label(kanan, f"Sisa Stok Lama: {item['stok_lama']} pcs ({persen_txt}%)", 12, True, Colors.TEXT_BODY).pack(anchor="w", pady=(4, 0))
        muted(kanan, f"Kadaluarsa: {item['tgl_exp_lama']}  |  {teks_hari}").pack(anchor="w", pady=(2, 0))

        if item["stok_baru"] > 0:
            muted(kanan, f"Antrean Stok Baru: {item['stok_baru']} pcs (Exp: {item['tgl_exp_baru']})").pack(anchor="w", pady=(2, 0))

        # Rekomendasi diskon anti-rugi
        if item["diskon_persen"] > 0:
            kotak_promo = ctk.CTkFrame(kartu.body, fg_color=Colors.PRIMARY_SOFT, corner_radius=Radius.MD)
            kotak_promo.pack(fill="x", pady=(8, 0))
            label(
                kotak_promo,
                f"Rekomendasi Diskon {item['diskon_persen']}% — {item['alasan_diskon']}",
                11, True, Colors.PRIMARY, wrap=300,
            ).pack(anchor="w", padx=10, pady=6)
        elif item["sisa_hari"] is not None and item["sisa_hari"] <= 0:
            kotak_exp = ctk.CTkFrame(kartu.body, fg_color=Colors.DANGER_BG, corner_radius=Radius.MD)
            kotak_exp.pack(fill="x", pady=(8, 0))
            label(kotak_exp, item["alasan_diskon"], 11, True, Colors.DANGER, wrap=300).pack(anchor="w", padx=10, pady=6)

    # ==========================================================
    # SUB-TAB 2: RESTOCK BARANG CEPAT (TAP + / -)
    # ==========================================================
    def _render_restock(self):
        section(self.konten, "Catat Barang Datang", "Tekan + sesuai jumlah barang yang sampai")

        perlu_restock = [p for p in self.daftar_produk if p["perlu_restock"]]
        if perlu_restock:
            info = card(self.konten, padx=14, pady=10, fg_color=Colors.WARNING_BG)
            info.pack(fill="x", pady=(0, 8))
            label(
                info.body,
                f"Prioritas Restock ({len(perlu_restock)}): " + ", ".join(p["nama"] for p in perlu_restock),
                11, True, Colors.WARNING, wrap=320,
            ).pack(anchor="w")

        if not self.daftar_produk:
            empty_state(self.konten, "Belum ada daftar produk yang terbaca.")
            return

        wadah = card(self.konten, padx=12, pady=10)
        wadah.pack(fill="x")

        self.label_qty_restock = {}
        for idx, item in enumerate(self.daftar_produk):
            baris_id = item["baris"]
            qty_awal = self.keranjang_restock.get(baris_id, 0)

            row = ctk.CTkFrame(wadah.body, fg_color="transparent")
            row.pack(fill="x", pady=4)

            # Aset gambar makanan di sisi kiri baris
            gbr = ambil_gambar_produk(item["nama"], ukuran=38)
            ctk.CTkLabel(row, text="", image=gbr, width=38, height=38).pack(side="left")

            kiri = ctk.CTkFrame(row, fg_color="transparent")
            kiri.pack(side="left", fill="x", expand=True, padx=(8, 4))
            label(kiri, item["nama"], 12, True, Colors.TEXT_DARK, wrap=120).pack(anchor="w")
            sub = f"Lama: {item['stok_lama']} | Baru: {item['stok_baru']}"
            if item["perlu_restock"]:
                sub += " • RESTOCK"
            label(kiri, sub, 10, item["perlu_restock"], Colors.WARNING if item["perlu_restock"] else Colors.TEXT_MUTED).pack(anchor="w")

            kanan = ctk.CTkFrame(row, fg_color="transparent")
            kanan.pack(side="right")
            small_button(kanan, "-", lambda b=baris_id: self._ubah_qty_restock(b, -1), primary=False, width=28, height=28).pack(side="left", padx=1)
            lbl_n = ctk.CTkLabel(kanan, text=str(qty_awal), width=26, font=Fonts.get(12, "bold"), text_color=Colors.PRIMARY if qty_awal > 0 else Colors.TEXT_DARK)
            lbl_n.pack(side="left")
            self.label_qty_restock[baris_id] = lbl_n
            small_button(kanan, "+", lambda b=baris_id: self._ubah_qty_restock(b, 1), primary=True, width=28, height=28).pack(side="left", padx=1)
            small_button(kanan, "+5", lambda b=baris_id: self._ubah_qty_restock(b, 5), primary=False, width=34, height=28).pack(side="left", padx=(2, 0))

            if idx < len(self.daftar_produk) - 1:
                divider(wadah.body, pady=2)

        primary_button(self.konten, "Simpan Restock ke Spreadsheet", self._simpan_semua_restock, 46).pack(fill="x", pady=(14, 6))

    def _ubah_qty_restock(self, baris_id: int, delta: int):
        nilai_baru = max(0, self.keranjang_restock.get(baris_id, 0) + delta)
        self.keranjang_restock[baris_id] = nilai_baru
        lbl = self.label_qty_restock.get(baris_id)
        if lbl:
            lbl.configure(text=str(nilai_baru), text_color=Colors.PRIMARY if nilai_baru > 0 else Colors.TEXT_DARK)

    def _simpan_semua_restock(self):
        item_masuk = [
            (p, self.keranjang_restock.get(p["baris"], 0))
            for p in self.daftar_produk
            if self.keranjang_restock.get(p["baris"], 0) > 0
        ]
        if not item_masuk:
            messagebox.showwarning("Belum Ada Barang", "Tekan tombol + pada barang yang datang terlebih dahulu.")
            return

        for item, qty in item_masuk:
            self.service.simpan_restock(item, qty)

        self.keranjang_restock.clear()
        messagebox.showinfo(
            "Restock Tersimpan",
            f"{len(item_masuk)} jenis barang berhasil dicatat ke kolom STOCK BARU ({self.service.mode}).",
        )
        self._muat_ulang_data()