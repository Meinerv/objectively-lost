# services/review_service.py

from datetime import datetime


class ReviewService:
    """Ulasan pesanan. Satu pesanan hanya bisa diulas satu kali."""

    def __init__(self, order_service):
        self.order_service = order_service
        self._ulasan = {}

    def simpan(self, nomor, id_pelanggan, rating, komentar):
        order = self.order_service.cari(nomor)
        if order is None or order["id_pelanggan"] != id_pelanggan:
            return False, "Pesanan tidak ditemukan."
        if order["status"] != "Selesai":
            return False, "Ulasan hanya dapat diberikan setelah pesanan selesai."
        if nomor in self._ulasan:
            return False, "Pesanan ini sudah diulas."
        if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 5:
            return False, "Pilih rating 1 sampai 5 bintang."

        komentar = (komentar or "").strip()
        if not komentar:
            return False, "Komentar tidak boleh kosong."

        self._ulasan[nomor] = {
            "nomor": nomor,
            "rating": rating,
            "komentar": komentar,
            "waktu": datetime.now().strftime("%d/%m/%Y %H:%M"),
        }
        return True, "Terima kasih atas ulasanmu!"

    def ulasan_pesanan(self, nomor):
        return self._ulasan.get(nomor)

    def sudah_diulas(self, nomor):
        return nomor in self._ulasan
