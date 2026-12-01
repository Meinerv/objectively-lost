from .pelanggan import Pelanggan
from .produk import Produk


class Favorit:
    def __init__(self, id_favorit, pelanggan):
        if pelanggan is None:
            raise ValueError("Pelanggan tidak boleh kosong.")

        self.id_favorit = id_favorit
        self.__pelanggan = pelanggan
        self.__daftar_produk = []

    def tambah_favorit(self, produk):
        if produk is None:
            return False

        if produk in self.__daftar_produk:
            return False

        self.__daftar_produk.append(produk)
        return True

    def hapus_favorit(self, produk):
        if produk not in self.__daftar_produk:
            return False

        self.__daftar_produk.remove(produk)
        return True

    def cek_favorit(self, produk):
        return produk in self.__daftar_produk

    def tampilkan_favorit(self):
        return self.__daftar_produk.copy()