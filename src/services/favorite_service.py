# services/favorite_service.py

from models.favorit import Favorit


class FavoriteService:
    """Daftar menu favorit per pelanggan (memakai model Favorit)."""

    def __init__(self):
        self._favorit = {}

    def _milik(self, pelanggan):
        id_pelanggan = pelanggan.tampilkan_profil()["ID Pengguna"]
        if id_pelanggan not in self._favorit:
            self._favorit[id_pelanggan] = Favorit(f"FAV-{id_pelanggan}", pelanggan)
        return self._favorit[id_pelanggan]

    def daftar(self, pelanggan):
        return self._milik(pelanggan).tampilkan_favorit()

    def adalah_favorit(self, pelanggan, produk):
        return self._milik(pelanggan).cek_favorit(produk)

    def toggle(self, pelanggan, produk):
        """Tambah/hapus favorit. Mengembalikan True jika sekarang menjadi favorit."""
        favorit = self._milik(pelanggan)
        if favorit.cek_favorit(produk):
            favorit.hapus_favorit(produk)
            return False
        favorit.tambah_favorit(dict(produk))
        return True
