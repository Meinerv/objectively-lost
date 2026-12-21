# controllers/payment_controller.py

class PaymentController:
    def __init__(self, payment_service, order_service):
        self.service = payment_service
        self.order_service = order_service

    def metode(self):
        return self.service.daftar_metode()

    def pesanan(self, nomor):
        return self.order_service.cari(nomor)

    def perlu_bayar_online(self, order):
        return self.service.metode_online(order["pembayaran"])

    def referensi(self, order):
        return self.service.referensi(order["nomor"])

    def konfirmasi(self, nomor):
        return self.service.konfirmasi(nomor)
