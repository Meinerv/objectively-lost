from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

# src/assets/images/  (file ini ada di src/views/components/)
FOLDER_GAMBAR = Path(__file__).resolve().parents[2] / "assets" / "images"
EKSTENSI = (".png", ".jpg", ".jpeg", ".webp")

_cache: dict = {}


def cari_file(id_menu: str):
    """Cari src/assets/images/<ID>.png|jpg|jpeg|webp. None kalau tidak ada."""
    for ext in EKSTENSI:
        path = FOLDER_GAMBAR / f"{id_menu}{ext}"
        if path.exists():
            return path
    return None


def muat_gambar(id_menu: str, ukuran=(84, 84), radius=14):
    """Kembalikan CTkImage (dipotong rapi dari tengah, sudut membulat) atau None."""
    kunci = (id_menu, ukuran, radius)
    if kunci in _cache:
        return _cache[kunci]

    hasil = None
    path = cari_file(id_menu)
    if path is not None:
        try:
            skala = 2  # render 2x supaya tajam di layar HiDPI
            lebar, tinggi = ukuran[0] * skala, ukuran[1] * skala
            img = Image.open(path).convert("RGBA")
            img = ImageOps.fit(img, (lebar, tinggi), Image.LANCZOS)
            mask = Image.new("L", (lebar, tinggi), 0)
            ImageDraw.Draw(mask).rounded_rectangle(
                (0, 0, lebar, tinggi), radius=radius * skala, fill=255)
            img.putalpha(mask)
            hasil = ctk.CTkImage(light_image=img, dark_image=img, size=ukuran)
        except Exception:
            hasil = None  # file rusak: tampil tanpa gambar

    _cache[kunci] = hasil
    return hasil