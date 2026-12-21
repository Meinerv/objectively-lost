# services/customer_service.py

class CustomerService:
    """Akses data pelanggan yang sedang login."""

    def __init__(self, pelanggan):
        if pelanggan is None:
            raise ValueError("Pelanggan tidak boleh kosong.")
        self.pelanggan = pelanggan

    def _profil(self):
        return self.pelanggan.tampilkan_profil()

    def id_pelanggan(self):
        return self._profil().get("ID Pengguna", "")

    def nama_pelanggan(self):
        return self._profil().get("Nama", "Pelanggan")

    def email_pelanggan(self):
        return self.pelanggan.email

    def alamat_pelanggan(self):
        return self._profil().get("Alamat", "")

    def ubah_alamat(self, alamat_baru):
        return self.pelanggan.ubah_alamat(alamat_baru or "")
