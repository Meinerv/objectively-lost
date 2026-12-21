# services/app_services.py

from services.auth_service import AuthService
from services.menu_service import MenuService
from services.order_service import OrderService
from services.favorite_service import FavoriteService
from services.loyalty_service import LoyaltyService
from services.promo_service import PromoService
from services.payment_service import PaymentService
from services.review_service import ReviewService
from services.receipt_service import ReceiptService
from database.repository import AppsScriptRepository
from services.inventory_service import InventoryService

# Repositori Entitas Spreadsheet
pengguna_repo = AppsScriptRepository("pengguna", pk_column="id_pengguna")
pelanggan_repo = AppsScriptRepository("pelanggan", pk_column="id_pelanggan")
staf_repo = AppsScriptRepository("staf", pk_column="id_staf")

produk_repo = AppsScriptRepository("produk", pk_column="id_produk", cache_ttl=30)
menu_seblak_repo = AppsScriptRepository("menu_seblak", pk_column="id_menu", cache_ttl=30)
topping_repo = AppsScriptRepository("topping", pk_column="id_topping", cache_ttl=30)
promo_repo = AppsScriptRepository("promo", pk_column="id_promo", cache_ttl=60)

bahan_baku_repo = AppsScriptRepository("bahan_baku", pk_column="id_bahan")
komposisi_repo = AppsScriptRepository("komposisi_bahan", pk_column="id_komposisi", cache_ttl=60)

pesanan_repo = AppsScriptRepository("pesanan", pk_column="nomor")
item_pesanan_repo = AppsScriptRepository("item_pesanan", pk_column="id_item")
transaksi_repo = AppsScriptRepository("transaksi", pk_column="id_transaksi")

loyalitas_repo = AppsScriptRepository("loyalitas", pk_column="id_loyalitas")
favorit_repo = AppsScriptRepository("favorit", pk_column="id_favorit")
ulasan_repo = AppsScriptRepository("ulasan", pk_column="id_ulasan")
laporan_repo = AppsScriptRepository("laporan_penjualan", pk_column="id_laporan")


class AppServices:
    """Kumpulan service yang dipakai bersama selama aplikasi berjalan."""

    def __init__(self):
        self.auth = AuthService(pelanggan_repo=pelanggan_repo, staf_repo=staf_repo)
        self.inventory = InventoryService(produk_repo=produk_repo)
        self.menu = MenuService()
        self.order = OrderService(
            pesanan_repo=pesanan_repo,
            item_repo=item_pesanan_repo,
            transaksi_repo=transaksi_repo,
            inventory_service=self.inventory,
        )
        self.favorite = FavoriteService()
        self.loyalty = LoyaltyService()
        self.promo = PromoService()
        self.payment = PaymentService(self.order)
        self.review = ReviewService(self.order)
        self.receipt = ReceiptService()