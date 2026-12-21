import queue
import threading
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from views.components.theme import Colors, Fonts
from ml.gudang_service import (
    ambil_topping_diskon_tercache,
    cache_diskon_tersedia,
    lengkapi_bahan_custom_diskon,
)
from .widgets import (
    label, coret_label, money, badge, page_frame, back_header, heading, muted, section, card,
    primary_button, segmented, chip, Stepper,
)

LABEL_LEVEL = {1: "Mild", 2: "Medium", 3: "Hot", 4: "Extra Hot", 5: "Gila pedas!"}


def build(parent, ctx, product):
    """Seblak Custom: pengguna memilih sendiri isian dan jumlah tiap isian."""
    frame, inner = page_frame(parent)
    back_header(inner, "Racik Seblak", lambda: ctx.go("detail", product))
    heading(inner, product["nama"]).pack(anchor="w", pady=(2, 2))
    muted(inner, f"Harga dasar {money(product['harga'])} (kuah dan bumbu). "
                 "Isian dihitung terpisah.", wrap=360).pack(anchor="w")

    state = {"level": 1, "qty": 1, "daftar_bahan": []}
    jumlah_bahan = {}          # nama bahan -> jumlah
    caption = tk.StringVar()
    total = tk.StringVar()
    ringkas = tk.StringVar()

    # Level pedas
    section(inner, "Level pedas", "Pilih tingkat kepedasan 1 sampai 5")
    baris = ctk.CTkFrame(inner, fg_color="transparent")
    baris.pack(fill="x")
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

    # Isian pilihan sendiri
    section(inner, "Isian seblak", "Isian diskon berada di atas • Biarkan 0 kalau tidak mau")
    kotak = card(inner, pady=6)
    kotak.pack(fill="x")

    def ubah_bahan(nama, n):
        if n <= 0:
            jumlah_bahan.pop(nama, None)
        else:
            jumlah_bahan[nama] = n
        perbarui()

    def _render_bahan(daftar_bahan):
        if not kotak.winfo_exists():
            return
        state["daftar_bahan"] = daftar_bahan
        for w in kotak.body.winfo_children():
            w.destroy()

        for bahan in daftar_bahan:
            diskon = int(bahan.get("diskon_persen", 0) or 0)
            sisa_hari = bahan.get("sisa_hari")
            harga_asli = int(float(bahan.get("harga_asli", bahan.get("harga", 0)) or 0))
            harga_diskon = int(float(bahan.get("harga_diskon", harga_asli) or harga_asli))
            ada_diskon = diskon > 0 and sisa_hari is not None and int(sisa_hari) > 0

            row = ctk.CTkFrame(kotak.body, fg_color="transparent")
            row.pack(fill="x", pady=5)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)

            baris_nama = ctk.CTkFrame(info, fg_color="transparent")
            baris_nama.pack(anchor="w")
            label(baris_nama, bahan["nama"], 13, True).pack(side="left")
            if ada_diskon:
                b_disc = badge(
                    baris_nama, f"-{diskon}%", color=Colors.TEXT_ON_PRIMARY, bg=Colors.DANGER
                )
                b_disc.configure(height=18, padx=6)
                b_disc.pack(side="left", padx=(6, 0))

            if ada_diskon:
                baris_harga = ctk.CTkFrame(info, fg_color="transparent")
                baris_harga.pack(anchor="w")
                coret_label(
                    baris_harga, f"+{money(harga_asli)}", size=10, color=Colors.TEXT_MUTED
                ).pack(side="left")
                label(
                    baris_harga, f"+{money(harga_diskon)} / isian", 11, True, Colors.PRIMARY
                ).pack(side="left", padx=(4, 0))
                label(
                    info, f"Hemat {money(harga_asli - harga_diskon)} • Sisa {sisa_hari} hr",
                    10, True, Colors.SUCCESS,
                ).pack(anchor="w")
            else:
                label(info, f"+{money(harga_asli)} / porsi isian", 11, False,
                      Colors.TEXT_MUTED).pack(anchor="w")

            Stepper(
                row, awal=jumlah_bahan.get(bahan["nama"], 0), minimum=0,
                saat_ubah=lambda n, b=bahan: ubah_bahan(b["nama"], n),
            ).pack(side="right")

        perbarui()

    def isian_terpilih():
        peta = {b["nama"]: b for b in state["daftar_bahan"]}
        hasil = []
        for nama, n in jumlah_bahan.items():
            b = peta.get(nama)
            if not b:
                continue
            diskon = int(b.get("diskon_persen", 0) or 0)
            sisa_hari = b.get("sisa_hari")
            harga_asli = int(float(b.get("harga_asli", b.get("harga", 0)) or 0))
            harga_diskon = int(float(b.get("harga_diskon", harga_asli) or harga_asli))
            label_nama = f"{nama} x{n}" if n > 1 else nama
            if diskon > 0 and sisa_hari is not None and int(sisa_hari) > 0:
                hasil.append({
                    "nama": label_nama,
                    "nama_dasar": nama,
                    "qty": n,
                    "harga": harga_diskon * n,
                    "harga_asli": harga_asli * n,
                    "harga_diskon": harga_diskon * n,
                    "diskon_persen": diskon,
                    "hemat_rp": (harga_asli - harga_diskon) * n,
                    "sisa_hari": int(sisa_hari),
                })
            else:
                hasil.append({
                    "nama": label_nama,
                    "nama_dasar": nama,
                    "qty": n,
                    "harga": harga_asli * n,
                    "harga_asli": harga_asli * n,
                    "harga_diskon": harga_asli * n,
                    "diskon_persen": 0,
                    "hemat_rp": 0,
                })
        return hasil

    # Ringkasan & jumlah porsi
    section(inner, "Isian kamu")
    kartu = card(inner)
    kartu.pack(fill="x")
    ctk.CTkLabel(kartu.body, textvariable=ringkas, text_color=Colors.TEXT_BODY,
                 font=Fonts.get(12), anchor="w", justify="left", wraplength=320
                 ).pack(anchor="w")

    section(inner, "Jumlah porsi")

    def perbarui(*_):
        caption.set(f"Level {state['level']}  |  {LABEL_LEVEL.get(state['level'], '')}")
        pilihan = isian_terpilih()
        ringkas.set(
            ", ".join(
                f"{t['nama']} (-{t['diskon_persen']}%)" if t.get("diskon_persen", 0) > 0 else t["nama"]
                for t in pilihan
            ) if pilihan else "Belum ada isian dipilih."
        )
        satuan = product["harga"] + sum(t["harga"] for t in pilihan)
        total.set(f"Total: {money(satuan * state['qty'])}")

    def ubah_qty(n):
        state["qty"] = n
        perbarui()

    stepper = Stepper(inner, awal=1, minimum=1, saat_ubah=ubah_qty)
    stepper.pack(anchor="w")
    ctk.CTkLabel(inner, textvariable=total, text_color=Colors.TEXT_DARK,
                 font=Fonts.get(16, "bold"), anchor="e").pack(fill="x", pady=(14, 0))

    def tambah():
        pilihan = isian_terpilih()
        if not pilihan:
            messagebox.showwarning("Racik Seblak", "Pilih minimal satu isian dulu.")
            return
        ctx.cart.tambah_menu(product, stepper.get(), state["level"], pilihan, kuah.get())
        ctx.go("cart")

    primary_button(inner, "Tambah ke Keranjang", tambah, 48).pack(fill="x", pady=(10, 4))

    bahan_awal = ctx.menu.bahan_custom()
    menu_service = getattr(ctx.menu, "service", ctx.menu)
    if cache_diskon_tersedia():
        _render_bahan(
            lengkapi_bahan_custom_diskon(
                bahan_awal, ambil_topping_diskon_tercache(menu_service=menu_service)
            )
        )
    else:
        _render_bahan([dict(b) for b in bahan_awal])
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
            _render_bahan(lengkapi_bahan_custom_diskon(bahan_awal, data_diskon))

        threading.Thread(target=_worker, daemon=True).start()
        frame.after(100, _cek)

    pilih_level(1)
    return frame