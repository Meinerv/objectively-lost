import customtkinter as ctk

from views.components.image_loader import muat_gambar
from views.components.theme import Colors
from .widgets import label, money, card, badge, small_button, muted, empty_state


def render_catalog(parent, items, ctx, setelah_toggle=None):
    """Daftar kartu menu yang dipakai Home, Menu, dan Favorit."""
    box = ctk.CTkFrame(parent, fg_color="transparent")

    if not items:
        empty_state(box, "Menu tidak ditemukan.")
        return box

    for item in items:
        kartu = card(box, padx=14, pady=12)
        kartu.pack(fill="x", pady=5)
        row = kartu.body

        aksi = ctk.CTkFrame(row, fg_color="transparent")
        aksi.pack(side="right", padx=(8, 0))

        foto = muat_gambar(item["id"], (84, 84))
        if foto:
            ctk.CTkLabel(row, text="", image=foto, width=84, height=84
                         ).pack(side="left", padx=(0, 12))

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)
        badge(info, item["kategori"]).pack(anchor="w")
        label(info, item["nama"], 14, True).pack(anchor="w", pady=(4, 0))
        label(info, item["deskripsi"], 11, False, Colors.TEXT_MUTED,
              wrap=140 if foto else 190).pack(anchor="w")
        label(info, money(item["harga"]), 13, True, Colors.PRIMARY).pack(anchor="w", pady=(4, 0))

        small_button(aksi, "Pilih", lambda p=item: ctx.go("detail", p),
                     primary=True, width=76).pack()

        aktif = ctx.customer.adalah_favorit(item)
        tombol = small_button(aksi, "Tersimpan" if aktif else "Simpan", None, width=76)

        def ubah(p=item, b=tombol):
            sekarang = ctx.customer.toggle_favorit(p)
            b.configure(text="Tersimpan" if sekarang else "Simpan")
            if setelah_toggle:
                setelah_toggle()

        tombol.configure(command=ubah)
        tombol.pack(pady=(6, 0))

    return box