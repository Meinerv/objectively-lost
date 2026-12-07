# services/order_service.py

from datetime import datetime

from models.pesanan import Pesanan


class OrderService:
    """Penyimpanan pesanan sementara selama aplikasi berjalan."""

    STATUS_URUT = [s for s in Pesanan.STATUS_PESANAN if s != "Dibatalkan"]
    STATUS_AKHIR = ("Selesai", "Dibatalkan")

    def __init__(self):
        self.orders = []
        self.nomor_terakhir = 5000

    @staticmethod
    def _sekarang():
        return datetime.now().strftime("%d/%m/%Y %H:%M")

    def buat_pesanan(self, id_pelanggan, items, ringkasan, tipe, alamat,
                     pembayaran, status_bayar, catatan=""):
        if not items:
            raise ValueError("Keranjang masih kosong.")

        self.nomor_terakhir += 1
        waktu = self._sekarang()
        status_awal = self.STATUS_URUT[0]

        order = {
            "nomor": str(self.nomor_terakhir),
            "id_pelanggan": id_pelanggan,
            "items": [
                {**item, "produk": dict(item["produk"]),
                 "topping": [dict(t) for t in item["topping"]]}
                for item in items
            ],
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
            "riwayat_status": {status_awal: waktu},
            "poin_diperoleh": 0,
            "waktu": waktu,
        }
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

        # Pembayaran tunai dianggap lunas saat pesanan selesai.
        if status == "Selesai" and order["status_bayar"] == "Bayar di Tempat":
            order["status_bayar"] = "Lunas"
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
        return True

    def tandai_lunas(self, nomor):
        order = self.cari(nomor)
        if order is None:
            return False
        order["status_bayar"] = "Lunas"
        return True

    def catat_poin(self, nomor, poin):
        order = self.cari(nomor)
        if order is not None:
            order["poin_diperoleh"] = poin
