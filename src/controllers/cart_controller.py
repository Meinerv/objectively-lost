# controllers/cart_controller.py

class CartController:
    def __init__(self, cart_service):
        self.service = cart_service

    def tambah_menu(self, produk, jumlah=1, level=None, topping=None, jenis_kuah=None):
        self.service.tambah(produk, jumlah, level, topping, jenis_kuah)

    def items(self):
        return self.service.daftar_item()

    def hapus(self, index):
        self.service.hapus(index)

    def ubah_jumlah(self, index, jumlah):
        self.service.ubah_jumlah(index, jumlah)

    def harga_satuan(self, item):
        return self.service.harga_satuan(item)

    def subtotal(self, item):
        return self.service.subtotal_item(item)

    def total(self):
        return self.service.total()

    def jumlah_item(self):
        return self.service.jumlah_item()

    def kosongkan(self):
        self.service.kosongkan()
