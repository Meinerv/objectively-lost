# services/receipt_service.py

def _rupiah(nilai):
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


class ReceiptService:
    """Membuat struk pesanan dalam bentuk teks."""

    LEBAR = 38

    def buat_struk(self, order, nama_pelanggan=""):
        garis = "-" * self.LEBAR
        baris = [
            "SEBLAKIN".center(self.LEBAR),
            "Food Court Ketintang".center(self.LEBAR),
            garis,
            f"Pesanan  : #{order['nomor']}",
            f"Waktu    : {order['waktu']}",
        ]
        if nama_pelanggan:
            baris.append(f"Pelanggan: {nama_pelanggan}")
        baris += [
            f"Tipe     : {order['tipe']}",
            f"Bayar    : {order['pembayaran']} ({order['status_bayar']})",
            garis,
        ]

        for item in order["items"]:
            nama = item["produk"]["nama"]
            satuan = item["produk"]["harga"] + sum(t["harga"] for t in item["topping"])
            baris.append(f"{item['jumlah']}x {nama}")
            if item["level"] is not None:
                baris.append(f"   Level {item['level']} - {item['jenis_kuah']}")
            if item["topping"]:
                baris.append("   + " + ", ".join(t["nama"] for t in item["topping"]))
            baris.append(_rupiah(satuan * item["jumlah"]).rjust(self.LEBAR))

        baris.append(garis)
        baris.append("Subtotal".ljust(18) + _rupiah(order["subtotal"]).rjust(self.LEBAR - 18))
        if order["diskon_promo"]:
            kiri = f"Promo {order['kode_promo']}"
            baris.append(kiri.ljust(18) + ("-" + _rupiah(order["diskon_promo"])).rjust(self.LEBAR - 18))
        if order["potongan_poin"]:
            kiri = f"Poin ({order['poin_dipakai']})"
            baris.append(kiri.ljust(18) + ("-" + _rupiah(order["potongan_poin"])).rjust(self.LEBAR - 18))
        baris.append("TOTAL".ljust(18) + _rupiah(order["total"]).rjust(self.LEBAR - 18))
        baris.append(garis)
        baris.append("Terima kasih, selamat menikmati!".center(self.LEBAR))
        return "\n".join(baris)
# services/receipt_service.py

def _rupiah(nilai):
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


class ReceiptService:
    """Membuat struk pesanan dalam bentuk teks."""

    LEBAR = 38

    def buat_struk(self, order, nama_pelanggan=""):
        garis = "-" * self.LEBAR
        baris = [
            "SEBLAKIN".center(self.LEBAR),
            "Food Court Ketintang".center(self.LEBAR),
            garis,
            f"Pesanan  : #{order['nomor']}",
            f"Waktu    : {order['waktu']}",
        ]
        if nama_pelanggan:
            baris.append(f"Pelanggan: {nama_pelanggan}")
        baris += [
            f"Tipe     : {order['tipe']}",
            f"Bayar    : {order['pembayaran']} ({order['status_bayar']})",
            garis,
        ]

        for item in order["items"]:
            nama = item["produk"]["nama"]
            satuan = item["produk"]["harga"] + sum(t["harga"] for t in item["topping"])
            baris.append(f"{item['jumlah']}x {nama}")
            if item["level"] is not None:
                baris.append(f"   Level {item['level']} - {item['jenis_kuah']}")
            if item["topping"]:
                baris.append("   + " + ", ".join(t["nama"] for t in item["topping"]))
            baris.append(_rupiah(satuan * item["jumlah"]).rjust(self.LEBAR))

        baris.append(garis)
        baris.append("Subtotal".ljust(18) + _rupiah(order["subtotal"]).rjust(self.LEBAR - 18))
        if order["diskon_promo"]:
            kiri = f"Promo {order['kode_promo']}"
            baris.append(kiri.ljust(18) + ("-" + _rupiah(order["diskon_promo"])).rjust(self.LEBAR - 18))
        if order["potongan_poin"]:
            kiri = f"Poin ({order['poin_dipakai']})"
            baris.append(kiri.ljust(18) + ("-" + _rupiah(order["potongan_poin"])).rjust(self.LEBAR - 18))
        baris.append("TOTAL".ljust(18) + _rupiah(order["total"]).rjust(self.LEBAR - 18))
        baris.append(garis)
        baris.append("Terima kasih, selamat menikmati!".center(self.LEBAR))
        return "\n".join(baris)
