from datetime import date


class Promo:
    def __init__(self, kode_promo, jenis_diskon, nilai_diskon,
                 tanggal_mulai, tanggal_berakhir,
                 minimum_pembelian=0):

        if jenis_diskon not in ["persentase", "nominal"]:
            raise ValueError("Jenis diskon tidak valid")

        if nilai_diskon < 0 or minimum_pembelian < 0:
            raise ValueError("Nilai tidak boleh negatif")

        self.kode_promo = kode_promo
        self.jenis_diskon = jenis_diskon
        self.nilai_diskon = nilai_diskon
        self.tanggal_mulai = tanggal_mulai
        self.tanggal_berakhir = tanggal_berakhir
        self.minimum_pembelian = minimum_pembelian
        self.status_aktif = True

    def validasi_promo(self, total_pembelian):
        tanggal_sekarang = date.today()

        return (
            self.status_aktif
            and self.tanggal_mulai <= tanggal_sekarang
            and tanggal_sekarang <= self.tanggal_berakhir
            and total_pembelian >= self.minimum_pembelian
        )

    def hitung_diskon(self, total_pembelian):
        if not self.validasi_promo(total_pembelian):
            return 0

        if self.jenis_diskon == "persentase":
            diskon = total_pembelian * self.nilai_diskon / 100
        else:
            diskon = self.nilai_diskon

        return min(int(diskon), total_pembelian)

    def aktifkan_promo(self):
        self.status_aktif = True

    def nonaktifkan_promo(self):
        self.status_aktif = False
