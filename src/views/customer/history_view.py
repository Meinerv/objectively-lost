from .widgets import page_frame, back_header, muted, empty_state, small_button
from .orders_view import order_card


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    back_header(inner, "Riwayat Pesanan", lambda: ctx.go("orders"))

    riwayat = ctx.order.riwayat()
    muted(inner, f"{len(riwayat)} pesanan selesai / dibatalkan").pack(anchor="w", pady=(0, 6))

    if not riwayat:
        empty_state(inner, "Belum ada riwayat pesanan.")
        return frame

    def pesan_lagi(order):
        ctx.order.reorder(order)
        ctx.go("cart")

    for order in riwayat:
        _, aksi = order_card(inner, order)
        small_button(aksi, "Pesan Lagi", lambda o=order: pesan_lagi(o),
                     primary=True, width=92).pack(side="left")
        small_button(aksi, "Struk", lambda n=order["nomor"]: ctx.go("struk", n),
                     width=64).pack(side="left", padx=(8, 0))
        if order["status"] == "Selesai":
            ulas = ctx.order.ulasan(order["nomor"])
            small_button(aksi, "Ulasan" if ulas else "Beri Ulasan",
                         lambda n=order["nomor"]: ctx.go("review", n),
                         width=84).pack(side="left", padx=(8, 0))
    return frame
