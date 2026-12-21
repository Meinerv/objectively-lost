# Komponen bersama untuk halaman customer (customtkinter).
# Gaya: bersih, tanpa gambar & ikon, hanya tipografi, warna, dan kartu.

import customtkinter as ctk
from views.components.icon_loader import muat_ikon
from views.components.theme import Colors, Fonts, Radius


def money(value) -> str:
    return "Rp " + f"{int(value):,}".replace(",", ".")


# ---------------------------------------------------------------- teks
def label(parent, text="", size=13, bold=False, color=Colors.TEXT_DARK,
          wrap=0, anchor="w", justify="left", **kw):
    return ctk.CTkLabel(
        parent, text=text, font=Fonts.get(size, "bold" if bold else "normal"),
        text_color=color, wraplength=wrap, anchor=anchor, justify=justify,
        fg_color="transparent", **kw,
    )


def coret_label(parent, text="", size=11, color=Colors.TEXT_MUTED,
                anchor="w", **kw):
    """Label dengan garis coret (strikethrough) untuk harga asli sebelum diskon."""
    font_dasar = Fonts.get(size, "normal")
    if isinstance(font_dasar, ctk.CTkFont):
        font_coret = ctk.CTkFont(
            family=font_dasar.cget("family"),
            size=font_dasar.cget("size"),
            weight=font_dasar.cget("weight"),
            overstrike=True,
        )
    elif isinstance(font_dasar, tuple) and len(font_dasar) >= 2:
        font_coret = ctk.CTkFont(
            family=font_dasar[0], size=font_dasar[1], overstrike=True
        )
    else:
        font_coret = ctk.CTkFont(size=size, overstrike=True)
    return ctk.CTkLabel(
        parent, text=text, font=font_coret, text_color=color,
        anchor=anchor, fg_color="transparent", **kw,
    )


def title(parent, text):
    return label(parent, text, 24, True, Colors.PRIMARY)


def heading(parent, text, wrap=0):
    return label(parent, text, 16, True, Colors.TEXT_DARK, wrap=wrap)


def muted(parent, text="", wrap=0, anchor="w"):
    return label(parent, text, 11, False, Colors.TEXT_MUTED, wrap=wrap, anchor=anchor)


def section(parent, text, subtitle=None, icon=None):
    gambar = muat_ikon(icon, 18, Colors.PRIMARY) if icon else None
    if gambar:
        baris = ctk.CTkFrame(parent, fg_color="transparent")
        baris.pack(anchor="w", pady=(18, 2))
        ctk.CTkLabel(baris, text="", image=gambar).pack(side="left", padx=(0, 6))
        label(baris, text, 15, True, Colors.TEXT_DARK).pack(side="left")
    else:
        label(parent, text, 15, True, Colors.TEXT_DARK).pack(anchor="w", pady=(18, 2))
    if subtitle:
        muted(parent, subtitle).pack(anchor="w", pady=(0, 6))


def divider(parent, pady=8):
    ctk.CTkFrame(parent, height=1, fg_color=Colors.BORDER_LIGHT, corner_radius=0
                 ).pack(fill="x", pady=pady)


def page_frame(parent, padx=16, pady=16):
    """Bingkai halaman: mengembalikan (frame_luar, isi)."""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    inner = ctk.CTkFrame(frame, fg_color="transparent")
    inner.pack(fill="x", padx=padx, pady=pady)
    return frame, inner


def back_header(parent, text, on_back):
    ctk.CTkButton(
        parent, text="Kembali", width=88, height=26,
        image=muat_ikon("back", 14, Colors.PRIMARY), compound="left", corner_radius=Radius.PILL,
        fg_color=Colors.PRIMARY_SOFT, hover_color=Colors.BG_HOVER,
        text_color=Colors.PRIMARY, font=Fonts.get(11, "bold"), cursor="hand2",
        command=on_back,
    ).pack(anchor="w")
    title(parent, text).pack(anchor="w", pady=(10, 4))


