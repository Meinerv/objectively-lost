import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# Konstanta warna
WARNA_BG = "#F4F6F9"
WARNA_UTAMA = "#E85D3F"
WARNA_TEKS = "#263445"
WARNA_ABU = "#7B8794"
WARNA_HIJAU = "#218838"
WARNA_BIRU = "#2B6CB0"
WARNA_KUNING = "#D97706"
WARNA_MERAH = "#DC2626"

URUTAN_STATUS = [
    "Menunggu Konfirmasi",
    "Diproses",
    "Sedang Dimasak",
    "Selesai",
]


def format_rupiah(angka):
    try:
        return "Rp {:,.0f}".format(float(angka)).replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"


def ambil_nama_pelanggan(pesanan):
    pelanggan = getattr(pesanan, "pelanggan", None)
    if pelanggan is None:
        return "Tidak diketahui"

    for atribut in ("nama", "nama_pelanggan"):
        if hasattr(pelanggan, atribut):
            return str(getattr(pelanggan, atribut))

    if hasattr(pelanggan, "tampilkan_profil"):
        try:
            profil = pelanggan.tampilkan_profil()
            if isinstance(profil, dict):
                return profil.get("Nama", profil.get("nama", "Tidak diketahui"))
        except Exception:
            pass

    return str(pelanggan)


def ambil_waktu(pesanan):
    waktu = getattr(pesanan, "tanggal_pesanan", None)
    if isinstance(waktu, datetime):
        return waktu.strftime("%d-%m-%Y %H:%M")
    return str(waktu) if waktu else "-"


def ringkasan_item_pesanan(pesanan):
    items = getattr(pesanan, "daftar_item", []) or []
    if not items:
        return "-"
    bagian = []
    for item in items:
        produk = item.get("produk")
        jumlah = item.get("jumlah", 1)
        nama = getattr(produk, "nama", "Menu") if produk else "Menu"
        bagian.append(f"{jumlah}x {nama}")
    teks = ", ".join(bagian)
    return teks if len(teks) <= 42 else teks[:39] + "..."


