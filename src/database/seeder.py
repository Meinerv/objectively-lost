import hashlib
import os
from datetime import datetime
from database.repository import AppsScriptRepository


def _make_password_hash(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{dk.hex()}"


def seed_initial_data() -> None:
    """Mengisi akun staf/pelanggan bawaan & katalog awal jika sheet masih kosong."""
    pengguna_repo = AppsScriptRepository("pengguna", pk_column="id_pengguna")
    staf_repo = AppsScriptRepository("staf", pk_column="id_staf")
    pelanggan_repo = AppsScriptRepository("pelanggan", pk_column="id_pelanggan")
    produk_repo = AppsScriptRepository("produk", pk_column="id_produk")

    # 1. Seed Akun Default (Staf & Pelanggan Demo)
    if not pengguna_repo.get_all():
        now = datetime.now().isoformat(timespec="seconds")
        pengguna_repo.bulk_insert([
            {
                "id_pengguna": "USR-STAF01",
                "username": "admin",
                "password_hash": _make_password_hash("admin123"),
                "role": "staf",
                "created_at": now,
            },
            {
                "id_pengguna": "USR-PLG01",
                "username": "pelanggan",
                "password_hash": _make_password_hash("pelanggan123"),
                "role": "pelanggan",
                "created_at": now,
            },
        ])
        staf_repo.insert({
            "id_staf": "STF-001",
            "id_pengguna": "USR-STAF01",
            "nama": "Admin Seblakin",
            "jabatan": "Kasir & Dapur",
        })
        pelanggan_repo.insert({
            "id_pelanggan": "PLG-001",
            "id_pengguna": "USR-PLG01",
            "nama": "Pelanggan Demo",
            "no_hp": "081234567890",
            "alamat": "Surabaya",
        })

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