def empty_state(parent, text, action_text=None, action=None):
    box = ctk.CTkFrame(parent, fg_color=Colors.BG_SURFACE, corner_radius=Radius.LG,
                       border_width=1, border_color=Colors.BORDER_LIGHT)
    box.pack(fill="x", pady=12)
    label(box, text, 13, False, Colors.TEXT_MUTED, wrap=300, anchor="center",
          justify="center").pack(padx=16, pady=(22, 12 if action else 22))
    if action:
        small_button(box, action_text, action, primary=True, width=140).pack(pady=(0, 20))
    return box


# ---------------------------------------------------------------- tombol
def primary_button(parent, text, command, height=46, **kw):
    return ctk.CTkButton(
        parent, text=text, command=command, height=height, corner_radius=Radius.MD,
        fg_color=Colors.PRIMARY, hover_color=Colors.PRIMARY_HOVER,
        text_color=Colors.TEXT_ON_PRIMARY, font=Fonts.get(14, "bold"),
        cursor="hand2", **kw,
    )


def outline_button(parent, text, command, height=44, **kw):
    return ctk.CTkButton(
        parent, text=text, command=command, height=height, corner_radius=Radius.MD,
        fg_color=Colors.BG_SURFACE, hover_color=Colors.PRIMARY_SOFT,
        border_width=1, border_color=Colors.PRIMARY, text_color=Colors.PRIMARY,
        font=Fonts.get(14, "bold"), cursor="hand2", **kw,
    )


def small_button(parent, text, command, primary=False, width=84, height=32, icon=None):
    warna_teks = Colors.TEXT_ON_PRIMARY if primary else Colors.PRIMARY
    return ctk.CTkButton(
        parent, text=text, command=command, width=width, height=height,
        image=muat_ikon(icon, 14, warna_teks) if icon else None, compound="left",
        corner_radius=Radius.PILL, cursor="hand2", font=Fonts.get(12, "bold"),
        fg_color=Colors.PRIMARY if primary else Colors.PRIMARY_SOFT,
        hover_color=Colors.PRIMARY_HOVER if primary else Colors.BG_HOVER,
        text_color=Colors.TEXT_ON_PRIMARY if primary else Colors.PRIMARY,
    )


def chip(parent, text, active, command, height=34):
    return ctk.CTkButton(
        parent, text=text, command=command, width=10, height=height,
        corner_radius=Radius.PILL, cursor="hand2", font=Fonts.get(12, "bold" if active else "normal"),
        fg_color=Colors.PRIMARY if active else Colors.BG_SURFACE,
        hover_color=Colors.PRIMARY_HOVER if active else Colors.PRIMARY_SOFT,
        text_color=Colors.TEXT_ON_PRIMARY if active else Colors.TEXT_BODY,
        border_width=0 if active else 1, border_color=Colors.BORDER_LIGHT,
    )


def segmented(parent, values, awal=None, command=None):
    seg = ctk.CTkSegmentedButton(
        parent, values=list(values), command=command, height=38,
        corner_radius=Radius.MD, font=Fonts.get(12, "bold"),
        selected_color=Colors.PRIMARY, selected_hover_color=Colors.PRIMARY_HOVER,
        unselected_color=Colors.PRIMARY_SOFT, unselected_hover_color=Colors.BG_HOVER,
        text_color=Colors.TEXT_DARK, fg_color=Colors.PRIMARY_SOFT,
    )
    seg.set(awal if awal in values else list(values)[0])
    return seg


def tampilkan_favorit(tombol, aktif):
    """Atur teks + ikon tombol favorit sesuai status tersimpan."""
    tombol.configure(
        text="Tersimpan" if aktif else "Simpan",
        image=muat_ikon("heart_filled" if aktif else "heart", 14, Colors.PRIMARY),
        compound="left",
    )


def badge(parent, text, color=Colors.PRIMARY, bg=Colors.PRIMARY_SOFT):
    return ctk.CTkLabel(
        parent, text=text, font=Fonts.get(10, "bold"), text_color=color,
        fg_color=bg, corner_radius=Radius.PILL, padx=10, pady=2,
    )


