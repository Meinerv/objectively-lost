import customtkinter as ctk
from PIL import Image, ImageDraw
from views.components.theme import Colors, Fonts, Radius, Spacing, icon_path
from views.components.ui_components import (
    GhostLinkButton,
    IconInputField,
    LabeledDivider,
    OutlineBoxButton,
    PrimaryButton,
)


def _buat_ikon_mangkuk_panas(color: str = Colors.PRIMARY, size: int = 64) -> Image.Image:
    s = 4
    w, h = size * s, size * s
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    steam_w = max(2, int(2.2 * s))
    for offset_x, y_top in [(22 * s, 10 * s), (32 * s, 7 * s), (42 * s, 10 * s)]:
        d.arc(
            [offset_x - 3 * s, y_top, offset_x + 3 * s, y_top + 10 * s],
            start=190,
            end=350,
            fill=color,
            width=steam_w,
        )
        d.arc(
            [offset_x - 3 * s, y_top + 8 * s, offset_x + 3 * s, y_top + 18 * s],
            start=10,
            end=170,
            fill=color,
            width=steam_w,
        )

    d.pieslice([12 * s, 26 * s, 52 * s, 54 * s], start=0, end=180, fill=color)
    d.rounded_rectangle([23 * s, 40 * s, 41 * s, 44 * s], radius=2 * s, fill=color)

    return img.resize((size, size), Image.Resampling.LANCZOS)


