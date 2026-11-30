from abc import ABC, abstractmethod


class Produk(ABC):
    def __init__(self, kode, nama, kategori, harga_dasar):
        if harga_dasar < 0:
            raise ValueError("Harga tidak boleh negatif")

        self.kode = kode
        self.nama = nama
        self.kategori = kategori
        self.harga_dasar = harga_dasar

    @abstractmethod
    def hitung_harga(self):
        pass

    @abstractmethod
    def tampilkan_info(self):
        pass
