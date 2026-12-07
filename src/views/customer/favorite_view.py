from .widgets import page_frame, back_header, muted
from .catalog_view import render_catalog


def build(parent, ctx, data=None):
    frame, inner = page_frame(parent)
    back_header(inner, "Menu Favorit", lambda: ctx.go("profile"))

    favorit = ctx.customer.daftar_favorit()
    muted(inner, f"{len(favorit)} menu tersimpan").pack(anchor="w", pady=(0, 2))
    render_catalog(inner, favorit, ctx,
                   setelah_toggle=lambda: ctx.after(50, lambda: ctx.go("favorite"))
                   ).pack(fill="x")
    return frame
