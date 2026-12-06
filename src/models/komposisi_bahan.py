from .produk import Produk
from .bahan_baku import BahanBaku


class KomposisiBahan:
    def __init__(self, produk, bahan_baku, jumlah_pemakaian):
        if produk is None or bahan_baku is None:
            raise ValueError("Produk dan bahan baku harus tersedia.")

        if jumlah_pemakaian <= 0:
            raise ValueError("Jumlah pemakaian harus lebih dari nol.")

        self.__produk = produk
        self.__bahan_baku = bahan_baku
        self.__jumlah_pemakaian = jumlah_pemakaian

    def hitung_kebutuhan(self, jumlah_produk):
        if jumlah_produk <= 0:
            return 0

        return self.__jumlah_pemakaian * jumlah_produk

    def gunakan_bahan(self, jumlah_produk):
        if jumlah_produk <= 0:
            return False

        kebutuhan = self.hitung_kebutuhan(jumlah_produk)

        # Mengurangi stok bahan baku
        return self.__bahan_baku.kurangi_stok(kebutuhan)

    def tampilkan_info(self):
        return {
            "Produk": self.__produk.tampilkan_info(),
            "Bahan Baku": self.__bahan_baku.nama_bahan,
            "Jumlah Pemakaian": self.__jumlah_pemakaian
        }