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


class AppServices:
    """Kumpulan service yang dipakai bersama selama aplikasi berjalan.

    Dibuat sekali di SeblakinApp supaya data (akun, pesanan, favorit, poin)
    tidak hilang ketika pelanggan logout lalu login kembali.
    """

    def __init__(self):
        self.auth = AuthService()
        self.menu = MenuService()
        self.order = OrderService()
        self.favorite = FavoriteService()
        self.loyalty = LoyaltyService()
        self.promo = PromoService()
        self.payment = PaymentService(self.order)
        self.review = ReviewService(self.order)
        self.receipt = ReceiptService()
