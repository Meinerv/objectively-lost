import customtkinter as ctk

from views.components.theme import Colors
from .widgets import (
    label, money, page_frame, title, section, card, empty_state, kv_row,
    primary_button, outline_button, small_button, Stepper,
)


def _deskripsi_item(item):
    bagian = []
    if item["level"] is not None:
        bagian.append(f"Level {item['level']}")
    if item["jenis_kuah"]:
        bagian.append(item["jenis_kuah"])
    return "  |  ".join(bagian)


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    title(inner, "Keranjang").pack(anchor="w")

    items = ctx.cart.items()
    if not items:
        empty_state(inner, "Keranjang kamu masih kosong.", "Lihat Menu", lambda: ctx.go("menu"))
        return frame

    for index, item in enumerate(items):
        produk = item["produk"]
        topping = ", ".join(t["nama"] for t in item["topping"])
        kartu = card(inner, padx=14, pady=12)
        kartu.pack(fill="x", pady=5)
        isi = kartu.body

        label(isi, produk["nama"], 14, True, wrap=330).pack(anchor="w")
        detail = _deskripsi_item(item)
        if detail:
            label(isi, detail, 11, False, Colors.TEXT_MUTED).pack(anchor="w")
        if item["level"] is not None:
            if ctx.menu.adalah_custom(produk):
                teks_isi = f"Isian: {topping}"
            else:
                teks_isi = f"Topping: {topping}" if topping else "Tanpa topping tambahan"
            label(isi, teks_isi, 11, False, Colors.TEXT_MUTED, wrap=330).pack(anchor="w")
        label(isi, f"{money(ctx.cart.harga_satuan(item))} / porsi", 11, False,
              Colors.TEXT_MUTED).pack(anchor="w")

        bawah = ctk.CTkFrame(isi, fg_color="transparent")
        bawah.pack(fill="x", pady=(10, 0))
        Stepper(bawah, awal=item["jumlah"], minimum=1,
                saat_ubah=lambda n, i=index: (ctx.cart.ubah_jumlah(i, n), ctx.go("cart"))
                ).pack(side="left")
        small_button(bawah, "Hapus", lambda i=index: (ctx.cart.hapus(i), ctx.go("cart")),
             width=84, icon="delete").pack(side="right")
        label(bawah, money(ctx.cart.subtotal(item)), 13, True, Colors.PRIMARY
              ).pack(side="right", padx=10)

    section(inner, "Ringkasan belanja")
    ringkas = card(inner)
    ringkas.pack(fill="x")
    kv_row(ringkas.body, f"{ctx.cart.jumlah_item()} item", "", color=Colors.TEXT_MUTED)
    kv_row(ringkas.body, "Total", money(ctx.cart.total()), bold=True)

    outline_button(inner, "Tambah Menu", lambda: ctx.go("menu")).pack(fill="x", pady=(16, 4))
    primary_button(inner, "Checkout", lambda: ctx.go("checkout"), 48).pack(fill="x", pady=4)
    return frame