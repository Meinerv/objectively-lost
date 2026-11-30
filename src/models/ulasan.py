class Ulasan:
    def __init__(self, id_ulasan, pelanggan, pesanan,
                 rating, komentar=""):
        self.id_ulasan = id_ulasan
        self.pelanggan = pelanggan
        self.pesanan = pesanan
        self.rating = rating
        self.komentar = komentar
        self.status = "Belum Disimpan"

    def simpan_ulasan(self):
        if not 1 <= self.rating <= 5:
            return False

        if self.pesanan.status != "Selesai":
            return False

        self.status = "Tersimpan"
        return True

    def tampilkan_info(self):
        return {
            "id_ulasan": self.id_ulasan,
            "nama_pelanggan": self.pelanggan.nama,
            "id_pesanan": self.pesanan.id_pesanan,
            "rating": self.rating,
            "komentar": self.komentar,
            "status": self.status
        }
