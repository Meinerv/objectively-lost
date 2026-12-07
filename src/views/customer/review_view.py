import customtkinter as ctk

from views.components.theme import Colors, Fonts
from .widgets import (
    label, page_frame, back_header, heading, muted, section, card, empty_state,
    chip, primary_button,
)


def build(parent, ctx, nomor):
    frame, inner = page_frame(parent)
    back_header(inner, "Ulasan", lambda: ctx.go("tracking", nomor))

    order = ctx.order.cari(nomor)
    if order is None:
        empty_state(inner, "Pesanan tidak ditemukan.")
        return frame

    heading(inner, f"Pesanan #{order['nomor']}").pack(anchor="w")

    ulasan = ctx.order.ulasan(nomor)
    if ulasan:
        muted(inner, f"Diulas pada {ulasan['waktu']}").pack(anchor="w", pady=(0, 8))
        kartu = card(inner, pady=14)
        kartu.pack(fill="x")
        label(kartu.body, f"Rating {ulasan['rating']} dari 5", 14, True, Colors.PRIMARY).pack(anchor="w")
        label(kartu.body, ulasan["komentar"], 13, False, wrap=320).pack(anchor="w", pady=(6, 0))
        return frame

    if order["status"] != "Selesai":
        empty_state(inner, "Ulasan bisa diberikan setelah pesanan selesai.")
        return frame

    section(inner, "Rating", "1 = kurang puas, 5 = sangat puas")
    state = {"rating": 0}
    baris = ctk.CTkFrame(inner, fg_color="transparent")
    baris.pack(fill="x")
    tombol = {}

    def pilih(n):
        state["rating"] = n
        for k, b in tombol.items():
            aktif = k == n
            b.configure(
                fg_color=Colors.PRIMARY if aktif else Colors.BG_SURFACE,
                hover_color=Colors.PRIMARY_HOVER if aktif else Colors.PRIMARY_SOFT,
                text_color=Colors.TEXT_ON_PRIMARY if aktif else Colors.TEXT_BODY,
                border_width=0 if aktif else 1,
            )

    for i in range(1, 6):
        b = chip(baris, str(i), False, lambda n=i: pilih(n), height=44)
        b.pack(side="left", expand=True, fill="x", padx=2)
        tombol[i] = b

    section(inner, "Komentar")
    kolom = ctk.CTkTextbox(
        inner, height=110, corner_radius=12, border_width=1, border_color=Colors.BORDER,
        fg_color=Colors.BG_SURFACE, text_color=Colors.TEXT_DARK, font=Fonts.get(13),
    )
    kolom.pack(fill="x")
    pesan = label(inner, "", 12, False, Colors.DANGER, wrap=360)
    pesan.pack(anchor="w", pady=(6, 0))

    def kirim():
        if state["rating"] == 0:
            pesan.configure(text="Pilih rating 1 sampai 5 dulu.")
            return
        berhasil, teks = ctx.order.beri_ulasan(nomor, state["rating"], kolom.get("1.0", "end"))
        if not berhasil:
            pesan.configure(text=teks)
            return
        ctx.go("review", nomor)

    primary_button(inner, "Kirim Ulasan", kirim, 48).pack(fill="x", pady=(14, 4))
    return frame