class OrderView:

    # HALAMAN PESANAN (MASTER-DETAIL SPLIT VIEW)
    def buat_halaman_pesanan(self):
        wadah = tk.Frame(self.area_halaman, bg=WARNA_BG)
        self.semua_halaman["Pesanan"] = wadah

        # =================================================
        # PANEL KIRI: DAFTAR PESANAN
        # =================================================
        panel_kiri = tk.Frame(
            wadah,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1,
        )
        panel_kiri.pack(side="left", fill="both", expand=True, padx=(0, 12))

        bagian_atas = tk.Frame(panel_kiri, bg="white")
        bagian_atas.pack(fill="x", padx=15, pady=12)

        tk.Label(
            bagian_atas,
            text="Daftar Pesanan",
            font=("Segoe UI", 13, "bold"),
            fg=WARNA_TEKS,
            bg="white",
        ).pack(side="left")

        # Input pencarian dengan placeholder
        self.var_cari = tk.StringVar()
        self._placeholder_cari = "Cari ID / nama / menu..."

        self.input_cari = tk.Entry(
            bagian_atas,
            textvariable=self.var_cari,
            font=("Segoe UI", 9),
            fg=WARNA_ABU,
            width=24,
            relief="solid",
            bd=1,
        )
        self.input_cari.insert(0, self._placeholder_cari)
        self.input_cari.pack(side="right", padx=(8, 0), ipady=4)

        self.input_cari.bind("<FocusIn>", self._hapus_placeholder_cari)
        self.input_cari.bind("<FocusOut>", self._pasang_placeholder_cari)
        self.input_cari.bind("<KeyRelease>", lambda event: self.tampilkan_pesanan())

        self.var_filter = tk.StringVar(value="Semua Status")
        self.filter_status = ttk.Combobox(
            bagian_atas,
            textvariable=self.var_filter,
            values=[
                "Semua Status",
                "Menunggu Konfirmasi",
                "Diproses",
                "Sedang Dimasak",
                "Selesai",
                "Dibatalkan",
            ],
            state="readonly",
            width=20,
        )
        self.filter_status.pack(side="right", padx=6)
        self.filter_status.bind("<<ComboboxSelected>>", lambda event: self.tampilkan_pesanan())

        frame_tabel = tk.Frame(panel_kiri, bg="white")
        frame_tabel.pack(fill="both", expand=True, padx=15, pady=(2, 8))

        kolom = ("id", "pelanggan", "ringkasan", "waktu", "total", "status")
        self.tabel_pesanan = ttk.Treeview(
            frame_tabel,
            columns=kolom,
            show="headings",
            selectmode="browse",
        )

        judul = {
            "id": "ID",
            "pelanggan": "Pelanggan",
            "ringkasan": "Ringkasan Menu",
            "waktu": "Waktu",
            "total": "Total",
            "status": "Status",
        }
        for key, teks in judul.items():
            self.tabel_pesanan.heading(key, text=teks)

        self.tabel_pesanan.column("id", width=65, anchor="center", stretch=False)
        self.tabel_pesanan.column("pelanggan", width=115, anchor="w")
        self.tabel_pesanan.column("ringkasan", width=210, anchor="w")
        self.tabel_pesanan.column("waktu", width=115, anchor="center")
        self.tabel_pesanan.column("total", width=95, anchor="e")
        self.tabel_pesanan.column("status", width=135, anchor="center")

        # Warna baris berdasarkan status agar antrean aktif menonjol
        self.tabel_pesanan.tag_configure("Menunggu Konfirmasi", background="#FFFBEB", foreground="#92400E")
        self.tabel_pesanan.tag_configure("Diproses", background="#EFF6FF", foreground="#1E40AF")
        self.tabel_pesanan.tag_configure("Sedang Dimasak", background="#FFF7ED", foreground="#C2410C")
        self.tabel_pesanan.tag_configure("Selesai", background="#FFFFFF", foreground=WARNA_TEKS)
        self.tabel_pesanan.tag_configure("Dibatalkan", background="#FEF2F2", foreground="#B91C1C")

        scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tabel_pesanan.yview)
        self.tabel_pesanan.configure(yscrollcommand=scrollbar.set)

        self.tabel_pesanan.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabel_pesanan.bind("<<TreeviewSelect>>", self.simpan_pilihan_pesanan)

        bagian_bawah_kiri = tk.Frame(panel_kiri, bg="white")
        bagian_bawah_kiri.pack(fill="x", padx=15, pady=(4, 12))

        tk.Label(
            bagian_bawah_kiri,
            text="Klik baris pesanan untuk melihat rincian & aksi cepat di panel kanan.",
            font=("Segoe UI", 8),
            fg=WARNA_ABU,
            bg="white",
        ).pack(side="left")

        self.label_jumlah_pesanan = tk.Label(
            bagian_bawah_kiri,
            text="0 pesanan ditampilkan",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg=WARNA_ABU,
        )
        self.label_jumlah_pesanan.pack(side="right")

        # =================================================
        # PANEL KANAN: RINCIAN PESANAN & AKSI CEPAT LANGSUNG
        # =================================================
        panel_kanan = tk.Frame(
            wadah,
            bg="white",
            width=370,
            highlightbackground="#E3E7ED",
            highlightthickness=1,
        )
        panel_kanan.pack(side="right", fill="y")
        panel_kanan.pack_propagate(False)

        header_detail = tk.Frame(panel_kanan, bg="white")
        header_detail.pack(fill="x", padx=18, pady=(14, 8))

        self.lbl_detail_judul = tk.Label(
            header_detail,
            text="Rincian Pesanan",
            font=("Segoe UI", 14, "bold"),
            fg=WARNA_TEKS,
            bg="white",
        )
        self.lbl_detail_judul.pack(side="left")

        self.lbl_detail_badge = tk.Label(
            header_detail,
            text="-",
            font=("Segoe UI", 8, "bold"),
            fg="white",
            bg=WARNA_ABU,
            padx=9,
            pady=3,
        )
        self.lbl_detail_badge.pack(side="right")

        # Info pelanggan, waktu, tipe, pembayaran
        kotak_info = tk.Frame(panel_kanan, bg=WARNA_BG)
        kotak_info.pack(fill="x", padx=18, pady=(2, 8))

        self.lbl_info_vals = {}
        for key, judul_baris in [
            ("pelanggan", "Pelanggan"),
            ("waktu", "Waktu"),
            ("tipe", "Layanan"),
            ("bayar", "Pembayaran"),
            ("kuah", "Kuah / Pedas"),
        ]:
            baris = tk.Frame(kotak_info, bg=WARNA_BG)
            baris.pack(fill="x", padx=10, pady=3)
            tk.Label(
                baris,
                text=judul_baris,
                width=12,
                anchor="w",
                font=("Segoe UI", 9),
                fg=WARNA_ABU,
                bg=WARNA_BG,
            ).pack(side="left")
            val = tk.Label(
                baris,
                text="-",
                anchor="w",
                font=("Segoe UI", 9, "bold"),
                fg=WARNA_TEKS,
                bg=WARNA_BG,
            )
            val.pack(side="left", fill="x", expand=True)
            self.lbl_info_vals[key] = val

        # Kotak catatan dapur yang disorot
        self.kotak_catatan = tk.Frame(
            panel_kanan,
            bg="#FFF9EB",
            highlightbackground="#FCD34D",
            highlightthickness=1,
        )
        self.kotak_catatan.pack(fill="x", padx=18, pady=(0, 8))

        self.lbl_detail_catatan = tk.Label(
            self.kotak_catatan,
            text="Catatan: -",
            font=("Segoe UI", 9),
            fg="#92400E",
            bg="#FFF9EB",
            wraplength=315,
            justify="left",
            anchor="w",
        )
        self.lbl_detail_catatan.pack(fill="x", padx=10, pady=6)

        # Daftar item menu (scrollable)
        tk.Label(
            panel_kanan,
            text="Item Dipesan",
            font=("Segoe UI", 10, "bold"),
            fg=WARNA_TEKS,
            bg="white",
        ).pack(anchor="w", padx=18, pady=(2, 4))

        wadah_item = tk.Frame(panel_kanan, bg="white")
        wadah_item.pack(fill="both", expand=True, padx=18)

        self.canvas_item = tk.Canvas(wadah_item, bg="white", highlightthickness=0)
        scroll_item = ttk.Scrollbar(wadah_item, orient="vertical", command=self.canvas_item.yview)
        self.frame_daftar_item = tk.Frame(self.canvas_item, bg="white")

        self.frame_daftar_item.bind(
            "<Configure>",
            lambda e: self.canvas_item.configure(scrollregion=self.canvas_item.bbox("all")),
        )
        self._canvas_win = self.canvas_item.create_window((0, 0), window=self.frame_daftar_item, anchor="nw")
        self.canvas_item.bind(
            "<Configure>",
            lambda e: self.canvas_item.itemconfig(self._canvas_win, width=e.width),
        )
        self.canvas_item.configure(yscrollcommand=scroll_item.set)

        self.canvas_item.pack(side="left", fill="both", expand=True)
        scroll_item.pack(side="right", fill="y")

        # Footer total & tombol aksi cepat
        footer_detail = tk.Frame(panel_kanan, bg="white")
        footer_detail.pack(fill="x", side="bottom", padx=18, pady=(6, 14))

        tk.Frame(footer_detail, bg="#E3E7ED", height=1).pack(fill="x", pady=(0, 8))

        baris_total = tk.Frame(footer_detail, bg="white")
        baris_total.pack(fill="x", pady=(0, 8))

        tk.Label(
            baris_total,
            text="TOTAL BAYAR",
            font=("Segoe UI", 9, "bold"),
            fg=WARNA_ABU,
            bg="white",
        ).pack(side="left")

        self.lbl_detail_total = tk.Label(
            baris_total,
            text="Rp 0",
            font=("Segoe UI", 15, "bold"),
            fg=WARNA_UTAMA,
            bg="white",
        )
        self.lbl_detail_total.pack(side="right")

        # Tombol aksi cepat 1-klik ke tahap berikutnya
        self.btn_aksi_cepat = tk.Button(
            footer_detail,
            text="Pilih Pesanan",
            command=self._lanjutkan_status_cepat,
            bg=WARNA_UTAMA,
            fg="white",
            activebackground="#CE4C32",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            pady=9,
            state="disabled",
        )
        self.btn_aksi_cepat.pack(fill="x", pady=(0, 6))

        # Opsi ubah status manual / batalkan
        baris_manual = tk.Frame(footer_detail, bg="white")
        baris_manual.pack(fill="x")

        self.var_status_baru = tk.StringVar()
        self.pilih_status = ttk.Combobox(
            baris_manual,
            textvariable=self.var_status_baru,
            values=[
                "Menunggu Konfirmasi",
                "Diproses",
                "Sedang Dimasak",
                "Selesai",
                "Dibatalkan",
            ],
            state="readonly",
            width=21,
        )
        self.pilih_status.pack(side="left", fill="x", expand=True)

        tk.Button(
            baris_manual,
            text="Set Status",
            command=self.ubah_status_pesanan,
            bg="#334155",
            fg="white",
            activebackground="#1E293B",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
        ).pack(side="left", padx=(6, 0))

        self.lbl_feedback_status = tk.Label(
            footer_detail,
            text="",
            font=("Segoe UI", 8, "bold"),
            fg=WARNA_HIJAU,
            bg="white",
        )
        self.lbl_feedback_status.pack(anchor="w", pady=(4, 0))

    # =====================================================
    # PLACEHOLDER PENCARIAN
    # =====================================================
    def _hapus_placeholder_cari(self, _event=None):
        if self.input_cari.get() == self._placeholder_cari:
            self.input_cari.delete(0, "end")
            self.input_cari.config(fg=WARNA_TEKS)

    def _pasang_placeholder_cari(self, _event=None):
        if not self.input_cari.get().strip():
            self.input_cari.insert(0, self._placeholder_cari)
            self.input_cari.config(fg=WARNA_ABU)

    # =====================================================
    # MENAMPILKAN DAFTAR PESANAN
    # =====================================================
    def tampilkan_pesanan(self):
        id_sebelumnya = self.id_pesanan_terpilih

        for item in self.tabel_pesanan.get_children():
            self.tabel_pesanan.delete(item)

        teks_cari = self.var_cari.get().strip()
        kata_kunci = "" if teks_cari == self._placeholder_cari else teks_cari.lower()
        filter_status = self.var_filter.get()

        daftar_tampil = sorted(
            self.daftar_pesanan,
            key=lambda p: (
                getattr(p, "tanggal_pesanan", datetime.min)
                if isinstance(getattr(p, "tanggal_pesanan", None), datetime)
                else datetime.min
            ),
            reverse=True,
        )

        jumlah = 0
        id_pertama = None

        for pesanan in daftar_tampil:
            id_pesanan = str(getattr(pesanan, "id_pesanan", "-"))
            nama = ambil_nama_pelanggan(pesanan)
            ringkasan = ringkasan_item_pesanan(pesanan)
            status = getattr(pesanan, "status", "Tidak diketahui")

            if kata_kunci and (
                kata_kunci not in id_pesanan.lower()
                and kata_kunci not in nama.lower()
                and kata_kunci not in ringkasan.lower()
            ):
                continue

            if filter_status != "Semua Status" and status != filter_status:
                continue

            try:
                total = pesanan.hitung_total()
            except (AttributeError, TypeError, ValueError):
                total = 0

            self.tabel_pesanan.insert(
                "",
                "end",
                iid=id_pesanan,
                tags=(status,),
                values=(
                    f"#{id_pesanan}",
                    nama,
                    ringkasan,
                    ambil_waktu(pesanan),
                    format_rupiah(total),
                    status,
                ),
            )
            if id_pertama is None:
                id_pertama = id_pesanan
            jumlah += 1

        # Otomatis pilih pesanan sebelumnya atau pesanan paling atas agar panel kanan selalu terisi
        target_pilih = None
        if id_sebelumnya and self.tabel_pesanan.exists(id_sebelumnya):
            target_pilih = id_sebelumnya
        elif id_pertama is not None:
            target_pilih = id_pertama

        if target_pilih:
            self.id_pesanan_terpilih = target_pilih
            self.tabel_pesanan.selection_set(target_pilih)
            self.tabel_pesanan.focus(target_pilih)
            self._perbarui_panel_detail()
        else:
            self.id_pesanan_terpilih = None
            self._kosongkan_panel_detail()

        self.label_jumlah_pesanan.config(text=f"{jumlah} pesanan ditampilkan")

    def simpan_pilihan_pesanan(self, event=None):
        pilihan = self.tabel_pesanan.selection()
        if pilihan:
            self.id_pesanan_terpilih = str(pilihan[0])
            self._perbarui_panel_detail()

    def ambil_pesanan_terpilih(self):
        pilihan = self.tabel_pesanan.selection()
        if pilihan:
            id_terpilih = str(pilihan[0])
            self.id_pesanan_terpilih = id_terpilih
        else:
            id_terpilih = self.id_pesanan_terpilih

        if not id_terpilih:
            return None

        for pesanan in self.daftar_pesanan:
            if str(getattr(pesanan, "id_pesanan", "")) == id_terpilih:
                return pesanan
        return None

    # =====================================================
    # PANEL DETAIL REAL-TIME (KANAN)
    # =====================================================
    def _kosongkan_panel_detail(self):
        if not hasattr(self, "lbl_detail_judul"):
            return
        self.lbl_detail_judul.config(text="Rincian Pesanan")
        self.lbl_detail_badge.config(text="-", bg=WARNA_ABU)
        for lbl in self.lbl_info_vals.values():
            lbl.config(text="-")
        self.lbl_detail_catatan.config(text="Catatan: -")
        for w in self.frame_daftar_item.winfo_children():
            w.destroy()
        self.lbl_detail_total.config(text="Rp 0")
        self.btn_aksi_cepat.config(text="Pilih Pesanan", state="disabled", bg=WARNA_ABU)

    def _perbarui_panel_detail(self):
        if not hasattr(self, "lbl_detail_judul"):
            return
        pesanan = self.ambil_pesanan_terpilih()
        if pesanan is None:
            self._kosongkan_panel_detail()
            return

        id_pesanan = getattr(pesanan, "id_pesanan", "-")
        status = getattr(pesanan, "status", "Menunggu Konfirmasi")
        warna_badge = {
            "Menunggu Konfirmasi": WARNA_KUNING,
            "Diproses": WARNA_BIRU,
            "Sedang Dimasak": WARNA_UTAMA,
            "Selesai": WARNA_HIJAU,
            "Dibatalkan": WARNA_MERAH,
        }.get(status, WARNA_ABU)

        self.lbl_detail_judul.config(text=f"Pesanan #{id_pesanan}")
        self.lbl_detail_badge.config(text=status, bg=warna_badge)
        self.var_status_baru.set(status)

        self.lbl_info_vals["pelanggan"].config(text=ambil_nama_pelanggan(pesanan))
        self.lbl_info_vals["waktu"].config(text=ambil_waktu(pesanan))
        self.lbl_info_vals["tipe"].config(text=getattr(pesanan, "tipe", "-"))
        self.lbl_info_vals["bayar"].config(text=getattr(pesanan, "status_bayar", "-"))
        self.lbl_info_vals["kuah"].config(text=getattr(pesanan, "jenis_kuah", "-"))

        catatan = str(getattr(pesanan, "catatan", "") or "").strip()
        self.lbl_detail_catatan.config(text=f"Catatan: {catatan if catatan else '-'}")

        # Render daftar item beserta topping/kustomisasi
        for w in self.frame_daftar_item.winfo_children():
            w.destroy()

        items = getattr(pesanan, "daftar_item", []) or []
        if not items:
            tk.Label(
                self.frame_daftar_item,
                text="Tidak ada rincian item.",
                font=("Segoe UI", 9),
                fg=WARNA_ABU,
                bg="white",
            ).pack(anchor="w", pady=6)
        else:
            for item in items:
                produk = item.get("produk")
                jumlah = int(item.get("jumlah", 1))
                if produk is None:
                    continue

                nama_produk = getattr(produk, "nama", "Produk")
                try:
                    harga = produk.hitung_harga()
                except (AttributeError, TypeError, ValueError):
                    harga = 0

                baris_item = tk.Frame(self.frame_daftar_item, bg="#F8FAFC")
                baris_item.pack(fill="x", pady=3)

                tk.Label(
                    baris_item,
                    text=f"{jumlah}x  {nama_produk}",
                    font=("Segoe UI", 9, "bold"),
                    fg=WARNA_TEKS,
                    bg="#F8FAFC",
                    wraplength=215,
                    justify="left",
                    anchor="w",
                ).pack(side="left", padx=8, pady=6)

                tk.Label(
                    baris_item,
                    text=format_rupiah(harga * jumlah),
                    font=("Segoe UI", 9),
                    fg=WARNA_ABU,
                    bg="#F8FAFC",
                ).pack(side="right", padx=8, pady=6)

        try:
            total = pesanan.hitung_total()
        except (AttributeError, TypeError, ValueError):
            total = 0
        self.lbl_detail_total.config(text=format_rupiah(total))

        # Atur tombol aksi cepat 1-klik sesuai tahap status saat ini
        if status in URUTAN_STATUS and status != "Selesai":
            idx = URUTAN_STATUS.index(status)
            status_next = URUTAN_STATUS[idx + 1]
            label_aksi = {
                "Diproses": "▶  Terima & Proses Pesanan",
                "Sedang Dimasak": "🔥  Mulai Masak Seblak",
                "Selesai": "✔  Tandai Pesanan Selesai",
            }.get(status_next, f"Lanjut ke {status_next}")
            warna_btn = WARNA_HIJAU if status_next == "Selesai" else WARNA_UTAMA
            self.btn_aksi_cepat.config(
                text=label_aksi,
                state="normal",
                bg=warna_btn,
                activebackground=warna_btn,
            )
        elif status == "Selesai":
            self.btn_aksi_cepat.config(text="✔  Pesanan Sudah Selesai", state="disabled", bg=WARNA_HIJAU)
        else:
            self.btn_aksi_cepat.config(text="Pesanan Dibatalkan", state="disabled", bg=WARNA_MERAH)

    # =====================================================
    # UBAH STATUS (1-KLIK & MANUAL)
    # =====================================================
    def _lanjutkan_status_cepat(self):
        pesanan = self.ambil_pesanan_terpilih()
        if pesanan is None:
            return
        status_saat_ini = getattr(pesanan, "status", "")
        if status_saat_ini not in URUTAN_STATUS or status_saat_ini == "Selesai":
            return
        status_next = URUTAN_STATUS[URUTAN_STATUS.index(status_saat_ini) + 1]
        self._terapkan_status(pesanan, status_next)

    def ubah_status_pesanan(self):
        pesanan = self.ambil_pesanan_terpilih()
        if pesanan is None:
            messagebox.showwarning("Peringatan", "Pilih pesanan terlebih dahulu.")
            return

        status_baru = self.var_status_baru.get()
        if not status_baru or status_baru == getattr(pesanan, "status", ""):
            return

        if status_baru == "Dibatalkan" and not messagebox.askyesno(
            "Konfirmasi Pembatalan",
            f"Yakin ingin membatalkan pesanan #{getattr(pesanan, 'id_pesanan', '-')}?",
        ):
            return

        self._terapkan_status(pesanan, status_baru)

    def _terapkan_status(self, pesanan, status_baru):
        if pesanan.ubah_status(status_baru):
            self.perbarui_dashboard()
            if hasattr(self, "lbl_feedback_status"):
                self.lbl_feedback_status.config(
                    text=f"✓ Status #{getattr(pesanan, 'id_pesanan', '-')} diubah ke '{status_baru}'"
                )
                self.after(3500, lambda: self.lbl_feedback_status.config(text="") if hasattr(self, "lbl_feedback_status") else None)
        else:
            messagebox.showerror("Gagal", "Status pesanan tidak dapat diperbarui.")