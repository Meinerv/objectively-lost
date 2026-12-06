from .produk import Produk

class ItemPesanan:
    def __init__(self, produk, jumlah):
        if produk is None:
            raise ValueError("Produk tidak boleh kosong.")

        if not isinstance(jumlah, int) or jumlah <= 0:
            raise ValueError("Jumlah produk harus berupa bilangan bulat positif.")

        self.__produk = produk
        self.__jumlah = jumlah

        # Menyimpan harga produk saat item dibuat
        self.__harga_satuan = produk.hitung_harga()

    def hitung_subtotal(self):
        return self.__harga_satuan * self.__jumlah

    def ubah_jumlah(self, jumlah_baru):
        if not isinstance(jumlah_baru, int) or jumlah_baru <= 0:
            return False

        self.__jumlah = jumlah_baru
        return True

    def tampilkan_info(self):
        return {
            "Produk": self.__produk.tampilkan_info(),
            "Jumlah": self.__jumlah,
            "Harga Satuan": self.__harga_satuan,
            "Subtotal": self.hitung_subtotal()
        }

    def get_produk(self):
        return self.__produk

    def get_jumlah(self):
        return self.__jumlah

    def get_harga_satuan(self):
        return self.__harga_satuan