"""Windows launcher.

Starts the embedded interpreter, waits until the local UI answers, then shows
that UI in a native window. The system browser is used only for a loopback
address, and only after the server is healthy. External pages are never opened.
"""

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

CREATE_NO_WINDOW = 0x08000000
_LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def is_loopback_url(url: str) -> bool:
    if not isinstance(url, str) or not url:
        return False
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    return parsed.scheme in ("http", "https") and host in _LOOPBACK


def _root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def _message(text: str) -> None:
    try:
        import ctypes

        ctypes.windll.user32.MessageBoxW(0, text, "智图魔方", 0x10)
    except Exception:
        pass


def _read_status(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _probe(url: str) -> bool:
    if not is_loopback_url(url):
        return False
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            body = response.read(4000).decode("utf-8", errors="ignore")
            return response.status == 200 and "智图魔方" in body
    except Exception:
        return False


def _stop(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=8)
    except Exception:
        proc.kill()


def _tail(path: Path, limit: int = 40) -> str:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return ""
    return "\n".join(lines[-limit:])


def _wait_until_ready(proc: subprocess.Popen, status_file: Path, log_path: Path, timeout: float):
    deadline = time.time() + timeout
    last_error = ""
    while time.time() < deadline:
        if proc.poll() is not None:
            detail = _tail(log_path) or "没有日志输出。"
            return None, f"本地服务已退出（代码 {proc.returncode}）。\n日志：{log_path}\n\n{detail}"
        status = _read_status(status_file)
        if status.get("error"):
            last_error = str(status["error"])
        candidate = status.get("url") or ""
        if is_loopback_url(candidate) and _probe(candidate if candidate.endswith("/") else candidate + "/"):
            return candidate if candidate.endswith("/") else candidate + "/", ""
        # The configured port can move if 17356 is busy. Probe the usual range.
        for port in range(17356, 17386):
            guess = f"http://127.0.0.1:{port}/"
            if _probe(guess):
                return guess, ""
        time.sleep(0.5)
    detail = last_error or _tail(log_path) or "等待超时。"
    return None, f"本地界面没有在限定时间内打开。\n日志：{log_path}\n\n{detail}"


def _open_local_ui(url: str) -> None:
    if not is_loopback_url(url):
        _message(f"已拒绝打开非本机地址：\n{url}")
        return
    try:
        import webview

        webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = False
        window = webview.create_window("智图魔方", url, width=1440, height=920, text_select=True)

        def _on_closed():
            os._exit(0)

        try:
            window.events.closed += _on_closed
        except Exception:
            pass
        webview.start()
        return
    except Exception as exc:
        log = _root() / "logs" / "launcher.log"
        try:
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(f"原生窗口打开失败：{exc}\n", encoding="utf-8")
        except Exception:
            pass
    import webbrowser

    webbrowser.open(url)


def _wait_with_progress(proc, status_file, log_path):
    result = {}

    def worker():
        url, error = _wait_until_ready(proc, status_file, log_path, timeout=900)
        result["url"] = url
        result["error"] = error

    threading.Thread(target=worker, daemon=True).start()
    try:
        import tkinter as tk

        root = tk.Tk()
        root.title("智图魔方")
        root.geometry("480x180")
        root.resizable(False, False)
        root.configure(bg="#1c212b")
        tk.Label(
            root,
            text="智图魔方",
            bg="#1c212b",
            fg="#f8fafc",
            font=("Microsoft YaHei", 18, "bold"),
        ).pack(pady=(28, 8))
        message = tk.Label(
            root,
            text="正在启动本地服务…",
            bg="#1c212b",
            fg="#93c5fd",
            font=("Microsoft YaHei", 11),
            wraplength=440,
        )
        message.pack()

        def tick():
            status = _read_status(status_file)
            if status.get("message"):
                message.configure(text=str(status["message"]))
            if "url" in result:
                root.quit()
                return
            root.after(400, tick)

        root.after(400, tick)
        root.mainloop()
        try:
            root.destroy()
        except Exception:
            pass
    except Exception:
        while "url" not in result:
            time.sleep(0.2)
    return result.get("url"), result.get("error") or "启动失败。"


def main() -> int:
    root = _root()
    runtime = root / "runtime"
    pythonw = runtime / "pythonw.exe"
    logs = root / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    log_path = logs / "server.log"
    status_file = logs / "startup_status.json"
    if not pythonw.exists():
        _message(
            "未找到内置 Python（runtime\\pythonw.exe）。\n"
            "请先把压缩包完整解压到一个文件夹，再双击其中的 智图魔方.exe。\n"
            f"当前目录：{root}"
        )
        return 1
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["ZHITU_ROOT"] = str(root)
    env["ZHITU_DESKTOP"] = "1"
    # python*._pth puts the embeddable runtime in isolated mode and ignores
    # PYTHONPATH. The path file must list the application root itself.
    env.pop("PYTHONPATH", None)
    log_handle = open(log_path, "a", encoding="utf-8")
    proc = subprocess.Popen(
        [str(pythonw), "-m", "iopaint.desktop", "--server-only"],
        cwd=str(root),
        env=env,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        creationflags=CREATE_NO_WINDOW,
    )
    try:
        url, error = _wait_with_progress(proc, status_file, log_path)
        if not url:
            _message(error)
            return 1
        _open_local_ui(url)
    finally:
        _stop(proc)
        try:
            log_handle.close()
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
