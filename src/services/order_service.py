# services/order_service.py

import json
import uuid
from datetime import datetime
from models.pesanan import Pesanan


class OrderService:
    """Penyimpanan pesanan tersinkron ke Google Spreadsheet."""

    STATUS_URUT = [s for s in Pesanan.STATUS_PESANAN if s != "Dibatalkan"]
    STATUS_AKHIR = ("Selesai", "Dibatalkan")

    def __init__(self, pesanan_repo=None, item_repo=None, transaksi_repo=None, inventory_service=None):
        self.pesanan_repo = pesanan_repo or AppsScriptRepository("pesanan", pk_column="nomor")
        self.item_repo = item_repo or AppsScriptRepository("item_pesanan", pk_column="id_item")
        self.transaksi_repo = transaksi_repo or AppsScriptRepository("transaksi", pk_column="id_transaksi")
        self.inventory_service = inventory_service
        self.orders = []
        self.nomor_terakhir = 5000
        self._muat_dari_spreadsheet()
        

    @staticmethod
    def _sekarang():
        return datetime.now().strftime("%d/%m/%Y %H:%M")

    def _muat_dari_spreadsheet(self):
        if self.pesanan_repo is None:
            return
        try:
            rows = self.pesanan_repo.get_all(force_refresh=True)
            loaded = []
            max_nomor = 5000
            for r in rows:
                nomor = str(r.get("nomor", "")).strip()
                if not nomor:
                    continue
                if nomor.isdigit() and int(nomor) > max_nomor:
                    max_nomor = int(nomor)

                items_raw = r.get("items_json") or "[]"
                riwayat_raw = r.get("riwayat_status_json") or "{}"
                try:
                    items = json.loads(items_raw) if isinstance(items_raw, str) else items_raw
                except Exception:
                    items = []
                try:
                    riwayat = json.loads(riwayat_raw) if isinstance(riwayat_raw, str) else riwayat_raw
                except Exception:
                    riwayat = {}

                loaded.append({
                    "nomor": nomor,
                    "id_pelanggan": str(r.get("id_pelanggan", "")),
                    "items": items,
                    "subtotal": float(r.get("subtotal") or 0),
                    "kode_promo": r.get("kode_promo") or None,
                    "diskon_promo": float(r.get("diskon_promo") or 0),
                    "poin_dipakai": int(float(r.get("poin_dipakai") or 0)),
                    "potongan_poin": float(r.get("potongan_poin") or 0),
                    "total": float(r.get("total") or 0),
                    "tipe": str(r.get("tipe", "")),
                    "alamat": str(r.get("alamat", "")),
                    "pembayaran": str(r.get("pembayaran", "")),
                    "status_bayar": str(r.get("status_bayar", "")),
                    "catatan": str(r.get("catatan", "")),
                    "status": str(r.get("status", self.STATUS_URUT[0])),
                    "riwayat_status": riwayat,
                    "poin_diperoleh": int(float(r.get("poin_diperoleh") or 0)),
                    "waktu": str(r.get("waktu", "")),
                })

            self.nomor_terakhir = max_nomor
            self.orders = list(reversed(loaded))
        except Exception as exc:
            print(f"[OrderService] Gagal memuat pesanan dari Spreadsheet: {exc}")

    def buat_pesanan(self, id_pelanggan, items, ringkasan, tipe, alamat,
                     pembayaran, status_bayar, catatan=""):
        if not items:
            raise ValueError("Keranjang masih kosong.")

        # Cek ketersediaan bahan baku sebelum membuat pesanan
        if self.inventory_service is not None:
            cukup, pesan_stok = self.inventory_service.cek_ketersediaan(items)
            if not cukup:
                raise ValueError(pesan_stok)

        self.nomor_terakhir += 1
        waktu = self._sekarang()
        status_awal = self.STATUS_URUT[0]
        nomor_baru = str(self.nomor_terakhir)

        items_copy = [
            {**item, "produk": dict(item["produk"]),
             "topping": [dict(t) for t in item["topping"]]}
            for item in items
        ]
        riwayat_awal = {status_awal: waktu}

        order = {
            "nomor": nomor_baru,
            "id_pelanggan": id_pelanggan,
            "items": items_copy,
            "subtotal": ringkasan["subtotal"],
            "kode_promo": ringkasan["kode_promo"],
            "diskon_promo": ringkasan["diskon_promo"],
            "poin_dipakai": ringkasan["poin_dipakai"],
            "potongan_poin": ringkasan["potongan_poin"],
            "total": ringkasan["total"],
            "tipe": tipe,
            "alamat": alamat,
            "pembayaran": pembayaran,
            "status_bayar": status_bayar,
            "catatan": catatan,
            "status": status_awal,
            "riwayat_status": riwayat_awal,
            "poin_diperoleh": 0,
            "waktu": waktu,
        }

        # Simpan ke Google Spreadsheet
        if self.item_repo is not None:
            detail_rows = []
            for it in items_copy:
                produk = it.get("produk", {})
                qty = int(it.get("jumlah", it.get("qty", 1)))
                harga_produk = float(produk.get("harga_diskon", produk.get("harga", 0)))
                harga_topping = sum(
                    float(t.get("harga_diskon", t.get("harga", 0)))
                    for t in (it.get("topping", []) or [])
                )
                sub = float(it.get("subtotal", (harga_produk + harga_topping) * qty))
                detail_rows.append({
                    "id_item": f"ITM-{uuid.uuid4().hex[:8].upper()}",
                    "nomor_pesanan": nomor_baru,
                    "id_produk": produk.get("id", produk.get("id_produk", "")),
                    "nama_produk": produk.get("nama", ""),
                    "jumlah": qty,
                    "subtotal": sub,
                })
            if detail_rows:
                self.item_repo.bulk_insert(detail_rows)

        if self.item_repo is not None:
            detail_rows = []
            for it in items_copy:
                produk = it.get("produk", {})
                qty = int(it.get("jumlah", it.get("qty", 1)))
                sub = float(it.get("subtotal", produk.get("harga", 0) * qty))
                detail_rows.append({
                    "id_item": f"ITM-{uuid.uuid4().hex[:8].upper()}",
                    "nomor_pesanan": nomor_baru,
                    "id_produk": produk.get("id", produk.get("id_produk", "")),
                    "nama_produk": produk.get("nama", ""),
                    "jumlah": qty,
                    "subtotal": sub,
                })
            if detail_rows:
                self.item_repo.bulk_insert(detail_rows)

        if self.transaksi_repo is not None:
            self.transaksi_repo.insert({
                "id_transaksi": f"TRX-{nomor_baru}-{uuid.uuid4().hex[:4].upper()}",
                "nomor_pesanan": nomor_baru,
                "metode_bayar": pembayaran,
                "jumlah_bayar": ringkasan["total"],
                "status_bayar": status_bayar,
                "waktu_bayar": waktu,
            })

        # Potong stok bahan baku otomatis di Spreadsheet
        if self.inventory_service is not None:
            try:
                menipis = self.inventory_service.potong_stok_pesanan(items_copy)
                if menipis:
                    nama_bahan = ", ".join(b["nama_bahan"] for b in menipis)
                    print(f"[PERINGATAN STOK MENIPIS]: {nama_bahan}")
            except Exception as exc:
                print(f"[OrderService] Gagal memotong stok bahan baku: {exc}")   

        self.orders.insert(0, order)
        return order

    def cari(self, nomor):
        for order in self.orders:
            if order["nomor"] == nomor:
                return order
        return None

    def semua_pesanan(self, id_pelanggan=None):
        return [o for o in self.orders
                if id_pelanggan is None or o["id_pelanggan"] == id_pelanggan]

    def pesanan_aktif(self, id_pelanggan=None):
        return [o for o in self.semua_pesanan(id_pelanggan)
                if o["status"] not in self.STATUS_AKHIR]

    def riwayat(self, id_pelanggan=None):
        return [o for o in self.semua_pesanan(id_pelanggan)
                if o["status"] in self.STATUS_AKHIR]

    def status_berikutnya(self, nomor):
        order = self.cari(nomor)
        if order is None or order["status"] in self.STATUS_AKHIR:
            return None
        return self.STATUS_URUT[self.STATUS_URUT.index(order["status"]) + 1]

    def ubah_status(self, nomor, status):
        order = self.cari(nomor)
        if order is None or status not in Pesanan.STATUS_PESANAN:
            return False
        if order["status"] in self.STATUS_AKHIR:
            return False

        order["status"] = status
        order["riwayat_status"][status] = self._sekarang()

        if status == "Selesai":
            if order["status_bayar"] == "Bayar di Tempat":
                order["status_bayar"] = "Lunas"
            if int(order.get("poin_diperoleh") or 0) <= 0:
                order["poin_diperoleh"] = int(float(order.get("total") or 0)) // 1000

        if self.pesanan_repo is not None:
            self.pesanan_repo.update(nomor, {
                "status": order["status"],
                "status_bayar": order["status_bayar"],
                "poin_diperoleh": order["poin_diperoleh"],
                "riwayat_status_json": json.dumps(order["riwayat_status"], ensure_ascii=False),
            })
        return True

    def batalkan(self, nomor):
        """Pesanan hanya dapat dibatalkan sebelum diproses."""
        order = self.cari(nomor)
        if order is None or order["status"] != self.STATUS_URUT[0]:
            return False

        order["status"] = "Dibatalkan"
        order["riwayat_status"]["Dibatalkan"] = self._sekarang()
        if order["status_bayar"] == "Lunas":
            order["status_bayar"] = "Refund Diproses"
        else:
            order["status_bayar"] = "Dibatalkan"

        if self.pesanan_repo is not None:
            self.pesanan_repo.update(nomor, {
                "status": order["status"],
                "status_bayar": order["status_bayar"],
                "riwayat_status_json": json.dumps(order["riwayat_status"], ensure_ascii=False),
            })
        return True

    def tandai_lunas(self, nomor):
        order = self.cari(nomor)
        if order is None:
            return False
        order["status_bayar"] = "Lunas"
        if self.pesanan_repo is not None:
            self.pesanan_repo.update(nomor, {"status_bayar": "Lunas"})
        return True

    def catat_poin(self, nomor, poin):
        order = self.cari(nomor)
        if order is not None:
            order["poin_diperoleh"] = poin
            if self.pesanan_repo is not None:
                self.pesanan_repo.update(nomor, {"poin_diperoleh": poin})

    def segarkan_dari_spreadsheet(self) -> list:
        """Memaksa ambil ulang status & poin pesanan terbaru dari tab 'pesanan' Spreadsheet."""
        if getattr(self, "pesanan_repo", None) is None:
            return getattr(self, "orders", [])

        rows = self.pesanan_repo.get_all(force_refresh=True) or []
        row_map = {}
        for r in rows:
            kode = str(r.get("id_pesanan") or r.get("nomor") or "").strip()
            if kode:
                row_map[kode] = r

        waktu_sekarang = self._sekarang()
        for order in getattr(self, "orders", []):
            kode = str(order.get("nomor") or order.get("id_pesanan") or "").strip()
            r = row_map.get(kode)
            if not r:
                continue

            status_baru = str(r.get("status") or order.get("status") or "Menunggu Konfirmasi").strip()
            if order.get("status") != status_baru:
                order["status"] = status_baru
                order.setdefault("riwayat_status", {}).setdefault(status_baru, waktu_sekarang)

            if r.get("status_bayar"):
                order["status_bayar"] = str(r["status_bayar"]).strip()

            poin_sheet = int(float(r.get("poin_diperoleh") or 0))
            if status_baru == "Selesai" and poin_sheet <= 0:
                poin_sheet = int(float(order.get("total") or 0)) // 1000
                if poin_sheet > 0:
                    self.catat_poin(kode, poin_sheet)
            if poin_sheet > 0:
                order["poin_diperoleh"] = poin_sheet

        return rows

    def ambil_status_pesanan(self, id_pesanan: str) -> str | None:
        """Mengambil status terkini satu pesanan langsung dari Google Spreadsheet."""
        target = str(id_pesanan or "").strip()
        if not target:
            return None

        rows = self.segarkan_dari_spreadsheet()
        for r in rows:
            kode = str(r.get("id_pesanan") or r.get("nomor") or "").strip()
            if kode == target:
                return str(r.get("status") or "Menunggu Konfirmasi").strip()
        return None