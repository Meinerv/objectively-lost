
from .produk import Produk


class Topping(Produk):
    def __init__(self, kode, nama, harga_dasar, jenis_bahan):
        super().__init__(
            kode,
            nama,
            "Bahan Prasmanan",
            harga_dasar
        )

        self.jenis_bahan = jenis_bahan

    def hitung_harga(self):
        return self.harga_dasar

    def tampilkan_info(self):
        return (
            f"{super().tampilkan_info()}\n"
            f"Jenis Bahan : {self.jenis_bahan}"
        )
