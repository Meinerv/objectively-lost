import hashlib
import os
from datetime import datetime
from database.repository import AppsScriptRepository
from models.staf import Staf
from services.auth_service import AuthService


def _make_password_hash(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{dk.hex()}"


def seed_initial_data() -> None:
    """Mengisi akun khusus staf & katalog 20 menu beserta stok awal."""
    staf_repo = AppsScriptRepository("staf", pk_column="id_staf")
    produk_repo = AppsScriptRepository("produk", pk_column="id_produk")

    if not staf_repo.get_all():
        staf_admin = Staf(
            id_pengguna="USR-STF01",
            nama="Admin Seblakin",
            email="admin@seblakin.com",
            password="admin123",
            id_staf="STF001",
            jabatan="Kasir & Dapur",
        )
        staf_repo.insert({
            "id_staf": "STF001",
            "nama": "Admin Seblakin",
            "email": "admin@seblakin.com",
            "password_hash": AuthService._ekstrak_kredensial(staf_admin),
            "jabatan": "Kasir & Dapur",
            "created_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        })

    if not produk_repo.get_all():
        katalog_awal = [
            {"id_produk": "SBL001", "nama": "Seblak Original", "deskripsi": "Seblak dengan kuah kencur pedas khas yang dilengkapi kerupuk dan topping pilihan sesuai selera.", "harga": 10000, "kategori": "Seblak", "emoji": "🍲", "gambar": "SBL001.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "SBL002", "nama": "Seblak Seafood", "deskripsi": "Seblak berkuah gurih dengan aneka pilihan seafood seperti crab stick, udang, dan bakso ikan.", "harga": 15000, "kategori": "Seblak", "emoji": "🍜", "gambar": "SBL002.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "SBL003", "nama": "Seblak Komplit", "deskripsi": "Seblak dengan kombinasi berbagai topping seperti sosis, bakso, dumpling, makaroni, dan kerupuk.", "harga": 18000, "kategori": "Seblak", "emoji": "🍲", "gambar": "SBL003.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "SBL004", "nama": "Seblak Ceker", "deskripsi": "Seblak dengan ceker ayam empuk yang dimasak bersama kuah pedas gurih khas kencur.", "harga": 12000, "kategori": "Seblak", "emoji": "🍲", "gambar": "SBL004.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "SBL005", "nama": "Seblak Sosis Bakso", "deskripsi": "Kombinasi sosis dan bakso dengan kerupuk serta kuah pedas gurih khas seblak.", "harga": 15000, "kategori": "Seblak", "emoji": "🍲", "gambar": "SBL005.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "SBL006", "nama": "Seblak Prasmanan", "deskripsi": "Mangkuk dasar kuah seblak. Pilih sendiri semua isiannya.", "harga": 5000, "kategori": "Seblak", "emoji": "", "gambar": "SBL006.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP001", "nama": "Crab Stick", "deskripsi": "Crab stick pilihan.", "harga": 3000, "kategori": "Topping", "emoji": "🦀", "gambar": "TOP001.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP002", "nama": "Telur", "deskripsi": "Telur ayam.", "harga": 3000, "kategori": "Topping", "emoji": "🥚", "gambar": "TOP002.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP003", "nama": "Bakso", "deskripsi": "Bakso sapi.", "harga": 2000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP003.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP004", "nama": "Kerupuk", "deskripsi": "Kerupuk.", "harga": 1000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP004.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP005", "nama": "Mie", "deskripsi": "Mie kriting", "harga": 1000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP005.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP006", "nama": "Makroni", "deskripsi": "Makroni.", "harga": 1000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP006.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP007", "nama": "Ceker", "deskripsi": "Ceker.", "harga": 4000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP007.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP008", "nama": "Sosis", "deskripsi": "Sosis Ayam.", "harga": 2000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP008.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "TOP009", "nama": "Sayuran", "deskripsi": "Sayuran.", "harga": 2000, "kategori": "Topping", "emoji": "🥢", "gambar": "TOP009.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "ADD001", "nama": "Udang Keju", "deskripsi": "Udang tepung dengan isian keju.", "harga": 10000, "kategori": "Add Ons", "emoji": "🧀", "gambar": "ADD001.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "ADD002", "nama": "Dimsum Mentai", "deskripsi": "Dimsum ayam dengan saus mentai.", "harga": 15000, "kategori": "Add Ons", "emoji": "🌭", "gambar": "ADD002.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "DRK001", "nama": "Es Teh", "deskripsi": "Teh manis dingin.", "harga": 3000, "kategori": "Drinks", "emoji": "🧋", "gambar": "DRK001.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "DRK002", "nama": "Es Jeruk", "deskripsi": "Es jeruk manis dingin.", "harga": 5000, "kategori": "Drinks", "emoji": "🧋", "gambar": "DRK002.jpeg", "stok": 50, "tersedia": 1},
            {"id_produk": "DRK003", "nama": "Es Degan", "deskripsi": "Es degan menyegarkan.", "harga": 5000, "kategori": "Drinks", "emoji": "", "gambar": "DRK003.jpeg", "stok": 50, "tersedia": 1},
        ]
        produk_repo.bulk_insert(katalog_awal)

    # 2. Seed Katalog Produk sesuai aset gambar di src/assets/images/
    if not produk_repo.get_all():
        katalog_awal = [
            # Seblak Utama (SBL001 - SBL005)
            {"id_produk": "SBL001", "nama": "Seblak Original", "kategori": "Seblak", "harga": 12000, "gambar": "SBL001.jpeg", "tersedia": 1},
            {"id_produk": "SBL002", "nama": "Seblak Ceker Pedas", "kategori": "Seblak", "harga": 15000, "gambar": "SBL002.jpeg", "tersedia": 1},
            {"id_produk": "SBL003", "nama": "Seblak Tulang Rangu", "kategori": "Seblak", "harga": 17000, "gambar": "SBL003.jpeg", "tersedia": 1},
            {"id_produk": "SBL004", "nama": "Seblak Komplit Spesial", "kategori": "Seblak", "harga": 20000, "gambar": "SBL004.jpeg", "tersedia": 1},
            {"id_produk": "SBL005", "nama": "Seblak Seafood Kuah", "kategori": "Seblak", "harga": 22000, "gambar": "SBL005.jpeg", "tersedia": 1},
            # Topping (TOP001 - TOP009)
            {"id_produk": "TOP001", "nama": "Bakso Sapi", "kategori": "Topping", "harga": 3000, "gambar": "TOP001.jpeg", "tersedia": 1},
            {"id_produk": "TOP002", "nama": "Sosis Sapi", "kategori": "Topping", "harga": 3000, "gambar": "TOP002.jpeg", "tersedia": 1},
            {"id_produk": "TOP003", "nama": "Dumpling Keju", "kategori": "Topping", "harga": 4000, "gambar": "TOP003.jpeg", "tersedia": 1},
            {"id_produk": "TOP004", "nama": "Dumpling Ayam", "kategori": "Topping", "harga": 4000, "gambar": "TOP004.jpeg", "tersedia": 1},
            {"id_produk": "TOP005", "nama": "Chikuwa", "kategori": "Topping", "harga": 3500, "gambar": "TOP005.jpeg", "tersedia": 1},
            {"id_produk": "TOP006", "nama": "Crab Stick", "kategori": "Topping", "harga": 3500, "gambar": "TOP006.jpeg", "tersedia": 1},
            {"id_produk": "TOP007", "nama": "Cuanki Lidah", "kategori": "Topping", "harga": 2500, "gambar": "TOP007.jpeg", "tersedia": 1},
            {"id_produk": "TOP008", "nama": "Siomay Kering", "kategori": "Topping", "harga": 2500, "gambar": "TOP008.jpeg", "tersedia": 1},
            {"id_produk": "TOP009", "nama": "Telur Puyuh", "kategori": "Topping", "harga": 3000, "gambar": "TOP009.jpeg", "tersedia": 1},
            # Minuman (DRK001 - DRK002)
            {"id_produk": "DRK001", "nama": "Es Teh Manis", "kategori": "Minuman", "harga": 5000, "gambar": "DRK001.jpeg", "tersedia": 1},
            {"id_produk": "DRK002", "nama": "Es Jeruk Segar", "kategori": "Minuman", "harga": 6000, "gambar": "DRK002.jpeg", "tersedia": 1},
            # Add-on (ADD001 - ADD002)
            {"id_produk": "ADD001", "nama": "Ekstra Kerupuk Bawang", "kategori": "Addon", "harga": 2000, "gambar": "ADD001.jpeg", "tersedia": 1},
            {"id_produk": "ADD002", "nama": "Ekstra Sambal Mercon", "kategori": "Addon", "harga": 2000, "gambar": "ADD002.jpeg", "tersedia": 1},
        ]
        produk_repo.bulk_insert(katalog_awal)

def seed_bahan_dan_resep() -> None:
    """Mengisi master stok bahan baku dapur dan resep komposisi per produk."""
    bahan_repo = AppsScriptRepository("bahan_baku", pk_column="id_bahan")
    komposisi_repo = AppsScriptRepository("komposisi_bahan", pk_column="id_komposisi")

    if not bahan_repo.get_all():
        bahan_awal = [
            {"id_bahan": "BHN001", "nama_bahan": "Kerupuk Bawang Mentah", "stok": 5000, "satuan": "gram", "stok_minimum": 1000, "harga_satuan": 25},
            {"id_bahan": "BHN002", "nama_bahan": "Telur Ayam", "stok": 100, "satuan": "butir", "stok_minimum": 20, "harga_satuan": 2000},
            {"id_bahan": "BHN003", "nama_bahan": "Bumbu Kencur & Cabai", "stok": 3000, "satuan": "gram", "stok_minimum": 500, "harga_satuan": 40},
            {"id_bahan": "BHN004", "nama_bahan": "Sayur Sawi Hijau", "stok": 2000, "satuan": "gram", "stok_minimum": 400, "harga_satuan": 15},
            {"id_bahan": "BHN005", "nama_bahan": "Ceker Ayam", "stok": 60, "satuan": "pcs", "stok_minimum": 15, "harga_satuan": 1500},
            {"id_bahan": "BHN006", "nama_bahan": "Tulang Rangu Sapi", "stok": 2500, "satuan": "gram", "stok_minimum": 500, "harga_satuan": 65},
            {"id_bahan": "BHN007", "nama_bahan": "Bakso Sapi", "stok": 120, "satuan": "butir", "stok_minimum": 25, "harga_satuan": 1000},
            {"id_bahan": "BHN008", "nama_bahan": "Sosis Sapi", "stok": 80, "satuan": "pcs", "stok_minimum": 20, "harga_satuan": 1200},
            {"id_bahan": "BHN009", "nama_bahan": "Dumpling Keju", "stok": 80, "satuan": "pcs", "stok_minimum": 20, "harga_satuan": 1500},
            {"id_bahan": "BHN010", "nama_bahan": "Dumpling Ayam", "stok": 80, "satuan": "pcs", "stok_minimum": 20, "harga_satuan": 1500},
            {"id_bahan": "BHN011", "nama_bahan": "Chikuwa", "stok": 80, "satuan": "pcs", "stok_minimum": 20, "harga_satuan": 1300},
            {"id_bahan": "BHN012", "nama_bahan": "Crab Stick", "stok": 80, "satuan": "pcs", "stok_minimum": 20, "harga_satuan": 1300},
            {"id_bahan": "BHN013", "nama_bahan": "Cuanki Lidah", "stok": 100, "satuan": "pcs", "stok_minimum": 25, "harga_satuan": 800},
            {"id_bahan": "BHN014", "nama_bahan": "Siomay Kering", "stok": 150, "satuan": "pcs", "stok_minimum": 30, "harga_satuan": 500},
            {"id_bahan": "BHN015", "nama_bahan": "Telur Puyuh", "stok": 120, "satuan": "butir", "stok_minimum": 30, "harga_satuan": 600},
            {"id_bahan": "BHN016", "nama_bahan": "Teh & Gula Cair", "stok": 5000, "satuan": "ml", "stok_minimum": 1000, "harga_satuan": 10},
            {"id_bahan": "BHN017", "nama_bahan": "Jeruk Peras", "stok": 60, "satuan": "buah", "stok_minimum": 15, "harga_satuan": 1500},
        ]
        bahan_repo.bulk_insert(bahan_awal)

    if not komposisi_repo.get_all():
        resep_awal = [
            # Seblak Original (SBL001)
            {"id_komposisi": "KMP001", "id_produk": "SBL001", "id_bahan": "BHN001", "jumlah_pakai": 50},
            {"id_komposisi": "KMP002", "id_produk": "SBL001", "id_bahan": "BHN002", "jumlah_pakai": 1},
            {"id_komposisi": "KMP003", "id_produk": "SBL001", "id_bahan": "BHN003", "jumlah_pakai": 30},
            {"id_komposisi": "KMP004", "id_produk": "SBL001", "id_bahan": "BHN004", "jumlah_pakai": 25},
            # Seblak Ceker Pedas (SBL002)
            {"id_komposisi": "KMP005", "id_produk": "SBL002", "id_bahan": "BHN001", "jumlah_pakai": 50},
            {"id_komposisi": "KMP006", "id_produk": "SBL002", "id_bahan": "BHN002", "jumlah_pakai": 1},
            {"id_komposisi": "KMP007", "id_produk": "SBL002", "id_bahan": "BHN003", "jumlah_pakai": 40},
            {"id_komposisi": "KMP008", "id_produk": "SBL002", "id_bahan": "BHN005", "jumlah_pakai": 3},
            # Seblak Tulang Rangu (SBL003)
            {"id_komposisi": "KMP009", "id_produk": "SBL003", "id_bahan": "BHN001", "jumlah_pakai": 50},
            {"id_komposisi": "KMP010", "id_produk": "SBL003", "id_bahan": "BHN002", "jumlah_pakai": 1},
            {"id_komposisi": "KMP011", "id_produk": "SBL003", "id_bahan": "BHN003", "jumlah_pakai": 35},
            {"id_komposisi": "KMP012", "id_produk": "SBL003", "id_bahan": "BHN006", "jumlah_pakai": 60},
            # Seblak Komplit Spesial (SBL004)
            {"id_komposisi": "KMP013", "id_produk": "SBL004", "id_bahan": "BHN001", "jumlah_pakai": 50},
            {"id_komposisi": "KMP014", "id_produk": "SBL004", "id_bahan": "BHN002", "jumlah_pakai": 1},
            {"id_komposisi": "KMP015", "id_produk": "SBL004", "id_bahan": "BHN003", "jumlah_pakai": 35},
            {"id_komposisi": "KMP016", "id_produk": "SBL004", "id_bahan": "BHN007", "jumlah_pakai": 2},
            {"id_komposisi": "KMP017", "id_produk": "SBL004", "id_bahan": "BHN008", "jumlah_pakai": 1},
            # Seblak Seafood Kuah (SBL005)
            {"id_komposisi": "KMP018", "id_produk": "SBL005", "id_bahan": "BHN001", "jumlah_pakai": 50},
            {"id_komposisi": "KMP019", "id_produk": "SBL005", "id_bahan": "BHN003", "jumlah_pakai": 35},
            {"id_komposisi": "KMP020", "id_produk": "SBL005", "id_bahan": "BHN011", "jumlah_pakai": 2},
            {"id_komposisi": "KMP021", "id_produk": "SBL005", "id_bahan": "BHN012", "jumlah_pakai": 2},
            # Topping Satuan (TOP001 - TOP009)
            {"id_komposisi": "KMP022", "id_produk": "TOP001", "id_bahan": "BHN007", "jumlah_pakai": 2},
            {"id_komposisi": "KMP023", "id_produk": "TOP002", "id_bahan": "BHN008", "jumlah_pakai": 1},
            {"id_komposisi": "KMP024", "id_produk": "TOP003", "id_bahan": "BHN009", "jumlah_pakai": 2},
            {"id_komposisi": "KMP025", "id_produk": "TOP004", "id_bahan": "BHN010", "jumlah_pakai": 2},
            {"id_komposisi": "KMP026", "id_produk": "TOP005", "id_bahan": "BHN011", "jumlah_pakai": 2},
            {"id_komposisi": "KMP027", "id_produk": "TOP006", "id_bahan": "BHN012", "jumlah_pakai": 2},
            {"id_komposisi": "KMP028", "id_produk": "TOP007", "id_bahan": "BHN013", "jumlah_pakai": 2},
            {"id_komposisi": "KMP029", "id_produk": "TOP008", "id_bahan": "BHN014", "jumlah_pakai": 3},
            {"id_komposisi": "KMP030", "id_produk": "TOP009", "id_bahan": "BHN015", "jumlah_pakai": 3},
            # Minuman & Addon
            {"id_komposisi": "KMP031", "id_produk": "DRK001", "id_bahan": "BHN016", "jumlah_pakai": 250},
            {"id_komposisi": "KMP032", "id_produk": "DRK002", "id_bahan": "BHN017", "jumlah_pakai": 2},
            {"id_komposisi": "KMP033", "id_produk": "ADD001", "id_bahan": "BHN001", "jumlah_pakai": 30},
            {"id_komposisi": "KMP034", "id_produk": "ADD002", "id_bahan": "BHN003", "jumlah_pakai": 20},
        ]
        komposisi_repo.bulk_insert(resep_awal)