class RegisterView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        controller=None,
        on_register_success=None,
        on_navigate_login=None,
        auto_redirect_login: bool = False,
        redirect_delay_ms: int = 400,
        **kwargs,
    ):
        super().__init__(master, fg_color=Colors.BG_CREAM, corner_radius=Radius.NONE, **kwargs)

        self.controller = controller
        self.on_register_success = on_register_success
        self.on_navigate_login = on_navigate_login
        self.auto_redirect_login = auto_redirect_login
        self.redirect_delay_ms = redirect_delay_ms

        self.view_width = 410
        self.view_height = 840

        self._load_assets()
        self._build_ui()

    def _load_assets(self) -> None:
        self.bowl_icon = self._try_load_ctk_image(icon_path("bowl_steam.png"), size=(64, 64))
        if self.bowl_icon is None:
            self.bowl_icon = ctk.CTkImage(
                light_image=_buat_ikon_mangkuk_panas(Colors.PRIMARY, 64),
                size=(64, 64),
            )

        self.email_icon = self._try_load_ctk_image(icon_path("email.png"), size=(20, 20))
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
        container = ctk.CTkFrame(
            self,
            width=self.view_width,
            height=self.view_height,
            fg_color=Colors.BG_CREAM,
            corner_radius=Radius.NONE,
        )
        container.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            container,
            text="",
            image=self.bowl_icon,
            fg_color="transparent",
        ).place(relx=0.5, y=104, anchor="center")

        ctk.CTkLabel(
            container,
            text="Sign Up",
            font=Fonts.h1(),
            text_color=Colors.PRIMARY,
            fg_color="transparent",
        ).place(relx=0.5, y=178, anchor="center")

        self.email_field = IconInputField(
            container,
            placeholder="E-mail",
            icon_image=self.email_icon,
            width=336,
            height=48,
        )
        self.email_field.place(relx=0.5, y=268, anchor="center")

        self.name_field = IconInputField(
            container,
            placeholder="Enter name",
            icon_image=self.user_icon,
            width=336,
            height=48,
        )
        self.name_field.place(relx=0.5, y=326, anchor="center")

        self.password_field = IconInputField(
            container,
            placeholder="Password",
            icon_image=self.lock_icon,
            show="*",
            width=336,
            height=48,
        )
        self.password_field.place(relx=0.5, y=384, anchor="center")

        self.confirm_password_field = IconInputField(
            container,
            placeholder="Confirm Password",
            icon_image=self.lock_icon,
            show="*",
            width=336,
            height=48,
        )
        self.confirm_password_field.place(relx=0.5, y=442, anchor="center")
        self.confirm_password_field.entry.bind("<Return>", lambda _e: self._handle_register())

        PrimaryButton(
            container,
            text="Sign Up",
            command=self._handle_register,
            width=336,
            height=46,
        ).place(relx=0.5, y=526, anchor="center")

        LabeledDivider(container, text="or continue with", width=336).place(relx=0.5, y=584, anchor="center")

        social_x = [76, 171, 266]
        for idx, x_pos in enumerate(social_x):
            OutlineBoxButton(
                container,
                text="",
                image=self.social_icons[idx],
                command=lambda i=idx: self._handle_social_register(i),
            ).place(x=x_pos, y=612)

        self.status_label = ctk.CTkLabel(
            container,
            text="",
            font=Fonts.caption(),
            text_color=Colors.DANGER,
            fg_color="transparent",
        )
        self.status_label.place(relx=0.5, y=712, anchor="center")

        footer = ctk.CTkFrame(container, fg_color="transparent")
        footer.place(relx=0.5, y=778, anchor="center")

        ctk.CTkLabel(
            footer,
            text="Already have an account?",
            font=Fonts.get(12, "normal"),
            text_color=Colors.TEXT_DARK,
        ).pack(side="left")

        GhostLinkButton(
            footer,
            text="Log In",
            font=Fonts.get(12, "bold"),
            text_color=Colors.TEXT_DARK,
            width=50,
            command=self._handle_login_link,
        ).pack(side="left", padx=(Spacing.XS, 0))

    def _finish_register_success(self, data_or_result, email_to_prefill: str) -> None:
        if callable(self.on_register_success):
            self.on_register_success(data_or_result)

        if self.auto_redirect_login and callable(self.on_navigate_login):
            def _go_login() -> None:
                if self.winfo_exists() and callable(self.on_navigate_login):
                    try:
                        self.on_navigate_login(email_to_prefill)
                    except TypeError:
                        self.on_navigate_login()

            if self.redirect_delay_ms > 0:
                self.after(self.redirect_delay_ms, _go_login)
            else:
                _go_login()

    def _handle_register(self) -> None:
        email = self.email_field.get().strip()
        name = self.name_field.get().strip()
        password = self.password_field.get()
        confirm_password = self.confirm_password_field.get()

        if not email or not name or not password or not confirm_password:
            self.status_label.configure(text="Semua field wajib diisi.", text_color=Colors.DANGER)
            return

        if "@" not in email or "." not in email.split("@")[-1]:
            self.status_label.configure(text="Format e-mail tidak valid.", text_color=Colors.DANGER)
            return

        if password != confirm_password:
            self.status_label.configure(text="Konfirmasi password tidak cocok.", text_color=Colors.DANGER)
            return

        payload = {"email": email, "name": name, "password": password}

        if self.controller is not None and hasattr(self.controller, "register"):
            result = self.controller.register(email, name, password)
            if isinstance(result, tuple):
                success, message = result[0], result[1]
                user_obj = result[2] if len(result) >= 3 else None
            else:
                success, message, user_obj = bool(result), "Registrasi berhasil." if result else "Registrasi gagal.", None

            if not success:
                self.status_label.configure(text=message, text_color=Colors.DANGER)
                return

            prefill = getattr(user_obj, "email", "") or email
            self.status_label.configure(text=message, text_color=Colors.SUCCESS)
            self._finish_register_success(result, prefill)
            return

        self.status_label.configure(text=f"Akun '{name}' siap didaftarkan.", text_color=Colors.SUCCESS)
        self._finish_register_success(payload, email)

    def _handle_social_register(self, index: int) -> None:
        self.status_label.configure(text=f"Opsi daftar sosial #{index + 1} diklik.", text_color=Colors.TEXT_MUTED)

    def _handle_login_link(self) -> None:
        if callable(self.on_navigate_login):
            try:
                self.on_navigate_login("")
            except TypeError:
                self.on_navigate_login()
        else:
            self.status_label.configure(text="Beralih ke halaman Log In.", text_color=Colors.TEXT_MUTED)