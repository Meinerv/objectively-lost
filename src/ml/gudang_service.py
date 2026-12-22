import csv
import datetime
import io
import json
import os
import threading
import time
import urllib.request
import openpyxl

# Tempel Web App URL dari Google Apps Script (stok gudang & kadaluarsa):
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbw1trJjCFm7kq63NeWTSfHMt29VQ4Kw39jVdJO76GIeW3Gdudg_P97w94NYgbklE2t-YA/exec"

# Export CSV langsung dari sheet "produk" (tetap pakai /export agar header kolom angka tidak hilang)
PRODUK_SHEET_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1q3nWkcPRGmYiDKm98P3I3-9SQJLxjL2eO3Isjpu62uo/export?format=csv&gid=1189949953"
)

# Nomor baris judul, kategori, dan baris kosong pada Google Sheets stok yang dilewati
BARIS_SKIP = {1, 2, 3, 24, 25, 29, 30, 42, 43, 49, 50}

# Kapasitas stok normal & masa simpan (hari) tiap kategori untuk notifikasi restock & tanggal kadaluarsa
ATURAN_KATEGORI = {
    "Kerupuk & Kering": {"stok_normal": 80, "masa_simpan": 120},
    "Olahan Aci":       {"stok_normal": 60, "masa_simpan": 12},
    "Bakso":            {"stok_normal": 70, "masa_simpan": 12},
    "Sosis":            {"stok_normal": 60, "masa_simpan": 18},
    "Seafood":          {"stok_normal": 60, "masa_simpan": 21},
    "Tahu":             {"stok_normal": 40, "masa_simpan": 4},
    "Telur":            {"stok_normal": 80, "masa_simpan": 18},
}

# Harga fallback per kategori (hanya dipakai jika nama tidak ditemukan di sheet "produk" maupun MenuService)
HARGA_FALLBACK_KATEGORI = {
    "Kerupuk & Kering": 1000,
    "Olahan Aci":       2000,
    "Bakso":            2000,
    "Sosis":            2000,
    "Seafood":          3000,
    "Tahu":             2000,
    "Telur":            3000,
}

# Pencocokan kata kunci nama stok gudang -> kemungkinan nama di sheet "produk" / MenuService
KATA_KUNCI_TOPPING = [
    ("dumpling keju", ("dumpling keju",)),
    ("crab stick", ("crab stick",)),
    ("crabstick", ("crab stick",)),
    ("otak otak", ("otak otak",)),
    ("dumpling", ("dumpling keju",)),
    ("kerupuk", ("kerupuk",)),
    ("makaroni", ("makroni", "makaroni")),
    ("makroni", ("makroni", "makaroni")),
    ("bakso", ("bakso",)),
    ("baso", ("bakso",)),
    ("sosis", ("sosis",)),
    ("tahu", ("tahu",)),
    ("telur", ("telur",)),
    ("otak", ("otak otak",)),
    ("ceker", ("ceker",)),
    ("kikil", ("kikil",)),
    ("sayur", ("sayuran", "sawi")),
    ("mie", ("mie",)),
]


def _normalisasi_nama(teks: str) -> str:
    """Merapikan nama bahan agar mudah dicocokkan antar sheet."""
    return " ".join(str(teks or "").lower().replace("-", " ").replace("_", " ").split())


def _tentukan_kategori(baris: int) -> str:
    """Menentukan kategori produk berdasarkan nomor baris di spreadsheet."""
    if 4 <= baris <= 11:
        return "Kerupuk & Kering"
    if 12 <= baris <= 15:
        return "Olahan Aci"
    if 16 <= baris <= 23:
        return "Bakso"
    if 26 <= baris <= 28:
        return "Sosis"
    if 31 <= baris <= 41:
        return "Seafood"
    if 44 <= baris <= 48:
        return "Tahu"
    return "Telur"


def _parse_tanggal(nilai) -> datetime.date | None:
    """Mengonversi nilai sel tanggal menjadi objek datetime.date."""
    if nilai is None or str(nilai).strip() == "":
        return None
    if isinstance(nilai, datetime.datetime):
        return nilai.date()
    if isinstance(nilai, datetime.date):
        return nilai
    teks = str(nilai).strip()[:10]
    try:
        return datetime.date.fromisoformat(teks)
    except ValueError:
        return None


