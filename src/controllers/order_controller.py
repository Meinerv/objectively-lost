# controllers/order_controller.py

class OrderController:
    def __init__(self, order_service, cart_controller, customer_service,
                 promo_service, loyalty_service, payment_service,
                 review_service, receipt_service):
        self.service = order_service
        self.cart = cart_controller
        self.customer_service = customer_service
        self.promo_service = promo_service
        self.loyalty_service = loyalty_service
        self.payment_service = payment_service
        self.review_service = review_service
        self.receipt_service = receipt_service

    @property
    def _pelanggan(self):
        return self.customer_service.pelanggan

    @property
    def _id(self):
        return self.customer_service.id_pelanggan()

    # Checkout
    def hitung_ringkasan(self, kode_promo="", pakai_poin=False):
        subtotal = self.cart.total()

        promo_valid, diskon, pesan = self.promo_service.hitung(kode_promo, subtotal)
        sisa = subtotal - diskon

        poin = 0
        if pakai_poin:
            poin = self.loyalty_service.poin_maksimal(self._pelanggan, sisa)
        potongan = self.loyalty_service.nilai_rupiah(poin)

        return {
            "subtotal": subtotal,
            "kode_promo": kode_promo.strip().upper() if promo_valid else "",
            "promo_valid": promo_valid,
            "pesan_promo": pesan,
            "diskon_promo": diskon,
            "poin_dipakai": poin,
            "potongan_poin": potongan,
            "total": max(0, sisa - potongan),
            "saldo_poin": self.loyalty_service.saldo(self._pelanggan),
        }

    def checkout(self, tipe, alamat, pembayaran, kode_promo="",
                 pakai_poin=False, catatan=""):
        """Membuat pesanan dari keranjang. Melempar ValueError jika tidak valid."""
        items = self.cart.items()
        if not items:
            raise ValueError("Keranjang masih kosong.")
        if tipe == "Delivery" and not alamat.strip():
            raise ValueError("Masukkan alamat pengiriman.")

        ringkasan = self.hitung_ringkasan(kode_promo, pakai_poin)
        if kode_promo.strip() and not ringkasan["promo_valid"]:
            raise ValueError(ringkasan["pesan_promo"])

        if ringkasan["poin_dipakai"] > 0:
            if not self.loyalty_service.tukar(self._pelanggan, ringkasan["poin_dipakai"]):
                raise ValueError("Poin tidak mencukupi.")

        order = self.service.buat_pesanan(
            self._id, items, ringkasan, tipe, alamat.strip(), pembayaran,
            self.payment_service.status_awal(pembayaran), catatan.strip()
        )
        self.cart.kosongkan()
        return order

    # Pesanan
    def semua_pesanan(self):
        return self.service.semua_pesanan(self._id)

    def pesanan_aktif(self):
        return self.service.pesanan_aktif(self._id)

    def riwayat(self):
        return self.service.riwayat(self._id)

    def cari(self, nomor):
        order = self.service.cari(nomor)
        if order is not None and order["id_pelanggan"] == self._id:
            return order
        return None

    def status_berikutnya(self, nomor):
        return self.service.status_berikutnya(nomor)

    def ubah_status(self, nomor, status):
        """Dipakai staf / simulasi. Pesanan selesai memberi poin loyalitas."""
        order = self.cari(nomor)
        if order is None or not self.service.ubah_status(nomor, status):
            return False

        if status == "Selesai" and order["poin_diperoleh"] == 0:
            poin = self.loyalty_service.tambah_dari_pesanan(self._pelanggan, order["total"])
            self.service.catat_poin(nomor, poin)
        return True

    def majukan_status(self, nomor):
        """Simulasi: pindahkan pesanan ke status berikutnya."""
        berikutnya = self.service.status_berikutnya(nomor)
        if berikutnya is None:
            return False, "Pesanan sudah tidak bisa diproses lagi."
        self.ubah_status(nomor, berikutnya)
        return True, berikutnya

    def bisa_dibatalkan(self, order):
        return order["status"] == self.service.STATUS_URUT[0]

    def batalkan(self, nomor):
        order = self.cari(nomor)
        if order is None:
            return False, "Pesanan tidak ditemukan."
        if not self.service.batalkan(nomor):
            return False, "Pesanan sudah diproses dan tidak dapat dibatalkan."

        if order["poin_dipakai"] > 0:
            self.loyalty_service.kembalikan(self._pelanggan, order["poin_dipakai"])
        return True, "Pesanan dibatalkan."

    def reorder(self, order):
        for item in order["items"]:
            self.cart.tambah_menu(
                item["produk"], item["jumlah"], item["level"],
                item["topping"], item["jenis_kuah"]
            )

    # Ulasan & struk
    def ulasan(self, nomor):
        return self.review_service.ulasan_pesanan(nomor)

    def beri_ulasan(self, nomor, rating, komentar):
        return self.review_service.simpan(nomor, self._id, rating, komentar)

    def struk(self, order):
        return self.receipt_service.buat_struk(order, self.customer_service.nama_pelanggan())
