from datetime import date


class BahanBaku:
    def __init__(self, id_bahan, nama_bahan, jumlah_stok,
                 satuan, tanggal_kedaluwarsa=None):
        if jumlah_stok < 0:
            raise ValueError("Stok tidak boleh negatif")

        self.id_bahan = id_bahan
        self.nama_bahan = nama_bahan
        self.jumlah_stok = jumlah_stok
        self.satuan = satuan
        self.tanggal_kedaluwarsa = tanggal_kedaluwarsa

    def tambah_stok(self, jumlah):
        if jumlah <= 0:
            return False

        self.jumlah_stok += jumlah
        return True

    def kurangi_stok(self, jumlah):
        if jumlah <= 0 or jumlah > self.jumlah_stok:
            return False

        self.jumlah_stok -= jumlah
        return True

    def cek_stok(self):
        return self.jumlah_stok

    def cek_kedaluwarsa(self):
        if self.tanggal_kedaluwarsa is None:
            return "Tanggal kedaluwarsa belum diatur"

        if self.tanggal_kedaluwarsa < date.today():
            return "Kedaluwarsa"

        return "Masih layak"

    def tampilkan_info(self):
        return {
            "id_bahan": self.id_bahan,
            "nama_bahan": self.nama_bahan,
            "jumlah_stok": self.jumlah_stok,
            "satuan": self.satuan,
            "kedaluwarsa": self.cek_kedaluwarsa()
        }
