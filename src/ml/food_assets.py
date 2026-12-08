import os
import re
from PIL import Image, ImageDraw

# Menyimpan aset gambar di src/assets/food/ agar konsisten dari direktori mana pun
ASSET_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "food"))

# Cache CTkImage agar tidak terhapus oleh garbage collector Tkinter
_IMAGE_CACHE: dict[tuple[str, int], object] = {}


def slugify_nama(nama: str) -> str:
    """Mengubah nama produk menjadi nama file aman, misal 'Kerupuk mawar' -> 'kerupuk_mawar'."""
    teks = nama.lower().strip()
    teks = re.sub(r"[^a-z0-9]+", "_", teks)
    return teks.strip("_")


def _buat_kanvas(bg_hex: str, size: int = 192) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Membuat kanvas 2x resolusi untuk hasil anti-aliasing yang halus."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Latar rounded-square lembut
    draw.rounded_rectangle([6, 6, size - 6, size - 6], radius=44, fill=bg_hex)
    return img, draw


def _gambar_ikon_makanan(nama: str) -> Image.Image:
    """Menggambar ilustrasi makanan khas seblak sesuai nama produk."""
    key = nama.lower().strip()

    # 1. KERUPUK & KERINGAN
    if "kerupuk mawar" in key:
        img, d = _buat_kanvas("#FDE8E8")
        for dx, dy, r, col in [
            (96, 66, 36, "#F8A5C2"), (68, 92, 34, "#F78FB3"), (124, 92, 34, "#F78FB3"),
            (76, 122, 32, "#F8A5C2"), (116, 122, 32, "#F8A5C2"), (96, 98, 34, "#FFF5F7"),
        ]:
            d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=col, outline="#E66767", width=4)
        d.ellipse([82, 84, 110, 112], fill="#F8A5C2", outline="#E66767", width=3)

    elif "kerupuk bawang" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.ellipse([40, 46, 146, 146], fill="#FFFBEB", outline="#D97706", width=5)
        d.ellipse([54, 60, 132, 132], fill="#FEF3C7", outline="#F59E0B", width=3)
        for px, py, col in [(76, 80, "#16A34A"), (110, 74, "#15803D"), (94, 102, "#B45309"), (74, 114, "#16A34A"), (114, 112, "#D97706")]:
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col)

    elif "kerupuk warna" in key:
        img, d = _buat_kanvas("#F3E8FF")
        for x, y, fill, out in [
            (46, 56, "#F472B6", "#DB2777"),
            (86, 48, "#FACC15", "#CA8A04"),
            (64, 92, "#4ADE80", "#16A34A"),
        ]:
            d.ellipse([x, y, x + 62, y + 62], fill=fill, outline=out, width=4)
            d.ellipse([x + 16, y + 16, x + 46, y + 46], fill="#FFFFFF", outline=out, width=2)

    elif "kerupuk udang" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.pieslice([34, 42, 158, 162], start=200, end=355, fill="#FDBA74", outline="#EA580C", width=5)
        d.pieslice([48, 66, 152, 166], start=205, end=350, fill="#FED7AA", outline="#EA580C", width=4)

    elif "siomay" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.polygon([(52, 136), (140, 136), (150, 76), (124, 58), (96, 74), (68, 58), (42, 76)], fill="#F59E0B", outline="#B45309", width=5)
        d.line([(74, 72), (68, 128)], fill="#B45309", width=4)
        d.line([(96, 76), (96, 128)], fill="#B45309", width=4)
        d.line([(118, 72), (124, 128)], fill="#B45309", width=4)

    elif "batagor" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.polygon([(96, 42), (152, 138), (40, 138)], fill="#D97706", outline="#92400E", width=5)
        d.polygon([(96, 62), (134, 128), (58, 128)], fill="#F59E0B")

    elif "cuanki lidah" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.rounded_rectangle([42, 64, 150, 128], radius=32, fill="#FBBF24", outline="#B45309", width=5)
        d.rounded_rectangle([58, 78, 134, 114], radius=18, fill="#FDE68A", outline="#D97706", width=3)

    elif "cuanki tahu" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.polygon([(96, 44), (150, 136), (42, 136)], fill="#D97706", outline="#92400E", width=5)
        d.ellipse([72, 92, 120, 132], fill="#FEF3C7", outline="#B45309", width=3)

    # 2. OLAHAN ACI
    elif "baso aci" in key:
        img, d = _buat_kanvas("#F1F5F9")
        for cx, cy, r in [(74, 84, 30), (120, 88, 28), (96, 122, 32)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#F8FAFC", outline="#94A3B8", width=4)
            d.ellipse([cx - 10, cy - 12, cx - 2, cy - 4], fill="#FFFFFF")

    elif "cilok" in key:
        img, d = _buat_kanvas("#FEE2E2")
        d.line([(44, 148), (148, 44)], fill="#92400E", width=7)
        for cx, cy in [(68, 124), (96, 96), (124, 68)]:
            d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill="#F8FAFC", outline="#64748B", width=4)
            d.arc([cx - 14, cy - 10, cx + 14, cy + 12], start=0, end=180, fill="#DC2626", width=5)

    elif "cireng" in key:
        img, d = _buat_kanvas("#FEF9C3")
        d.rounded_rectangle([40, 62, 152, 132], radius=28, fill="#FFFBEB", outline="#CA8A04", width=5)
        for px, py in [(68, 86), (112, 82), (88, 108), (126, 110)]:
            d.ellipse([px - 6, py - 4, px + 6, py + 4], fill="#FDE047")

    elif "cimol" in key:
        img, d = _buat_kanvas("#FEE2E2")
        for cx, cy in [(68, 76), (122, 74), (66, 122), (122, 120), (95, 98)]:
            d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill="#FEF3C7", outline="#D97706", width=4)
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill="#DC2626")

    # 3. BAKSO
    elif "bakso keju" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.ellipse([42, 42, 150, 150], fill="#A16207", outline="#713F12", width=5)
        d.pieslice([52, 52, 140, 140], start=20, end=160, fill="#FACC15", outline="#CA8A04", width=4)

    elif "bakso mercon" in key:
        img, d = _buat_kanvas("#FEE2E2")
        d.ellipse([42, 42, 150, 150], fill="#991B1B", outline="#7F1D1D", width=5)
        d.pieslice([54, 54, 138, 138], start=25, end=155, fill="#EF4444", outline="#FCA5A5", width=4)
        for sx, sy in [(84, 108), (104, 114), (94, 124)]:
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill="#FEF08A")

    elif "bakso ikan" in key:
        img, d = _buat_kanvas("#E0F2FE")
        d.ellipse([44, 44, 148, 148], fill="#F8FAFC", outline="#0284C7", width=5)
        d.arc([64, 64, 128, 128], start=200, end=320, fill="#BAE6FD", width=5)

    elif "bakso ayam" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.ellipse([44, 44, 148, 148], fill="#D6A87C", outline="#92400E", width=5)
        d.line([(74, 74), (118, 118)], fill="#78350F", width=5)
        d.line([(118, 74), (74, 118)], fill="#78350F", width=5)

    elif "bakso mini" in key:
        img, d = _buat_kanvas("#FFEDD5")
        for cx, cy in [(68, 82), (124, 82), (96, 124)]:
            d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill="#B45309", outline="#78350F", width=4)

    elif "bakso urat" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.ellipse([42, 42, 150, 150], fill="#92400E", outline="#451A03", width=5)
        for lx1, ly1, lx2, ly2 in [(68, 72, 92, 86), (104, 68, 126, 94), (66, 112, 98, 126), (106, 108, 124, 128)]:
            d.line([(lx1, ly1), (lx2, ly2)], fill="#D97706", width=4)

    elif "bakso" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.ellipse([42, 42, 150, 150], fill="#A16207", outline="#713F12", width=5)
        d.line([(72, 72), (120, 120)], fill="#451A03", width=6)
        d.line([(120, 72), (72, 120)], fill="#451A03", width=6)

    # 4. SOSIS
    elif "sosis mini" in key:
        img, d = _buat_kanvas("#FEE2E2")
        for x0 in [54, 102]:
            d.rounded_rectangle([x0, 56, x0 + 36, 138], radius=18, fill="#EF4444", outline="#991B1B", width=4)
            for y in [78, 96, 114]:
                d.line([(x0 + 8, y), (x0 + 28, y + 6)], fill="#FCA5A5", width=3)

    elif "sosis ayam" in key:
        img, d = _buat_kanvas("#FFE4E6")
        d.rounded_rectangle([72, 36, 120, 156], radius=24, fill="#FB7185", outline="#BE123C", width=5)
        for y in [64, 86, 108, 130]:
            d.line([(80, y), (112, y + 8)], fill="#FFE4E6", width=4)

    elif "sosis" in key:
        img, d = _buat_kanvas("#FEE2E2")
        d.rounded_rectangle([72, 36, 120, 156], radius=24, fill="#DC2626", outline="#7F1D1D", width=5)
        for y in [64, 86, 108, 130]:
            d.line([(80, y), (112, y + 8)], fill="#FCA5A5", width=4)

    # 5. SEAFOOD & OLAHAN IKAN
    elif "dumpling" in key:
        bg = "#FEF3C7" if "keju" in key else ("#FFE4E6" if "udang" in key else "#FFEDD5")
        accent = "#FACC15" if "keju" in key else ("#FB7185" if "udang" in key else "#F59E0B")
        img, d = _buat_kanvas(bg)
        d.ellipse([44, 70, 148, 148], fill="#FFFBEB", outline="#D97706", width=5)
        d.polygon([(66, 76), (76, 46), (96, 56), (116, 46), (126, 76)], fill="#FDE68A", outline="#D97706", width=4)
        d.ellipse([80, 96, 112, 126], fill=accent)

    elif "chikuwa" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.rounded_rectangle([46, 62, 146, 130], radius=22, fill="#FFFBEB", outline="#B45309", width=5)
        d.rectangle([68, 64, 124, 128], fill="#D97706")
        d.ellipse([40, 66, 62, 126], fill="#FDE68A", outline="#B45309", width=4)
        d.ellipse([46, 82, 56, 110], fill="#78350F")

    elif "crab stick" in key:
        img, d = _buat_kanvas("#FFE4E6")
        d.rounded_rectangle([42, 68, 150, 124], radius=18, fill="#FFFFFF", outline="#E11D48", width=5)
        d.rectangle([44, 68, 148, 90], fill="#F43F5E")
        for x in [66, 92, 118]:
            d.line([(x, 68), (x - 10, 124)], fill="#FDA4AF", width=4)

    elif "fish roll" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.ellipse([46, 46, 146, 146], fill="#F59E0B", outline="#B45309", width=5)
        d.ellipse([60, 60, 132, 132], fill="#FFFBEB", outline="#D97706", width=4)
        d.arc([74, 74, 118, 118], start=0, end=270, fill="#F59E0B", width=5)

    elif "fish cake" in key or "fish tofu" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.rounded_rectangle([46, 52, 146, 140], radius=20, fill="#FBBF24", outline="#B45309", width=5)
        d.rounded_rectangle([62, 68, 130, 124], radius=12, fill="#FEF3C7", outline="#D97706", width=3)

    elif "bola ikan" in key or "bola udang" in key:
        is_udang = "udang" in key
        img, d = _buat_kanvas("#FFE4E6" if is_udang else "#E0F2FE")
        fill_c = "#FDA4AF" if is_udang else "#F8FAFC"
        out_c = "#E11D48" if is_udang else "#0284C7"
        for cx, cy in [(72, 86), (120, 108)]:
            d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=fill_c, outline=out_c, width=5)

    elif "otak" in key:
        img, d = _buat_kanvas("#FEF3C7")
        d.rounded_rectangle([38, 68, 154, 124], radius=26, fill="#FDE68A", outline="#B45309", width=5)
        for x in [66, 96, 126]:
            d.line([(x, 74), (x - 8, 118)], fill="#92400E", width=5)

    # 6. TAHU
    elif "tahu kuning" in key:
        img, d = _buat_kanvas("#FEF9C3")
        d.rounded_rectangle([46, 46, 146, 146], radius=18, fill="#FACC15", outline="#A16207", width=5)

    elif "tahu pong" in key or "tahu kulit" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.rounded_rectangle([46, 46, 146, 146], radius=22, fill="#D97706", outline="#78350F", width=5)
        d.rounded_rectangle([64, 64, 128, 128], radius=14, fill="#F59E0B")

    elif "tahu bakso" in key:
        img, d = _buat_kanvas("#FFEDD5")
        d.polygon([(46, 140), (146, 140), (134, 56), (58, 56)], fill="#D97706", outline="#78350F", width=5)
        d.ellipse([68, 68, 124, 114], fill="#92400E", outline="#451A03", width=4)

    elif "tahu" in key:
        img, d = _buat_kanvas("#F1F5F9")
        d.rounded_rectangle([46, 46, 146, 146], radius=18, fill="#FFFFFF", outline="#94A3B8", width=5)

    # 7. TELUR
    elif "telur puyuh" in key:
        img, d = _buat_kanvas("#FEF3C7")
        for cx, cy in [(74, 96), (118, 96)]:
            d.ellipse([cx - 24, cy - 32, cx + 24, cy + 32], fill="#FFFBEB", outline="#A16207", width=4)
            for bx, by in [(cx - 8, cy - 10), (cx + 7, cy - 4), (cx - 4, cy + 12), (cx + 8, cy + 14)]:
                d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill="#78350F")

    else:  # Telur ayam / default
        img, d = _buat_kanvas("#FEF3C7")
        d.ellipse([44, 48, 112, 138], fill="#D97706", outline="#92400E", width=5)
        d.ellipse([86, 68, 152, 146], fill="#FFFFFF", outline="#CBD5E1", width=4)
        d.ellipse([104, 90, 134, 120], fill="#FACC15", outline="#EA580C", width=3)

    # Perkecil 2x ke 96x96 dengan LANCZOS agar tepi gambar halus
    return img.resize((96, 96), Image.Resampling.LANCZOS)


def ambil_gambar_produk(nama_produk: str, ukuran: int = 44):
    """
    Mengambil CTkImage untuk produk tertentu.
    Jika file src/assets/food/<nama_produk>.png sudah ada, langsung dimuat;
    jika belum ada, otomatis dibuat dan disimpan ke folder tersebut.
    """
    import customtkinter as ctk

    cache_key = (nama_produk.lower().strip(), ukuran)
    if cache_key in _IMAGE_CACHE:
        return _IMAGE_CACHE[cache_key]

    os.makedirs(ASSET_DIR, exist_ok=True)
    slug = slugify_nama(nama_produk)
    path_png = os.path.join(ASSET_DIR, f"{slug}.png")

    if os.path.exists(path_png):
        pil_img = Image.open(path_png).convert("RGBA")
    else:
        pil_img = _gambar_ikon_makanan(nama_produk)
        pil_img.save(path_png, format="PNG")

    ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(ukuran, ukuran))
    _IMAGE_CACHE[cache_key] = ctk_img
    return ctk_img