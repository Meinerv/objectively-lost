
class Transaksi:
    def __init__(self, id_transaksi, pesanan, metode_pembayaran):
        self.id_transaksi = id_transaksi
        self.pesanan = pesanan
        self.metode_pembayaran = metode_pembayaran
        self.total_bayar = pesanan.hitung_total()
        self.status_pembayaran = "Belum Dibayar"

    def konfirmasi_pembayaran(self):
        self.status_pembayaran = "Berhasil"

    def tampilkan_info(self):
        return (
            f"ID Transaksi : {self.id_transaksi}\n"
            f"ID Pesanan   : {self.pesanan.id_pesanan}\n"
            f"Metode       : {self.metode_pembayaran}\n"
            f"Total        : Rp{self.total_bayar:,.0f}\n"
            f"Status       : {self.status_pembayaran}"
        )
