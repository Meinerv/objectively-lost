import queue
import threading
import customtkinter as ctk

from views.components.theme import Colors, Radius
from .widgets import (
    label, coret_label, badge, card, muted, section, small_button, money, status_badge,
)
from .catalog_view import render_catalog
from views.components.icon_loader import muat_ikon
from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
)


def build(parent, ctx, data=None):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    inner = ctk.CTkFrame(frame, fg_color="transparent")
    inner.pack(fill="x", padx=16, pady=16)

    _header(inner, ctx)
    _mode_pesanan(inner, ctx)
    _pesanan_aktif(inner, ctx)
    _promo(inner, ctx)
    _topping_diskon(inner, ctx)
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


def _ambil_gambar_aman(nama: str, ukuran: int = 46):
    try:
        from ml.food_assets import ambil_gambar_produk
        return ambil_gambar_produk(nama, ukuran=ukuran)
    except Exception:
        return None


def _saring_dan_urutkan_diskon(items: list[dict]) -> list[dict]:
    """Pastikan hanya barang segar (belum kadaluarsa) yang lolos, urut diskon terbesar -> terkecil."""
    layak = [
        it for it in items
        if int(it.get("diskon_persen", 0)) > 0
        and not it.get("sudah_kadaluarsa", False)
        and it.get("sisa_hari") is not None
        and int(it.get("sisa_hari", 0)) > 0
        and int(it.get("stok_lama", 0)) > 0
    ]
    layak.sort(
        key=lambda x: (
            -int(x.get("diskon_persen", 0)),
            int(x.get("sisa_hari", 9999)),
            str(x.get("nama", "")).lower(),
        )
    )
    return layak


