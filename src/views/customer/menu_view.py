import queue
import threading
import customtkinter as ctk

from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    lengkapi_daftar_menu_diskon,
)
from .widgets import SearchBox, page_frame, title, muted, chip
from .catalog_view import render_catalog


def build(parent, ctx, data=None):
    """data: {"kategori": "Semua" | nama kategori, "keyword": teks pencarian}"""
    state = data if isinstance(data, dict) else {}
    kategori_aktif = state.get("kategori", "Semua")
    keyword = state.get("keyword", "")
    urutkan_diskon = kategori_aktif in ("Semua", "Topping", "Add Ons")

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

    hasil_awal = ctx.menu.menu(kategori_aktif, keyword)
    wadah = ctk.CTkFrame(inner, fg_color="transparent")
    wadah.pack(fill="x")

    def _render(daftar_diskon=None):
        if not wadah.winfo_exists():
            return
        for w in wadah.winfo_children():
            w.destroy()

        daftar = (
            lengkapi_daftar_menu_diskon(
                hasil_awal, daftar_diskon, urutkan_atas=urutkan_diskon
            )
            if daftar_diskon is not None
            else [dict(x) for x in hasil_awal]
        )

        jumlah_diskon = sum(1 for x in daftar if int(x.get("diskon_persen", 0)) > 0)
        keterangan = f"{len(daftar)} menu"
        if keyword:
            keterangan += f' untuk "{keyword}"'
        if jumlah_diskon > 0:
            keterangan += f"  •  {jumlah_diskon} sedang diskon"
        muted(wadah, keterangan).pack(anchor="w", pady=(0, 2))

        render_catalog(
            wadah,
            daftar,
            ctx,
            terapkan_diskon=(daftar_diskon is None),
            urutkan_diskon=urutkan_diskon,
        ).pack(fill="x")

    menu_service = getattr(ctx.menu, "service", ctx.menu)
    if cache_diskon_tersedia():
        _render(ambil_topping_diskon_tercache(menu_service=menu_service))
    else:
        _render(None)
        antrean: queue.Queue = queue.Queue()

        def _worker():
            try:
                antrean.put(ambil_topping_diskon_tercache(menu_service=menu_service))
            except Exception:
                antrean.put([])

        def _cek():
            if not wadah.winfo_exists():
                return
            try:
                data_diskon = antrean.get_nowait()
            except queue.Empty:
                wadah.after(100, _cek)
                return
            _render(data_diskon)

        threading.Thread(target=_worker, daemon=True).start()
        wadah.after(100, _cek)

    return frame