from pathlib import Path
import customtkinter as ctk

# Lokasi direktori proyek & aset (src/)
COMPONENTS_DIR = Path(__file__).resolve().parent
VIEWS_DIR = COMPONENTS_DIR.parent
SRC_DIR = VIEWS_DIR.parent

ASSETS_DIR = SRC_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
ICONS_DIR = ASSETS_DIR / "icons"
FONTS_DIR = ASSETS_DIR / "fonts"


class Colors:
    # Warna merek utama (nuansa kuah merah & krem hangat)
    PRIMARY = "#C83E26"
    PRIMARY_HOVER = "#B0331D"
    PRIMARY_SOFT = "#FBEAE6"
    PRIMARY_LIGHT = "#FBEAE6"
    ACCENT = "#E27A2A"

    # Latar & permukaan
    BG_CREAM = "#FAF4EE"
    BG_SURFACE = "#FFFFFF"
    BG_SUBTLE = "#F2E7DC"
    BG_HOVER = "#EFE4D8"

    # Border & pembatas
    BORDER = "#BDBDBD"
    BORDER_LIGHT = "#D9D1C7"
    DIVIDER = "#C9C2BA"

    # Teks
    TEXT_DARK = "#1E1E1E"
    TEXT_BODY = "#3A3A3A"
    TEXT_MUTED = "#7A7A7A"
    TEXT_ON_PRIMARY = "#FFFFFF"
    TEXT_ON_PRIMARY_SUB = "#F7EAE5"

    # Status
    SUCCESS = "#2E7D32"
    SUCCESS_BG = "#E8F5E9"
    WARNING = "#ED6C02"
    WARNING_BG = "#FFF3E0"
    DANGER = "#D32F2F"
    DANGER_BG = "#FFEBEE"


class Radius:
    NONE = 0
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    SHEET = 32
    PILL = 999


class Spacing:
    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32


class Fonts:
    FAMILY = "Segoe UI"

    @classmethod
    def get(cls, size: int = 13, weight: str = "normal") -> ctk.CTkFont:
        return ctk.CTkFont(family=cls.FAMILY, size=size, weight=weight)

    @classmethod
    def display(cls) -> ctk.CTkFont:
        return cls.get(32, "bold")

    @classmethod
    def h1(cls) -> ctk.CTkFont:
        return cls.get(26, "bold")

    @classmethod
    def h2(cls) -> ctk.CTkFont:
        return cls.get(20, "bold")

    @classmethod
    def h3(cls) -> ctk.CTkFont:
        return cls.get(16, "bold")

    @classmethod
    def body(cls) -> ctk.CTkFont:
        return cls.get(13, "normal")

    @classmethod
    def body_bold(cls) -> ctk.CTkFont:
        return cls.get(13, "bold")

    @classmethod
    def caption(cls) -> ctk.CTkFont:
        return cls.get(11, "normal")

    @classmethod
    def caption_bold(cls) -> ctk.CTkFont:
        return cls.get(11, "bold")

    @classmethod
    def button(cls) -> ctk.CTkFont:
        return cls.get(15, "bold")


def image_path(filename: str) -> Path:
    return IMAGES_DIR / filename


def icon_path(filename: str) -> Path:
    return ICONS_DIR / filename


def font_path(filename: str) -> Path:
    return FONTS_DIR / filename