"""Optional GUI progress hook. Core downloads stay unchanged when no callback is set."""

from typing import Callable, Optional
import threading

ProgressCallback = Callable[[Optional[str], Optional[float]], None]

_lock = threading.Lock()
_callback: Optional[ProgressCallback] = None
_ORIGINAL_TQDM = None


def set_progress_callback(callback: Optional[ProgressCallback]) -> None:
    global _callback
    with _lock:
        _callback = callback


def report(message: Optional[str] = None, percent: Optional[float] = None) -> None:
    with _lock:
        callback = _callback
    if callback is None:
        return
    try:
        callback(message, percent)
    except Exception:
        return


def install_gui_tqdm() -> None:
    """Route tqdm progress bars used by torch.hub and Hugging Face to the GUI.

    tqdm.std.format_meter looks up format_interval on the class stored in the
    tqdm.std module. A wrapper that is not a real tqdm subclass crashes the
    first Hugging Face download with AttributeError.
    """
    global _ORIGINAL_TQDM
    import tqdm
    import tqdm.auto
    import tqdm.std

    if _ORIGINAL_TQDM is None:
        _ORIGINAL_TQDM = tqdm.std.tqdm

    class GuiTqdm(_ORIGINAL_TQDM):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._emit()

        def _emit(self) -> None:
            total = getattr(self, "total", None) or 0
            current = getattr(self, "n", 0) or 0
            percent = (current / total * 100.0) if total else None
            report(None, percent)

        def update(self, n=1):
            result = super().update(n)
            self._emit()
            return result

        def close(self):
            self._emit()
            return super().close()

        def __iter__(self):
            for item in super().__iter__():
                self._emit()
                yield item

    tqdm.tqdm = GuiTqdm
    tqdm.auto.tqdm = GuiTqdm
    tqdm.std.tqdm = GuiTqdm
