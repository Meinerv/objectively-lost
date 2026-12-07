import customtkinter as ctk

from views.components.theme import Colors, Radius
from .widgets import page_frame, back_header, empty_state


def build(parent, ctx, nomor):
    frame, inner = page_frame(parent)
    back_header(inner, "Struk", lambda: ctx.go("tracking", nomor))

    order = ctx.order.cari(nomor)
    if order is None:
        empty_state(inner, "Pesanan tidak ditemukan.")
        return frame

    kotak = ctk.CTkFrame(inner, fg_color=Colors.BG_SURFACE, corner_radius=Radius.MD,
                         border_width=1, border_color=Colors.BORDER_LIGHT)
    kotak.pack(fill="x", pady=8)
    ctk.CTkLabel(
        kotak, text=ctx.order.struk(order), justify="left", anchor="w",
        font=ctk.CTkFont(family="Courier New", size=11), text_color=Colors.TEXT_DARK,
    ).pack(padx=14, pady=14, anchor="w")
    return frame
