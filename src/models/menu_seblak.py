
from .produk import Produk


class MenuSeblak(Produk):
    def __init__(self, kode, nama, harga_dasar, level_pedas):
        super().__init__(
            kode,
            nama,
            "Menu Utama",
            harga_dasar
        )

        self.level_pedas = level_pedas

    def hitung_harga(self):
        return self.harga_dasar

    def tampilkan_info(self):
        return (
            f"{super().tampilkan_info()}\n"
            f"Level Pedas : {self.level_pedas}"
        )
