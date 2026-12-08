# controllers/menu_controller.py

class MenuController:
    def __init__(self, menu_service):
        self.service = menu_service

    def kategori(self):
        return self.service.daftar_kategori()

    def menu(self, kategori="Semua", keyword=""):
        return self.service.cari_menu(keyword, kategori)

    def detail(self, id_menu):
        return self.service.cari_by_id(id_menu)

    def menu_favorit(self, jumlah=3):
        return self.service.menu_favorit(jumlah)

    def daftar_topping(self):
        return self.service.daftar_topping()

    def jenis_kuah(self):
        return self.service.jenis_kuah()

    def level_pedas(self):
        return self.service.level_pedas()

    def bahan_custom(self):
        return self.service.bahan_custom()

    def adalah_custom(self, produk):
        return produk["id"] == self.service.ID_CUSTOM

    @staticmethod
    def butuh_kustomisasi(produk):
        """Hanya menu Seblak yang punya level pedas, kuah, dan topping."""
        return produk["kategori"] == "Seblak"