# services/receipt_service.py

from ml.gudang_service import hitung_diskon_items_order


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
            p = item["produk"]
            diskon_p = int(p.get("diskon_persen", 0) or 0)
            nama = f"{p['nama']} (-{diskon_p}%)" if diskon_p > 0 else p["nama"]
            harga_p = int(float(p.get("harga_diskon", p.get("harga", 0)) or 0))
            harga_t = sum(
                int(float(t.get("harga_diskon", t.get("harga", 0)) or 0))
                for t in item.get("topping", [])
            )
            satuan = harga_p + harga_t

            baris.append(f"{item['jumlah']}x {nama}")
            if item["level"] is not None:
                baris.append(f"   Level {item['level']} - {item['jenis_kuah']}")
            if item.get("topping"):
                teks_top = ", ".join(
                    f"{t['nama']} (-{t['diskon_persen']}%)"
                    if int(t.get("diskon_persen", 0) or 0) > 0
                    else t["nama"]
                    for t in item["topping"]
                )
                baris.append("   + " + teks_top)
            baris.append(_rupiah(satuan * item["jumlah"]).rjust(self.LEBAR))

        subtotal_asli, diskon_topping = hitung_diskon_items_order(order.get("items", []))
        baris.append(garis)
        if diskon_topping > 0:
            baris.append("Harga normal".ljust(18) + _rupiah(subtotal_asli).rjust(self.LEBAR - 18))
            baris.append(
                "Diskon topping".ljust(18)
                + ("-" + _rupiah(diskon_topping)).rjust(self.LEBAR - 18)
            )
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