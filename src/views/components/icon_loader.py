from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageColor, ImageOps

# src/assets/icons/  (file ini ada di src/views/components/)
FOLDER_IKON = Path(__file__).resolve().parents[2] / "assets" / "icons"

_cache: dict = {}


def muat_ikon(nama: str, ukuran: int = 22, warna: str | None = None):
    """Muat src/assets/icons/<nama>.png sebagai CTkImage, atau None kalau tidak ada.

    warna : hex (mis. Colors.PRIMARY). Ikon diwarnai ulang dengan warna ini,
            jadi satu file hitam/putih bisa dipakai untuk semua keadaan.
    """
    kunci = (nama, ukuran, warna)
    if kunci in _cache:
        return _cache[kunci]

    hasil = None
    path = FOLDER_IKON / f"{nama}.png"
    if path.exists():
        try:
            img = Image.open(path).convert("RGBA")
            sisi = ukuran * 2  # render 2x supaya tajam di layar HiDPI
            img = img.resize((sisi, sisi), Image.LANCZOS)

            if warna:
                alpha = img.getchannel("A")
                if alpha.getextrema()[0] == 255:
                    # PNG tanpa transparansi (latar putih): pakai gelap-terangnya sebagai bentuk
                    alpha = ImageOps.invert(img.convert("L"))
                r, g, b = ImageColor.getrgb(warna)[:3]
                img = Image.new("RGBA", img.size, (r, g, b, 255))
                img.putalpha(alpha)

            hasil = ctk.CTkImage(light_image=img, dark_image=img, size=(ukuran, ukuran))
        except Exception:
            hasil = None  # file rusak: tampil tanpa ikon

    _cache[kunci] = hasil
    return hasil