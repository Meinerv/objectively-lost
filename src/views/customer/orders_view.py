import customtkinter as ctk

from views.components.theme import Colors
from .widgets import (
    label, money, page_frame, title, card, muted, empty_state, status_badge,
    small_button, outline_button,
)


def ringkas_item(order, maksimum=3):
    bagian = [f"{i['jumlah']}x {i['produk']['nama']}" for i in order["items"]]
    teks = ", ".join(bagian[:maksimum])
    if len(bagian) > maksimum:
        teks += f" +{len(bagian) - maksimum} lagi"
    return teks


def order_card(parent, order):
    """Kartu ringkas pesanan; mengembalikan (kartu, baris_aksi)."""
    kartu = card(parent, padx=14, pady=12)
    kartu.pack(fill="x", pady=5)
    atas = ctk.CTkFrame(kartu.body, fg_color="transparent")
    atas.pack(fill="x")
    label(atas, f"Pesanan #{order['nomor']}", 14, True).pack(side="left")
    status_badge(atas, order["status"]).pack(side="right")
    muted(kartu.body, f"{order['waktu']}  |  {order['tipe']}  |  {order['status_bayar']}"
          ).pack(anchor="w", pady=(2, 4))
    label(kartu.body, ringkas_item(order), 12, False, Colors.TEXT_BODY, wrap=330).pack(anchor="w")
    label(kartu.body, money(order["total"]), 14, True, Colors.PRIMARY).pack(anchor="w", pady=(6, 8))
    aksi = ctk.CTkFrame(kartu.body, fg_color="transparent")
    aksi.pack(fill="x")
    return kartu, aksi


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    title(inner, "Pesanan").pack(anchor="w")

    aktif = ctx.order.pesanan_aktif()
    muted(inner, f"{len(aktif)} pesanan berjalan").pack(anchor="w", pady=(2, 6))

    if not aktif:
        empty_state(inner, "Belum ada pesanan yang sedang berjalan.", "Pesan Sekarang",
                    lambda: ctx.go("menu"))
    for order in aktif:
        _, aksi = order_card(inner, order)
        small_button(aksi, "Lacak", lambda n=order["nomor"]: ctx.go("tracking", n),
                     primary=True, width=80).pack(side="left")
        if order["status_bayar"] == "Belum Dibayar":
            small_button(aksi, "Bayar", lambda n=order["nomor"]: ctx.go("payment", n),
                         width=80).pack(side="left", padx=(8, 0))

    outline_button(inner, "Riwayat Pesanan", lambda: ctx.go("history")).pack(fill="x", pady=(18, 4))
    return frame
