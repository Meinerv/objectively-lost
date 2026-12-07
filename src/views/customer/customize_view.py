import tkinter as tk

import customtkinter as ctk

from views.components.theme import Colors, Fonts
from .widgets import (
    label, money, page_frame, back_header, heading, muted, section, card,
    primary_button, segmented, chip, Stepper,
)

LABEL_LEVEL = {1: "Mild", 2: "Medium", 3: "Hot", 4: "Extra Hot", 5: "Gila pedas!"}


def build(parent, ctx, product):
    frame, inner = page_frame(parent)
    back_header(inner, "Atur Pesanan", lambda: ctx.go("detail", product))
    heading(inner, product["nama"]).pack(anchor="w", pady=(2, 2))
    muted(inner, product["deskripsi"], wrap=360).pack(anchor="w")

    # Level pedas
    section(inner, "Level pedas", "Pilih tingkat kepedasan 1 sampai 5")
    state = {"level": 1, "qty": 1}
    baris = ctk.CTkFrame(inner, fg_color="transparent")
    baris.pack(fill="x")
    caption = tk.StringVar()
    total = tk.StringVar()
    tombol = {}

    def pilih_level(n):
        state["level"] = n
        for k, b in tombol.items():
            aktif = k == n
            b.configure(
                fg_color=Colors.PRIMARY if aktif else Colors.BG_SURFACE,
                hover_color=Colors.PRIMARY_HOVER if aktif else Colors.PRIMARY_SOFT,
                text_color=Colors.TEXT_ON_PRIMARY if aktif else Colors.TEXT_BODY,
                border_width=0 if aktif else 1,
            )
        perbarui()

    for i in ctx.menu.level_pedas():
        b = chip(baris, str(i), False, lambda n=i: pilih_level(n), height=42)
        b.pack(side="left", expand=True, fill="x", padx=2)
        tombol[i] = b
    ctk.CTkLabel(inner, textvariable=caption, text_color=Colors.PRIMARY,
                 font=Fonts.get(12, "bold"), anchor="w").pack(anchor="w", pady=(6, 0))

    # Jenis kuah
    section(inner, "Jenis kuah")
    kuah = segmented(inner, ctx.menu.jenis_kuah())
    kuah.pack(fill="x")

    # Topping
    section(inner, "Topping & Add Ons", "Centang bahan tambahan yang diinginkan")
    kotak = card(inner, pady=8)
    kotak.pack(fill="x")
    pilihan = []
    for topping in ctx.menu.daftar_topping():
        var = tk.BooleanVar(value=False)
        pilihan.append((topping, var))
        row = ctk.CTkFrame(kotak.body, fg_color="transparent")
        row.pack(fill="x", pady=4)
        ctk.CTkCheckBox(
            row, text=topping["nama"], variable=var, command=lambda: perbarui(),
            fg_color=Colors.PRIMARY, hover_color=Colors.PRIMARY_HOVER,
            border_color=Colors.BORDER, text_color=Colors.TEXT_DARK, font=Fonts.get(13),
            checkbox_width=22, checkbox_height=22, corner_radius=7,
        ).pack(side="left")
        label(row, f"+{money(topping['harga'])}", 11, False, Colors.TEXT_MUTED).pack(side="right")

    # Jumlah
    section(inner, "Jumlah")

    def terpilih():
        return [{"nama": t["nama"], "harga": t["harga"]} for t, v in pilihan if v.get()]

    def perbarui(*_):
        caption.set(f"Level {state['level']}  |  {LABEL_LEVEL.get(state['level'], '')}")
        satuan = product["harga"] + sum(t["harga"] for t in terpilih())
        total.set(f"Total: {money(satuan * state['qty'])}")

    def ubah_qty(n):
        state["qty"] = n
        perbarui()

    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=ubah_qty)
    stepper.pack(anchor="w")
    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        ctx.cart.tambah_menu(product, stepper.get(), state["level"], terpilih(), kuah.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))
    pilih_level(1)
    return frame
