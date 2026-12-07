# services/menu_service.py

class MenuService:
    """Sumber data menu sementara; nanti dapat diganti repository SQLite."""

    KATEGORI = ["Seblak", "Topping", "Add Ons", "Drinks"]
    JENIS_KUAH = ["Berkuah", "Nyemek"]
    LEVEL_PEDAS = [1, 2, 3, 4, 5]

    def __init__(self):
        self.menus = [
            {"id": "SBL001", "nama": "Seblak Original", "deskripsi": "Kerupuk, makaroni, telur, dan kuah seblak khas.", "harga": 15000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "SBL002", "nama": "Seblak Nyemek", "deskripsi": "Seblak dengan kuah lebih kental dan gurih.", "harga": 18000, "kategori": "Seblak", "emoji": "🍜"},
            {"id": "SBL003", "nama": "Seblak Ceker", "deskripsi": "Seblak dengan ceker empuk dan bumbu pedas.", "harga": 20000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "TOP001", "nama": "Crab Stick", "deskripsi": "Crab stick pilihan.", "harga": 3000, "kategori": "Topping", "emoji": "🦀"},
            {"id": "TOP002", "nama": "Telur", "deskripsi": "Telur ayam.", "harga": 3000, "kategori": "Topping", "emoji": "🥚"},
            {"id": "TOP003", "nama": "Bakso", "deskripsi": "Bakso sapi.", "harga": 2000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "ADD001", "nama": "Dumpling Keju", "deskripsi": "Dumpling dengan isian keju.", "harga": 3000, "kategori": "Add Ons", "emoji": "🧀"},
            {"id": "ADD002", "nama": "Sosis", "deskripsi": "Sosis ayam.", "harga": 2000, "kategori": "Add Ons", "emoji": "🌭"},
            {"id": "DRK001", "nama": "Es Teh", "deskripsi": "Teh manis dingin.", "harga": 5000, "kategori": "Drinks", "emoji": "🧋"},
        ]

    def daftar_kategori(self):
        return list(self.KATEGORI)

    def jenis_kuah(self):
        return list(self.JENIS_KUAH)

    def level_pedas(self):
        return list(self.LEVEL_PEDAS)

    def semua_menu(self):
        return [dict(m) for m in self.menus]

    def berdasarkan_kategori(self, kategori):
        if not kategori or kategori == "Semua":
            return self.semua_menu()
        return [dict(m) for m in self.menus if m["kategori"] == kategori]

    def cari_menu(self, kata_kunci, kategori="Semua"):
        kata_kunci = (kata_kunci or "").lower().strip()
        hasil = self.berdasarkan_kategori(kategori)
        if not kata_kunci:
            return hasil
        return [
            m for m in hasil
            if kata_kunci in m["nama"].lower()
            or kata_kunci in m["deskripsi"].lower()
        ]

    def cari_by_id(self, id_menu):
        for m in self.menus:
            if m["id"] == id_menu:
                return dict(m)
        return None

    def daftar_topping(self):
        """Topping dan Add Ons yang bisa ditambahkan ke semangkuk seblak."""
        return [dict(m) for m in self.menus if m["kategori"] in ("Topping", "Add Ons")]

    def menu_favorit(self, jumlah=3):
        """Menu unggulan untuk bagian 'The crowd favorites'."""
        return [dict(m) for m in self.menus if m["kategori"] == "Seblak"][:jumlah]
