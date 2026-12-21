import customtkinter as ctk

from views.components.theme import Colors
from .widgets import (
    label, coret_label, money, badge, page_frame, title, section, card, empty_state, kv_row,
    primary_button, outline_button, small_button, Stepper,
)


def _deskripsi_item(item):
    bagian = []
    if item["level"] is not None:
        bagian.append(f"Level {item['level']}")
    if item["jenis_kuah"]:
        bagian.append(item["jenis_kuah"])
    return "  |  ".join(bagian)


def _format_nama_topping(daftar_topping):
    bagian = []
    for t in daftar_topping:
        diskon = int(t.get("diskon_persen", 0) or 0)
        bagian.append(f"{t['nama']} (-{diskon}%)" if diskon > 0 else t["nama"])
    return ", ".join(bagian)


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    title(inner, "Keranjang").pack(anchor="w")

    items = ctx.cart.items()
    if not items:
        empty_state(inner, "Keranjang kamu masih kosong.", "Lihat Menu", lambda: ctx.go("menu"))
        return frame

    for index, item in enumerate(items):
        produk = item["produk"]
        diskon_produk = int(produk.get("diskon_persen", 0) or 0)
        topping_teks = _format_nama_topping(item["topping"])

        satuan_akhir = ctx.cart.harga_satuan(item)
        satuan_asli = ctx.cart.harga_satuan_asli(item)
        hemat = ctx.cart.hemat_item(item)

        kartu = card(inner, padx=14, pady=12)
        kartu.pack(fill="x", pady=5)
        isi = kartu.body

        baris_nama = ctk.CTkFrame(isi, fg_color="transparent")
        baris_nama.pack(fill="x")
        label(baris_nama, produk["nama"], 14, True, wrap=260).pack(side="left")
        if diskon_produk > 0:
            b_disc = badge(
                baris_nama, f"-{diskon_produk}%", color=Colors.TEXT_ON_PRIMARY, bg=Colors.DANGER
            )
            b_disc.configure(height=20, padx=7)
            b_disc.pack(side="right")

        detail = _deskripsi_item(item)
        if detail:
            label(isi, detail, 11, False, Colors.TEXT_MUTED).pack(anchor="w")
        if item["level"] is not None:
            if ctx.menu.adalah_custom(produk):
                teks_isi = f"Isian: {topping_teks}"
            else:
                teks_isi = f"Topping: {topping_teks}" if topping_teks else "Tanpa topping tambahan"
            label(isi, teks_isi, 11, False, Colors.TEXT_MUTED, wrap=330).pack(anchor="w")

        if hemat > 0:
            baris_satuan = ctk.CTkFrame(isi, fg_color="transparent")
            baris_satuan.pack(anchor="w", pady=(2, 0))
            coret_label(
                baris_satuan, money(satuan_asli), size=11, color=Colors.TEXT_MUTED
            ).pack(side="left")
            label(
                baris_satuan, f"{money(satuan_akhir)} / porsi", 11, True, Colors.PRIMARY
            ).pack(side="left", padx=(5, 0))
            label(
                baris_satuan, f"Hemat {money(hemat)}", 10, True, Colors.SUCCESS
            ).pack(side="left", padx=(8, 0))
        else:
            label(isi, f"{money(satuan_akhir)} / porsi", 11, False,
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
    total_hemat = ctx.cart.total_hemat()
    if total_hemat > 0:
        kv_row(ringkas.body, f"Subtotal normal ({ctx.cart.jumlah_item()} item)",
               money(ctx.cart.total_asli()), color=Colors.TEXT_MUTED)
        kv_row(ringkas.body, "Diskon topping", f"-{money(total_hemat)}", color=Colors.SUCCESS)
    else:
        kv_row(ringkas.body, f"{ctx.cart.jumlah_item()} item", "", color=Colors.TEXT_MUTED)
    kv_row(ringkas.body, "Total", money(ctx.cart.total()), bold=True)

    outline_button(inner, "Tambah Menu", lambda: ctx.go("menu")).pack(fill="x", pady=(16, 4))
    primary_button(inner, "Checkout", lambda: ctx.go("checkout"), 48).pack(fill="x", pady=4)
    return frame