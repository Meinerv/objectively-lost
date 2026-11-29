
class Produk:
    def __init__(self, kode, nama, kategori, harga_dasar):
        self.kode = kode
        self.nama = nama
        self.kategori = kategori
        self.harga_dasar = harga_dasar

    def hitung_harga(self):
        return self.harga_dasar

    def tampilkan_info(self):
        return (
            f"Kode       : {self.kode}\n"
            f"Nama       : {self.nama}\n"
            f"Kategori   : {self.kategori}\n"
            f"Harga      : Rp{self.hitung_harga():,.0f}"
        )
