import customtkinter as ctk

from views.components.theme import Colors, Fonts, Radius
from .widgets import label, badge, card, muted, section, small_button, money, status_badge
from .catalog_view import render_catalog
from views.components.icon_loader import muat_ikon


def build(parent, ctx, data=None):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    inner = ctk.CTkFrame(frame, fg_color="transparent")
    inner.pack(fill="x", padx=16, pady=16)

    _header(inner, ctx)
    _mode_pesanan(inner, ctx)
    _pesanan_aktif(inner, ctx)
    _promo(inner, ctx)
    _favorit(inner, ctx)
    return frame


def _header(parent, ctx):
    top = ctk.CTkFrame(parent, fg_color="transparent")
    top.pack(fill="x", pady=(0, 8))
    label(top, f"Halo, {ctx.customer.nama()}", 12, True, Colors.TEXT_MUTED).pack(side="left")
    badge(top, "SEBLAKIN").pack(side="right")

    line = ctk.CTkFrame(parent, fg_color="transparent")
    line.pack(anchor="w")
    label(line, "Customize Your ", 24, True).pack(side="left")
    label(line, "Spice,", 24, True, Colors.PRIMARY).pack(side="left")
    label(parent, "Enjoy Every Bite!", 24, True).pack(anchor="w")
    muted(parent, "Atur level pedas dan isian favoritmu sesuai selera."
          ).pack(anchor="w", pady=(4, 0))


def _mode_pesanan(parent, ctx):
    wrap = card(parent, padx=12, pady=12)
    wrap.pack(fill="x", pady=(16, 0))
    wrap.body.columnconfigure((0, 1), weight=1, uniform="mode")

    kartu, judul, sub, ikon = {}, {}, {}, {}
    for kolom, (mode, teks, ket) in enumerate([
        ("Pickup", "Pickup", "Ambil di outlet"),
        ("Delivery", "Delivery", "Diantar ke lokasi"),
    ]):
        k = ctk.CTkFrame(wrap.body, height=64, corner_radius=Radius.MD, border_width=1)
        k.grid(row=0, column=kolom, sticky="ew", padx=(0, 6) if kolom == 0 else (6, 0))
        k.pack_propagate(False)
        ada_ikon = muat_ikon(mode.lower(), 22, Colors.TEXT_DARK) is not None
        geser = 46 if ada_ikon else 14
        j = label(k, teks, 14, True)
        j.place(x=geser, y=21, anchor="w")
        s = label(k, ket, 11, False)
        s.place(x=geser, y=43, anchor="w")
        i = None
        if ada_ikon:
            i = ctk.CTkLabel(k, text="", width=22, height=22)
            i.place(x=14, y=32, anchor="w")
        kartu[mode], judul[mode], sub[mode], ikon[mode] = k, j, s, i
        for w in (k, j, s) + ((i,) if i else ()):
            w.bind("<Button-1>", lambda _e, m=mode: pilih(m))
            w.configure(cursor="hand2")

    def pilih(mode):
        ctx.tipe = mode
        for m in kartu:
            aktif = m == mode
            kartu[m].configure(fg_color=Colors.PRIMARY if aktif else Colors.BG_CREAM,
                               border_color=Colors.PRIMARY if aktif else Colors.BORDER_LIGHT)
            judul[m].configure(
                text_color=Colors.TEXT_ON_PRIMARY if aktif else Colors.TEXT_DARK)
            sub[m].configure(
                text_color=Colors.TEXT_ON_PRIMARY_SUB if aktif else Colors.TEXT_MUTED)
            if ikon[m] is not None:
                ikon[m].configure(image=muat_ikon(
                    m.lower(), 22, Colors.TEXT_ON_PRIMARY if aktif else Colors.TEXT_DARK))

    pilih(ctx.tipe)


def _pesanan_aktif(parent, ctx):
    aktif = ctx.order.pesanan_aktif()
    if not aktif:
        return
    order = aktif[0]
    section(parent, "Pesanan berjalan")
    kartu = card(parent)
    kartu.pack(fill="x")
    atas = ctk.CTkFrame(kartu.body, fg_color="transparent")
    atas.pack(fill="x")
    label(atas, f"Pesanan #{order['nomor']}", 14, True).pack(side="left")
    status_badge(atas, order["status"]).pack(side="right")
    label(kartu.body, f"{order['tipe']}  |  {money(order['total'])}", 12, False,
          Colors.TEXT_MUTED).pack(anchor="w", pady=(4, 8))
    small_button(kartu.body, "Lacak pesanan", lambda: ctx.go("tracking", order["nomor"]),
                 primary=True, width=130).pack(anchor="w")
    if len(aktif) > 1:
        muted(kartu.body, f"+{len(aktif) - 1} pesanan lain di tab Pesanan").pack(anchor="w", pady=(8, 0))


def _promo(parent, ctx):
    section(parent, "Promo hari ini", "Masukkan kodenya saat checkout", icon="promo")
    for promo in ctx.promo.daftar_promo():
        kartu = card(parent, padx=14, pady=12)
        kartu.pack(fill="x", pady=4)
        baris = ctk.CTkFrame(kartu.body, fg_color="transparent")
        baris.pack(fill="x")
        badge(baris, promo["kode"]).pack(side="left")
        label(baris, promo["deskripsi"], 11, False, Colors.TEXT_BODY, wrap=215
              ).pack(side="left", padx=(10, 0))


def _favorit(parent, ctx):
    label(parent, "THE CROWD FAVORITES", 10, True, Colors.PRIMARY).pack(anchor="w", pady=(22, 0))
    label(parent, "Big flavor. Happy bowls.", 20, True).pack(anchor="w", pady=(2, 0))
    muted(parent, "Tried, loved, and always worth another bite."
          ).pack(anchor="w", pady=(2, 8))
    render_catalog(parent, ctx.menu.menu_favorit(3), ctx).pack(fill="x")
