# services/menu_service.py

class MenuService:
    """Sumber data menu sementara; nanti dapat diganti repository SQLite."""

    KATEGORI = ["Seblak", "Topping", "Add Ons", "Drinks"]
    JENIS_KUAH = ["Berkuah", "Nyemek"]
    LEVEL_PEDAS = [1, 2, 3, 4, 5]
    ID_CUSTOM = "SBL004"

    # Bahan yang bisa dipilih sendiri pada "Seblak Custom".
    BAHAN_CUSTOM = [
        {"nama": "Kerupuk", "harga": 2000},
        {"nama": "Makaroni", "harga": 2000},
        {"nama": "Mie", "harga": 3000},
        {"nama": "Bihun", "harga": 3000},
        {"nama": "Sawi", "harga": 1000},
        {"nama": "Jamur", "harga": 3000},
        {"nama": "Tahu", "harga": 2000},
        {"nama": "Telur", "harga": 3000},
        {"nama": "Bakso", "harga": 2000},
        {"nama": "Sosis", "harga": 2000},
        {"nama": "Crab Stick", "harga": 3000},
        {"nama": "Dumpling Keju", "harga": 3000},
        {"nama": "Otak-otak", "harga": 3000},
        {"nama": "Ceker", "harga": 5000},
        {"nama": "Kikil", "harga": 5000},
    ]

    def __init__(self):
        self.menus = [
            {"id": "SBL001", "nama": "Seblak Original", "deskripsi": "Seblak dengan kuah kencur pedas khas yang dilengkapi kerupuk dan topping pilihan sesuai selera.", "harga": 10000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "SBL002", "nama": "Seblak Seafood", "deskripsi": "Seblak berkuah gurih dengan aneka pilihan seafood seperti crab stick, udang, dan bakso ikan.", "harga": 15000, "kategori": "Seblak", "emoji": "🍜"},
            {"id": "SBL003", "nama": "Seblak Komplit", "deskripsi": "Seblak dengan kombinasi berbagai topping seperti sosis, bakso, dumpling, makaroni, dan kerupuk.", "harga": 18000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "SBL004", "nama": "Seblak Ceker", "deskripsi": "Seblak dengan ceker ayam empuk yang dimasak bersama kuah pedas gurih khas kencur.", "harga": 12000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "SBL005", "nama": "Seblak Sosis Bakso", "deskripsi": "Kombinasi sosis dan bakso dengan kerupuk serta kuah pedas gurih khas seblak.", "harga": 15000, "kategori": "Seblak", "emoji": "🍲"},
            {"id": "SBL006", "nama": "Seblak Prasmanan", "deskripsi": "Mangkuk dasar kuah seblak. Pilih sendiri semua isiannya.", "harga": 5000, "kategori": "Seblak", "emoji": ""},
            {"id": "TOP001", "nama": "Crab Stick", "deskripsi": "Crab stick pilihan.", "harga": 3000, "kategori": "Topping", "emoji": "🦀"},
            {"id": "TOP002", "nama": "Telur", "deskripsi": "Telur ayam.", "harga": 3000, "kategori": "Topping", "emoji": "🥚"},
            {"id": "TOP003", "nama": "Bakso", "deskripsi": "Bakso sapi.", "harga": 2000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP004", "nama": "Kerupuk", "deskripsi": "Kerupuk.", "harga": 1000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP005", "nama": "Mie", "deskripsi": "Mie kriting", "harga": 1000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP006", "nama": "Makroni", "deskripsi": "Makroni.", "harga": 1000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP007", "nama": "Ceker", "deskripsi": "Ceker.", "harga": 4000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP008", "nama": "Sosis", "deskripsi": "Sosis Ayam.", "harga": 2000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "TOP009", "nama": "Sayuran", "deskripsi": "Sayuran.", "harga": 2000, "kategori": "Topping", "emoji": "🥢"},
            {"id": "ADD001", "nama": "Udang Keju", "deskripsi": "Udang tepung dengan isian keju.", "harga": 10000, "kategori": "Add Ons", "emoji": "🧀"},
            {"id": "ADD002", "nama": "Dimsum Mentai", "deskripsi": "Dimsum ayam dengan saus mentai.", "harga": 15000, "kategori": "Add Ons", "emoji": "🌭"},
            {"id": "DRK001", "nama": "Es Teh", "deskripsi": "Teh manis dingin.", "harga": 3000, "kategori": "Drinks", "emoji": "🧋"},
            {"id": "DRK002", "nama": "Es Jeruk", "deskripsi": "Es jeruk manis dingin.", "harga": 5000, "kategori": "Drinks", "emoji": "🧋"},
            {"id": "DRK003", "nama": "Es Degan", "deskripsi": "Es degan menyegarkan.", "harga": 5000, "kategori": "Drinks", "emoji": ""},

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

    def bahan_custom(self):
        """Bahan yang bisa dipilih sendiri pada Seblak Custom."""
        return [dict(b) for b in self.BAHAN_CUSTOM]

    def daftar_topping(self):
        """Topping dan Add Ons yang bisa ditambahkan ke semangkuk seblak."""
        return [dict(m) for m in self.menus if m["kategori"] in ("Topping", "Add Ons")]

    def menu_favorit(self, jumlah=3):
        """Menu unggulan untuk bagian 'The crowd favorites'."""
        return [dict(m) for m in self.menus if m["kategori"] == "Seblak"][:jumlah]