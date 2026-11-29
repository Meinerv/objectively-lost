
class Pesanan:
    def __init__(
        self,
        id_pesanan,
        pelanggan,
        jenis_kuah="Berkuah",
        catatan=""
    ):
        self.id_pesanan = id_pesanan
        self.pelanggan = pelanggan
        self.jenis_kuah = jenis_kuah
        self.catatan = catatan
        self.daftar_item = []
        self.status = "Menunggu Konfirmasi"

    def tambah_item(self, produk, jumlah=1):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0")

        self.daftar_item.append({
            "produk": produk,
            "jumlah": jumlah
        })

    def hitung_total(self):
        total = 0

        for item in self.daftar_item:
            produk = item["produk"]
            jumlah = item["jumlah"]

            total += produk.hitung_harga() * jumlah

        return total

    def ubah_status(self, status_baru):
        self.status = status_baru

    def batalkan_pesanan(self):
        if self.status != "Menunggu Konfirmasi":
            return False

        self.status = "Dibatalkan"
        return True
