from typing import Any, Dict, List
from database.connection import gas_post

SHEET_SCHEMAS: Dict[str, List[str]] = {
    "pengguna": ["id_pengguna", "username", "password_hash", "role", "created_at"],
    "pelanggan": ["id_pelanggan", "nama", "email", "password_hash", "alamat", "created_at"],
    "staf": ["id_staf", "nama", "email", "password_hash", "jabatan", "created_at"],
    "produk": ["id_produk", "nama", "deskripsi", "harga", "kategori", "emoji", "gambar", "stok", "tersedia"],
    "menu_seblak": ["id_menu", "id_produk", "deskripsi", "level_pedas_maks", "tipe_kuah"],
    "topping": ["id_topping", "id_produk", "kategori_topping", "stok_tersedia"],
    "bahan_baku": ["id_bahan", "nama_bahan", "stok", "satuan", "stok_minimum", "harga_satuan"],
    "komposisi_bahan": ["id_komposisi", "id_produk", "id_bahan", "jumlah_pakai"],
    "pesanan": [
        "nomor", "id_pelanggan", "waktu", "status", "status_bayar",
        "pembayaran", "tipe", "alamat", "subtotal", "kode_promo",
        "diskon_promo", "poin_dipakai", "potongan_poin", "total",
        "poin_diperoleh", "catatan", "items_json", "riwayat_status_json",
    ],
    "item_pesanan": ["id_item", "nomor_pesanan", "id_produk", "nama_produk", "jumlah", "subtotal"],
    "transaksi": ["id_transaksi", "nomor_pesanan", "metode_bayar", "jumlah_bayar", "status_bayar", "waktu_bayar"],
    "promo": ["id_promo", "kode_promo", "deskripsi", "diskon_persen", "min_belanja", "aktif"],
    "loyalitas": ["id_loyalitas", "id_pelanggan", "poin", "tier", "updated_at"],
    "favorit": ["id_favorit", "id_pelanggan", "id_produk", "created_at"],
    "ulasan": ["id_ulasan", "id_pesanan", "id_pelanggan", "rating", "komentar", "tanggal"],
    "laporan_penjualan": ["id_laporan", "periode", "total_transaksi", "total_pendapatan", "dibuat_pada"],
}


def init_db() -> Dict[str, Any]:
    """Otomatis membuat seluruh tab sheet & header yang belum ada di Spreadsheet."""
    return gas_post({"action": "initSchema", "schemas": SHEET_SCHEMAS})