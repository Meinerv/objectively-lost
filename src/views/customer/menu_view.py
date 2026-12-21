import customtkinter as ctk

from .widgets import SearchBox, page_frame, title, muted, chip
from .catalog_view import render_catalog


def build(parent, ctx, data=None):
    """data: {"kategori": "Semua" | nama kategori, "keyword": teks pencarian}"""
    state = data if isinstance(data, dict) else {}
    kategori_aktif = state.get("kategori", "Semua")
    keyword = state.get("keyword", "")

    frame, inner = page_frame(parent)
    title(inner, "Menu").pack(anchor="w")

    SearchBox(inner, "Cari seblak, topping, minuman...",
              lambda teks: ctx.go("menu", {"kategori": kategori_aktif, "keyword": teks}),
              awal=keyword).pack(fill="x", pady=(10, 10))

    chips = ctk.CTkFrame(inner, fg_color="transparent")
    chips.pack(fill="x", pady=(0, 8))
    chips.columnconfigure((0, 1, 2), weight=1, uniform="chip")
    for i, nama in enumerate(["Semua"] + ctx.menu.kategori()):
        chip(chips, nama, nama == kategori_aktif,
             lambda n=nama: ctx.go("menu", {"kategori": n, "keyword": keyword})
             ).grid(row=i // 3, column=i % 3, sticky="ew", padx=2, pady=2)

    hasil = ctx.menu.menu(kategori_aktif, keyword)
    keterangan = f"{len(hasil)} menu"
    if keyword:
        keterangan += f" untuk \"{keyword}\""
    muted(inner, keterangan).pack(anchor="w", pady=(0, 2))

    render_catalog(inner, hasil, ctx).pack(fill="x")
    return frame
