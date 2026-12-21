import customtkinter as ctk

from controllers.auth_controller import AuthController
from services.app_services import AppServices
from views.components.theme import Colors
from views.customer.dashboard_view import CustomerDashboard
from views.login_view import LoginView
from views.register_view import RegisterView


class SeblakApp(ctk.CTk):
    """
    Root application window yang mengatur navigasi antar view
    serta menyimpan controller, service, dan sesi pengguna aktif.
    Semua data disimpan di memori selama aplikasi berjalan.
    """

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")

        self.title("Seblakin")
        self.geometry("410x840")
        self.resizable(False, False)
        self.configure(fg_color=Colors.BG_CREAM)

        # Controller, service, & state sesi aktif
        self.services = AppServices()
        self.auth_controller = AuthController(auth_service=self.services.auth)
        self.current_user = None

        self._container = ctk.CTkFrame(self, fg_color=Colors.BG_CREAM, corner_radius=0)
        self._container.pack(fill="both", expand=True)

        self._current_view: ctk.CTkFrame | None = None
        self.show_login()

    def _swap_view(self, new_view: ctk.CTkFrame) -> None:
        if self._current_view is not None:
            self._current_view.destroy()
        self._current_view = new_view
        self._current_view.pack(fill="both", expand=True)

    # ================= AUTH ROUTES =================
    def show_login(self, prefill: str = "") -> None:
        view = LoginView(
            self._container,
            controller=self.auth_controller,
            initial_username=prefill,
            on_navigate_register=self.show_register,
            on_login_success=self._on_login_success,
        )
        self._swap_view(view)

    def show_register(self) -> None:
        view = RegisterView(
            self._container,
            controller=self.auth_controller,
            auto_redirect_login=True,
            redirect_delay_ms=400,
            on_navigate_login=self.show_login,
        )
        self._swap_view(view)

    def _on_login_success(self, result) -> None:
        if isinstance(result, tuple) and len(result) >= 3:
            self.current_user = result[2]
        else:
            self.current_user = result
        self.show_home()

    def logout(self) -> None:
        self.auth_controller.logout()
        self.current_user = None
        self.show_login()

    # ================= CUSTOMER ROUTES =================
    def show_home(self) -> None:
        view = CustomerDashboard(
            self._container,
            user=self.current_user,
            services=self.services,
            on_logout=self.logout,
        )
        self._swap_view(view)
