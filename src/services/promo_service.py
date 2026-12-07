# services/promo_service.py

from datetime import date, timedelta

from models.promo import Promo


class PromoService:
    """Kode promo yang bisa dipakai pelanggan saat checkout."""

    def __init__(self):
        mulai = date.today() - timedelta(days=1)
        akhir = date.today() + timedelta(days=365)

        self._promo = {
            "SEBLAKIN10": Promo("SEBLAKIN10", "persentase", 10, mulai, akhir, 20000),
            "HEMAT5": Promo("HEMAT5", "nominal", 5000, mulai, akhir, 30000),
        }
        self._deskripsi = {
            "SEBLAKIN10": "Diskon 10% untuk belanja minimal Rp 20.000",
            "HEMAT5": "Potongan Rp 5.000 untuk belanja minimal Rp 30.000",
        }

    def daftar_promo(self):
        return [{"kode": k, "deskripsi": self._deskripsi[k]} for k in self._promo]

    def hitung(self, kode, subtotal):
        """Mengembalikan (valid, diskon, pesan)."""
        kode = (kode or "").strip().upper()
        if not kode:
            return False, 0, ""

        promo = self._promo.get(kode)
        if promo is None:
            return False, 0, "Kode promo tidak ditemukan."

        if not promo.validasi_promo(subtotal):
            return False, 0, f"Syarat promo belum terpenuhi. {self._deskripsi[kode]}."

        diskon = promo.hitung_diskon(subtotal)
        return True, diskon, f"Promo {kode} dipakai."
