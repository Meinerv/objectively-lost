import queue
import threading
import tkinter as tk

import customtkinter as ctk

from views.components.theme import Colors, Fonts
from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    lengkapi_daftar_menu_diskon,
)
from .widgets import (
    label, coret_label, money, badge, page_frame, back_header, heading, muted, section, card,
    primary_button, segmented, chip, Stepper,
)

LABEL_LEVEL = {1: "Mild", 2: "Medium", 3: "Hot", 4: "Extra Hot", 5: "Gila pedas!"}


def build(parent, ctx, product):
    frame, inner = page_frame(parent)
    back_header(inner, "Atur Pesanan", lambda: ctx.go("detail", product))
    heading(inner, product["nama"]).pack(anchor="w", pady=(2, 2))
    muted(inner, product["deskripsi"], wrap=360).pack(anchor="w")

    # Level pedas
    section(inner, "Level pedas", "Pilih tingkat kepedasan 1 sampai 5")
    state = {"level": 1, "qty": 1, "daftar_topping": []}
    baris = ctk.CTkFrame(inner, fg_color="transparent")
    baris.pack(fill="x")
    caption = tk.StringVar()
    total = tk.StringVar()
    tombol = {}

    def pilih_level(n):
        state["level"] = n
        for k, b in tombol.items():
            aktif = k == n
            b.configure(
                fg_color=Colors.PRIMARY if aktif else Colors.BG_SURFACE,
                hover_color=Colors.PRIMARY_HOVER if aktif else Colors.PRIMARY_SOFT,
                text_color=Colors.TEXT_ON_PRIMARY if aktif else Colors.TEXT_BODY,
                border_width=0 if aktif else 1,
            )
        perbarui()

    for i in ctx.menu.level_pedas():
        b = chip(baris, str(i), False, lambda n=i: pilih_level(n), height=42)
        b.pack(side="left", expand=True, fill="x", padx=2)
        tombol[i] = b
    ctk.CTkLabel(inner, textvariable=caption, text_color=Colors.PRIMARY,
                 font=Fonts.get(12, "bold"), anchor="w").pack(anchor="w", pady=(6, 0))

    # Jenis kuah
    section(inner, "Jenis kuah")
    kuah = segmented(inner, ctx.menu.jenis_kuah())
    kuah.pack(fill="x")

    # Topping
    section(inner, "Topping & Add Ons", "Topping diskon berada di atas • Centang yang diinginkan")
    kotak = card(inner, pady=8)
    kotak.pack(fill="x")
    vars_pilihan = {}

    def _key_topping(t):
        return (t.get("id", ""), t.get("nama", ""))

    def _render_topping(daftar_topping):
        if not kotak.winfo_exists():
            return
        state["daftar_topping"] = daftar_topping
        for w in kotak.body.winfo_children():
            w.destroy()

        for topping in daftar_topping:
            kunci = _key_topping(topping)
            if kunci not in vars_pilihan:
                vars_pilihan[kunci] = tk.BooleanVar(value=False)
            var = vars_pilihan[kunci]

            diskon = int(topping.get("diskon_persen", 0) or 0)
            sisa_hari = topping.get("sisa_hari")
            harga_asli = int(float(topping.get("harga_asli", topping.get("harga", 0)) or 0))
            harga_diskon = int(float(topping.get("harga_diskon", harga_asli) or harga_asli))
            ada_diskon = diskon > 0 and sisa_hari is not None and int(sisa_hari) > 0

            row = ctk.CTkFrame(kotak.body, fg_color="transparent")
            row.pack(fill="x", pady=4)

            kiri = ctk.CTkFrame(row, fg_color="transparent")
            kiri.pack(side="left", fill="x", expand=True)
            ctk.CTkCheckBox(
                kiri, text=topping["nama"], variable=var, command=lambda: perbarui(),
                fg_color=Colors.PRIMARY, hover_color=Colors.PRIMARY_HOVER,
                border_color=Colors.BORDER, text_color=Colors.TEXT_DARK, font=Fonts.get(13),
                checkbox_width=22, checkbox_height=22, corner_radius=7,
            ).pack(side="left")

            if ada_diskon:
                b_disc = badge(
                    kiri, f"-{diskon}%", color=Colors.TEXT_ON_PRIMARY, bg=Colors.DANGER
                )
                b_disc.configure(height=20, padx=6)
                b_disc.pack(side="left", padx=(6, 0))

            kanan = ctk.CTkFrame(row, fg_color="transparent")
            kanan.pack(side="right")
            if ada_diskon:
                coret_label(
                    kanan, f"+{money(harga_asli)}", size=10, color=Colors.TEXT_MUTED
                ).pack(side="left")
                label(
                    kanan, f"+{money(harga_diskon)}", 11, True, Colors.PRIMARY
                ).pack(side="left", padx=(4, 0))
            else:
                label(kanan, f"+{money(harga_asli)}", 11, False, Colors.TEXT_MUTED).pack(side="right")

        perbarui()

    def terpilih():
        hasil = []
        for t in state["daftar_topping"]:
            var = vars_pilihan.get(_key_topping(t))
            if not var or not var.get():
                continue
            diskon = int(t.get("diskon_persen", 0) or 0)
            sisa_hari = t.get("sisa_hari")
            harga_asli = int(float(t.get("harga_asli", t.get("harga", 0)) or 0))
            harga_diskon = int(float(t.get("harga_diskon", harga_asli) or harga_asli))
            if diskon > 0 and sisa_hari is not None and int(sisa_hari) > 0:
                hasil.append({
                    "id": t.get("id", ""),
                    "nama": t["nama"],
                    "nama_dasar": t["nama"],
                    "qty": 1,
                    "harga": harga_diskon,
                    "harga_asli": harga_asli,
                    "harga_diskon": harga_diskon,
                    "diskon_persen": diskon,
                    "hemat_rp": harga_asli - harga_diskon,
                    "sisa_hari": int(sisa_hari),
                })
            else:
                hasil.append({
                    "id": t.get("id", ""),
                    "nama": t["nama"],
                    "nama_dasar": t["nama"],
                    "qty": 1,
                    "harga": harga_asli,
                    "harga_asli": harga_asli,
                    "harga_diskon": harga_asli,
                    "diskon_persen": 0,
                    "hemat_rp": 0,
                })
        return hasil

    def perbarui(*_):
        caption.set(f"Level {state['level']}  |  {LABEL_LEVEL.get(state['level'], '')}")
        satuan = product["harga"] + sum(t["harga"] for t in terpilih())
        total.set(f"Total: {money(satuan * state['qty'])}")

    def ubah_qty(n):
        state["qty"] = n
        perbarui()

    # Jumlah
    section(inner, "Jumlah")
    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=ubah_qty)
    stepper.pack(anchor="w")
    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        ctx.cart.tambah_menu(product, stepper.get(), state["level"], terpilih(), kuah.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))

    topping_awal = ctx.menu.daftar_topping()
    menu_service = getattr(ctx.menu, "service", ctx.menu)
    if cache_diskon_tersedia():
        _render_topping(
            lengkapi_daftar_menu_diskon(
                topping_awal, ambil_topping_diskon_tercache(menu_service=menu_service)
            )
        )
    else:
        _render_topping([dict(t) for t in topping_awal])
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
            _render_topping(lengkapi_daftar_menu_diskon(topping_awal, data_diskon))

        threading.Thread(target=_worker, daemon=True).start()
        frame.after(100, _cek)

    pilih_level(1)
    return frame