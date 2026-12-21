import queue
import threading
import customtkinter as ctk
from views.components.image_loader import muat_gambar

from views.components.theme import Colors, Fonts
from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    harga_efektif,
    lengkapi_satu_menu_diskon,
)
from .widgets import (
    label, coret_label, money, page_frame, back_header, badge, muted, section,
    primary_button, small_button, tampilkan_favorit, Stepper,
)


def build(parent, ctx, produk):
    frame, inner = page_frame(parent)
    back_header(inner, "Detail Menu", lambda: ctx.go("menu"))

    state = {"produk": dict(produk), "qty": 1}
    menu_service = getattr(ctx.menu, "service", ctx.menu)
    if cache_diskon_tersedia():
        state["produk"] = lengkapi_satu_menu_diskon(
            state["produk"], ambil_topping_diskon_tercache(menu_service=menu_service)
        )

    foto = muat_gambar(produk["id"], (340, 190), radius=18)
    if foto:
        ctk.CTkLabel(inner, text="", image=foto).pack(pady=(4, 10))

    atas = ctk.CTkFrame(inner, fg_color="transparent")
    atas.pack(fill="x", pady=(2, 0))
    label(atas, produk["nama"], 20, True, wrap=240).pack(side="left")

    favorit = small_button(atas, "", None, width=104)
    favorit.pack(side="right")

    def perbarui_favorit():
        tampilkan_favorit(favorit, ctx.customer.adalah_favorit(produk))

    def ubah_favorit():
        ctx.customer.toggle_favorit(produk)
        perbarui_favorit()

    favorit.configure(command=ubah_favorit)
    perbarui_favorit()

    wadah_info = ctk.CTkFrame(inner, fg_color="transparent")
    wadah_info.pack(fill="x", pady=(8, 8))

    total = ctk.StringVar()

    def _perbarui_total(n=None):
        if n is not None:
            state["qty"] = n
        satuan = harga_efektif(state["produk"])
        total.set(f"Total: {money(satuan * state['qty'])}")

    def _render_info_harga():
        if not wadah_info.winfo_exists():
            return
        for w in wadah_info.winfo_children():
            w.destroy()

        p = state["produk"]
        diskon = int(p.get("diskon_persen", 0) or 0)
        sisa_hari = p.get("sisa_hari")
        harga_asli = int(float(p.get("harga_asli", p.get("harga", 0)) or 0))
        harga_diskon = int(float(p.get("harga_diskon", harga_asli) or harga_asli))
        hemat_rp = int(float(p.get("hemat_rp", max(0, harga_asli - harga_diskon)) or 0))
        ada_diskon = diskon > 0 and sisa_hari is not None and int(sisa_hari) > 0

        baris_badge = ctk.CTkFrame(wadah_info, fg_color="transparent")
        baris_badge.pack(fill="x")
        badge(baris_badge, p["kategori"]).pack(side="left")
        if ada_diskon:
            b_disc = badge(
                baris_badge,
                f"-{diskon}%",
                color=Colors.TEXT_ON_PRIMARY,
                bg=Colors.DANGER,
            )
            b_disc.configure(height=22, padx=8)
            b_disc.pack(side="left", padx=(8, 0))
            baris_harga = ctk.CTkFrame(wadah_info, fg_color="transparent")
            baris_harga.pack(fill="x", pady=(6, 0))
            coret_label(
                baris_harga, money(harga_asli), size=13, color=Colors.TEXT_MUTED
            ).pack(side="left")
            label(
                baris_harga, money(harga_diskon), 17, True, Colors.PRIMARY
            ).pack(side="left", padx=(8, 0))
            label(
                baris_harga, f"Hemat {money(hemat_rp)}", 11, True, Colors.SUCCESS
            ).pack(side="left", padx=(10, 0))

            info_stok = f"Sisa {sisa_hari} hari lagi"
            if p.get("stok_diskon"):
                info_stok += f"  •  Stok promo {p['stok_diskon']} pcs"
            muted(wadah_info, info_stok).pack(anchor="w", pady=(2, 0))
        else:
            label(baris_badge, money(harga_asli), 16, True, Colors.PRIMARY).pack(
                side="left", padx=12
            )

        _perbarui_total()

    _render_info_harga()

    label(inner, produk["deskripsi"], 13, False, Colors.TEXT_BODY, wrap=360).pack(anchor="w")

    if not cache_diskon_tersedia() and produk.get("kategori") in ("Topping", "Add Ons"):
        antrean: queue.Queue = queue.Queue()

        def _worker():
            try:
                antrean.put(ambil_topping_diskon_tercache(menu_service=menu_service))
            except Exception:
                antrean.put([])

        def _cek():
            if not frame.winfo_exists():
                return
            try:
                data_diskon = antrean.get_nowait()
            except queue.Empty:
                frame.after(100, _cek)
                return
            state["produk"] = lengkapi_satu_menu_diskon(state["produk"], data_diskon)
            _render_info_harga()

        threading.Thread(target=_worker, daemon=True).start()
        frame.after(100, _cek)

    if ctx.menu.adalah_custom(produk):
        muted(inner, "Racik sendiri: pilih isian apa saja dan berapa banyak, lalu atur level pedas dan kuah.",
              wrap=360).pack(anchor="w", pady=(16, 0))
        primary_button(inner, "Racik Seblak Sendiri", lambda: ctx.go("racik", state["produk"]), 48
                       ).pack(fill="x", pady=(14, 4))
        return frame

    if ctx.menu.butuh_kustomisasi(produk):
        muted(inner, "Atur level pedas, jenis kuah, dan topping di langkah berikutnya.",
              wrap=360).pack(anchor="w", pady=(16, 0))
        primary_button(inner, "Atur & Tambah", lambda: ctx.go("customize", state["produk"]), 48
                       ).pack(fill="x", pady=(14, 4))
        return frame

    section(inner, "Jumlah")
    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=_perbarui_total)
    stepper.pack(anchor="w")
    _perbarui_total(1)

    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        ctx.cart.tambah_menu(state["produk"], stepper.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))
    return frame