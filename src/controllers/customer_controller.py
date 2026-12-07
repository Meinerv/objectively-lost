# controllers/customer_controller.py

class CustomerController:
    """Profil, favorit, dan poin loyalitas pelanggan yang sedang login."""

    def __init__(self, customer_service, favorite_service, loyalty_service):
        self.customer_service = customer_service
        self.favorite_service = favorite_service
        self.loyalty_service = loyalty_service

    @property
    def _pelanggan(self):
        return self.customer_service.pelanggan

    # Profil
    def nama(self):
        return self.customer_service.nama_pelanggan()

    def email(self):
        return self.customer_service.email_pelanggan()

    def alamat(self):
        return self.customer_service.alamat_pelanggan()

    def ubah_alamat(self, alamat_baru):
        if not (alamat_baru or "").strip():
            return False, "Alamat tidak boleh kosong."
        self.customer_service.ubah_alamat(alamat_baru.strip())
        return True, "Alamat berhasil diperbarui."

    # Favorit
    def daftar_favorit(self):
        return self.favorite_service.daftar(self._pelanggan)

    def adalah_favorit(self, produk):
        return self.favorite_service.adalah_favorit(self._pelanggan, produk)

    def toggle_favorit(self, produk):
        return self.favorite_service.toggle(self._pelanggan, produk)

    # Loyalitas
    def saldo_poin(self):
        return self.loyalty_service.saldo(self._pelanggan)

    def riwayat_poin(self):
        return self.loyalty_service.riwayat(self._pelanggan)

    def info_tier(self):
        return self.loyalty_service.info_tier(self._pelanggan)

    def nilai_poin(self, poin):
        return self.loyalty_service.nilai_rupiah(poin)

    @property
    def rupiah_per_poin(self):
        return self.loyalty_service.RUPIAH_PER_POIN

    @property
    def nilai_satu_poin(self):
        return self.loyalty_service.NILAI_POIN
