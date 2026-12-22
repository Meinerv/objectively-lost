import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from models.bahan_baku import BahanBaku


# Konstanta warna
WARNA_BG = "#F4F6F9"
WARNA_UTAMA = "#E85D3F"
WARNA_TEKS = "#263445"
WARNA_ABU = "#7B8794"
WARNA_HIJAU = "#218838"
WARNA_MERAH = "#D64545"
WARNA_KUNING = "#D97706"


class StockView:

    # HALAMAN PERSEDIAAN
    def buat_halaman_persediaan(self):
        halaman = tk.Frame(
            self.area_halaman,
            bg="white",
            highlightbackground="#E3E7ED",
            highlightthickness=1,
        )

        self.semua_halaman["Persediaan"] = halaman

        bagian_atas = tk.Frame(halaman, bg="white")
        bagian_atas.pack(fill="x", padx=15, pady=(12, 8))

        tk.Label(
            bagian_atas,
            text="Pengelolaan Stok Menu & Bahan",
            font=("Segoe UI", 13, "bold"),
            fg=WARNA_TEKS,
            bg="white",
        ).pack(side="left")

        self.label_peringatan_stok = tk.Label(
            bagian_atas,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=WARNA_MERAH,
            bg="white",
        )
        self.label_peringatan_stok.pack(side="right")

        # Baris Pencarian, Filter, & Quick Restock
        bagian_kontrol = tk.Frame(halaman, bg="white")
        bagian_kontrol.pack(fill="x", padx=15, pady=(0, 10))

        self.var_cari_stok = tk.StringVar()
        self._placeholder_stok = "Cari kode atau nama..."

        self.input_cari_stok = tk.Entry(
            bagian_kontrol,
            textvariable=self.var_cari_stok,
            font=("Segoe UI", 9),
            fg=WARNA_ABU,
            width=24,
            relief="solid",
            bd=1,
        )
        self.input_cari_stok.insert(0, self._placeholder_stok)
        self.input_cari_stok.pack(side="left", ipady=4)

        self.input_cari_stok.bind("<FocusIn>", self._hapus_placeholder_stok)
        self.input_cari_stok.bind("<FocusOut>", self._pasang_placeholder_stok)
        self.input_cari_stok.bind("<KeyRelease>", lambda event: self.tampilkan_stok())

        self.var_filter_stok = tk.StringVar(value="Semua Stok")
        self.filter_stok = ttk.Combobox(
            bagian_kontrol,
            textvariable=self.var_filter_stok,
            values=["Semua Stok", "Stok Aman", "Stok Menipis", "Stok Habis"],
            state="readonly",
            width=16,
        )
        self.filter_stok.pack(side="left", padx=8)
        self.filter_stok.bind("<<ComboboxSelected>>", lambda event: self.tampilkan_stok())

        # Tombol Quick Restock 1-Klik di kanan
        box_quick = tk.Frame(bagian_kontrol, bg="white")
        box_quick.pack(side="right")

        tk.Label(
            box_quick,
            text="Aksi Cepat:",
            font=("Segoe UI", 9, "bold"),
            fg=WARNA_ABU,
            bg="white",
        ).pack(side="left", padx=(0, 6))

        for teks_btn, delta, warna_btn in [
            ("-1", -1, WARNA_KUNING),
            ("+1", 1, WARNA_HIJAU),
            ("+5", 5, WARNA_HIJAU),
            ("+10", 10, WARNA_HIJAU),
        ]:
            tk.Button(
                box_quick,
                text=f"{teks_btn} Stok",
                command=lambda d=delta: self.ubah_stok_cepat(d),
                bg=warna_btn,
                fg="white",
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                cursor="hand2",
                padx=9,
                pady=5,
            ).pack(side="left", padx=2)

        # Baris Tombol CRUD & Riwayat
        frame_tombol = tk.Frame(halaman, bg="white")
        frame_tombol.pack(fill="x", padx=15, pady=(0, 10))

        tk.Button(
            frame_tombol,
            text="+ Tambah Item",
            command=self.tambah_bahan,
            bg=WARNA_UTAMA,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            frame_tombol,
            text="Edit Detail",
            command=self.edit_bahan,
            bg="#3478C8",
            fg="white",
            font=("Segoe UI", 9),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        ).pack(side="left", padx=5)

        tk.Button(
            frame_tombol,
            text="Hapus Item",
            command=self.hapus_bahan,
            bg=WARNA_MERAH,
            fg="white",
            font=("Segoe UI", 9),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        ).pack(side="left", padx=5)

        tk.Button(
            frame_tombol,
            text="Riwayat Stok",
            command=self.lihat_riwayat_stok,
            bg="#596579",
            fg="white",
            font=("Segoe UI", 9),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        ).pack(side="left", padx=5)

        self.lbl_feedback_stok = tk.Label(
            frame_tombol,
            text="Pilih baris lalu klik +1 / +5 / +10 Stok, atau klik ganda untuk edit.",
            font=("Segoe UI", 8),
            fg=WARNA_ABU,
            bg="white",
        )
        self.lbl_feedback_stok.pack(side="right")

        # Tabel stok
        frame_tabel = tk.Frame(halaman, bg="white")
        frame_tabel.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        kolom = ("kode", "nama", "stok", "minimum", "kedaluwarsa", "keterangan")
        self.tabel_stok = ttk.Treeview(
            frame_tabel,
            columns=kolom,
            show="headings",
            selectmode="browse",
        )

        judul = {
            "kode": "Kode",
            "nama": "Nama Menu / Bahan",
            "stok": "Stok Saat Ini",
            "minimum": "Stok Minimum",
            "kedaluwarsa": "Kedaluwarsa",
            "keterangan": "Status",
        }
        for key, teks in judul.items():
            self.tabel_stok.heading(key, text=teks)

        self.tabel_stok.column("kode", width=95, anchor="center", stretch=False)
        self.tabel_stok.column("nama", width=210, anchor="w")
        self.tabel_stok.column("stok", width=110, anchor="center")
        self.tabel_stok.column("minimum", width=110, anchor="center")
        self.tabel_stok.column("kedaluwarsa", width=120, anchor="center")
        self.tabel_stok.column("keterangan", width=130, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tabel_stok.yview)
        self.tabel_stok.configure(yscrollcommand=scrollbar.set)

        self.tabel_stok.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabel_stok.bind("<Double-1>", lambda _e: self.edit_bahan())

        self.tabel_stok.tag_configure("menipis", foreground=WARNA_MERAH)
        self.tabel_stok.tag_configure("aman", foreground=WARNA_HIJAU)
        self.tabel_stok.tag_configure("habis", foreground="#8B0000")

    def _hapus_placeholder_stok(self, _event=None):
        if self.input_cari_stok.get() == self._placeholder_stok:
            self.input_cari_stok.delete(0, "end")
            self.input_cari_stok.config(fg=WARNA_TEKS)

    def _pasang_placeholder_stok(self, _event=None):
        if not self.input_cari_stok.get().strip():
            self.input_cari_stok.insert(0, self._placeholder_stok)
            self.input_cari_stok.config(fg=WARNA_ABU)

    # MENGAMBIL BAHAN TERPILIH
    def ambil_bahan_terpilih(self):
        pilihan = self.tabel_stok.selection()
        if not pilihan:
            messagebox.showwarning("Peringatan", "Pilih item stok pada tabel terlebih dahulu.")
            return None

        kode = str(self.tabel_stok.item(pilihan[0], "values")[0]).strip()
        for bahan in self.daftar_bahan:
            kode_item = str(
                getattr(bahan, "kode_bahan", "") or getattr(bahan, "id_produk", "") or getattr(bahan, "kode", "")
            ).strip()
            if kode_item == kode:
                return bahan

        messagebox.showwarning("Peringatan", "Data item tidak ditemukan.")
        return None

    # QUICK RESTOCK 1-KLIK (+1, +5, +10, -1)
    def ubah_stok_cepat(self, delta: int):
        bahan = self.ambil_bahan_terpilih()
        if bahan is None:
            return

        stok_lama = float(getattr(bahan, "stok", 0))
        satuan = getattr(bahan, "satuan", "porsi")
        nama = getattr(bahan, "nama_bahan", "-")

        if delta > 0:
            if hasattr(bahan, "tambah_stok"):
                bahan.tambah_stok(delta)
            else:
                bahan.stok = stok_lama + delta
        else:
            jumlah_kurang = abs(delta)
            if stok_lama < jumlah_kurang:
                messagebox.showwarning("Stok Tidak Cukup", f"Stok {nama} tersisa {stok_lama:g} {satuan}.")
                return
            if hasattr(bahan, "kurangi_stok"):
                bahan.kurangi_stok(jumlah_kurang)
            else:
                bahan.stok = max(0.0, stok_lama - jumlah_kurang)

        stok_baru = float(getattr(bahan, "stok", 0))
        tanda = f"+{delta}" if delta > 0 else str(delta)
        self.catat_riwayat(bahan, f"Quick Stok ({tanda})", f"{stok_lama:g} -> {stok_baru:g} {satuan}")
        self.perbarui_dashboard()

        if hasattr(self, "lbl_feedback_stok"):
            self.lbl_feedback_stok.config(
                text=f"✓ {nama}: {stok_lama:g} → {stok_baru:g} {satuan} (tersimpan)",
                fg=WARNA_HIJAU,
            )

    # TAMBAH BAHAN
    def tambah_bahan(self):
        jendela = tk.Toplevel(self.root)
        jendela.title("Tambah Item Stok")
        jendela.geometry("400x520")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.grab_set()
        jendela.configure(bg="white")

        tk.Label(
            jendela,
            text="Tambah Item / Bahan Baru",
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg=WARNA_TEKS,
        ).pack(pady=(14, 10))

        input_data = {}
        daftar_field = [
            ("Kode Item (cth: PRD007)", "kode", ""),
            ("Nama Menu / Bahan", "nama", ""),
            ("Kategori (Menu / Topping / Minuman)", "kategori", "Menu"),
            ("Harga Jual (Rp)", "harga", "10000"),
            ("Jumlah Stok Awal", "stok", "20"),
            ("Satuan", "satuan", "porsi"),
            ("Stok Minimum", "minimum", "5"),
            ("Kedaluwarsa (opsional, YYYY-MM-DD)", "tanggal", "-"),
        ]

        for label_teks, key, default_val in daftar_field:
            tk.Label(jendela, text=label_teks, font=("Segoe UI", 9), bg="white", fg=WARNA_TEKS).pack(anchor="w", padx=25)
            entry = tk.Entry(jendela, width=38)
            entry.pack(padx=25, pady=(2, 6), ipady=3)
            if default_val:
                entry.insert(0, default_val)
            input_data[key] = entry

        def simpan():
            kode = input_data["kode"].get().strip()
            nama = input_data["nama"].get().strip()
            kategori = input_data["kategori"].get().strip() or "Menu"
            harga_str = input_data["harga"].get().strip() or "0"
            stok = input_data["stok"].get().strip()
            satuan = input_data["satuan"].get().strip() or "porsi"
            minimum = input_data["minimum"].get().strip() or "5"
            tanggal = input_data["tanggal"].get().strip() or "-"

            if not all([kode, nama, stok]):
                messagebox.showwarning("Peringatan", "Kode, Nama, dan Jumlah Stok wajib diisi.", parent=jendela)
                return

            if any(
                str(getattr(b, "kode_bahan", "") or getattr(b, "id_produk", "")).lower() == kode.lower()
                for b in self.daftar_bahan
            ):
                messagebox.showerror("Gagal", "Kode item sudah digunakan.", parent=jendela)
                return

            try:
                stok_angka = float(stok)
                minimum_angka = float(minimum)
                harga_angka = float(harga_str)
                if stok_angka < 0 or minimum_angka < 0 or harga_angka < 0:
                    raise ValueError
                if tanggal != "-":
                    datetime.strptime(tanggal, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror(
                    "Input Tidak Valid",
                    "Stok, minimum, dan harga harus angka positif (tanggal YYYY-MM-DD atau '-').",
                    parent=jendela,
                )
                return

            tgl_model = tanggal if tanggal != "-" else "2099-12-31"
            try:
                bahan = BahanBaku(kode, nama, stok_angka, satuan, minimum_angka, tgl_model)
                bahan.tanggal_kedaluwarsa = tanggal
                bahan.id_produk = kode
                bahan.kode = kode
                bahan.kategori = kategori
                bahan.harga = harga_angka
            except (TypeError, ValueError) as error:
                messagebox.showerror("Gagal", f"Data tidak dapat dibuat:\n{error}", parent=jendela)
                return

            self.daftar_bahan.append(bahan)
            self.catat_riwayat(bahan, "Penambahan item", f"Stok awal: {stok_angka:g} {satuan}")

            # Simpan ke Google Spreadsheet jika terhubung
            inv_srv = getattr(self, "inventory_service", None)
            if inv_srv and getattr(inv_srv, "produk_repo", None):
                def _sync_insert():
                    try:
                        inv_srv.produk_repo.insert({
                            "id_produk": kode,
                            "nama": nama,
                            "kategori": kategori,
                            "harga": int(harga_angka),
                            "stok": int(stok_angka),
                            "tersedia": 1 if stok_angka > 0 else 0,
                        })
                    except Exception as exc:
                        print(f"[StockView] Gagal menambah item ke Spreadsheet: {exc}")

                threading.Thread(target=_sync_insert, daemon=True).start()

            self.perbarui_dashboard()
            jendela.destroy()
            messagebox.showinfo("Berhasil", f"'{nama}' berhasil ditambahkan.")

        tk.Button(
            jendela,
            text="Simpan Item",
            command=simpan,
            bg=WARNA_UTAMA,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=20,
            pady=8,
        ).pack(pady=10)

    # EDIT BAHAN
    def edit_bahan(self):
        bahan = self.ambil_bahan_terpilih()
        if bahan is None:
            return

        jendela = tk.Toplevel(self.root)
        jendela.title("Edit Detail Stok")
        jendela.geometry("400x370")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.grab_set()
        jendela.configure(bg="white")

        tk.Label(
            jendela,
            text=f"Edit {getattr(bahan, 'nama_bahan', 'Item')}",
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg=WARNA_TEKS,
        ).pack(pady=15)

        input_data = {}
        daftar_field = [
            ("Nama Menu / Bahan", "nama_bahan"),
            ("Jumlah Stok", "stok"),
            ("Satuan", "satuan"),
            ("Stok Minimum", "stok_minimum"),
        ]

        for label_teks, atribut in daftar_field:
            tk.Label(jendela, text=label_teks, bg="white", fg=WARNA_TEKS).pack(anchor="w", padx=25)
            entry = tk.Entry(jendela, width=38)
            entry.pack(padx=25, pady=(3, 9), ipady=4)
            val = getattr(bahan, atribut, "")
            if isinstance(val, float) and val.is_integer():
                val = int(val)
            entry.insert(0, str(val))
            input_data[atribut] = entry

        def simpan():
            nama = input_data["nama_bahan"].get().strip()
            satuan = input_data["satuan"].get().strip()
            try:
                stok_baru = float(input_data["stok"].get())
                minimum_baru = float(input_data["stok_minimum"].get())
                if stok_baru < 0 or minimum_baru < 0 or not nama or not satuan:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Input Tidak Valid", "Periksa nama, satuan, dan jumlah stok.", parent=jendela)
                return

            stok_lama = float(getattr(bahan, "stok", 0))
            nama_lama = getattr(bahan, "nama_bahan", "")

            bahan.nama_bahan = nama
            if hasattr(bahan, "nama"):
                bahan.nama = nama
            bahan.stok = stok_baru
            bahan.satuan = satuan
            bahan.stok_minimum = minimum_baru

            if hasattr(bahan, "simpan_ke_spreadsheet"):
                bahan.simpan_ke_spreadsheet()

            if stok_baru != stok_lama:
                self.catat_riwayat(bahan, "Perubahan stok", f"{stok_lama:g} -> {stok_baru:g} {satuan}")
            elif nama != nama_lama:
                self.catat_riwayat(bahan, "Perubahan informasi", f"{nama_lama} -> {nama}")

            self.perbarui_dashboard()
            jendela.destroy()
            messagebox.showinfo("Berhasil", "Informasi stok berhasil diperbarui.")

        tk.Button(
            jendela,
            text="Simpan Perubahan",
            command=simpan,
            bg=WARNA_UTAMA,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=20,
            pady=8,
        ).pack(pady=12)

    # HAPUS BAHAN
    def hapus_bahan(self):
        bahan = self.ambil_bahan_terpilih()
        if bahan is None:
            return

        if not messagebox.askyesno("Konfirmasi", f"Yakin ingin menghapus {bahan.nama_bahan}?"):
            return

        self.catat_riwayat(bahan, "Penghapusan item", "Dihapus dari persediaan")
        if hasattr(bahan, "hapus_dari_spreadsheet"):
            bahan.hapus_dari_spreadsheet()
        self.daftar_bahan.remove(bahan)
        self.perbarui_dashboard()
        messagebox.showinfo("Berhasil", "Item berhasil dihapus.")

    # RIWAYAT STOK
    def catat_riwayat(self, bahan, aksi, perubahan):
        self.riwayat_stok.append({
            "kode": getattr(bahan, "kode_bahan", "-"),
            "nama": getattr(bahan, "nama_bahan", "-"),
            "aksi": aksi,
            "perubahan": perubahan,
            "waktu": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        })

    def lihat_riwayat_stok(self):
        jendela = tk.Toplevel(self.root)
        jendela.title("Riwayat Perubahan Stok")
        jendela.geometry("850x450")
        jendela.configure(bg="white")
        jendela.transient(self.root)

        tk.Label(
            jendela,
            text="Riwayat Perubahan Stok",
            font=("Segoe UI", 17, "bold"),
            bg="white",
            fg=WARNA_TEKS,
        ).pack(anchor="w", padx=20, pady=15)

        tabel = ttk.Treeview(
            jendela,
            columns=("kode", "nama", "aksi", "perubahan", "waktu"),
            show="headings",
        )
        kolom = {
            "kode": ("Kode", 100),
            "nama": ("Nama Item", 170),
            "aksi": ("Aktivitas", 150),
            "perubahan": ("Perubahan", 210),
            "waktu": ("Waktu", 170),
        }
        for key, (judul, lebar) in kolom.items():
            tabel.heading(key, text=judul)
            tabel.column(key, width=lebar)

        tabel.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        for data in reversed(self.riwayat_stok):
            tabel.insert("", "end", values=(data["kode"], data["nama"], data["aksi"], data["perubahan"], data["waktu"]))

        if not self.riwayat_stok:
            tabel.insert("", "end", values=("-", "-", "Belum ada aktivitas", "-", "-"))

    # MENAMPILKAN STOK (MEMPERTAHANKAN PILIHAN BARIS SAAT AUTO-REFRESH)
    def tampilkan_stok(self):
        if not hasattr(self, "tabel_stok"):
            return

        # Simpan item yang sedang dipilih sebelum tabel dirender ulang
        kode_terpilih = None
        pilihan_lama = self.tabel_stok.selection()
        if pilihan_lama:
            vals = self.tabel_stok.item(pilihan_lama[0], "values")
            if vals:
                kode_terpilih = str(vals[0]).strip()

        for item in self.tabel_stok.get_children():
            self.tabel_stok.delete(item)

        jumlah_menipis = 0
        teks_cari = self.var_cari_stok.get().strip()
        kata_kunci = "" if teks_cari == getattr(self, "_placeholder_stok", "") else teks_cari.lower()
        filter_stok = self.var_filter_stok.get()

        for bahan in self.daftar_bahan:
            try:
                info = bahan.tampilkan_info()
            except (AttributeError, TypeError):
                info = {}

            kode = str(getattr(bahan, "kode_bahan", "") or getattr(bahan, "id_produk", "-")).strip()
            nama = getattr(bahan, "nama_bahan", "-")
            stok = getattr(bahan, "stok", 0)
            minimum = getattr(bahan, "stok_minimum", 0)
            satuan = getattr(bahan, "satuan", "porsi")
            tanggal = getattr(bahan, "tanggal_kedaluwarsa", "-")

            if isinstance(info, dict):
                kode = str(info.get("Kode Bahan") or kode).strip()
                nama = info.get("Nama Bahan", nama)
                stok = info.get("Stok", stok)
                minimum = info.get("Stok Minimum", minimum)
                satuan = info.get("Satuan", satuan)
                tanggal = info.get("Tanggal Kedaluwarsa", tanggal)

            try:
                stok_angka = float(stok)
                minimum_angka = float(minimum)
            except (ValueError, TypeError):
                stok_angka = 0
                minimum_angka = 0

            if stok_angka <= 0:
                keterangan = "Stok Habis"
                tag = "habis"
                jumlah_menipis += 1
            elif stok_angka < minimum_angka:
                keterangan = "Stok Menipis"
                tag = "menipis"
                jumlah_menipis += 1
            else:
                keterangan = "Stok Aman"
                tag = "aman"

            if kata_kunci and (kata_kunci not in str(nama).lower() and kata_kunci not in kode.lower()):
                continue

            if filter_stok != "Semua Stok" and keterangan != filter_stok:
                continue

            row_id = self.tabel_stok.insert(
                "",
                "end",
                iid=kode,
                values=(
                    kode,
                    nama,
                    f"{stok_angka:g} {satuan}",
                    f"{minimum_angka:g} {satuan}",
                    tanggal,
                    keterangan,
                ),
                tags=(tag,),
            )

            if kode_terpilih and kode == kode_terpilih:
                self.tabel_stok.selection_set(row_id)
                self.tabel_stok.focus(row_id)

        if jumlah_menipis > 0:
            self.label_peringatan_stok.config(
                text=f"⚠ {jumlah_menipis} item perlu diperiksa",
                fg=WARNA_MERAH,
            )
        else:
            self.label_peringatan_stok.config(
                text="✓ Semua stok aman",
                fg=WARNA_HIJAU,
            )