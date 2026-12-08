import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from views.components.theme import Colors, Fonts
from .widgets import (
    label, money, page_frame, back_header, heading, muted, section, card, divider,
    primary_button, segmented, chip, Stepper,
)

LABEL_LEVEL = {1: "Mild", 2: "Medium", 3: "Hot", 4: "Extra Hot", 5: "Gila pedas!"}


def build(parent, ctx, product):
    """Seblak Custom: pengguna memilih sendiri isian dan jumlah tiap isian."""
    frame, inner = page_frame(parent)
    back_header(inner, "Racik Seblak", lambda: ctx.go("detail", product))
    heading(inner, product["nama"]).pack(anchor="w", pady=(2, 2))
    muted(inner, f"Harga dasar {money(product['harga'])} (kuah dan bumbu). "
                 "Isian dihitung terpisah.", wrap=360).pack(anchor="w")

    state = {"level": 1, "qty": 1}
    jumlah_bahan = {}          # nama bahan -> jumlah
    caption = tk.StringVar()
    total = tk.StringVar()
    ringkas = tk.StringVar()

    # Level pedas
    section(inner, "Level pedas", "Pilih tingkat kepedasan 1 sampai 5")
    baris = ctk.CTkFrame(inner, fg_color="transparent")
    baris.pack(fill="x")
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

    # Isian pilihan sendiri
    section(inner, "Isian seblak", "Atur jumlah tiap isian. Biarkan 0 kalau tidak mau.")
    kotak = card(inner, pady=6)
    kotak.pack(fill="x")
    for bahan in ctx.menu.bahan_custom():
        row = ctk.CTkFrame(kotak.body, fg_color="transparent")
        row.pack(fill="x", pady=5)
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left")
        label(info, bahan["nama"], 13, True).pack(anchor="w")
        label(info, f"+{money(bahan['harga'])} / porsi isian", 11, False,
              Colors.TEXT_MUTED).pack(anchor="w")
        Stepper(row, awal=0, minimum=0,
                saat_ubah=lambda n, b=bahan: ubah_bahan(b["nama"], n)
                ).pack(side="right")

    def ubah_bahan(nama, n):
        if n <= 0:
            jumlah_bahan.pop(nama, None)
        else:
            jumlah_bahan[nama] = n
        perbarui()

    def isian_terpilih():
        harga = {b["nama"]: b["harga"] for b in ctx.menu.bahan_custom()}
        hasil = []
        for nama, n in jumlah_bahan.items():
            hasil.append({"nama": f"{nama} x{n}" if n > 1 else nama,
                          "harga": harga[nama] * n})
        return hasil

    # Ringkasan & jumlah porsi
    section(inner, "Isian kamu")
    kartu = card(inner)
    kartu.pack(fill="x")
    ctk.CTkLabel(kartu.body, textvariable=ringkas, text_color=Colors.TEXT_BODY,
                 font=Fonts.get(12), anchor="w", justify="left", wraplength=320
                 ).pack(anchor="w")

    section(inner, "Jumlah porsi")

    def perbarui(*_):
        caption.set(f"Level {state['level']}  |  {LABEL_LEVEL.get(state['level'], '')}")
        pilihan = isian_terpilih()
        ringkas.set(", ".join(t["nama"] for t in pilihan) if pilihan
                    else "Belum ada isian dipilih.")
        satuan = product["harga"] + sum(t["harga"] for t in pilihan)
        total.set(f"Total: {money(satuan * state['qty'])}")

    def ubah_qty(n):
        state["qty"] = n
        perbarui()

    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=ubah_qty)
    stepper.pack(anchor="w")
    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        pilihan = isian_terpilih()
        if not pilihan:
            messagebox.showwarning("Racik Seblak", "Pilih minimal satu isian dulu.")
            return
        ctx.cart.tambah_menu(product, stepper.get(), state["level"], pilihan, kuah.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))
    pilih_level(1)
    return frame