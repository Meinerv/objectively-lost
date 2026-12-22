import random
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from views.components.theme import Colors, Radius
from ml.gudang_service import hitung_diskon_items_order
from .widgets import (
    label, money, page_frame, title, section, card, muted, empty_state,
    divider, kv_row, primary_button, outline_button,
)
from views.components.icon_loader import muat_ikon

PUTIH = "#FFFFFF"


def _gambar_qr(parent, seed, ukuran=25, sel=9):
    """QR acak untuk simulasi (bukan kode pembayaran asli)."""
    sisi = ukuran * sel
    canvas = tk.Canvas(parent, width=sisi, height=sisi, bg=PUTIH, highlightthickness=0)
    rnd = random.Random(seed)
    ink = Colors.TEXT_DARK

    def finder(x0, y0):
        canvas.create_rectangle(x0 * sel, y0 * sel, (x0 + 7) * sel, (y0 + 7) * sel, fill=ink, outline=ink)
        canvas.create_rectangle((x0 + 1) * sel, (y0 + 1) * sel, (x0 + 6) * sel, (y0 + 6) * sel, fill=PUTIH, outline=PUTIH)
        canvas.create_rectangle((x0 + 2) * sel, (y0 + 2) * sel, (x0 + 5) * sel, (y0 + 5) * sel, fill=ink, outline=ink)

    def zona_finder(x, y):
        return (x < 8 and y < 8) or (x >= ukuran - 8 and y < 8) or (x < 8 and y >= ukuran - 8)

    for y in range(ukuran):
        for x in range(ukuran):
            if not zona_finder(x, y) and rnd.random() < 0.5:
                canvas.create_rectangle(x * sel, y * sel, (x + 1) * sel, (y + 1) * sel, fill=ink, outline=ink)
    finder(0, 0)
    finder(ukuran - 7, 0)
    finder(0, ukuran - 7)
    return canvas


def build_kosong(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    title(inner, "QRIS").pack(anchor="w")
    empty_state(inner, "Tidak ada pembayaran QRIS yang menunggu.\nPesan dulu, lalu bayar lewat QRIS di sini.",
                "Lihat Menu", lambda: ctx.go("menu"))
    return frame


def build(parent, ctx, nomor):
    frame, inner = page_frame(parent)
    title(inner, "Pembayaran").pack(anchor="w")

    order = ctx.payment.pesanan(nomor)
    if order is None:
        empty_state(inner, "Pesanan tidak ditemukan.", "Ke Pesanan", lambda: ctx.go("orders"))
        return frame

    subtotal_asli, diskon_topping = hitung_diskon_items_order(order.get("items", []))
    diskon_promo = int(float(order.get("diskon_promo") or 0))
    potongan_poin = int(float(order.get("potongan_poin") or 0))
    total_hemat = diskon_topping + diskon_promo + potongan_poin

    ringkas = card(inner, pady=14)
    ringkas.pack(fill="x", pady=10)
    label(ringkas.body, f"Pesanan #{order['nomor']}", 14, True).pack(anchor="w")
    label(ringkas.body, f"{order['tipe']}  |  {order['pembayaran']}", 12, False,
          Colors.TEXT_MUTED).pack(anchor="w")
    label(ringkas.body, money(order["total"]), 26, True, Colors.PRIMARY).pack(anchor="w", pady=(8, 0))

    if total_hemat > 0:
        divider(ringkas.body, pady=8)
        if diskon_topping > 0:
            kv_row(ringkas.body, "Harga normal", money(subtotal_asli), color=Colors.TEXT_MUTED)
            kv_row(ringkas.body, "Diskon topping", f"-{money(diskon_topping)}", color=Colors.SUCCESS)
        kv_row(ringkas.body, "Subtotal", money(order["subtotal"]))
        if diskon_promo > 0:
            kv_row(ringkas.body, f"Promo {order['kode_promo']}", f"-{money(diskon_promo)}",
                   color=Colors.SUCCESS)
        if potongan_poin > 0:
            kv_row(ringkas.body, f"Poin ({order['poin_dipakai']})", f"-{money(potongan_poin)}",
                   color=Colors.SUCCESS)
        label(ringkas.body, f"Total hemat {money(total_hemat)}", 11, True, Colors.SUCCESS
              ).pack(anchor="w", pady=(6, 0))

    def ke_tracking():
        ctx.go("tracking", nomor)

    if order["status"] == "Dibatalkan":
        muted(inner, "Pesanan ini sudah dibatalkan.").pack(pady=10)
    elif order["status_bayar"] == "Lunas":
        label(inner, " Pembayaran sudah diterima.", 13, True, Colors.SUCCESS,
              image=muat_ikon("check", 16, Colors.SUCCESS), compound="left").pack(pady=10)
    elif ctx.payment.perlu_bayar_online(order):
        section(inner, "Scan QRIS", "Simulasi - tidak ada uang yang sebenarnya dipindahkan")
        kotak = ctk.CTkFrame(inner, fg_color=PUTIH, corner_radius=Radius.LG,
                             border_width=1, border_color=Colors.BORDER_LIGHT)
        kotak.pack(pady=6)
        _gambar_qr(kotak, nomor).pack(padx=18, pady=18)
        muted(inner, f"Referensi: {ctx.payment.referensi(order)}", anchor="center"
              ).pack(fill="x", pady=(6, 10))

        def bayar():
            berhasil, pesan = ctx.payment.konfirmasi(nomor)
            if not berhasil:
                messagebox.showwarning("Pembayaran", pesan)
                return
            messagebox.showinfo("Pembayaran", pesan)
            ke_tracking()

        primary_button(inner, "Saya Sudah Bayar", bayar, 48).pack(fill="x", pady=4)
    else:
        label(inner, "Bayar tunai saat pesanan diambil / diterima.", 13, False,
              wrap=360).pack(pady=10)

    outline_button(inner, "Lacak Pesanan", ke_tracking).pack(fill="x", pady=4)
    if order["status_bayar"] == "Belum Dibayar" and order["status"] != "Dibatalkan":
        muted(inner, "Kamu juga bisa membayar nanti lewat tombol QR di navigasi bawah.",
              wrap=360, anchor="center").pack(fill="x", pady=(4, 0))
    return frame