def _topping_diskon(parent, ctx):
    state = {"memuat": False, "scroll": None}
    antrean: queue.Queue = queue.Queue()

    # Header section dengan tombol geser kiri/kanan + Refresh
    baris_judul = ctk.CTkFrame(parent, fg_color="transparent")
    baris_judul.pack(fill="x", pady=(18, 2))

    judul_kiri = ctk.CTkFrame(baris_judul, fg_color="transparent")
    judul_kiri.pack(side="left")
    ikon_promo = muat_ikon("promo", 18, Colors.PRIMARY)
    if ikon_promo:
        ctk.CTkLabel(judul_kiri, text="", image=ikon_promo).pack(side="left", padx=(0, 6))
    lbl_judul = label(judul_kiri, "Topping Diskon", 15, True, Colors.TEXT_DARK)
    lbl_judul.pack(side="left")

    kontrol = ctk.CTkFrame(baris_judul, fg_color="transparent")
    kontrol.pack(side="right")

    def _geser(arah: int):
        sf = state.get("scroll")
        if sf is None or not sf.winfo_exists():
            return
        try:
            canvas = sf._parent_canvas
            awal, akhir = canvas.xview()
            lebar_terlihat = max(akhir - awal, 0.01)
            if lebar_terlihat >= 1.0:
                return
            langkah = lebar_terlihat * 0.75 * arah
            target = max(0.0, min(1.0 - lebar_terlihat, awal + langkah))
            canvas.xview_moveto(target)
        except Exception:
            pass

    btn_kiri = small_button(kontrol, "<", lambda: _geser(-1), primary=False, width=28, height=26)
    btn_kiri.pack(side="left", padx=(0, 4))
    btn_kanan = small_button(kontrol, ">", lambda: _geser(1), primary=False, width=28, height=26)
    btn_kanan.pack(side="left", padx=(0, 6))
    small_button(
        kontrol, "Refresh", lambda: _muat_data(paksa=True),
        primary=False, width=70, height=26,
    ).pack(side="left")

    muted(
        parent,
        "Urut diskon terbesar • Geser samping • Masih segar",
        wrap=320,
    ).pack(anchor="w", pady=(0, 6))

    wadah = ctk.CTkFrame(parent, fg_color="transparent")
    wadah.pack(fill="x")

    def _bersihkan():
        state["scroll"] = None
        for w in wadah.winfo_children():
            w.destroy()

    def _render_pesan(teks: str):
        _bersihkan()
        btn_kiri.configure(state="disabled")
        btn_kanan.configure(state="disabled")
        k = card(wadah, padx=14, pady=12)
        k.pack(fill="x", pady=4)
        muted(k.body, teks, wrap=300).pack(anchor="w")

    def _kartu_diskon(container, item: dict, terakhir: bool = False):
        kartu = ctk.CTkFrame(
            container,
            width=256,
            height=138,
            fg_color=Colors.BG_SURFACE,
            corner_radius=Radius.LG,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
        )
        kartu.pack(side="left", padx=(0, 0 if terakhir else 10), pady=(2, 4))
        kartu.pack_propagate(False)

        isi = ctk.CTkFrame(kartu, fg_color="transparent")
        isi.pack(fill="both", expand=True, padx=12, pady=10)

        # Bagian atas: gambar produk + badge diskon + sisa hari + nama
        atas = ctk.CTkFrame(isi, fg_color="transparent")
        atas.pack(fill="x")

        gbr = _ambil_gambar_aman(item["nama"], ukuran=46)
        if gbr is not None:
            ctk.CTkLabel(atas, text="", image=gbr, width=46, height=46).pack(
                side="left", anchor="n", pady=(2, 0)
            )

        info_atas = ctk.CTkFrame(atas, fg_color="transparent")
        info_atas.pack(side="left", fill="x", expand=True, padx=(10, 0) if gbr is not None else 0)

        baris_meta = ctk.CTkFrame(info_atas, fg_color="transparent")
        baris_meta.pack(fill="x")
        lbl_disc = badge(
            baris_meta,
            f"-{item['diskon_persen']}%",
            color=Colors.TEXT_ON_PRIMARY,
            bg=Colors.DANGER,
        )
        lbl_disc.configure(height=22, padx=8)
        lbl_disc.pack(side="left")
        label(
            baris_meta,
            f"Sisa {item['sisa_hari']} hr",
            10, True, Colors.WARNING,
        ).pack(side="right")

        label(
            info_atas,
            item["nama"],
            13, True, Colors.TEXT_DARK,
            wrap=176 if gbr is not None else 224,
        ).pack(anchor="w", pady=(4, 0))

        # Bagian bawah: harga coret -> harga diskon + nominal hemat + stok
        bawah = ctk.CTkFrame(isi, fg_color="transparent")
        bawah.pack(side="bottom", fill="x")

        baris_harga = ctk.CTkFrame(bawah, fg_color="transparent")
        baris_harga.pack(fill="x")
        coret_label(
            baris_harga, money(item["harga_asli"]), size=11, color=Colors.TEXT_MUTED
        ).pack(side="left")
        label(
            baris_harga, money(item["harga_diskon"]), 14, True, Colors.PRIMARY
        ).pack(side="left", padx=(6, 0))
        label(
            baris_harga, f"Hemat {money(item['hemat_rp'])}", 10, True, Colors.SUCCESS
        ).pack(side="right")

        muted(bawah, f"Stok tersedia: {item['stok_lama']} pcs").pack(anchor="w", pady=(2, 0))

    def _render_daftar(items: list[dict]):
        layak = _saring_dan_urutkan_diskon(items)
        lbl_judul.configure(text=f"Topping Diskon ({len(layak)})" if layak else "Topping Diskon")

        if not layak:
            _render_pesan("Belum ada topping diskon yang masih segar saat ini.")
            return

        _bersihkan()
        state_tombol = "normal" if len(layak) > 1 else "disabled"
        btn_kiri.configure(state=state_tombol)
        btn_kanan.configure(state=state_tombol)

        scroll_diskon = ctk.CTkScrollableFrame(
            wadah,
            orientation="horizontal",
            height=156,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.PRIMARY,
        )
        scroll_diskon.pack(fill="x")
        state["scroll"] = scroll_diskon

        # Tampilkan SEMUA topping diskon layak jual (sudah diurutkan terbesar -> terkecil)
        for idx, item in enumerate(layak):
            _kartu_diskon(scroll_diskon, item, terakhir=(idx == len(layak) - 1))

    def _cek_antrean():
        if not wadah.winfo_exists():
            return
        try:
            status, payload = antrean.get_nowait()
        except queue.Empty:
            wadah.after(100, _cek_antrean)
            return

        state["memuat"] = False
        if status == "ok":
            _render_daftar(payload)
        else:
            _render_pesan(f"Gagal memuat promo topping: {payload}")

    def _muat_data(paksa: bool = False):
        if state["memuat"]:
            return
        menu_service = getattr(ctx.menu, "service", ctx.menu)
        if not paksa and cache_diskon_tersedia():
            _render_daftar(ambil_topping_diskon_tercache(menu_service=menu_service))
            return

        state["memuat"] = True
        _render_pesan("Memuat topping diskon...")

        def _worker():
            try:
                hasil = ambil_topping_diskon_tercache(menu_service=menu_service, paksa=paksa)
                antrean.put(("ok", hasil))
            except Exception as e:
                antrean.put(("err", str(e)))

        threading.Thread(target=_worker, daemon=True).start()
        wadah.after(100, _cek_antrean)

    _muat_data()


def _favorit(parent, ctx):
    label(parent, "THE CROWD FAVORITES", 10, True, Colors.PRIMARY).pack(anchor="w", pady=(22, 0))
    label(parent, "Big flavor. Happy bowls.", 20, True).pack(anchor="w", pady=(2, 0))
    muted(parent, "Tried, loved, and always worth another bite."
          ).pack(anchor="w", pady=(2, 8))
    render_catalog(parent, ctx.menu.menu_favorit(3), ctx).pack(fill="x")