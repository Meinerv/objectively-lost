import threading
from typing import Any, Callable, Optional


def run_async(
    widget: Any,
    task: Callable[[], Any],
    on_success: Optional[Callable[[Any], None]] = None,
    on_error: Optional[Callable[[Exception], None]] = None,
) -> None:
    """Menjalankan operasi Apps Script di background thread tanpa membuat GUI freeze."""
    def worker() -> None:
        try:
            result = task()
            if on_success:
                widget.after(0, lambda res=result: on_success(res))
        except Exception as exc:
            if on_error:
                widget.after(0, lambda err=exc: on_error(err))

    threading.Thread(target=worker, daemon=True).start()