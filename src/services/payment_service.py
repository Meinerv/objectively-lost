# services/payment_service.py

class PaymentService:
    """Pembayaran simulasi (belum terhubung ke payment gateway)."""

    METODE = ["QRIS (Simulasi)", "Tunai"]

    def __init__(self, order_service):
        self.order_service = order_service

    def daftar_metode(self):
        return list(self.METODE)

    @staticmethod
    def metode_online(metode):
        return metode.startswith("QRIS")

    def status_awal(self, metode):
        return "Belum Dibayar" if self.metode_online(metode) else "Bayar di Tempat"

    @staticmethod
    def referensi(nomor):
        return f"SBLK-{nomor}"

    def konfirmasi(self, nomor):
        """Menandai pembayaran QRIS simulasi sebagai lunas."""
        order = self.order_service.cari(nomor)
        if order is None:
            return False, "Pesanan tidak ditemukan."
        if order["status"] == "Dibatalkan":
            return False, "Pesanan sudah dibatalkan."
        if order["status_bayar"] == "Lunas":
            return False, "Pesanan ini sudah dibayar."
        if not self.metode_online(order["pembayaran"]):
            return False, "Pesanan ini dibayar langsung di tempat."

        self.order_service.tandai_lunas(nomor)
        return True, "Pembayaran berhasil."
