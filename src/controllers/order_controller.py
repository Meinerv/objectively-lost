# controllers/order_controller.py

from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    lengkapi_satu_menu_diskon,
)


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
        subtotal_asli = self.cart.total_asli()
        diskon_topping = self.cart.total_hemat()

        promo_valid, diskon, pesan = self.promo_service.hitung(kode_promo, subtotal)
        sisa = subtotal - diskon

        poin = 0
        if pakai_poin:
            poin = self.loyalty_service.poin_maksimal(self._pelanggan, sisa)
        potongan = self.loyalty_service.nilai_rupiah(poin)

        return {
            "subtotal_asli": subtotal_asli,
            "diskon_topping": diskon_topping,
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
        """Memasukkan ulang item ke keranjang dengan harga diskon segar terbaru (bukan diskon basi)."""
        daftar_diskon = ambil_topping_diskon_tercache() if cache_diskon_tersedia() else []

        for item in order["items"]:
            p_raw = dict(item["produk"])
            harga_asli_p = int(float(p_raw.get("harga_asli", p_raw.get("harga", 0)) or 0))
            p_raw["harga"] = harga_asli_p
            p_raw["harga_asli"] = harga_asli_p
            for k in ("harga_diskon", "diskon_persen", "hemat_rp", "sisa_hari", "stok_diskon"):
                p_raw.pop(k, None)
            p_baru = lengkapi_satu_menu_diskon(p_raw, daftar_diskon)

            toppings_baru = []
            for t in (item.get("topping") or []):
                t_raw = dict(t)
                qty_t = max(1, int(t_raw.get("qty", 1) or 1))
                total_asli_t = int(float(t_raw.get("harga_asli", t_raw.get("harga", 0)) or 0))
                unit_asli_t = int(round(total_asli_t / qty_t))
                dasar = {
                    "id": t_raw.get("id", ""),
                    "nama": t_raw.get("nama_dasar", t_raw.get("nama", "")),
                    "kategori": "Topping",
                    "harga": unit_asli_t,
                    "harga_asli": unit_asli_t,
                }
                hasil_t = lengkapi_satu_menu_diskon(dasar, daftar_diskon)
                diskon_t = int(hasil_t.get("diskon_persen", 0) or 0)
                if diskon_t > 0:
                    toppings_baru.append({
                        "id": hasil_t.get("id", ""),
                        "nama": t_raw.get("nama", hasil_t["nama"]),
                        "nama_dasar": hasil_t["nama"],
                        "qty": qty_t,
                        "harga": hasil_t["harga_diskon"] * qty_t,
                        "harga_asli": unit_asli_t * qty_t,
                        "harga_diskon": hasil_t["harga_diskon"] * qty_t,
                        "diskon_persen": diskon_t,
                        "hemat_rp": (unit_asli_t - hasil_t["harga_diskon"]) * qty_t,
                        "sisa_hari": hasil_t["sisa_hari"],
                    })
                else:
                    toppings_baru.append({
                        "id": hasil_t.get("id", ""),
                        "nama": t_raw.get("nama", hasil_t["nama"]),
                        "nama_dasar": hasil_t["nama"],
                        "qty": qty_t,
                        "harga": unit_asli_t * qty_t,
                        "harga_asli": unit_asli_t * qty_t,
                        "harga_diskon": unit_asli_t * qty_t,
                        "diskon_persen": 0,
                        "hemat_rp": 0,
                    })

            self.cart.tambah_menu(
                p_baru, item["jumlah"], item["level"], toppings_baru, item["jenis_kuah"]
            )

    # Ulasan & struk
    def ulasan(self, nomor):
        return self.review_service.ulasan_pesanan(nomor)

    def beri_ulasan(self, nomor, rating, komentar):
        return self.review_service.simpan(nomor, self._id, rating, komentar)

    def struk(self, order):
        return self.receipt_service.buat_struk(order, self.customer_service.nama_pelanggan())