def _parse_int(nilai) -> int:
    """Mengonversi nilai sel angka menjadi integer (0 jika kosong)."""
    if nilai is None or str(nilai).strip() == "":
        return 0
    try:
        return int(float(str(nilai).replace(",", "").strip()))
    except ValueError:
        return 0


class GudangService:
    """Mengelola baca/tulis stok gudang via Google Apps Script Web App (atau Excel lokal)."""

    BATAS_RESTOCK_PERSEN = 0.25
    BATAS_HARI_BADGE_BARU = 3

    def __init__(
        self,
        web_app_url: str = WEB_APP_URL,
        fallback_excel: str = "ml/Dataset_Stok_Seblak.xlsx",
        produk_csv_url: str = PRODUK_SHEET_CSV_URL,
    ):
        self.web_app_url = web_app_url.strip()
        self.fallback_excel = fallback_excel
        self.produk_csv_url = produk_csv_url.strip()
        self.online = (
            self.web_app_url.startswith("https://script.google.com/")
            and "TEMPEL_KODE" not in self.web_app_url
        )
        self.mode = "Google Sheets (Online)" if self.online else "Lokal (Excel)"

    def muat_semua_produk(self) -> list[dict]:
        """Mengambil seluruh daftar produk stok gudang dari Google Sheets atau fallback Excel."""
        if self.online:
            try:
                req = urllib.request.Request(self.web_app_url, method="GET")
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return self._parse_baris_gsheet(data.get("rows", []))
            except Exception as e:
                print(f"[WARN] Gagal membaca Google Sheets ({e}), beralih ke Excel lokal.")
        return self._muat_dari_excel()

    def muat_katalog_produk_gsheet(self) -> dict[str, dict]:
        """
        Membaca harga asli, stok katalog, dan status tersedia dari sheet 'produk'.
        Hanya mengambil kategori 'Topping' dan 'Add Ons'.
        Tetap aman walau header kolom A (id_produk) berubah/typo.
        """
        if not self.produk_csv_url:
            return {}
        try:
            req = urllib.request.Request(
                self.produk_csv_url,
                headers={"User-Agent": "Mozilla/5.0"},
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                teks = resp.read().decode("utf-8-sig")

            baris_csv = list(csv.reader(io.StringIO(teks)))
            if not baris_csv:
                return {}

            kolom = [k.strip().lower() for k in baris_csv[0]]
            if "nama" not in kolom or "harga" not in kolom:
                print(
                    f"[WARN] Header sheet 'produk' belum sesuai katalog. "
                    f"Kolom terbaca: {kolom}"
                )
                return {}

            def _ambil(row: list[str], nama_kolom: str, default: str = "") -> str:
                if nama_kolom in kolom:
                    idx = kolom.index(nama_kolom)
                    if idx < len(row):
                        return row[idx].strip()
                return default

            katalog: dict[str, dict] = {}
            for row in baris_csv[1:]:
                if not row:
                    continue
                kategori = _ambil(row, "kategori").lower()
                if kategori not in ("topping", "add ons"):
                    continue

                nama = _ambil(row, "nama")
                harga = _parse_int(_ambil(row, "harga"))
                if not nama or harga <= 0:
                    continue

                id_produk = _ambil(row, "id_produk") or _ambil(row, "id")
                if not id_produk and "id_produk" not in kolom and "id" not in kolom:
                    id_produk = row[0].strip()

                stok_raw = _ambil(row, "stok")
                stok_katalog = _parse_int(stok_raw) if stok_raw != "" else None
                tersedia_raw = _ambil(row, "tersedia", "1").lower()
                tersedia = tersedia_raw in ("1", "true", "ya", "yes")

                katalog[_normalisasi_nama(nama)] = {
                    "id_produk": id_produk,
                    "nama_produk": nama,
                    "harga": harga,
                    "stok_katalog": stok_katalog,
                    "tersedia": tersedia,
                    "gambar_produk": _ambil(row, "gambar"),
                    "sumber_harga": "sheet_produk",
                }
            return katalog
        except Exception as e:
            print(f"[WARN] Gagal membaca sheet 'produk' ({e}), fallback ke MenuService.")
            return {}

    def _bangun_peta_produk(self, menu_service=None) -> dict[str, dict]:
        """
        Menggabungkan katalog harga dengan urutan prioritas:
        1. Sheet 'produk' (harga resmi terbaru + status tersedia/stok)
        2. MenuService.daftar_topping() (fallback jika sheet 'produk' offline)
        3. MenuService.bahan_custom() (hanya mengisi item yang belum ada)
        """
        peta: dict[str, dict] = {}

        if menu_service is not None:
            for item in menu_service.bahan_custom():
                kunci = _normalisasi_nama(item["nama"])
                peta[kunci] = {
                    "id_produk": "",
                    "nama_produk": item["nama"],
                    "harga": int(item["harga"]),
                    "stok_katalog": None,
                    "tersedia": True,
                    "gambar_produk": "",
                    "sumber_harga": "bahan_custom",
                }
            for item in menu_service.daftar_topping():
                kunci = _normalisasi_nama(item["nama"])
                peta[kunci] = {
                    "id_produk": item.get("id", ""),
                    "nama_produk": item["nama"],
                    "harga": int(item["harga"]),
                    "stok_katalog": None,
                    "tersedia": True,
                    "gambar_produk": item.get("gambar", ""),
                    "sumber_harga": "menu_service",
                }

        peta_gsheet = self.muat_katalog_produk_gsheet()
        peta.update(peta_gsheet)
        return peta

    @staticmethod
    def _cari_info_produk(nama: str, kategori: str, peta_produk: dict[str, dict]) -> dict:
        """Mencari info harga & ketersediaan: cocok persis -> kata kunci -> fallback kategori."""
        nama_norm = _normalisasi_nama(nama)
        if nama_norm in peta_produk:
            return peta_produk[nama_norm]

        for kata, daftar_kunci in KATA_KUNCI_TOPPING:
            if kata in nama_norm:
                for kunci_menu in daftar_kunci:
                    if kunci_menu in peta_produk:
                        return peta_produk[kunci_menu]

        return {
            "id_produk": "",
            "nama_produk": nama,
            "harga": HARGA_FALLBACK_KATEGORI.get(kategori, 1000),
            "stok_katalog": None,
            "tersedia": True,
            "gambar_produk": "",
            "sumber_harga": "estimasi_kategori",
        }

    def ambil_topping_diskon(self, menu_service=None) -> list[dict]:
        """
        Mengembalikan daftar topping yang sedang diskon dan LAYAK JUAL:
        - diskon_persen > 0
        - belum kadaluarsa (not sudah_kadaluarsa & sisa_hari > 0)
        - stok_lama > 0
        - jika cocok di sheet 'produk', wajib tersedia == True dan stok_katalog > 0
        """
        peta_produk = self._bangun_peta_produk(menu_service)
        hasil = []

        for item in self.muat_semua_produk():
            sisa_hari = item.get("sisa_hari")
            diskon = int(item.get("diskon_persen", 0))

            if (
                diskon <= 0
                or item.get("sudah_kadaluarsa", False)
                or item.get("stok_lama", 0) <= 0
                or sisa_hari is None
                or sisa_hari <= 0
            ):
                continue

            info = self._cari_info_produk(item["nama"], item["kategori"], peta_produk)

            if info["sumber_harga"] == "sheet_produk":
                if not info["tersedia"] or (
                    info["stok_katalog"] is not None and info["stok_katalog"] <= 0
                ):
                    continue

            harga_asli = int(info["harga"])
            harga_diskon = int(round(harga_asli * (100 - diskon) / 100))

            data_promo = dict(item)
            data_promo["id_produk"] = info["id_produk"]
            data_promo["gambar_produk"] = info["gambar_produk"]
            data_promo["harga_asli"] = harga_asli
            data_promo["harga_diskon"] = harga_diskon
            data_promo["hemat_rp"] = harga_asli - harga_diskon
            data_promo["sumber_harga"] = info["sumber_harga"]
            hasil.append(data_promo)

        hasil.sort(key=lambda x: (-x["diskon_persen"], x["sisa_hari"], x["nama"].lower()))
        return hasil

    def _parse_baris_gsheet(self, semua_baris: list[list[str]]) -> list[dict]:
        """Mengubah array 2D dari Google Sheets menjadi list dictionary produk."""
        hasil = []
        for idx, row in enumerate(semua_baris, start=1):
            if idx in BARIS_SKIP or not row or not row[0].strip():
                continue
            row = row + [""] * (7 - len(row))
            hasil.append(
                self._bangun_item(idx, row[0].strip(), row[1], row[2], row[3], row[4], row[5], row[6])
            )
        return hasil

    def _muat_dari_excel(self) -> list[dict]:
        """Membaca data dari file Excel lokal jika mode offline."""
        if not os.path.exists(self.fallback_excel):
            return []
        wb = openpyxl.load_workbook(self.fallback_excel)
        ws = wb.active
        hasil = []
        for r in range(4, ws.max_row + 1):
            if r in BARIS_SKIP:
                continue
            nama = ws.cell(r, 1).value
            if not nama or str(nama).strip() == "":
                continue
            vals = [ws.cell(r, c).value for c in range(2, 8)]
            hasil.append(self._bangun_item(r, str(nama).strip(), *vals))
        return hasil

    def _bangun_item(
        self, baris, nama, stok_lama, tgl_beli_lama, tgl_exp_lama, stok_baru, tgl_beli_baru, tgl_exp_baru
    ) -> dict:
        """Menghitung sisa hari kadaluarsa, persentase stok, status restock, dan diskon optimal."""
        kategori = _tentukan_kategori(baris)
        aturan = ATURAN_KATEGORI[kategori]
        hari_ini = datetime.date.today()

        s_lama = _parse_int(stok_lama)
        s_baru = _parse_int(stok_baru)
        exp_lama = _parse_tanggal(tgl_exp_lama)
        beli_lama = _parse_tanggal(tgl_beli_lama)
        beli_baru = _parse_tanggal(tgl_beli_baru)
        exp_baru = _parse_tanggal(tgl_exp_baru)

        sisa_hari = (exp_lama - hari_ini).days if exp_lama else None
        persen_stok = min(s_lama / aturan["stok_normal"], 1.0)
        perlu_restock = (persen_stok <= self.BATAS_RESTOCK_PERSEN) and (s_baru == 0)

        diskon, alasan_diskon = self.hitung_diskon_optimal(s_lama, sisa_hari)
        sudah_kadaluarsa = (s_lama > 0) and (sisa_hari is not None) and (sisa_hari <= 0)

        umur_stok_baru = (hari_ini - beli_baru).days if beli_baru else None
        tampilkan_badge_baru = (
            s_baru > 0
            and umur_stok_baru is not None
            and umur_stok_baru <= self.BATAS_HARI_BADGE_BARU
        )

        return {
            "baris": baris,
            "nama": nama,
            "kategori": kategori,
            "stok_normal": aturan["stok_normal"],
            "masa_simpan": aturan["masa_simpan"],
            "stok_lama": s_lama,
            "tgl_beli_lama": str(beli_lama) if beli_lama else "-",
            "tgl_exp_lama": str(exp_lama) if exp_lama else "-",
            "sisa_hari": sisa_hari,
            "persen_stok": persen_stok,
            "perlu_restock": perlu_restock,
            "stok_baru": s_baru,
            "tgl_beli_baru": str(beli_baru) if beli_baru else "",
            "tgl_exp_baru": str(exp_baru) if exp_baru else "",
            "diskon_persen": diskon,
            "alasan_diskon": alasan_diskon,
            "sudah_kadaluarsa": sudah_kadaluarsa,
            "umur_stok_baru": umur_stok_baru,
            "tampilkan_badge_baru": tampilkan_badge_baru,
        }

    @staticmethod
    def hitung_diskon_optimal(stok_lama: int, sisa_hari: int | None) -> tuple[int, str]:
        """Menghitung persentase diskon (maks 50%) agar stok terjual sebelum basi tanpa rugi besar."""
        if stok_lama <= 0 or sisa_hari is None:
            return 0, "Stok kosong"
        if sisa_hari <= 0:
            return 0, "Sudah kadaluarsa! Tarik dari dapur."
        if sisa_hari == 1:
            diskon = 50 if stok_lama >= 25 else 40
            return diskon, f"Darurat H-1 ({stok_lama} pcs): diskon {diskon}% agar balik modal."
        if sisa_hari <= 3:
            if stok_lama >= 35:
                return 35, f"Stok tinggi & exp {sisa_hari} hari lagi: diskon 35%."
            if stok_lama >= 20:
                return 25, f"Exp {sisa_hari} hari lagi: diskon 25% untuk percepat penjualan."
            return 15, f"Exp {sisa_hari} hari lagi: diskon ringan 15%."
        if sisa_hari <= 5:
            if stok_lama >= 45:
                return 20, f"Stok menumpuk ({stok_lama} pcs) & exp {sisa_hari} hari: diskon 20%."
            if stok_lama >= 25:
                return 10, f"Exp {sisa_hari} hari lagi: diskon ringan 10%."
        if sisa_hari <= 7 and stok_lama >= 55:
            return 10, f"Stok masih banyak ({stok_lama} pcs): promo ringan 10%."
        return 0, "Aman (tidak perlu diskon)"

    def _tulis_baris(self, baris: int, nilai_b_sampai_g: list):
        """Mengirim pembaruan kolom B sampai G ke Google Sheets (doPost) atau Excel."""
        if self.online:
            payload = json.dumps({"baris": baris, "values": nilai_b_sampai_g}).encode("utf-8")
            req = urllib.request.Request(
                self.web_app_url,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                resp.read()
        elif os.path.exists(self.fallback_excel):
            wb = openpyxl.load_workbook(self.fallback_excel)
            ws = wb.active
            for offset, val in enumerate(nilai_b_sampai_g):
                ws.cell(baris, 2 + offset, value=None if val == "" else val)
            wb.save(self.fallback_excel)

    def simpan_restock(self, item: dict, tambahan_qty: int):
        """Menyimpan barang restock yang baru datang ke kolom STOCK BARU (E, F, G)."""
        if tambahan_qty <= 0:
            return
        hari_ini = datetime.date.today()
        tgl_beli = str(hari_ini)
        tgl_exp = str(hari_ini + datetime.timedelta(days=item["masa_simpan"]))

        if item["stok_lama"] <= 0:
            nilai = [tambahan_qty, tgl_beli, tgl_exp, "", "", ""]
        else:
            total_baru = item["stok_baru"] + tambahan_qty
            nilai = [
                item["stok_lama"],
                "" if item["tgl_beli_lama"] == "-" else item["tgl_beli_lama"],
                "" if item["tgl_exp_lama"] == "-" else item["tgl_exp_lama"],
                total_baru,
                tgl_beli,
                tgl_exp,
            ]
        self._tulis_baris(item["baris"], nilai)

    def pakai_stok(self, item: dict, jumlah_pakai: int) -> bool:
        """Mengurangi STOK LAMA dan menjalankan rotasi FIFO dari STOCK BARU bila habis."""
        if jumlah_pakai <= 0:
            return False

        sisa_lama = item["stok_lama"] - jumlah_pakai
        terjadi_fifo = False

        if sisa_lama <= 0 and item["stok_baru"] > 0:
            kelebihan_pakai = abs(sisa_lama)
            stok_pengganti = max(item["stok_baru"] - kelebihan_pakai, 0)
            nilai = [
                stok_pengganti,
                item["tgl_beli_baru"],
                item["tgl_exp_baru"],
                "",
                "",
                "",
            ]
            terjadi_fifo = True
        else:
            nilai = [
                max(sisa_lama, 0),
                "" if item["tgl_beli_lama"] == "-" else item["tgl_beli_lama"],
                "" if item["tgl_exp_lama"] == "-" else item["tgl_exp_lama"],
                item["stok_baru"] if item["stok_baru"] > 0 else "",
                item["tgl_beli_baru"],
                item["tgl_exp_baru"],
            ]

        self._tulis_baris(item["baris"], nilai)
        return terjadi_fifo

    def buang_stok_kadaluarsa(self, item: dict) -> bool:
        """Membuang STOK LAMA kadaluarsa dan menaikkan antrean STOCK BARU bila ada (FIFO)."""
        if item["stok_lama"] <= 0 or not item.get("sudah_kadaluarsa", False):
            return False

        if item["stok_baru"] > 0:
            nilai = [
                item["stok_baru"],
                item["tgl_beli_baru"],
                item["tgl_exp_baru"],
                "",
                "",
                "",
            ]
            terjadi_fifo = True
        else:
            nilai = [0, "", "", "", "", ""]
            terjadi_fifo = False

        self._tulis_baris(item["baris"], nilai)
        return terjadi_fifo


# ---------------------------------------------------------------- helper cache, pencocokan menu & order
_LOCK_CACHE_DISKON = threading.Lock()
_CACHE_DISKON_GUDANG = {"waktu": 0.0, "data": None}
_TTL_CACHE_DISKON = 60


def cache_diskon_tersedia() -> bool:
    """True jika cache diskon sedang tersedia dan belum kedaluwarsa (TTL 60 detik)."""
    with _LOCK_CACHE_DISKON:
        return (
            _CACHE_DISKON_GUDANG["data"] is not None
            and (time.time() - _CACHE_DISKON_GUDANG["waktu"]) < _TTL_CACHE_DISKON
        )


def ambil_topping_diskon_tercache(menu_service=None, paksa: bool = False) -> list[dict]:
    """Cache diskon bersama untuk Home, Menu, Detail, Customize, Racik, dan Reorder."""
    sekarang = time.time()
    if not paksa:
        with _LOCK_CACHE_DISKON:
            if (
                _CACHE_DISKON_GUDANG["data"] is not None
                and (sekarang - _CACHE_DISKON_GUDANG["waktu"]) < _TTL_CACHE_DISKON
            ):
                return [dict(x) for x in _CACHE_DISKON_GUDANG["data"]]

    data = GudangService().ambil_topping_diskon(menu_service=menu_service)
    with _LOCK_CACHE_DISKON:
        _CACHE_DISKON_GUDANG["waktu"] = time.time()
        _CACHE_DISKON_GUDANG["data"] = [dict(x) for x in data]
    return [dict(x) for x in data]


def _cocokkan_diskon_menu(menu_item: dict, daftar_diskon: list[dict]) -> dict | None:
    """Mencari diskon segar terbesar yang cocok untuk satu item Topping / Add Ons."""
    kategori = str(menu_item.get("kategori", "")).strip().lower()
    if kategori not in ("topping", "add ons"):
        return None

    id_menu = str(menu_item.get("id", "")).strip().upper()
    nama_norm = _normalisasi_nama(menu_item.get("nama", ""))

    kandidat = []
    for d in (daftar_diskon or []):
        if (
            int(d.get("diskon_persen", 0)) <= 0
            or d.get("sudah_kadaluarsa", False)
            or d.get("sisa_hari") is None
            or int(d.get("sisa_hari", 0)) <= 0
            or int(d.get("stok_lama", 0)) <= 0
        ):
            continue

        cocok = False
        id_diskon = str(d.get("id_produk", "")).strip().upper()
        if id_menu and id_diskon and id_diskon == id_menu:
            cocok = True
        else:
            nama_d = _normalisasi_nama(d.get("nama", ""))
            if nama_d == nama_norm:
                cocok = True
            else:
                for kata, daftar_kunci in KATA_KUNCI_TOPPING:
                    if kata in nama_d and nama_norm in daftar_kunci:
                        cocok = True
                        break

        if cocok:
            kandidat.append(d)

    if not kandidat:
        return None

    kandidat.sort(
        key=lambda x: (-int(x.get("diskon_persen", 0)), int(x.get("sisa_hari", 9999)))
    )
    return kandidat[0]


def lengkapi_daftar_menu_diskon(
    daftar_menu: list[dict],
    daftar_diskon: list[dict],
    urutkan_atas: bool = True,
) -> list[dict]:
    """Menambahkan field harga diskon ke list menu & menaikkan item diskon ke urutan paling atas."""
    hasil = []
    for idx, item in enumerate(daftar_menu or []):
        salinan = dict(item)
        harga_raw = int(float(salinan.get("harga", 0) or 0))
        harga_asli = max(int(float(salinan.get("harga_asli", harga_raw) or harga_raw)), harga_raw)
        info = _cocokkan_diskon_menu(salinan, daftar_diskon)

        if info is not None:
            diskon = int(info["diskon_persen"])
            harga_diskon = int(round(harga_asli * (100 - diskon) / 100))
            salinan["harga_asli"] = harga_asli
            salinan["harga_diskon"] = harga_diskon
            salinan["diskon_persen"] = diskon
            salinan["hemat_rp"] = harga_asli - harga_diskon
            salinan["sisa_hari"] = int(info["sisa_hari"])
            salinan["stok_diskon"] = int(info["stok_lama"])
            salinan["nama_stok_diskon"] = info.get("nama", "")
        else:
            salinan["harga_asli"] = harga_asli
            salinan["harga_diskon"] = harga_asli
            salinan["diskon_persen"] = 0
            salinan["hemat_rp"] = 0
            salinan["sisa_hari"] = None
            salinan["stok_diskon"] = None
            salinan["nama_stok_diskon"] = ""

        hasil.append((idx, salinan))

    if urutkan_atas:
        hasil.sort(
            key=lambda pair: (
                0 if pair[1]["diskon_persen"] > 0 else 1,
                -pair[1]["diskon_persen"],
                pair[1]["sisa_hari"] if pair[1]["sisa_hari"] is not None else 9999,
                pair[0],
            )
        )

    return [pair[1] for pair in hasil]


def lengkapi_satu_menu_diskon(menu_item: dict, daftar_diskon: list[dict]) -> dict:
    """Melengkapi satu dictionary menu dengan info diskon segar terbaru."""
    return lengkapi_daftar_menu_diskon([menu_item], daftar_diskon, urutkan_atas=False)[0]


def lengkapi_bahan_custom_diskon(
    daftar_bahan: list[dict],
    daftar_diskon: list[dict],
    urutkan_atas: bool = True,
) -> list[dict]:
    """Melengkapi daftar BAHAN_CUSTOM (Seblak Prasmanan) dengan info diskon topping."""
    temp = [{**b, "kategori": "Topping"} for b in (daftar_bahan or [])]
    return lengkapi_daftar_menu_diskon(temp, daftar_diskon, urutkan_atas=urutkan_atas)


def harga_efektif(obj: dict) -> int:
    """Mengambil harga satuan yang berlaku (harga_diskon jika diskon masih aktif/segar)."""
    harga_raw = int(float(obj.get("harga", 0) or 0))
    diskon = int(obj.get("diskon_persen", 0) or 0)
    sisa = obj.get("sisa_hari")
    if diskon > 0 and not obj.get("sudah_kadaluarsa", False) and sisa is not None and int(sisa) > 0:
        return int(float(obj.get("harga_diskon", harga_raw) or harga_raw))
    return harga_raw


def hitung_diskon_items_order(items: list[dict]) -> tuple[int, int]:
    """Mengembalikan (subtotal_asli, diskon_topping) dari daftar item keranjang/pesanan."""
    subtotal_asli = 0
    subtotal_akhir = 0
    for item in (items or []):
        qty = int(item.get("jumlah", item.get("qty", 1)) or 1)
        p = item.get("produk") or {}
        p_akhir = int(float(p.get("harga_diskon", p.get("harga", 0)) or 0))
        p_asli = max(int(float(p.get("harga_asli", p_akhir) or p_akhir)), p_akhir)

        t_akhir = 0
        t_asli = 0
        for t in (item.get("topping") or []):
            ta = int(float(t.get("harga_diskon", t.get("harga", 0)) or 0))
            tl = max(int(float(t.get("harga_asli", ta) or ta)), ta)
            t_akhir += ta
            t_asli += tl

        subtotal_asli += (p_asli + t_asli) * qty
        subtotal_akhir += (p_akhir + t_akhir) * qty

    return subtotal_asli, max(0, subtotal_asli - subtotal_akhir)