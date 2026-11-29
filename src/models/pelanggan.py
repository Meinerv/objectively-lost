
class Pelanggan:
    def __init__(self, id_pelanggan, nama, email):
        self.id_pelanggan = id_pelanggan
        self.nama = nama
        self.email = email
        self.poin = 0

    def tambah_poin(self, jumlah):
        if jumlah > 0:
            self.poin += jumlah

    def tukar_poin(self, jumlah):
        if jumlah <= 0:
            return False

        if self.poin >= jumlah:
            self.poin -= jumlah
            return True

        return False

    def tampilkan_info(self):
        return (
            f"ID Pelanggan : {self.id_pelanggan}\n"
            f"Nama         : {self.nama}\n"
            f"Email        : {self.email}\n"
            f"Poin         : {self.poin}"
        )
