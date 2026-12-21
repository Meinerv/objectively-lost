# services/inventory_service.py

from collections import defaultdict
from typing import Any, Dict, List, Tuple
from database.repository import AppsScriptRepository


class InventoryService:
    """Manajemen stok langsung per item produk & topping di Google Spreadsheet."""

    def __init__(self, produk_repo: AppsScriptRepository | None = None):
        self.produk_repo = produk_repo or AppsScriptRepository(
            "produk", pk_column="id_produk", cache_ttl=30
        )

    def get_semua_stok(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        return self.produk_repo.get_all(force_refresh=force_refresh)

    def hitung_jumlah_dibeli(self, items: List[Dict[str, Any]]) -> Dict[str, int]:
        """Menghitung total porsi terjual per id_produk (menu utama + topping)."""
        terjual: Dict[str, int] = defaultdict(int)

        for item in items:
            qty = int(item.get("jumlah", item.get("qty", 1)))
            produk = item.get("produk") or {}
            id_produk = str(produk.get("id") or produk.get("id_produk") or "").strip()
            if id_produk:
                terjual[id_produk] += qty

            for top in item.get("topping") or []:
                id_top = str(top.get("id") or top.get("id_produk") or "").strip()
                top_qty = int(top.get("jumlah", top.get("qty", 1)))
                if id_top:
                    terjual[id_top] += top_qty * qty

        return dict(terjual)

    def cek_ketersediaan(self, items: List[Dict[str, Any]]) -> Tuple[bool, str]:
        """Mengecek apakah stok produk & topping mencukupi sebelum checkout."""
        kebutuhan = self.hitung_jumlah_dibeli(items)
        if not kebutuhan:
            return True, "OK"

        produk_map = {
            str(p.get("id_produk", "")).strip(): p
            for p in self.get_semua_stok(force_refresh=True)
        }

        for id_produk, butuh in kebutuhan.items():
            produk = produk_map.get(id_produk)
            if not produk:
                continue
            stok_sekarang = int(float(produk.get("stok") or 0))
            if stok_sekarang < butuh:
                nama = produk.get("nama", id_produk)
                return False, f"Stok {nama} tidak cukup (tersisa {stok_sekarang} porsi)."

        return True, "Stok mencukupi."

    def potong_stok_pesanan(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Mengurangi kolom stok di sheet produk saat pesanan dibuat."""
        kebutuhan = self.hitung_jumlah_dibeli(items)
        if not kebutuhan:
            return []

        produk_list = self.get_semua_stok(force_refresh=True)
        updates = []
        stok_menipis = []

        for produk in produk_list:
            id_produk = str(produk.get("id_produk", "")).strip()
            if id_produk not in kebutuhan:
                continue

            stok_lama = int(float(produk.get("stok") or 0))
            stok_baru = max(0, stok_lama - kebutuhan[id_produk])
            tersedia_baru = 1 if stok_baru > 0 else 0

            updates.append({
                "id": id_produk,
                "data": {"stok": stok_baru, "tersedia": tersedia_baru},
            })

            if stok_baru <= 5:
                stok_menipis.append({**produk, "stok": stok_baru})

        if updates:
            self.produk_repo.bulk_update(updates)

        return stok_menipis

    def restock_produk(self, id_produk: str, jumlah_tambah: int) -> int:
        """Menambah stok menu atau topping."""
        if jumlah_tambah <= 0:
            raise ValueError("Jumlah penambahan stok harus lebih dari 0.")

        produk = self.produk_repo.get_by_id(id_produk)
        if not produk:
            raise ValueError(f"Produk '{id_produk}' tidak ditemukan.")

        stok_baru = int(float(produk.get("stok") or 0)) + int(jumlah_tambah)
        self.produk_repo.update(id_produk, {"stok": stok_baru, "tersedia": 1})
        return stok_baru