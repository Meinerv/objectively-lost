from datetime import datetime


class Ulasan:
    def __init__(self, id_ulasan, pelanggan, pesanan,
                 rating, komentar):

        if pelanggan is None or pesanan is None:
            raise ValueError("Pelanggan dan pesanan harus tersedia.")

        self.id_ulasan = id_ulasan
        self.__pelanggan = pelanggan
        self.__pesanan = pesanan
        self.__rating = None
        self.komentar = komentar
        self.tanggal_ulasan = datetime.now()

        if not self.validasi_rating(rating):
            raise ValueError("Rating harus berupa angka 1 sampai 5.")

        if pesanan.status != "Selesai":
            raise ValueError("Ulasan hanya dapat diberikan setelah pesanan selesai.")

        self.__rating = rating

    def validasi_rating(self, rating):
        return (
            isinstance(rating, int)
            and not isinstance(rating, bool)
            and 1 <= rating <= 5
        )

    def simpan_ulasan(self):
        if self.__rating is None:
            return False

        if self.__pesanan.status != "Selesai":
            return False

        if not self.komentar.strip():
            return False

        return True

    def tampilkan_ulasan(self):
        return {
            "ID Ulasan": self.id_ulasan,
            "Nama Pelanggan": self.__pelanggan.tampilkan_profil()["Nama"],
            "Rating": self.__rating,
            "Komentar": self.komentar,
            "Tanggal Ulasan": self.tanggal_ulasan
        }

    def get_rating(self):
        return self.__rating
