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


class GuiTqdm:
    """Wrap the real tqdm class and forward percent updates to the GUI."""

    def __init__(self, *args, **kwargs):
        if _ORIGINAL_TQDM is None:
            raise RuntimeError("install_gui_tqdm() was not called")
        self._bar = _ORIGINAL_TQDM(*args, **kwargs)
        self._emit()

    def _emit(self) -> None:
        total = getattr(self._bar, "total", None) or 0
        current = getattr(self._bar, "n", 0) or 0
        percent = (current / total * 100.0) if total else None
        report(None, percent)

    def update(self, n=1):
        result = self._bar.update(n)
        self._emit()
        return result

    def close(self):
        self._emit()
        return self._bar.close()

    def set_description(self, desc=None, refresh=True):
        return self._bar.set_description(desc, refresh)

    def __enter__(self):
        self._bar.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._bar.__exit__(exc_type, exc, tb)

    def __iter__(self):
        for item in self._bar:
            self._emit()
            yield item

    def __getattr__(self, name):
        return getattr(self._bar, name)


def install_gui_tqdm() -> None:
    """Route tqdm progress bars used by torch.hub and Hugging Face to the GUI."""
    global _ORIGINAL_TQDM
    import tqdm
    import tqdm.auto
    import tqdm.std

    if _ORIGINAL_TQDM is None:
        _ORIGINAL_TQDM = tqdm.std.tqdm
    tqdm.tqdm = GuiTqdm
    tqdm.auto.tqdm = GuiTqdm
    tqdm.std.tqdm = GuiTqdm
