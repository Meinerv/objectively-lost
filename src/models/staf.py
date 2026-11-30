
from .pengguna import Pengguna


class Staf(Pengguna):
    def __init__(self, id_pengguna, nama, email, password,
                 id_staf, jabatan):

        super().__init__(id_pengguna, nama, email, password)

        self.__id_staf = id_staf
        self.jabatan = jabatan

    def kelola_pesanan(self, daftar_pesanan):
        return daftar_pesanan.copy()

    def ubah_status_pesanan(self, pesanan, status_baru):
        if pesanan is None:
            return False

        return pesanan.ubah_status(status_baru)

    def kelola_menu(self, daftar_menu, produk, aksi):
        if aksi == "tambah":
            if produk in daftar_menu:
                return False

            daftar_menu.append(produk)
            return True

        elif aksi == "hapus":
            if produk not in daftar_menu:
                return False

            daftar_menu.remove(produk)
            return True

        return False

    def kelola_stok(self, bahan_baku, jumlah, aksi):
        if bahan_baku is None or jumlah <= 0:
            return False

        if aksi == "tambah":
            return bahan_baku.tambah_stok(jumlah)

        elif aksi == "kurangi":
            return bahan_baku.kurangi_stok(jumlah)

        return False

    def lihat_laporan(self, laporan, periode):
        if laporan is None:
            return None

        return laporan.buat_laporan(periode)

    def tampilkan_profil(self):
        profil = super().tampilkan_profil()

        profil["ID Staf"] = self.__id_staf
        profil["Jabatan"] = self.jabatan

        return profil
