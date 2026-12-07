from tkinter import messagebox

import customtkinter as ctk

from views.components.theme import Colors
from .widgets import (
    label, money, page_frame, back_header, section, card, heading, muted,
    empty_state, primary_button, outline_button,
)

KETERANGAN = {
    "Menunggu Konfirmasi": "Pesanan diterima, menunggu konfirmasi penjual.",
    "Diproses": "Pesanan sedang disiapkan.",
    "Sedang Dimasak": "Seblak kamu sedang dimasak.",
    "Selesai": "Pesanan selesai. Selamat menikmati!",
}


def _titik(parent, warna, aktif=False):
    ukuran = 18 if aktif else 14
    kotak = ctk.CTkFrame(parent, width=22, height=22, fg_color="transparent")
    kotak.pack_propagate(False)
    ctk.CTkFrame(kotak, width=ukuran, height=ukuran, corner_radius=ukuran // 2,
                 fg_color=warna).pack(expand=True)
    return kotak


def build(parent, ctx, nomor):
    frame, inner = page_frame(parent)
    back_header(inner, "Lacak Pesanan", lambda: ctx.go("orders"))

    order = ctx.order.cari(nomor)
    if order is None:
        empty_state(inner, "Pesanan tidak ditemukan.")
        return frame

    heading(inner, f"Pesanan #{order['nomor']}").pack(anchor="w")
    muted(inner, f"{order['waktu']}  |  {order['tipe']}  |  {order['status_bayar']}"
          ).pack(anchor="w", pady=(0, 8))

    # Linimasa status
    kotak = card(inner, pady=14)
    kotak.pack(fill="x")
    if order["status"] == "Dibatalkan":
        label(kotak.body, "Pesanan dibatalkan", 14, True, Colors.DANGER).pack(anchor="w")
        label(kotak.body, order["riwayat_status"].get("Dibatalkan", ""), 12, False,
              Colors.TEXT_MUTED).pack(anchor="w")
    else:
        urutan = ctx.order.service.STATUS_URUT
        posisi = urutan.index(order["status"])
        for i, status in enumerate(urutan):
            selesai = i < posisi or order["status"] == "Selesai"
            aktif = i == posisi
            warna = Colors.SUCCESS if selesai else (Colors.PRIMARY if aktif else Colors.BORDER_LIGHT)
            row = ctk.CTkFrame(kotak.body, fg_color="transparent")
            row.pack(fill="x", pady=4)
            _titik(row, warna, aktif and not selesai).pack(side="left")
            teks = ctk.CTkFrame(row, fg_color="transparent")
            teks.pack(side="left", padx=10)
            label(teks, status, 13, aktif,
                  Colors.TEXT_DARK if (selesai or aktif) else Colors.TEXT_MUTED).pack(anchor="w")
            waktu = order["riwayat_status"].get(status)
            if waktu:
                label(teks, waktu, 11, False, Colors.TEXT_MUTED).pack(anchor="w")
        label(inner, KETERANGAN.get(order["status"], ""), 12, False, wrap=360
              ).pack(anchor="w", pady=10)

    # Isi pesanan
    section(inner, "Isi pesanan")
    isi = card(inner, pady=10)
    isi.pack(fill="x")
    for item in order["items"]:
        label(isi.body, f"{item['jumlah']}x {item['produk']['nama']}", 12, False
              ).pack(anchor="w", pady=1)
    label(inner, f"Total: {money(order['total'])}", 16, True, anchor="e"
          ).pack(fill="x", pady=10)

    if order["poin_diperoleh"]:
        label(inner, f"Kamu mendapat {order['poin_diperoleh']} poin dari pesanan ini.",
              12, True, Colors.SUCCESS, wrap=360).pack(anchor="w")

    # Aksi
    if order["status_bayar"] == "Belum Dibayar" and order["status"] != "Dibatalkan":
        primary_button(inner, "Bayar Sekarang", lambda: ctx.go("payment", nomor), 48
                       ).pack(fill="x", pady=4)

    if ctx.order.bisa_dibatalkan(order):
        def batalkan():
            if messagebox.askyesno("Batalkan pesanan", f"Batalkan pesanan #{nomor}?"):
                _, pesan = ctx.order.batalkan(nomor)
                messagebox.showinfo("Pesanan", pesan)
                ctx.go("tracking", nomor)

        outline_button(inner, "Batalkan Pesanan", batalkan).pack(fill="x", pady=4)

    outline_button(inner, "Lihat Struk", lambda: ctx.go("struk", nomor)).pack(fill="x", pady=4)

    if order["status"] == "Selesai":
        sudah = ctx.order.ulasan(nomor)
        primary_button(inner, "Lihat Ulasan" if sudah else "Beri Ulasan",
                       lambda: ctx.go("review", nomor), 48).pack(fill="x", pady=4)

    berikutnya = ctx.order.status_berikutnya(nomor)
    if berikutnya:
        section(inner, "Mode demo")
        muted(inner, "Belum ada aplikasi staf, jadi status bisa dimajukan manual untuk uji coba.",
              wrap=360).pack(anchor="w")

        def maju():
            ctx.order.majukan_status(nomor)
            ctx.go("tracking", nomor)

        outline_button(inner, f"Simulasi: lanjut ke \"{berikutnya}\"", maju, 46
                       ).pack(fill="x", pady=8)
    return frame
