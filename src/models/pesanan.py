from datetime import datetime


class Pesanan:
    STATUS_PESANAN = [
        "Menunggu Konfirmasi",
        "Diproses",
        "Sedang Dimasak",
        "Selesai",
        "Dibatalkan"
    ]

    def __init__(self, id_pesanan, pelanggan,
                 jenis_kuah="Berkuah", catatan=""):
        self.id_pesanan = id_pesanan
        self.pelanggan = pelanggan
        self.jenis_kuah = jenis_kuah
        self.catatan = catatan
        self.daftar_item = []
        self.status = "Menunggu Konfirmasi"
        self.tanggal_pesanan = datetime.now()
        self.promo = None

    def tambah_item(self, produk, jumlah=1):
        if produk is None or jumlah <= 0:
            return False

        self.daftar_item.append({
            "produk": produk,
            "jumlah": jumlah
        })
        return True

    def hapus_item(self, nomor_item):
        if nomor_item < 0 or nomor_item >= len(self.daftar_item):
            return False

        self.daftar_item.pop(nomor_item)
        return True

    def hitung_subtotal(self):
        total = 0

        for item in self.daftar_item:
            produk = item["produk"]
            jumlah = item["jumlah"]
            total += produk.hitung_harga() * jumlah

        return total

    def gunakan_promo(self, promo):
        if promo is None:
            return False

        if not promo.validasi_promo(self.hitung_subtotal()):
            return False

        self.promo = promo
        return True

    def hitung_total(self):
        subtotal = self.hitung_subtotal()

        if self.promo is None:
            return subtotal

        diskon = self.promo.hitung_diskon(subtotal)
        return max(0, subtotal - diskon)

    def ubah_status(self, status_baru):
        if status_baru not in self.STATUS_PESANAN:
            return False

        if self.status in ("Selesai", "Dibatalkan"):
            return False

        self.status = status_baru
        return True

    def batalkan_pesanan(self):
        if self.status != "Menunggu Konfirmasi":
            return False

        self.status = "Dibatalkan"
        return True
