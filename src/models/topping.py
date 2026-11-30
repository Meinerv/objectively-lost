from .produk import Produk


class Topping(Produk):
    def __init__(self, kode, nama, harga_dasar, jenis_bahan):
        super().__init__(kode, nama, "Topping", harga_dasar)
        self.jenis_bahan = jenis_bahan

    def hitung_harga(self):
        return self.harga_dasar

    def tampilkan_info(self):
        return {
            "kode": self.kode,
            "nama": self.nama,
            "kategori": self.kategori,
            "harga": self.hitung_harga(),
            "jenis_bahan": self.jenis_bahan
        }
