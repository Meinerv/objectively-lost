import customtkinter as ctk
from .theme import Colors, Fonts, Radius, Spacing


def apply_selective_corners(
    parent,
    widget: ctk.CTkBaseClass,
    x: int,
    y: int,
    width: int,
    height: int,
    radius: int,
    fill_color: str,
    corners: tuple[bool, bool, bool, bool] = (True, True, True, True),
) -> list[ctk.CTkFrame]:
    """
    Menutupi sudut widget yang tidak diinginkan agar efek melengkung hanya muncul
    di sudut tertentu. Urutan `corners`: (top_left, top_right, bottom_left, bottom_right).
    Pastikan `fill_color` sama dengan warna permukaan widget yang dirapikan.
    """
    if radius <= 0:
        return []

    r = min(radius, width // 2, height // 2)
    patches: list[ctk.CTkFrame] = []

    coords = [
        (corners[0], x, y),
        (corners[1], x + width - r, y),
        (corners[2], x, y + height - r),
        (corners[3], x + width - r, y + height - r),
    ]

    for keep_round, px, py in coords:
        if not keep_round:
            patch = ctk.CTkFrame(
                parent,
                width=r,
                height=r,
                corner_radius=Radius.NONE,
                fg_color=fill_color,
                border_width=0,
            )
            patch.place(x=px, y=py)
            patches.append(patch)

    return patches


class PrimaryButton(ctk.CTkButton):
    def __init__(self, master, text: str, command=None, width: int = 336, height: int = 46, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=kwargs.pop("corner_radius", Radius.MD),
            fg_color=kwargs.pop("fg_color", Colors.PRIMARY),
            hover_color=kwargs.pop("hover_color", Colors.PRIMARY_HOVER),
            text_color=kwargs.pop("text_color", Colors.TEXT_ON_PRIMARY),
            font=kwargs.pop("font", Fonts.button()),
            **kwargs,
        )


class OutlineBoxButton(ctk.CTkButton):
    def __init__(self, master, text: str = "", command=None, width: int = 68, height: int = 64, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=kwargs.pop("corner_radius", Radius.LG),
            fg_color=kwargs.pop("fg_color", Colors.BG_CREAM),
            hover_color=kwargs.pop("hover_color", Colors.BG_HOVER),
            border_color=kwargs.pop("border_color", Colors.BORDER),
            border_width=kwargs.pop("border_width", 1.2),
            text_color=kwargs.pop("text_color", Colors.TEXT_DARK),
            font=kwargs.pop("font", Fonts.body_bold()),
            **kwargs,
        )


class GhostLinkButton(ctk.CTkButton):
    def __init__(self, master, text: str, command=None, font=None, text_color: str = Colors.PRIMARY, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color="transparent",
            hover_color=kwargs.pop("hover_color", Colors.BG_HOVER),
            text_color=text_color,
            font=font or Fonts.caption_bold(),
            width=kwargs.pop("width", 90),
            height=kwargs.pop("height", 22),
            **kwargs,
        )


class IconInputField(ctk.CTkFrame):
    def __init__(
        self,
        master,
        placeholder: str = "",
        icon_image: ctk.CTkImage | None = None,
        show: str | None = None,
        width: int = 336,
        height: int = 48,
        **kwargs,
    ):
        bg_color = kwargs.pop("fg_color", Colors.BG_CREAM)
        super().__init__(
            master,
            width=width,
            height=height,
            corner_radius=kwargs.pop("corner_radius", Radius.MD),
            fg_color=bg_color,
            border_color=kwargs.pop("border_color", Colors.BORDER),
            border_width=kwargs.pop("border_width", 1.2),
            **kwargs,
        )
        self.pack_propagate(False)

        icon_pad_x = Spacing.MD
        entry_x = icon_pad_x

        if icon_image is not None:
            icon_size = icon_image.cget("size")[0]
            icon_y = max(0, (height - icon_size) // 2)
            self.icon_label = ctk.CTkLabel(self, text="", image=icon_image, fg_color="transparent")
            self.icon_label.place(x=icon_pad_x, y=icon_y)
            entry_x = icon_pad_x + icon_size + 10
        else:
            self.icon_label = None

        entry_width = max(80, width - entry_x - Spacing.MD)
        entry_height = max(28, height - 10)
        entry_y = max(0, (height - entry_height) // 2)

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            placeholder_text_color=Colors.TEXT_MUTED,
            text_color=Colors.TEXT_DARK,
            fg_color=bg_color,
            border_width=0,
            show=show or "",
            font=Fonts.get(14, "normal"),
            width=entry_width,
            height=entry_height,
        )
        self.entry.place(x=entry_x, y=entry_y)

    def get(self) -> str:
        return self.entry.get()

    def set(self, value: str) -> None:
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def clear(self) -> None:
        self.entry.delete(0, "end")


class LabeledDivider(ctk.CTkFrame):
    def __init__(self, master, text: str = "or continue with", width: int = 336, **kwargs):
        super().__init__(master, width=width, height=20, fg_color="transparent", **kwargs)

        line_w = max(40, (width - len(text) * 7 - 24) // 2)
        ctk.CTkFrame(self, width=line_w, height=1, fg_color=Colors.DIVIDER).place(x=0, y=10)

        ctk.CTkLabel(
            self,
            text=text,
            font=Fonts.caption(),
            text_color=Colors.TEXT_MUTED,
            fg_color="transparent",
        ).place(relx=0.5, y=10, anchor="center")

        ctk.CTkFrame(self, width=line_w, height=1, fg_color=Colors.DIVIDER).place(x=width - line_w, y=10)


class SurfaceCard(ctk.CTkFrame):
    def __init__(self, master, fg_color: str = Colors.BG_SURFACE, corner_radius: int = Radius.LG, **kwargs):
        super().__init__(
            master,
            fg_color=fg_color,
            corner_radius=corner_radius,
            border_color=kwargs.pop("border_color", Colors.BORDER_LIGHT),
            border_width=kwargs.pop("border_width", 1),
            **kwargs,
        )