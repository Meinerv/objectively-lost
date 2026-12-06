from datetime import date


class BahanBaku:
    def __init__(self, kode_bahan, nama_bahan, stok,
                 satuan, stok_minimum, tanggal_kedaluwarsa):

        if stok < 0:
            raise ValueError("Stok tidak boleh negatif.")

        if stok_minimum < 0:
            raise ValueError("Stok minimum tidak boleh negatif.")

        self.kode_bahan = kode_bahan
        self.nama_bahan = nama_bahan
        self.__stok = stok
        self.satuan = satuan
        self.__stok_minimum = stok_minimum
        self.tanggal_kedaluwarsa = tanggal_kedaluwarsa

    def tambah_stok(self, jumlah):
        if jumlah <= 0:
            return False

        self.__stok += jumlah
        return True

    def kurangi_stok(self, jumlah):
        if jumlah <= 0:
            return False

        if jumlah > self.__stok:
            return False

        self.__stok -= jumlah
        return True

    def cek_stok(self):
        return self.__stok

    def cek_kedaluwarsa(self):
        if self.tanggal_kedaluwarsa is None:
            return False

        return self.tanggal_kedaluwarsa < date.today()

    def cek_stok_minimum(self):
        return self.__stok <= self.__stok_minimum

    def tampilkan_info(self):
        return {
            "Kode Bahan": self.kode_bahan,
            "Nama Bahan": self.nama_bahan,
            "Stok": self.__stok,
            "Satuan": self.satuan,
            "Stok Minimum": self.__stok_minimum,
            "Tanggal Kedaluwarsa": self.tanggal_kedaluwarsa
        }