def status_badge(parent, status):
    if status == "Selesai":
        return badge(parent, status, Colors.SUCCESS, Colors.SUCCESS_BG)
    if status == "Dibatalkan":
        return badge(parent, status, Colors.DANGER, Colors.DANGER_BG)
    return badge(parent, status, Colors.WARNING, Colors.WARNING_BG)


def entry(parent, placeholder="", height=42):
    return ctk.CTkEntry(
        parent, height=height, corner_radius=Radius.MD, border_width=1,
        border_color=Colors.BORDER, fg_color=Colors.BG_SURFACE,
        text_color=Colors.TEXT_DARK, placeholder_text=placeholder,
        placeholder_text_color=Colors.TEXT_MUTED, font=Fonts.get(13),
    )


# ---------------------------------------------------------------- kartu
class Card(ctk.CTkFrame):
    """Kartu putih; tambahkan isi ke `card.body`."""

    def __init__(self, parent, padx=14, pady=12, fg_color=Colors.BG_SURFACE):
        super().__init__(parent, fg_color=fg_color, corner_radius=Radius.LG,
                         border_width=1, border_color=Colors.BORDER_LIGHT)
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="x", padx=padx, pady=pady)


def card(parent, padx=14, pady=12, **kw):
    return Card(parent, padx=padx, pady=pady, **kw)


def kv_row(parent, left, right, bold=False, color=Colors.TEXT_DARK, right_color=None):
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=1)
    size = 15 if bold else 12
    label(row, left, size, bold, color).pack(side="left")
    label(row, right, size, bold, right_color or (Colors.PRIMARY if bold else color)
          ).pack(side="right")
    return row


# ---------------------------------------------------------------- stepper
class Stepper(ctk.CTkFrame):
    """Pengatur jumlah [-] n [+]. saat_ubah(nilai_baru) dipanggil tiap perubahan."""

    def __init__(self, parent, awal=1, minimum=1, saat_ubah=None):
        super().__init__(parent, fg_color=Colors.PRIMARY_SOFT, corner_radius=Radius.PILL)
        self.nilai = awal
        self.minimum = minimum
        self.saat_ubah = saat_ubah

        def tombol(teks, delta):
            return ctk.CTkButton(
                self, text=teks, width=32, height=32, corner_radius=Radius.PILL,
                fg_color=Colors.BG_SURFACE, hover_color=Colors.BG_HOVER,
                text_color=Colors.PRIMARY, font=Fonts.get(16, "bold"), cursor="hand2",
                command=lambda: self.atur(self.nilai + delta),
            )

        tombol("-", -1).pack(side="left", padx=(4, 0), pady=4)
        self.teks = ctk.CTkLabel(self, text=str(awal), width=36,
                                 font=Fonts.get(14, "bold"), text_color=Colors.TEXT_DARK)
        self.teks.pack(side="left")
        tombol("+", 1).pack(side="left", padx=(0, 4), pady=4)

    def atur(self, nilai):
        nilai = max(self.minimum, nilai)
        if nilai == self.nilai:
            return
        self.nilai = nilai
        self.teks.configure(text=str(nilai))
        if self.saat_ubah:
            self.saat_ubah(nilai)

    def get(self):
        return self.nilai


# ---------------------------------------------------------------- pencarian
class SearchBox(ctk.CTkFrame):
    def __init__(self, parent, placeholder, on_submit, awal=""):
        super().__init__(parent, fg_color="transparent")
        self.on_submit = on_submit
        self.entry = entry(self, placeholder, height=42)
        self.entry.pack(side="left", fill="x", expand=True)
        small_button(self, "Cari", self._submit, primary=True, width=64, height=42
                     ).pack(side="left", padx=(8, 0))
        self.entry.bind("<Return>", lambda _e: self._submit())
        if awal:
            self.entry.insert(0, awal)

    def teks(self):
        return self.entry.get().strip()

    def _submit(self):
        self.on_submit(self.teks())