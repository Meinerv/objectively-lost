import threading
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

    status_awal = order["status"]

    heading(inner, f"Pesanan #{order['nomor']}").pack(anchor="w")
    muted(inner, f"{order['waktu']}  |  {order['tipe']}  |  {order['status_bayar']}"
          ).pack(anchor="w", pady=(0, 8))

    # Linimasa status
    kotak = card(inner, pady=14)
    kotak.pack(fill="x")
    if status_awal == "Dibatalkan":
        label(kotak.body, "Pesanan dibatalkan", 14, True, Colors.DANGER).pack(anchor="w")
        label(kotak.body, order["riwayat_status"].get("Dibatalkan", ""), 12, False,
              Colors.TEXT_MUTED).pack(anchor="w")
    else:
        urutan = ctx.order.service.STATUS_URUT
        posisi = urutan.index(status_awal) if status_awal in urutan else 0
        for i, status in enumerate(urutan):
            selesai = i < posisi or status_awal == "Selesai"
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
        label(inner, KETERANGAN.get(status_awal, ""), 12, False, wrap=360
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
    if order["status_bayar"] == "Belum Dibayar" and status_awal != "Dibatalkan":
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

    if status_awal == "Selesai":
        sudah = ctx.order.ulasan(nomor)
        primary_button(inner, "Lihat Ulasan" if sudah else "Beri Ulasan",
                       lambda: ctx.go("review", nomor), 48).pack(fill="x", pady=4)

    # Sinkronisasi otomatis status dari Spreadsheet (tanpa Mode Demo)
    if status_awal not in ("Selesai", "Dibatalkan"):
        muted(inner, "Status diperbarui otomatis saat pesanan diproses dapur.",
              wrap=360).pack(anchor="w", pady=(10, 0))

        def _cek_status_terbaru():
            if not frame.winfo_exists() or getattr(ctx, "current_page", "") != "tracking":
                return

            def _worker():
                try:
                    srv = ctx.order.service
                    if hasattr(srv, "segarkan_dari_spreadsheet"):
                        srv.segarkan_dari_spreadsheet()
                    elif hasattr(srv, "_muat_dari_spreadsheet"):
                        srv._muat_dari_spreadsheet()
                except Exception as exc:
                    print(f"[TrackingView] Gagal menyegarkan status: {exc}")

                def _apply():
                    if not frame.winfo_exists() or getattr(ctx, "current_page", "") != "tracking":
                        return
                    order_terbaru = ctx.order.cari(nomor)
                    if order_terbaru and order_terbaru["status"] != status_awal:
                        ctx.go("tracking", nomor)
                    else:
                        frame.after(4000, _cek_status_terbaru)

                if frame.winfo_exists():
                    frame.after(0, _apply)

            threading.Thread(target=_worker, daemon=True).start()

        frame.after(4000, _cek_status_terbaru)

    return frame