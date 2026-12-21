import customtkinter as ctk
from tkinter import messagebox
from views.components.theme import Colors, Fonts, Radius
from views.customer.widgets import (
    label, badge, card, muted, section, small_button, primary_button,
    chip, empty_state,
)
from ml.gudang_service import GudangService
from ml.food_assets import ambil_gambar_produk


class FoodWasteView(ctk.CTkFrame):
    """Tab Food Waste (Desktop): Monitoring Stok Gudang, Diskon Kadaluarsa, & Restock Cepat."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.service = GudangService()
        self.daftar_produk = []
        self.sub_tab = "Stok Gudang"
        self.filter_aktif = "Semua"
        self.keranjang_restock = {}  # {nomor_baris: qty_tambahan}
        self.label_qty_restock = {}
        self.lbl_ringkasan_restock = None
        self._bangun_ui()
        self._muat_ulang_data()

    def _bangun_ui(self):
        # Toolbar atas 1 baris: Sub-navigasi di kiri, info koneksi + Refresh di kanan
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", pady=(6, 12))
        toolbar.columnconfigure(0, weight=0, minsize=340)
        toolbar.columnconfigure(1, weight=1)
        toolbar.columnconfigure(2, weight=0)

        self.baris_subtab = ctk.CTkFrame(toolbar, fg_color="transparent")
        self.baris_subtab.grid(row=0, column=0, sticky="w")
        self.baris_subtab.columnconfigure((0, 1), weight=1, uniform="subtab", minsize=160)

        baris_info = ctk.CTkFrame(toolbar, fg_color="transparent")
        baris_info.grid(row=0, column=2, sticky="e")
        muted(baris_info, f"Sumber: {self.service.mode}").pack(side="left", padx=(0, 12))
        small_button(baris_info, "Refresh", self._muat_ulang_data, primary=False, width=84, height=30).pack(side="left")

        self.konten = ctk.CTkFrame(self, fg_color="transparent")
        self.konten.pack(fill="both", expand=True)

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
                height=36,
            ).grid(row=0, column=idx, sticky="ew", padx=(0, 6) if idx == 0 else (6, 0))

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
            if p["diskon_persen"] > 0 and not p["sudah_kadaluarsa"]
        ]
        sudah_exp = [p for p in self.daftar_produk if p["sudah_kadaluarsa"]]

        # Ringkasan KPI 4 kolom
        baris_kpi = ctk.CTkFrame(self.konten, fg_color="transparent")
        baris_kpi.pack(fill="x", pady=(0, 12))
        baris_kpi.columnconfigure((0, 1, 2, 3), weight=1, uniform="fwkpi")

        kpi_items = [
            ("Total Bahan", str(len(self.daftar_produk)), Colors.TEXT_DARK, Colors.BG_SURFACE),
            ("Perlu Restock", str(len(perlu_restock)), Colors.WARNING, Colors.WARNING_BG if perlu_restock else Colors.BG_SURFACE),
            ("Rekomendasi Promo", str(len(perlu_diskon)), Colors.PRIMARY, Colors.PRIMARY_SOFT if perlu_diskon else Colors.BG_SURFACE),
            ("Sudah Kadaluarsa", str(len(sudah_exp)), Colors.DANGER, Colors.DANGER_BG if sudah_exp else Colors.BG_SURFACE),
        ]
        for idx, (judul, nilai, warna_teks, warna_bg) in enumerate(kpi_items):
            pad_kiri = 0 if idx == 0 else 6
            pad_kanan = 0 if idx == 3 else 6
            k = card(baris_kpi, padx=16, pady=12, fg_color=warna_bg)
            k.grid(row=0, column=idx, sticky="nsew", padx=(pad_kiri, pad_kanan))
            muted(k.body, judul).pack(anchor="w")
            label(k.body, nilai, 24, True, warna_teks).pack(anchor="w", pady=(2, 0))

        # Notifikasi horizontal jika ada stok lama <= 25% & belum dipesan
        if perlu_restock:
            notif = card(self.konten, padx=18, pady=14, fg_color=Colors.WARNING_BG)
            notif.pack(fill="x", pady=(0, 12))

            baris_notif = ctk.CTkFrame(notif.body, fg_color="transparent")
            baris_notif.pack(fill="x")

            kiri_notif = ctk.CTkFrame(baris_notif, fg_color="transparent")
            kiri_notif.pack(side="left", fill="x", expand=True, padx=(0, 16))
            badge(kiri_notif, f"PERLU RESTOCK ({len(perlu_restock)} BAHAN)", Colors.WARNING, Colors.BG_SURFACE).pack(anchor="w")

            nama_list = ", ".join(p["nama"] for p in perlu_restock[:8])
            if len(perlu_restock) > 8:
                nama_list += f" +{len(perlu_restock) - 8} lainnya"
            label(
                kiri_notif,
                f"Stok lama <= 25% dan belum dipesan: {nama_list}",
                12, False, Colors.TEXT_DARK, wrap=680,
            ).pack(anchor="w", pady=(6, 0))

            small_button(
                baris_notif, "Catat Restock", lambda: self._ganti_subtab("Restock Barang"),
                primary=True, width=136, height=34,
            ).pack(side="right")

        # Filter daftar produk (lebar terukur di kiri, jumlah item di kanan)
        baris_filter_wrap = ctk.CTkFrame(self.konten, fg_color="transparent")
        baris_filter_wrap.pack(fill="x", pady=(2, 10))
        baris_filter_wrap.columnconfigure(0, weight=0, minsize=420)
        baris_filter_wrap.columnconfigure(1, weight=1)

        baris_filter = ctk.CTkFrame(baris_filter_wrap, fg_color="transparent")
        baris_filter.grid(row=0, column=0, sticky="w")
        baris_filter.columnconfigure((0, 1, 2), weight=1, uniform="flt", minsize=132)

        opsi = [
            ("Semua", f"Semua ({len(self.daftar_produk)})"),
            ("Restock", f"Restock ({len(perlu_restock)})"),
            ("Diskon", f"Promo ({len(perlu_diskon)})"),
        ]
        for idx, (kode, teks) in enumerate(opsi):
            chip(
                baris_filter, teks, self.filter_aktif == kode,
                lambda k=kode: self._set_filter(k), height=32,
            ).grid(row=0, column=idx, sticky="ew", padx=(0, 6) if idx < 2 else 0)

        if self.filter_aktif == "Restock":
            tampil = perlu_restock
        elif self.filter_aktif == "Diskon":
            tampil = perlu_diskon
        else:
            tampil = self.daftar_produk

        muted(baris_filter_wrap, f"Menampilkan {len(tampil)} bahan").grid(row=0, column=1, sticky="e")

        if not tampil:
            empty_state(
                self.konten,
                "Data kosong. Pastikan Google Sheets terhubung atau Dataset_Stok_Seblak.xlsx ada di src/ml/.",
            )
            return

        # Grid produk 2 kolom
        grid_produk = ctk.CTkFrame(self.konten, fg_color="transparent")
        grid_produk.pack(fill="x", pady=(0, 12))
        grid_produk.columnconfigure((0, 1), weight=1, uniform="prod")

        for idx, item in enumerate(tampil):
            baris, kolom = divmod(idx, 2)
            self._kartu_produk(grid_produk, item, baris, kolom)

    def _set_filter(self, kode: str):
        self.filter_aktif = kode
        self._render_konten()

    def _kartu_produk(self, parent, item: dict, row: int, col: int):
        kartu = card(parent, padx=16, pady=14)
        kartu.grid(
            row=row,
            column=col,
            sticky="nsew",
            padx=(0, 7) if col == 0 else (7, 0),
            pady=7,
        )

        # Baris utama: Gambar produk di kiri + Detail informasi di kanan
        utama = ctk.CTkFrame(kartu.body, fg_color="transparent")
        utama.pack(fill="x", anchor="n")

        gbr = ambil_gambar_produk(item["nama"], ukuran=56)
        ctk.CTkLabel(utama, text="", image=gbr, width=56, height=56).pack(side="left", anchor="n", pady=(2, 0))

        kanan = ctk.CTkFrame(utama, fg_color="transparent")
        kanan.pack(side="left", fill="x", expand=True, padx=(12, 0))

        atas = ctk.CTkFrame(kanan, fg_color="transparent")
        atas.pack(fill="x")
        label(atas, item["nama"], 14, True, Colors.TEXT_DARK, wrap=220).pack(side="left", anchor="n")

        if item["sudah_kadaluarsa"]:
            badge(atas, "KADALUARSA", Colors.DANGER, Colors.DANGER_BG).pack(side="right", anchor="n", padx=(8, 0))
        elif item["perlu_restock"]:
            badge(atas, "PERLU RESTOCK", Colors.WARNING, Colors.WARNING_BG).pack(side="right", anchor="n", padx=(8, 0))
        elif item["tampilkan_badge_baru"]:
            badge(atas, f"BARU +{item['stok_baru']}", Colors.SUCCESS, Colors.SUCCESS_BG).pack(side="right", anchor="n", padx=(8, 0))
        else:
            badge(atas, item["kategori"]).pack(side="right", anchor="n", padx=(8, 0))

        persen_txt = int(item["persen_stok"] * 100)
        if item["sisa_hari"] is None:
            teks_hari = "Belum ada tanggal"
        elif item["sisa_hari"] < 0:
            teks_hari = f"Lewat {abs(item['sisa_hari'])} hari"
        elif item["sisa_hari"] == 0:
            teks_hari = "Kadaluarsa hari ini!"
        else:
            teks_hari = f"Sisa {item['sisa_hari']} hari lagi"

        label(kanan, f"Sisa Stok Lama: {item['stok_lama']} pcs ({persen_txt}%)", 12, True, Colors.TEXT_BODY).pack(anchor="w", pady=(5, 0))
        muted(kanan, f"Kadaluarsa: {item['tgl_exp_lama']}  |  {teks_hari}").pack(anchor="w", pady=(2, 0))

        if item["stok_baru"] > 0:
            muted(kanan, f"Antrean Stok Baru: {item['stok_baru']} pcs (Exp: {item['tgl_exp_baru']})").pack(anchor="w", pady=(2, 0))

        # Kotak promo / kadaluarsa ditempel di bawah kartu agar tinggi grid rapi
        if item["diskon_persen"] > 0:
            kotak_promo = ctk.CTkFrame(kartu.body, fg_color=Colors.PRIMARY_SOFT, corner_radius=Radius.MD)
            kotak_promo.pack(side="bottom", fill="x", pady=(10, 0))
            label(
                kotak_promo,
                f"Rekomendasi Diskon {item['diskon_persen']}% — {item['alasan_diskon']}",
                11, True, Colors.PRIMARY, wrap=360,
            ).pack(anchor="w", padx=12, pady=8)
        elif item["sudah_kadaluarsa"]:
            kotak_exp = ctk.CTkFrame(kartu.body, fg_color=Colors.DANGER_BG, corner_radius=Radius.MD)
            kotak_exp.pack(side="bottom", fill="x", pady=(10, 0))

            baris_exp = ctk.CTkFrame(kotak_exp, fg_color="transparent")
            baris_exp.pack(fill="x", padx=12, pady=8)

            label(
                baris_exp,
                item["alasan_diskon"],
                11, True, Colors.DANGER,
                wrap=250,
            ).pack(side="left", fill="x", expand=True)

            ctk.CTkButton(
                baris_exp,
                text=f"Buang ({item['stok_lama']} pcs)",
                width=116,
                height=30,
                corner_radius=8,
                fg_color=Colors.DANGER,
                hover_color="#962D22",
                text_color="#FFFFFF",
                font=Fonts.get(11, "bold"),
                command=lambda it=item: self._buang_kadaluarsa(it),
            ).pack(side="right", padx=(10, 0))

    # ==========================================================
    # SUB-TAB 2: RESTOCK BARANG CEPAT (GRID 2 KOLOM)
    # ==========================================================
    def _render_restock(self):
        # Header section + ringkasan & tombol simpan di kanan
        header_rst = ctk.CTkFrame(self.konten, fg_color="transparent")
        header_rst.pack(fill="x", pady=(0, 8))
        header_rst.columnconfigure(0, weight=1)
        header_rst.columnconfigure(1, weight=0, minsize=260)

        kiri_rst = ctk.CTkFrame(header_rst, fg_color="transparent")
        kiri_rst.grid(row=0, column=0, sticky="w", padx=(0, 16))
        section(kiri_rst, "Catat Barang Datang", "Tekan + atau +5 sesuai jumlah barang yang sampai")

        kanan_rst = ctk.CTkFrame(header_rst, fg_color="transparent")
        kanan_rst.grid(row=0, column=1, sticky="se")
        self.lbl_ringkasan_restock = label(kanan_rst, "", 11, True, Colors.TEXT_MUTED)
        self.lbl_ringkasan_restock.pack(anchor="e", pady=(0, 4))
        primary_button(kanan_rst, "Simpan Restock ke Spreadsheet", self._simpan_semua_restock, 40).pack(fill="x")

        perlu_restock = [p for p in self.daftar_produk if p["perlu_restock"]]
        if perlu_restock:
            info = card(self.konten, padx=16, pady=12, fg_color=Colors.WARNING_BG)
            info.pack(fill="x", pady=(0, 10))
            label(
                info.body,
                f"Prioritas Restock ({len(perlu_restock)}): " + ", ".join(p["nama"] for p in perlu_restock),
                12, True, Colors.WARNING, wrap=860,
            ).pack(anchor="w")

        if not self.daftar_produk:
            empty_state(self.konten, "Belum ada daftar produk yang terbaca.")
            return

        grid_restock = ctk.CTkFrame(self.konten, fg_color="transparent")
        grid_restock.pack(fill="x", pady=(0, 12))
        grid_restock.columnconfigure((0, 1), weight=1, uniform="rst")

        self.label_qty_restock = {}
        for idx, item in enumerate(self.daftar_produk):
            baris_id = item["baris"]
            qty_awal = self.keranjang_restock.get(baris_id, 0)
            baris, kolom = divmod(idx, 2)

            kartu_rst = card(grid_restock, padx=14, pady=10)
            kartu_rst.grid(
                row=baris,
                column=kolom,
                sticky="nsew",
                padx=(0, 6) if kolom == 0 else (6, 0),
                pady=5,
            )

            row = ctk.CTkFrame(kartu_rst.body, fg_color="transparent")
            row.pack(fill="x")

            gbr = ambil_gambar_produk(item["nama"], ukuran=42)
            ctk.CTkLabel(row, text="", image=gbr, width=42, height=42).pack(side="left")

            kiri = ctk.CTkFrame(row, fg_color="transparent")
            kiri.pack(side="left", fill="x", expand=True, padx=(10, 8))
            label(kiri, item["nama"], 13, True, Colors.TEXT_DARK, wrap=200).pack(anchor="w")
            sub = f"Lama: {item['stok_lama']}  |  Baru: {item['stok_baru']}"
            if item["perlu_restock"]:
                sub += " • RESTOCK"
            label(kiri, sub, 11, item["perlu_restock"], Colors.WARNING if item["perlu_restock"] else Colors.TEXT_MUTED).pack(anchor="w", pady=(2, 0))

            kanan = ctk.CTkFrame(row, fg_color="transparent")
            kanan.pack(side="right")
            small_button(kanan, "-", lambda b=baris_id: self._ubah_qty_restock(b, -1), primary=False, width=30, height=30).pack(side="left", padx=2)
            lbl_n = ctk.CTkLabel(
                kanan,
                text=str(qty_awal),
                width=32,
                font=Fonts.get(13, "bold"),
                text_color=Colors.PRIMARY if qty_awal > 0 else Colors.TEXT_DARK,
            )
            lbl_n.pack(side="left")
            self.label_qty_restock[baris_id] = lbl_n
            small_button(kanan, "+", lambda b=baris_id: self._ubah_qty_restock(b, 1), primary=True, width=30, height=30).pack(side="left", padx=2)
            small_button(kanan, "+5", lambda b=baris_id: self._ubah_qty_restock(b, 5), primary=False, width=38, height=30).pack(side="left", padx=(3, 0))

        self._perbarui_ringkasan_restock()

        # Tombol simpan bawah untuk kenyamanan setelah scroll
        footer_rst = ctk.CTkFrame(self.konten, fg_color="transparent")
        footer_rst.pack(fill="x", pady=(8, 12))
        footer_rst.columnconfigure(0, weight=1)
        footer_rst.columnconfigure(1, weight=0, minsize=280)
        primary_button(footer_rst, "Simpan Restock ke Spreadsheet", self._simpan_semua_restock, 44).grid(row=0, column=1, sticky="ew")

    def _perbarui_ringkasan_restock(self):
        if not self.lbl_ringkasan_restock:
            return
        jumlah_jenis = sum(1 for v in self.keranjang_restock.values() if v > 0)
        total_pcs = sum(v for v in self.keranjang_restock.values() if v > 0)
        if jumlah_jenis == 0:
            self.lbl_ringkasan_restock.configure(text="Belum ada barang dipilih", text_color=Colors.TEXT_MUTED)
        else:
            self.lbl_ringkasan_restock.configure(
                text=f"{jumlah_jenis} jenis barang • +{total_pcs} pcs",
                text_color=Colors.PRIMARY,
            )

    def _ubah_qty_restock(self, baris_id: int, delta: int):
        nilai_baru = max(0, self.keranjang_restock.get(baris_id, 0) + delta)
        self.keranjang_restock[baris_id] = nilai_baru
        lbl = self.label_qty_restock.get(baris_id)
        if lbl:
            lbl.configure(text=str(nilai_baru), text_color=Colors.PRIMARY if nilai_baru > 0 else Colors.TEXT_DARK)
        self._perbarui_ringkasan_restock()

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

    def _buang_kadaluarsa(self, item: dict):
        info_fifo = (
            f"\n\nAntrean Stok Baru ({item['stok_baru']} pcs) akan otomatis naik menggantikan Stok Lama (FIFO)."
            if item["stok_baru"] > 0
            else "\n\nStok Lama akan menjadi 0 pcs dan masuk status perlu restock."
        )
        yakin = messagebox.askyesno(
            "Konfirmasi Buang Stok",
            f"Buang {item['stok_lama']} pcs {item['nama']} yang sudah kadaluarsa ({item['tgl_exp_lama']})?{info_fifo}",
        )
        if not yakin:
            return

        try:
            terjadi_fifo = self.service.buang_stok_kadaluarsa(item)
            if terjadi_fifo:
                messagebox.showinfo(
                    "Berhasil Dibuang",
                    f"{item['nama']} kadaluarsa telah dibuang.\n"
                    f"Antrean stok baru otomatis dipindahkan ke Stok Lama (FIFO).",
                )
            else:
                messagebox.showinfo(
                    "Berhasil Dibuang",
                    f"{item['nama']} kadaluarsa ({item['stok_lama']} pcs) telah dibuang. Stok sekarang 0 pcs.",
                )
            self._muat_ulang_data()
        except Exception as e:
            messagebox.showerror(
                "Gagal Membuang Stok",
                f"Terjadi kesalahan saat memperbarui data:\n{e}",
            )