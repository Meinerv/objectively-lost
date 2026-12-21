from tkinter import messagebox

import customtkinter as ctk

from views.components.icon_loader import muat_ikon
from views.components.theme import Colors, Fonts
from .widgets import (
    label, page_frame, back_header, title, section, card, muted, entry,
    primary_button, small_button,
)

INFO = {
    "Pusat Bantuan": [
        "Bagaimana cara memesan?",
        "Pilih menu, atur level pedas dan topping, lalu tambahkan ke keranjang dan checkout.",
        "Kapan pesanan bisa dibatalkan?",
        "Hanya saat statusnya masih Menunggu Konfirmasi.",
        "Bagaimana memakai poin?",
        "Centang Pakai poin di halaman checkout. 1 poin bernilai Rp 50.",
    ],
    "Syarat & Ketentuan": [
        "Pesanan yang sudah diproses tidak dapat dibatalkan.",
        "Harga sudah termasuk topping yang dipilih.",
        "Pembayaran QRIS pada aplikasi ini masih berupa simulasi.",
    ],
    "Tentang Seblakin": [
        "Seblakin adalah aplikasi pemesanan seblak dengan level pedas dan topping yang bisa diatur sendiri.",
        "Versi ini menyimpan data di memori, jadi data kembali kosong saat aplikasi ditutup.",
    ],
}


def _baris_menu(parent, teks, perintah, ikon=None):
    return ctk.CTkButton(
        parent, text=teks, anchor="w", height=46, corner_radius=14,
        image=muat_ikon(ikon, 18, Colors.PRIMARY) if ikon else None, compound="left",
        fg_color=Colors.BG_SURFACE, hover_color=Colors.PRIMARY_SOFT,
        text_color=Colors.TEXT_DARK, border_width=1, border_color=Colors.BORDER_LIGHT,
        font=Fonts.get(13), cursor="hand2", command=perintah,
    )


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent, padx=18, pady=18)
    title(inner, "Profile").pack(anchor="w")
    c = ctx.customer

    kartu = card(inner, pady=16)
    kartu.pack(fill="x", pady=(12, 4))
    atas = ctk.CTkFrame(kartu.body, fg_color="transparent")
    atas.pack(fill="x")
    nama = c.nama()
    avatar = ctk.CTkFrame(atas, width=56, height=56, corner_radius=28, fg_color=Colors.PRIMARY)
    avatar.pack_propagate(False)
    avatar.pack(side="left")
    label(avatar, (nama[:1] or "?").upper(), 24, True, Colors.TEXT_ON_PRIMARY,
          anchor="center").pack(expand=True)
    teks = ctk.CTkFrame(atas, fg_color="transparent")
    teks.pack(side="left", padx=12)
    label(teks, nama, 16, True).pack(anchor="w")
    label(teks, c.email(), 12, False, Colors.TEXT_MUTED).pack(anchor="w")

    section(inner, "Alamat", icon="location")
    alamat = entry(inner, "Alamat pengiriman")
    alamat.pack(fill="x", pady=(0, 4))
    alamat.insert(0, c.alamat())

    def simpan_alamat():
        berhasil, pesan = c.ubah_alamat(alamat.get())
        (messagebox.showinfo if berhasil else messagebox.showwarning)("Alamat", pesan)

    small_button(inner, "Simpan Alamat", simpan_alamat, primary=True, width=130
                 ).pack(anchor="e", pady=(2, 0))

    section(inner, "Aktivitas")
    for teks_menu, halaman, ikon in [("Menu Favorit", "favorite", "favorite"),
                                     ("Poin Loyalitas", "loyalty", "loyalty"),
                                     ("Riwayat Pesanan", "history", "history")]:
        _baris_menu(inner, teks_menu, lambda h=halaman: ctx.go(h), ikon).pack(fill="x", pady=3)

    section(inner, "Bantuan")
    for nama_menu in INFO:
        ikon = "help" if nama_menu == "Pusat Bantuan" else "info"
        _baris_menu(inner, nama_menu, lambda x=nama_menu: ctx.go("info", x), ikon
                    ).pack(fill="x", pady=3)

    def konfirmasi_logout():
        if messagebox.askyesno("Logout", "Yakin ingin keluar dari akun?"):
            ctx.on_logout()

    primary_button(inner, "Logout", konfirmasi_logout, 48,
                   image=muat_ikon("logout", 18, Colors.TEXT_ON_PRIMARY), compound="left"
                   ).pack(fill="x", pady=(22, 5))
    return frame


def build_info(parent, ctx, judul):
    frame, inner = page_frame(parent, padx=20, pady=20)
    back_header(inner, judul or "Informasi", lambda: ctx.go("profile"))
    kartu = card(inner, pady=14)
    kartu.pack(fill="x", pady=6)
    for i, baris in enumerate(INFO.get(judul, ["Informasi belum tersedia."])):
        tebal = judul == "Pusat Bantuan" and i % 2 == 0
        label(kartu.body, baris, 13 if tebal else 12, tebal,
              Colors.TEXT_DARK if tebal else Colors.TEXT_BODY, wrap=320
              ).pack(anchor="w", pady=(8 if tebal and i else 2, 0))
    return frame