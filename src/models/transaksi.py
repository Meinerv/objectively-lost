from datetime import datetime


class Transaksi:
    METODE_PEMBAYARAN = [
        "Tunai",
        "E-Wallet",
        "M-Banking",
        "QRIS"
    ]

    def __init__(self, id_transaksi, pesanan, metode_pembayaran):
        if pesanan is None:
            raise ValueError("Pesanan tidak boleh kosong")

        self.id_transaksi = id_transaksi
        self.pesanan = pesanan
        self.metode_pembayaran = metode_pembayaran
        self.total_bayar = pesanan.hitung_total()
        self.status_pembayaran = "Belum Dibayar"
        self.tanggal_pembayaran = None

    def proses_pembayaran(self, metode_pembayaran):
        if metode_pembayaran not in self.METODE_PEMBAYARAN:
            return False

        self.metode_pembayaran = metode_pembayaran
        self.status_pembayaran = "Menunggu Konfirmasi"
        return True

    def konfirmasi_pembayaran(self, berhasil=True):
        if self.status_pembayaran == "Berhasil":
            return False

        if berhasil:
            self.status_pembayaran = "Berhasil"
            self.tanggal_pembayaran = datetime.now()
        else:
            self.status_pembayaran = "Gagal"

        return True

    def tampilkan_info(self):
        return (
            f"ID Transaksi : {self.id_transaksi}\n"
            f"ID Pesanan   : {self.pesanan.id_pesanan}\n"
            f"Metode       : {self.metode_pembayaran}\n"
            f"Total        : Rp{self.total_bayar:,.0f}\n"
            f"Status       : {self.status_pembayaran}"
        )
