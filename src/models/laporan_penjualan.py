
from datetime import datetime, date, timedelta


class LaporanPenjualan:
    def __init__(self, periode, daftar_transaksi=None):
        self.periode = periode
        self.__daftar_transaksi = daftar_transaksi or []
        self.__total_pendapatan = 0
        self.produk_terlaris = None

    def tambah_transaksi(self, transaksi):
        if transaksi is None:
            return False

        if transaksi not in self.__daftar_transaksi:
            self.__daftar_transaksi.append(transaksi)
            return True

        return False

    def hitung_pendapatan(self, tanggal_mulai=None, tanggal_selesai=None):
        total = 0

        for transaksi in self.__daftar_transaksi:
            if transaksi.get_status_pembayaran() != "Berhasil":
                continue

            tanggal = transaksi.tanggal_pembayaran

            if tanggal is None:
                continue

            tanggal_transaksi = tanggal.date() if isinstance(
                tanggal, datetime
            ) else tanggal

            if tanggal_mulai and tanggal_transaksi < tanggal_mulai:
                continue

            if tanggal_selesai and tanggal_transaksi > tanggal_selesai:
                continue

            total += transaksi.get_total_bayar()

        self.__total_pendapatan = total
        return total

    def hitung_penjualan_produk(self, tanggal_mulai=None, tanggal_selesai=None):
        penjualan = {}

        for transaksi in self.__daftar_transaksi:
            if transaksi.get_status_pembayaran() != "Berhasil":
                continue

            tanggal = transaksi.tanggal_pembayaran

            if tanggal is None:
                continue

            tanggal_transaksi = tanggal.date() if isinstance(
                tanggal, datetime
            ) else tanggal

            if tanggal_mulai and tanggal_transaksi < tanggal_mulai:
                continue

            if tanggal_selesai and tanggal_transaksi > tanggal_selesai:
                continue

            pesanan = transaksi._Transaksi__pesanan

            for item in pesanan._Pesanan__daftar_item:
                produk = item.get_produk()
                nama_produk = produk.nama

                jumlah = item.get_jumlah()

                penjualan[nama_produk] = (
                    penjualan.get(nama_produk, 0) + jumlah
                )

        return penjualan

    def cari_produk_terlaris(self, tanggal_mulai=None, tanggal_selesai=None):
        penjualan = self.hitung_penjualan_produk(
            tanggal_mulai,
            tanggal_selesai
        )

        if not penjualan:
            self.produk_terlaris = None
            return None

        nama_produk = max(penjualan, key=penjualan.get)

        self.produk_terlaris = {
            "Nama Produk": nama_produk,
            "Jumlah Terjual": penjualan[nama_produk]
        }

        return self.produk_terlaris

    def buat_laporan(self, periode=None):
        periode = periode or self.periode

        hari_ini = date.today()

        if periode == "harian":
            tanggal_mulai = hari_ini
            tanggal_selesai = hari_ini

        elif periode == "mingguan":
            tanggal_mulai = hari_ini - timedelta(days=hari_ini.weekday())
            tanggal_selesai = tanggal_mulai + timedelta(days=6)

        elif periode == "bulanan":
            tanggal_mulai = hari_ini.replace(day=1)

            if hari_ini.month == 12:
                tanggal_selesai = date(hari_ini.year, 12, 31)
            else:
                tanggal_selesai = (
                    hari_ini.replace(
                        month=hari_ini.month + 1,
                        day=1
                    ) - timedelta(days=1)
                )

        elif periode == "tahunan":
            tanggal_mulai = date(hari_ini.year, 1, 1)
            tanggal_selesai = date(hari_ini.year, 12, 31)

        else:
            return None

        total = self.hitung_pendapatan(
            tanggal_mulai,
            tanggal_selesai
        )

        penjualan = self.hitung_penjualan_produk(
            tanggal_mulai,
            tanggal_selesai
        )

        terlaris = self.cari_produk_terlaris(
            tanggal_mulai,
            tanggal_selesai
        )

        return {
            "Periode": periode.capitalize(),
            "Tanggal Mulai": tanggal_mulai,
            "Tanggal Selesai": tanggal_selesai,
            "Total Pendapatan": total,
            "Penjualan Produk": penjualan,
            "Produk Terlaris": terlaris
        }

    def get_total_pendapatan(self):
        return self.__total_pendapatan

    def get_daftar_transaksi(self):
        return self.__daftar_transaksi.copy()
