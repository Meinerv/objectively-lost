
from .pengguna import Pengguna


class Pelanggan(Pengguna):
    def __init__(self, id_pengguna, nama, email, password, alamat):
        super().__init__(id_pengguna, nama, email, password)

        self.__alamat = alamat
        self.__riwayat_pesanan = []

    def buat_pesanan(self, pesanan):
        if pesanan is None:
            return False

        self.__riwayat_pesanan.append(pesanan)
        return True

    def lihat_riwayat(self):
        return self.__riwayat_pesanan.copy()

    def lihat_favorit(self, favorit):
        return favorit.tampilkan_favorit()

    def lihat_poin(self, loyalitas):
        return loyalitas.cek_saldo()

    def berikan_ulasan(self, ulasan):
        if ulasan is None:
            return False

        return ulasan.simpan_ulasan()

    def ubah_alamat(self, alamat_baru):
        if not alamat_baru.strip():
            return False

        self.__alamat = alamat_baru
        return True

    def tampilkan_profil(self):
        profil = super().tampilkan_profil()

        profil["Alamat"] = self.__alamat

        return profil
