import customtkinter as ctk
from PIL import Image
from views.components.theme import Colors, Fonts, Radius, Spacing, icon_path, image_path
from views.components.ui_components import (
    GhostLinkButton,
    IconInputField,
    LabeledDivider,
    OutlineBoxButton,
    PrimaryButton,
    apply_selective_corners,
)


class LoginView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        controller=None,
        on_login_success=None,
        on_navigate_register=None,
        on_forgot_password=None,
        initial_username: str = "",
        **kwargs,
    ):
        super().__init__(master, fg_color=Colors.PRIMARY, corner_radius=Radius.NONE, **kwargs)

        self.controller = controller
        self.on_login_success = on_login_success
        self.on_navigate_register = on_navigate_register
        self.on_forgot_password = on_forgot_password
        self.initial_username = initial_username

        self.card_width = 410
        self.card_height = 550

        self._load_assets()
        self._build_ui()

    def _load_assets(self) -> None:
        self.hero_image = self._try_load_ctk_image(image_path("login_bowl.png"), size=(240, 240))
        self.user_icon = self._try_load_ctk_image(icon_path("user.png"), size=(20, 20))
        self.lock_icon = self._try_load_ctk_image(icon_path("lock.png"), size=(20, 20))

        self.social_icons = [
            self._try_load_ctk_image(icon_path("google.png"), size=(26, 26)),
            self._try_load_ctk_image(icon_path("facebook.png"), size=(26, 26)),
            self._try_load_ctk_image(icon_path("apple.png"), size=(26, 26)),
        ]

    @staticmethod
    def _try_load_ctk_image(path, size: tuple[int, int]) -> ctk.CTkImage | None:
        if path.exists():
            img = Image.open(path)
            return ctk.CTkImage(light_image=img, size=size)
        return None

    def _build_ui(self) -> None:
        container = ctk.CTkFrame(self, width=self.card_width, height=840, fg_color=Colors.PRIMARY, corner_radius=0)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            container,
            text="Welcome",
            font=Fonts.display(),
            text_color=Colors.TEXT_ON_PRIMARY,
            fg_color="transparent",
        ).place(relx=0.5, y=76, anchor="center")

        ctk.CTkLabel(
            container,
            text="Good to see you again!\nSign in to continue exploring your favorite flavors",
            font=Fonts.get(12, "normal"),
            text_color=Colors.TEXT_ON_PRIMARY_SUB,
            fg_color="transparent",
            justify="center",
        ).place(relx=0.5, y=126, anchor="center")

        if self.hero_image is not None:
            ctk.CTkLabel(
                container,
                text="",
                image=self.hero_image,
                fg_color="transparent",
            ).place(relx=0.5, y=265, anchor="center")

        card_x = 0
        card_y = 290
        card = ctk.CTkFrame(
            container,
            width=self.card_width,
            height=self.card_height,
            corner_radius=Radius.SHEET,
            fg_color=Colors.BG_CREAM,
            border_width=0,
        )
        card.place(x=card_x, y=card_y)

        apply_selective_corners(
            parent=container,
            widget=card,
            x=card_x,
            y=card_y,
            width=self.card_width,
            height=self.card_height,
            radius=Radius.SHEET,
            fill_color=Colors.BG_CREAM,
            corners=(True, True, False, False),
        )

        ctk.CTkLabel(
            card,
            text="Log In",
            font=Fonts.h1(),
            text_color=Colors.PRIMARY,
            fg_color="transparent",
        ).place(relx=0.5, y=46, anchor="center")

        self.username_field = IconInputField(
            card,
            placeholder="Username",
            icon_image=self.user_icon,
            width=336,
            height=48,
        )
        self.username_field.place(relx=0.5, y=114, anchor="center")
        if self.initial_username:
            self.username_field.set(self.initial_username)

        self.password_field = IconInputField(
            card,
            placeholder="Password",
            icon_image=self.lock_icon,
            show="*",
            width=336,
            height=48,
        )
        self.password_field.place(relx=0.5, y=174, anchor="center")
        self.password_field.entry.bind("<Return>", lambda _e: self._handle_login())

        GhostLinkButton(
            card,
            text="Forgot password?",
            command=self._handle_forgot_password,
            width=105,
        ).place(x=373, y=213, anchor="ne")

        PrimaryButton(
            card,
            text="Login",
            command=self._handle_login,
            width=336,
            height=46,
        ).place(relx=0.5, y=266, anchor="center")

        LabeledDivider(card, text="or continue with", width=336).place(relx=0.5, y=322, anchor="center")

        social_x = [76, 171, 266]
        for idx, x_pos in enumerate(social_x):
            OutlineBoxButton(
                card,
                text="",
                image=self.social_icons[idx],
                command=lambda i=idx: self._handle_social_login(i),
            ).place(x=x_pos, y=348)

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.place(relx=0.5, y=452, anchor="center")

        ctk.CTkLabel(
            footer,
            text="Don't have an account?",
            font=Fonts.get(12, "normal"),
            text_color=Colors.TEXT_DARK,
        ).pack(side="left")

        GhostLinkButton(
            footer,
            text="Sign Up",
            font=Fonts.get(12, "bold"),
            text_color=Colors.TEXT_DARK,
            width=55,
            command=self._handle_register,
        ).pack(side="left", padx=(Spacing.XS, 0))

        self.status_label = ctk.CTkLabel(
            card,
            text="",
            font=Fonts.caption(),
            text_color=Colors.DANGER,
            fg_color="transparent",
        )
        self.status_label.place(relx=0.5, y=486, anchor="center")

    def _handle_login(self) -> None:
        username = self.username_field.get().strip()
        password = self.password_field.get().strip()

        if not username or not password:
            self.status_label.configure(text="Username dan password wajib diisi.", text_color=Colors.DANGER)
            return

        if self.controller is not None:
            result = self.controller.login(username, password)
            if isinstance(result, tuple):
                success, message = result[0], result[1]
            else:
                success, message = bool(result), "Login berhasil." if result else "Username atau password salah."

            if not success:
                self.status_label.configure(text=message, text_color=Colors.DANGER)
                return

            self.status_label.configure(text="", text_color=Colors.SUCCESS)
            if callable(self.on_login_success):
                self.on_login_success(result)
            return

        self.status_label.configure(text=f"Login sebagai '{username}'...", text_color=Colors.SUCCESS)
        if callable(self.on_login_success):
            self.on_login_success({"username": username})

    def _handle_forgot_password(self) -> None:
        if callable(self.on_forgot_password):
            self.on_forgot_password()
        else:
            self.status_label.configure(text="Fitur lupa password belum dihubungkan.", text_color=Colors.TEXT_MUTED)

    def _handle_social_login(self, index: int) -> None:
        self.status_label.configure(text=f"Opsi login sosial #{index + 1} diklik.", text_color=Colors.TEXT_MUTED)

    def _handle_register(self) -> None:
        if callable(self.on_navigate_register):
            self.on_navigate_register()
        else:
            self.status_label.configure(text="Beralih ke halaman Sign Up.", text_color=Colors.TEXT_MUTED)