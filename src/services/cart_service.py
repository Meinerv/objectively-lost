# services/cart_service.py

class CartService:
    def __init__(self):
        self.items = []

    @staticmethod
    def _kunci(produk_id, level, topping, jenis_kuah):
        return (produk_id, level, tuple(sorted(t["nama"] for t in topping)), jenis_kuah)

    def tambah(self, produk, jumlah=1, level=None, topping=None, jenis_kuah=None):
        if not produk:
            raise ValueError("Produk tidak boleh kosong.")
        if not isinstance(jumlah, int) or jumlah < 1:
            raise ValueError("Jumlah minimal 1.")

        topping = [dict(t) for t in (topping or [])]

        # Item dengan konfigurasi sama digabung.
        kunci_baru = self._kunci(produk["id"], level, topping, jenis_kuah)
        for existing in self.items:
            kunci = self._kunci(existing["produk"]["id"], existing["level"],
                                existing["topping"], existing["jenis_kuah"])
            if kunci == kunci_baru:
                existing["jumlah"] += jumlah
                return

        self.items.append({
            "produk": dict(produk),
            "jumlah": jumlah,
            "level": level,
            "topping": topping,
            "jenis_kuah": jenis_kuah,
        })

    def hapus(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def ubah_jumlah(self, index, jumlah):
        if 0 <= index < len(self.items) and jumlah >= 1:
            self.items[index]["jumlah"] = jumlah

    def harga_satuan(self, item):
        """Harga satu porsi termasuk topping."""
        return item["produk"]["harga"] + sum(t["harga"] for t in item["topping"])

    def subtotal_item(self, item):
        return self.harga_satuan(item) * item["jumlah"]

    def total(self):
        return sum(self.subtotal_item(item) for item in self.items)

    def jumlah_item(self):
        return sum(item["jumlah"] for item in self.items)

    def kosongkan(self):
        self.items.clear()

    def daftar_item(self):
        return self.items.copy()
