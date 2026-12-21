import datetime
import json
import os
import urllib.request
import openpyxl

# Tempel Web App URL dari Google Apps Script di baris bawah ini:
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbw1trJjCFm7kq63NeWTSfHMt29VQ4Kw39jVdJO76GIeW3Gdudg_P97w94NYgbklE2t-YA/exec"

# Nomor baris judul, kategori, dan baris kosong pada Google Sheets yang dilewati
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
    """Mengonversi nilai sel stok menjadi angka bulat (0 jika kosong)."""
    if nilai is None or str(nilai).strip() == "":
        return 0
    try:
        return int(float(str(nilai).replace(",", "").strip()))
    except ValueError:
        return 0


class GudangService:
    """Mengelola baca/tulis stok gudang via Google Apps Script Web App (atau Excel lokal)."""

    # Notifikasi restock otomatis aktif jika stok lama <= 25% dari stok normal
    BATAS_RESTOCK_PERSEN = 0.25
    BATAS_HARI_BADGE_BARU = 3

    def __init__(
        self,
        web_app_url: str = WEB_APP_URL,
        fallback_excel: str = "ml/Dataset_Stok_Seblak.xlsx",
    ):
        self.web_app_url = web_app_url.strip()
        self.fallback_excel = fallback_excel
        # Cek apakah URL Apps Script valid dan bukan placeholder
        self.online = (
            self.web_app_url.startswith("https://script.google.com/")
            and "TEMPEL_KODE" not in self.web_app_url
        )
        self.mode = "Google Sheets (Online)" if self.online else "Lokal (Excel)"

    def muat_semua_produk(self) -> list[dict]:
        """Mengambil seluruh daftar produk dari Google Sheets atau fallback Excel."""
        if self.online:
            try:
                # Kirim request GET ke endpoint doGet() Google Apps Script
                req = urllib.request.Request(self.web_app_url, method="GET")
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return self._parse_baris_gsheet(data.get("rows", []))
            except Exception as e:
                print(f"[WARN] Gagal membaca Google Sheets ({e}), beralih ke Excel lokal.")
        return self._muat_dari_excel()

    def _parse_baris_gsheet(self, semua_baris: list[list[str]]) -> list[dict]:
        """Mengubah array 2D dari Google Sheets menjadi list dictionary produk."""
        hasil = []
        for idx, row in enumerate(semua_baris, start=1):
            if idx in BARIS_SKIP or not row or not row[0].strip():
                continue
            # Pastikan panjang baris selalu 7 kolom (A sampai G)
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

        # Hitung selisih hari dari hari ini ke tanggal kadaluarsa
        sisa_hari = (exp_lama - hari_ini).days if exp_lama else None
        persen_stok = min(s_lama / aturan["stok_normal"], 1.0)
        # Notifikasi muncul jika stok lama <= 25% dan kolom STOCK BARU masih kosong
        perlu_restock = (persen_stok <= self.BATAS_RESTOCK_PERSEN) and (s_baru == 0)

        diskon, alasan_diskon = self.hitung_diskon_optimal(s_lama, sisa_hari)
        sudah_kadaluarsa = (s_lama > 0) and (sisa_hari is not None) and (sisa_hari <= 0)

        # Umur stok baru sejak tanggal beli (dalam hari)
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

        # Jika stok lama kosong (0), langsung masuk ke STOK LAMA; jika masih ada, masuk ke STOCK BARU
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
        """
        Mengurangi STOK LAMA. Saat STOK LAMA habis (<= 0) dan STOCK BARU tersedia,
        otomatis memindahkan STOCK BARU ke STOK LAMA (FIFO) dan mengosongkan STOCK BARU.
        """
        if jumlah_pakai <= 0:
            return False

        sisa_lama = item["stok_lama"] - jumlah_pakai
        terjadi_fifo = False

        if sisa_lama <= 0 and item["stok_baru"] > 0:
            # Sisa pemakaian berlebih otomatis memotong stok baru yang naik menggantikan stok lama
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
        """
        Membuang seluruh STOK LAMA yang sudah kadaluarsa.
        - Jika ada antrean STOCK BARU, otomatis dipindahkan ke STOK LAMA (FIFO).
        - Jika tidak ada STOCK BARU, stok lama diset 0 dan tanggal lama dikosongkan.
        Mengembalikan True jika terjadi rotasi FIFO dari STOCK BARU.
        """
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