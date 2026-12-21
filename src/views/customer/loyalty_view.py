import customtkinter as ctk

from views.components.theme import Colors
from .widgets import (
    label, money, page_frame, back_header, section, card, muted, empty_state, kv_row,
)


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    back_header(inner, "Poin Loyalitas", lambda: ctx.go("profile"))

    c = ctx.customer
    saldo = c.saldo_poin()
    tier = c.info_tier()

    kartu = card(inner, pady=16, fg_color=Colors.PRIMARY_SOFT)
    kartu.pack(fill="x", pady=(4, 0))
    muted(kartu.body, "Saldo poin").pack(anchor="w")
    label(kartu.body, f"{saldo} poin", 30, True, Colors.PRIMARY).pack(anchor="w")
    label(kartu.body, f"Setara potongan {money(c.nilai_poin(saldo))}", 12, False,
          Colors.TEXT_BODY).pack(anchor="w", pady=(2, 0))

    section(inner, f"Tier {tier['tier']}")
    bar = ctk.CTkProgressBar(inner, height=10, corner_radius=5,
                             progress_color=Colors.PRIMARY, fg_color=Colors.BORDER_LIGHT)
    bar.set(tier["progres"])
    bar.pack(fill="x", pady=(2, 6))
    if tier["berikutnya"]:
        muted(inner, f"{tier['sisa']} poin lagi menuju {tier['berikutnya']} "
                     f"(total diperoleh {tier['total']} poin)").pack(anchor="w")
    else:
        muted(inner, f"Tier tertinggi tercapai (total diperoleh {tier['total']} poin)"
              ).pack(anchor="w")

    section(inner, "Cara kerja")
    aturan = card(inner)
    aturan.pack(fill="x")
    kv_row(aturan.body, "Belanja", f"{money(c.rupiah_per_poin)} = 1 poin")
    kv_row(aturan.body, "Tukar", f"1 poin = {money(c.nilai_satu_poin)}")
    muted(aturan.body, "Poin masuk saat pesanan selesai dan dipakai di halaman checkout."
          , wrap=320).pack(anchor="w", pady=(6, 0))

    section(inner, "Riwayat poin")
    riwayat = list(reversed(c.riwayat_poin()))
    if not riwayat:
        empty_state(inner, "Belum ada aktivitas poin.")
        return frame
    daftar = card(inner)
    daftar.pack(fill="x")
    for r in riwayat:
        tambah = r["Jenis"] == "Penambahan"
        kv_row(daftar.body, r["Jenis"],
               f"{'+' if tambah else '-'}{r['Jumlah Poin']}  (saldo {r['Saldo Akhir']})",
               right_color=Colors.SUCCESS if tambah else Colors.DANGER)
    return frame
