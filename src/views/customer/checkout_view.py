import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from views.components.theme import Colors, Fonts
from .widgets import (
    label, money, page_frame, back_header, section, card, muted, empty_state,
    kv_row, divider, entry, segmented, small_button, primary_button,
)


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    back_header(inner, "Checkout", lambda: ctx.go("cart"))

    if not ctx.cart.items():
        empty_state(inner, "Keranjang kosong. Tambahkan menu sebelum checkout.",
                    "Lihat Menu", lambda: ctx.go("menu"))
        return frame

    # Tipe pesanan & alamat
    section(inner, "Tipe pesanan")
    tipe = segmented(inner, ["Pickup", "Delivery"], awal=ctx.tipe,
                     command=lambda _v: atur_alamat())
    tipe.pack(fill="x")

    section(inner, "Alamat pengiriman", icon="location")
    alamat = entry(inner, "Alamat lengkap")
    alamat.pack(fill="x")
    alamat.insert(0, ctx.customer.alamat())
    info_alamat = muted(inner, "")
    info_alamat.pack(anchor="w", pady=(4, 0))

    def atur_alamat():
        ctx.tipe = tipe.get()
        delivery = tipe.get() == "Delivery"
        alamat.configure(state="normal" if delivery else "disabled")
        info_alamat.configure(text="Pesanan akan diantar ke alamat ini." if delivery
                              else "Alamat hanya dipakai untuk pesanan Delivery.")

    atur_alamat()

    # Pembayaran & catatan
    section(inner, "Metode pembayaran")
    metode = list(ctx.payment.metode())
    pembayaran = segmented(inner, metode)
    pembayaran.pack(fill="x")

    section(inner, "Catatan (opsional)")
    catatan = entry(inner, "Contoh: jangan pakai sawi")
    catatan.pack(fill="x")

    # Promo & poin
    section(inner, "Kode promo")
    baris_promo = ctk.CTkFrame(inner, fg_color="transparent")
    baris_promo.pack(fill="x")
    kode = entry(baris_promo, "Masukkan kode")
    kode.pack(side="left", fill="x", expand=True)
    pesan_promo = label(inner, "", 11, False, Colors.TEXT_MUTED, wrap=360)
    pesan_promo.pack(anchor="w", pady=(4, 0))

    pakai_poin = tk.BooleanVar(value=False)
    cek_poin = ctk.CTkCheckBox(
        inner, text="", variable=pakai_poin, fg_color=Colors.PRIMARY,
        hover_color=Colors.PRIMARY_HOVER, border_color=Colors.BORDER,
        text_color=Colors.TEXT_DARK, font=Fonts.get(12), checkbox_width=22,
        checkbox_height=22, corner_radius=7,
    )
    cek_poin.pack(anchor="w", pady=(10, 0))

    # Ringkasan
    section(inner, "Ringkasan")
    kartu = card(inner, pady=12)
    kartu.pack(fill="x")
    for item in ctx.cart.items():
        produk = item["produk"]
        qty = item["jumlah"]
        kv_row(kartu.body, f"{produk['nama']} x{qty}", money(ctx.cart.subtotal(item)))
        hemat = ctx.cart.hemat_item(item)
        diskon_p = int(produk.get("diskon_persen", 0) or 0)
        if diskon_p > 0:
            label(
                kartu.body,
                f"Diskon -{diskon_p}%  (normal {money(ctx.cart.subtotal_asli(item))}, hemat {money(hemat)})",
                10, True, Colors.SUCCESS, wrap=320,
            ).pack(anchor="w", pady=(0, 3))
        if item.get("topping"):
            teks_top = ", ".join(
                f"{t['nama']} (-{t['diskon_persen']}%)" if int(t.get("diskon_persen", 0) or 0) > 0
                else t["nama"]
                for t in item["topping"]
            )
            label(kartu.body, f"+ {teks_top}", 10, False, Colors.TEXT_MUTED, wrap=320
                  ).pack(anchor="w")
            if diskon_p == 0 and hemat > 0:
                label(kartu.body, f"Hemat diskon topping {money(hemat)}",
                      10, True, Colors.SUCCESS).pack(anchor="w", pady=(0, 3))

    divider(kartu.body)
    ringkasan_box = ctk.CTkFrame(kartu.body, fg_color="transparent")
    ringkasan_box.pack(fill="x")

    kode_terpakai = {"nilai": ""}

    def perbarui():
        r = ctx.order.hitung_ringkasan(kode_terpakai["nilai"], pakai_poin.get())

        saldo = r["saldo_poin"]
        if saldo > 0:
            cek_poin.configure(text=f"Pakai poin (saldo {saldo} poin)", state="normal")
        else:
            cek_poin.configure(text="Pakai poin (belum ada poin)", state="disabled")
            if pakai_poin.get():
                pakai_poin.set(False)
                r = ctx.order.hitung_ringkasan(kode_terpakai["nilai"], False)

        for child in ringkasan_box.winfo_children():
            child.destroy()

        if r.get("diskon_topping", 0) > 0:
            kv_row(ringkasan_box, "Harga normal", money(r["subtotal_asli"]), color=Colors.TEXT_MUTED)
            kv_row(ringkasan_box, "Diskon topping", f"-{money(r['diskon_topping'])}",
                   color=Colors.SUCCESS)
        kv_row(ringkasan_box, "Subtotal", money(r["subtotal"]))
        if r["diskon_promo"]:
            kv_row(ringkasan_box, f"Promo {r['kode_promo']}", f"-{money(r['diskon_promo'])}",
                   color=Colors.SUCCESS)
        if r["potongan_poin"]:
            kv_row(ringkasan_box, f"Poin ({r['poin_dipakai']})", f"-{money(r['potongan_poin'])}",
                   color=Colors.SUCCESS)
        kv_row(ringkasan_box, "Total", money(r["total"]), bold=True)

    def terapkan_promo():
        teks = kode.get().strip()
        if not teks:
            kode_terpakai["nilai"] = ""
            pesan_promo.configure(text="", text_color=Colors.TEXT_MUTED)
            perbarui()
            return
        r = ctx.order.hitung_ringkasan(teks, pakai_poin.get())
        if r["promo_valid"]:
            kode_terpakai["nilai"] = teks
            pesan_promo.configure(
                text=f"{r['pesan_promo']} Hemat {money(r['diskon_promo'])}.",
                text_color=Colors.SUCCESS)
        else:
            kode_terpakai["nilai"] = ""
            pesan_promo.configure(text=r["pesan_promo"], text_color=Colors.DANGER)
        perbarui()

    small_button(baris_promo, "Pakai", terapkan_promo, primary=True, width=70, height=42
                 ).pack(side="left", padx=(8, 0))
    cek_poin.configure(command=perbarui)
    perbarui()

    def buat_pesanan():
        try:
            order = ctx.order.checkout(
                tipe.get(), alamat.get(), pembayaran.get(),
                kode_terpakai["nilai"], pakai_poin.get(), catatan.get(),
            )
        except ValueError as e:
            messagebox.showwarning("Checkout", str(e))
            return
        ctx.go("payment", order["nomor"])

    primary_button(inner, "Buat Pesanan", buat_pesanan, 48).pack(fill="x", pady=(20, 4))
    return frame