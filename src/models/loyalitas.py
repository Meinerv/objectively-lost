from .pelanggan import Pelanggan


class Loyalitas:
    def __init__(self, id_loyalitas, pelanggan):
        if pelanggan is None:
            raise ValueError("Pelanggan tidak boleh kosong.")

        self.id_loyalitas = id_loyalitas
        self.__pelanggan = pelanggan
        self.__saldo_poin = 0
        self.__riwayat_poin = []

    def tambah_poin(self, jumlah_poin):
        if not isinstance(jumlah_poin, int) or jumlah_poin <= 0:
            return False

        self.__saldo_poin += jumlah_poin

        self.catat_riwayat_poin(
            "Penambahan",
            jumlah_poin
        )

        return True

    def tukar_poin(self, jumlah_poin):
        if not isinstance(jumlah_poin, int) or jumlah_poin <= 0:
            return False

        if jumlah_poin > self.__saldo_poin:
            return False

        self.__saldo_poin -= jumlah_poin

        self.catat_riwayat_poin(
            "Penukaran",
            jumlah_poin
        )

        return True

    def cek_saldo(self):
        return self.__saldo_poin

    def catat_riwayat_poin(self, jenis, jumlah_poin):
        riwayat = {
            "Jenis": jenis,
            "Jumlah Poin": jumlah_poin,
            "Saldo Akhir": self.__saldo_poin
        }

        self.__riwayat_poin.append(riwayat)

    def tampilkan_riwayat_poin(self):
        return self.__riwayat_poin.copy()