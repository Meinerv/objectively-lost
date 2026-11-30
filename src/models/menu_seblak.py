from .produk import Produk


class MenuSeblak(Produk):
    def __init__(self, kode, nama, harga_dasar, level_pedas):
        super().__init__(kode, nama, "Menu Utama", harga_dasar)

        if not 0 <= level_pedas <= 5:
            raise ValueError("Level pedas harus antara 0 sampai 5")

        self.__level_pedas = level_pedas

    @property
    def level_pedas(self):
        return self.__level_pedas

    def hitung_harga(self):
        return self.harga_dasar

    def tampilkan_info(self):
        return {
            "kode": self.kode,
            "nama": self.nama,
            "kategori": self.kategori,
            "harga": self.hitung_harga(),
            "level_pedas": self.__level_pedas
        }
