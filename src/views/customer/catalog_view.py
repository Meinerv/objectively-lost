import customtkinter as ctk

from views.components.image_loader import muat_gambar
from views.components.theme import Colors
from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    lengkapi_daftar_menu_diskon,
)
from .widgets import (
    label, coret_label, money, card, badge, small_button, empty_state, tampilkan_favorit,
)


def render_catalog(
    parent,
    items,
    ctx,
    setelah_toggle=None,
    terapkan_diskon=True,
    urutkan_diskon=False,
):
    """Daftar kartu menu yang dipakai Home, Menu, dan Favorit."""
    box = ctk.CTkFrame(parent, fg_color="transparent")

    daftar = [dict(x) for x in (items or [])]
    if terapkan_diskon and daftar and cache_diskon_tersedia():
        menu_service = getattr(ctx.menu, "service", ctx.menu)
        daftar_diskon = ambil_topping_diskon_tercache(menu_service=menu_service)
        daftar = lengkapi_daftar_menu_diskon(
            daftar, daftar_diskon, urutkan_atas=urutkan_diskon
        )
    elif urutkan_diskon and daftar:
        daftar.sort(
            key=lambda x: (
                0 if int(x.get("diskon_persen", 0)) > 0 else 1,
                -int(x.get("diskon_persen", 0)),
                int(x.get("sisa_hari", 9999)) if x.get("sisa_hari") is not None else 9999,
            )
        )

    if not daftar:
        empty_state(box, "Menu tidak ditemukan.")
        return box

    for item in daftar:
        diskon = int(item.get("diskon_persen", 0) or 0)
        sisa_hari = item.get("sisa_hari")
        harga_asli = int(float(item.get("harga_asli", item.get("harga", 0)) or 0))
        harga_diskon = int(float(item.get("harga_diskon", harga_asli) or harga_asli))
        hemat_rp = int(float(item.get("hemat_rp", max(0, harga_asli - harga_diskon)) or 0))
        ada_diskon = diskon > 0 and (sisa_hari is None or int(sisa_hari) > 0)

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

        baris_badge = ctk.CTkFrame(info, fg_color="transparent")
        baris_badge.pack(anchor="w")
        badge(baris_badge, item["kategori"]).pack(side="left")
        if ada_diskon:
            b_disc = badge(
                baris_badge,
                f"-{diskon}%",
                color=Colors.TEXT_ON_PRIMARY,
                bg=Colors.DANGER,
            )
            b_disc.configure(height=20, padx=7)
            b_disc.pack(side="left", padx=(6, 0))

        lebar_wrap = 140 if foto else 190
        label(info, item["nama"], 14, True, wrap=lebar_wrap).pack(anchor="w", pady=(4, 0))
        label(info, item["deskripsi"], 11, False, Colors.TEXT_MUTED,
              wrap=lebar_wrap).pack(anchor="w")

        if ada_diskon:
            baris_harga = ctk.CTkFrame(info, fg_color="transparent")
            baris_harga.pack(anchor="w", pady=(4, 0))
            coret_label(
                baris_harga, money(harga_asli), size=10, color=Colors.TEXT_MUTED
            ).pack(side="left")
            label(
                baris_harga, money(harga_diskon), 13, True, Colors.PRIMARY
            ).pack(side="left", padx=(5, 0))

            teks_hemat = f"Hemat {money(hemat_rp)}"
            if sisa_hari is not None:
                teks_hemat += f" • Sisa {sisa_hari} hr"
            label(info, teks_hemat, 10, True, Colors.SUCCESS, wrap=lebar_wrap).pack(anchor="w")
        else:
            label(info, money(harga_asli), 13, True, Colors.PRIMARY).pack(anchor="w", pady=(4, 0))

        small_button(aksi, "Pilih", lambda p=item: ctx.go("detail", p), primary=True, width=98).pack()

        aktif = ctx.customer.adalah_favorit(item)
        tombol = small_button(aksi, "", None, width=98)
        tampilkan_favorit(tombol, aktif)

        def ubah(p=item, b=tombol):
            sekarang = ctx.customer.toggle_favorit(p)
            tampilkan_favorit(b, sekarang)
            if setelah_toggle:
                setelah_toggle()

        tombol.configure(command=ubah)
        tombol.pack(pady=(6, 0))

    return box