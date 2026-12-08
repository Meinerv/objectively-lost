import customtkinter as ctk
from views.components.image_loader import muat_gambar

from views.components.theme import Colors, Fonts
from .widgets import (
    label, money, page_frame, back_header, badge, muted, section,
    primary_button, small_button, Stepper,
)


def build(parent, ctx, produk):
    frame, inner = page_frame(parent)
    back_header(inner, "Detail Menu", lambda: ctx.go("menu"))

    foto = muat_gambar(produk["id"], (340, 190), radius=18)
    if foto:
        ctk.CTkLabel(inner, text="", image=foto).pack(pady=(4, 10))

    atas = ctk.CTkFrame(inner, fg_color="transparent")
    atas.pack(fill="x", pady=(2, 0))
    label(atas, produk["nama"], 20, True, wrap=240).pack(side="left")

    favorit = small_button(atas, "", None, width=84)
    favorit.pack(side="right")

    def perbarui_favorit():
        favorit.configure(text="Tersimpan" if ctx.customer.adalah_favorit(produk) else "Simpan")

    def ubah_favorit():
        ctx.customer.toggle_favorit(produk)
        perbarui_favorit()

    favorit.configure(command=ubah_favorit)
    perbarui_favorit()

    info = ctk.CTkFrame(inner, fg_color="transparent")
    info.pack(fill="x", pady=(8, 8))
    badge(info, produk["kategori"]).pack(side="left")
    label(info, money(produk["harga"]), 16, True, Colors.PRIMARY).pack(side="left", padx=12)

    label(inner, produk["deskripsi"], 13, False, Colors.TEXT_BODY, wrap=360).pack(anchor="w")

    if ctx.menu.adalah_custom(produk):
        muted(inner, "Racik sendiri: pilih isian apa saja dan berapa banyak, lalu atur level pedas dan kuah.",
              wrap=360).pack(anchor="w", pady=(16, 0))
        primary_button(inner, "Racik Seblak Sendiri", lambda: ctx.go("racik", produk), 48
                       ).pack(fill="x", pady=(14, 4))
        return frame

    if ctx.menu.butuh_kustomisasi(produk):
        muted(inner, "Atur level pedas, jenis kuah, dan topping di langkah berikutnya.",
              wrap=360).pack(anchor="w", pady=(16, 0))
        primary_button(inner, "Atur & Tambah", lambda: ctx.go("customize", produk), 48
                       ).pack(fill="x", pady=(14, 4))
        return frame

    section(inner, "Jumlah")
    total = ctk.StringVar()

    def perbarui_total(n):
        total.set(f"Total: {money(produk['harga'] * n)}")

    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=perbarui_total)
    stepper.pack(anchor="w")
    perbarui_total(1)

    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        ctx.cart.tambah_menu(produk, stepper.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))
    return frame