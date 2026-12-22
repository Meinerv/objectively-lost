# services/cart_service.py


class CartService:
    def __init__(self):
        self.items = []

    @staticmethod
    def _normalisasi_harga(obj: dict) -> dict:
        """Mengunci harga_diskon ke field 'harga' untuk salinan keranjang tanpa double-discount."""
        salinan = dict(obj)
        harga_raw = int(float(salinan.get("harga", 0) or 0))
        harga_asli = max(int(float(salinan.get("harga_asli", harga_raw) or harga_raw)), harga_raw)
        diskon = int(salinan.get("diskon_persen", 0) or 0)
        sisa_hari = salinan.get("sisa_hari")
        masih_segar = (
            not bool(salinan.get("sudah_kadaluarsa", False))
            and sisa_hari is not None
            and int(sisa_hari) > 0
        )

        if diskon > 0 and masih_segar:
            if "harga_diskon" in salinan and int(float(salinan["harga_diskon"] or 0)) > 0:
                harga_diskon = min(int(float(salinan["harga_diskon"])), harga_asli)
            else:
                harga_diskon = int(round(harga_asli * (100 - diskon) / 100))
            salinan["harga_asli"] = harga_asli
            salinan["harga_diskon"] = harga_diskon
            salinan["harga"] = harga_diskon
            salinan["diskon_persen"] = diskon
            salinan["hemat_rp"] = max(0, harga_asli - harga_diskon)
        else:
            salinan["harga_asli"] = harga_asli
            salinan["harga_diskon"] = harga_asli
            salinan["harga"] = harga_asli
            salinan["diskon_persen"] = 0
            salinan["hemat_rp"] = 0
        return salinan

    @staticmethod
    def _kunci(produk_id, level, topping, jenis_kuah, diskon_produk=0):
        return (
            produk_id,
            level,
            int(diskon_produk),
            tuple(sorted((t["nama"], int(t.get("diskon_persen", 0))) for t in topping)),
            jenis_kuah,
        )

    def tambah(self, produk, jumlah=1, level=None, topping=None, jenis_kuah=None):
        if not produk:
            raise ValueError("Produk tidak boleh kosong.")
        if not isinstance(jumlah, int) or jumlah < 1:
            raise ValueError("Jumlah minimal 1.")

        produk_simpan = self._normalisasi_harga(produk)
        topping_simpan = [self._normalisasi_harga(t) for t in (topping or [])]

        # Item dengan konfigurasi & status diskon sama digabung.
        kunci_baru = self._kunci(
            produk_simpan["id"],
            level,
            topping_simpan,
            jenis_kuah,
            produk_simpan.get("diskon_persen", 0),
        )
        for existing in self.items:
            kunci = self._kunci(
                existing["produk"]["id"],
                existing["level"],
                existing["topping"],
                existing["jenis_kuah"],
                existing["produk"].get("diskon_persen", 0),
            )
            if kunci == kunci_baru:
                existing["jumlah"] += jumlah
                return

        self.items.append({
            "produk": produk_simpan,
            "jumlah": jumlah,
            "level": level,
            "topping": topping_simpan,
            "jenis_kuah": jenis_kuah,
        })

    def hapus(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def ubah_jumlah(self, index, jumlah):
        if 0 <= index < len(self.items) and jumlah >= 1:
            self.items[index]["jumlah"] = jumlah

    def harga_satuan(self, item):
        """Harga satu porsi setelah diskon termasuk topping."""
        p = item["produk"]
        harga_p = int(float(p.get("harga_diskon", p.get("harga", 0)) or 0))
        harga_t = sum(int(float(t.get("harga_diskon", t.get("harga", 0)) or 0)) for t in item["topping"])
        return harga_p + harga_t

    def harga_satuan_asli(self, item):
        """Harga normal satu porsi sebelum diskon topping."""
        p = item["produk"]
        p_akhir = int(float(p.get("harga_diskon", p.get("harga", 0)) or 0))
        harga_p = max(int(float(p.get("harga_asli", p_akhir) or p_akhir)), p_akhir)
        harga_t = 0
        for t in item["topping"]:
            t_akhir = int(float(t.get("harga_diskon", t.get("harga", 0)) or 0))
            harga_t += max(int(float(t.get("harga_asli", t_akhir) or t_akhir)), t_akhir)
        return harga_p + harga_t

    def subtotal_item(self, item):
        return self.harga_satuan(item) * item["jumlah"]

    def subtotal_item_asli(self, item):
        return self.harga_satuan_asli(item) * item["jumlah"]

    def hemat_item(self, item):
        return max(0, self.subtotal_item_asli(item) - self.subtotal_item(item))

    def total(self):
        return sum(self.subtotal_item(item) for item in self.items)

    def total_asli(self):
        return sum(self.subtotal_item_asli(item) for item in self.items)

    def total_hemat(self):
        return max(0, self.total_asli() - self.total())

    def jumlah_item(self):
        return sum(item["jumlah"] for item in self.items)

    def kosongkan(self):
        self.items.clear()

    def daftar_item(self):
        return self.items.copy()