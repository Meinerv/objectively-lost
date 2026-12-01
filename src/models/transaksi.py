from .pesanan import Pesanan
from datetime import datetime

class Transaksi:
    def __init__(self, id_transaksi, pesanan, metode_pembayaran):
        if pesanan is None:
            raise ValueError("Pesanan tidak boleh kosong.")

        metode_valid = ["Tunai", "QRIS"]

        if metode_pembayaran not in metode_valid:
            raise ValueError("Metode pembayaran tidak tersedia.")

        self.id_transaksi = id_transaksi
        self.__pesanan = pesanan
        self.metode_pembayaran = metode_pembayaran

        self.__total_bayar = pesanan.hitung_total()

        self.__status_pembayaran = "Menunggu"
        self.tanggal_pembayaran = None

    def proses_pembayaran(self):
        if self.__status_pembayaran != "Menunggu":
            return False

        self.__status_pembayaran = "Diproses"
        return True

    def konfirmasi_pembayaran(self):
        if self.__status_pembayaran != "Diproses":
            return False

        self.__status_pembayaran = "Berhasil"

        from datetime import datetime
        self.tanggal_pembayaran = datetime.now()

        return True

    def batalkan_transaksi(self):
        if self.__status_pembayaran == "Berhasil":
            return False

        if self.__status_pembayaran == "Dibatalkan":
            return False

        self.__status_pembayaran = "Dibatalkan"
        return True

    def tampilkan_bukti_pembayaran(self):
        return {
            "ID Transaksi": self.id_transaksi,
            "Metode Pembayaran": self.metode_pembayaran,
            "Total Bayar": self.__total_bayar,
            "Status Pembayaran": self.__status_pembayaran,
            "Tanggal Pembayaran": self.tanggal_pembayaran
        }

    def get_status_pembayaran(self):
        return self.__status_pembayaran

    def get_total_bayar(self):
        return self.__total_bayar