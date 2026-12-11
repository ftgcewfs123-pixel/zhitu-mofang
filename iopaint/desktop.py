"""Desktop entry for 智图魔方.

--server-only runs the local server and writes Chinese startup status for the
Windows launcher. Without that flag, this process owns both the server and a
window (pywebview, otherwise the system browser).
"""

import os
import sys

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

import argparse
import json
import socket
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional


SPLASH_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>__TITLE__</title>
  <style>
    html, body { margin: 0; height: 100%; background: #1c212b; color: #f8fafc;
      font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", sans-serif; }
    .wrap { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    h1 { font-size: 32px; font-weight: 650; margin: 0 0 8px; letter-spacing: 0.04em; }
    .sub { color: #93c5fd; margin-bottom: 28px; }
    .msg { min-height: 24px; margin: 12px 24px; text-align: center; }
    .track { width: 360px; height: 8px; background: #2a3140; border-radius: 999px; overflow: hidden; }
    .bar { height: 100%; width: 0; background: #3b82f6; transition: width 0.2s linear; }
    .pct { margin-top: 8px; color: #93c5fd; height: 18px; }
    button { margin-top: 22px; background: transparent; color: #cbd5e1; border: 1px solid #334155;
      border-radius: 8px; padding: 6px 14px; cursor: pointer; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>__TITLE__</h1>
    <div class="sub">本地运行，图片不会上传</div>
    <div class="msg" id="msg">正在启动…</div>
    <div class="track"><div class="bar" id="bar"></div></div>
    <div class="pct" id="pct"></div>
    <button id="quit" type="button">退出</button>
  </div>
  <script>
    async function tick() {
      try {
        const res = await fetch("/startup-status");
        const data = await res.json();
        if (data.message) document.getElementById("msg").textContent = data.message;
        if (typeof data.percent === "number") {
          document.getElementById("bar").style.width = Math.max(0, Math.min(100, data.percent)) + "%";
          document.getElementById("pct").textContent = Math.round(data.percent) + "%";
        }
        if (data.error) {
          document.getElementById("msg").textContent = data.error;
          return;
        }
        var local = /^https?:\/\/(127\.0\.0\.1|localhost)(:\d+)?(\/|$)/;
        if (data.ready && local.test(data.url || "")) {
          window.location.replace(data.url);
          return;
        }
      } catch (err) {}
      setTimeout(tick, 400);
    }
    document.getElementById("quit").onclick = () => fetch("/shutdown", {method: "POST"});
    tick();
  </script>
</body>
</html>
"""


def _app_root() -> Path:
    env_root = os.environ.get("ZHITU_ROOT")
    if env_root:
        return Path(env_root)
    return Path(__file__).resolve().parents[1]


def _status_path(root: Path) -> Path:
    log_dir = root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir / "startup_status.json"


class StartupStatus:
    def __init__(self, path: Path, url: str):
        self.path = path
        self.url = url
        self.message = "正在启动…"
        self.percent: Optional[float] = None
        self.ready = False
        self.error: Optional[str] = None
        self._lock = threading.Lock()
        self.write()

    def update(self, message, percent) -> None:
        with self._lock:
            if message:
                self.message = message
            if percent is not None:
                self.percent = percent
            self.write_locked()

    def set_ready(self) -> None:
        with self._lock:
            self.ready = True
            self.percent = 100
            self.message = "界面已就绪"
            self.write_locked()

    def set_error(self, message: str) -> None:
        with self._lock:
            self.error = message
            self.message = message
            self.write_locked()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "message": self.message,
                "percent": self.percent,
                "ready": self.ready,
                "url": self.url,
                "error": self.error,
            }

    def write(self) -> None:
        with self._lock:
            self.write_locked()

    def write_locked(self) -> None:
        payload = {
            "message": self.message,
            "percent": self.percent,
            "ready": self.ready,
            "url": self.url,
            "error": self.error,
        }
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)


def _read_variant(root: Path) -> str:
    variant_file = root / "variant.txt"
    if variant_file.exists():
        return variant_file.read_text(encoding="utf-8").strip().lower()
    return os.environ.get("ZHITU_VARIANT", "cpu").strip().lower()


def _load_user_config(root: Path) -> dict:
    path = root / "zhitu.config.json"
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _pick_port(preferred: int) -> int:
    for port in range(preferred, preferred + 30):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return preferred


def _probe(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=1.5) as response:
            return response.status == 200
    except Exception:
        return False


def _build_argv(host: str, port: int, model: str, device: str, config: dict) -> list:
    argv = [
        "start",
        "--host",
        host,
        "--port",
        str(port),
        "--model",
        str(config.get("model", model)),
        "--device",
        str(config.get("device", device)),
    ]
    flag_map = {
        "enable_interactive_seg": "--enable-interactive-seg",
        "enable_remove_bg": "--enable-remove-bg",
        "enable_anime_seg": "--enable-anime-seg",
        "enable_realesrgan": "--enable-realesrgan",
        "enable_gfpgan": "--enable-gfpgan",
        "enable_restoreformer": "--enable-restoreformer",
        "low_mem": "--low-mem",
        "cpu_offload": "--cpu-offload",
        "no_half": "--no-half",
    }
    for key, flag in flag_map.items():
        if config.get(key):
            argv.append(flag)
    value_map = {
        "model_dir": "--model-dir",
        "input": "--input",
        "output_dir": "--output-dir",
        "mask_dir": "--mask-dir",
        "interactive_seg_model": "--interactive-seg-model",
        "interactive_seg_device": "--interactive-seg-device",
        "remove_bg_model": "--remove-bg-model",
        "remove_bg_device": "--remove-bg-device",
        "realesrgan_model": "--realesrgan-model",
        "realesrgan_device": "--realesrgan-device",
        "gfpgan_device": "--gfpgan-device",
        "restoreformer_device": "--restoreformer-device",
    }
    for key, flag in value_map.items():
        value = config.get(key)
        if value:
            argv.extend([flag, str(value)])
    return argv


def _serve_status(status: StartupStatus, title: str):
    html = SPLASH_HTML.replace("__TITLE__", title).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def _send(self, code, body, content_type):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path.startswith("/startup-status"):
                data = status.snapshot()
                url = data.get("url") or ""
                if url and _probe(url + "api/v1/server-config"):
                    status.set_ready()
                    data = status.snapshot()
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
                self._send(200, body, "application/json; charset=utf-8")
                return
            self._send(200, html, "text/html; charset=utf-8")

        def do_POST(self):
            if self.path.startswith("/shutdown"):
                self._send(200, b"ok", "text/plain")
                threading.Thread(target=lambda: os._exit(0), daemon=True).start()
                return
            self._send(404, b"not found", "text/plain")

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def _open_loopback(url: str) -> None:
    from iopaint.local_url import is_loopback_url

    if not is_loopback_url(url):
        raise RuntimeError(f"拒绝打开非本机地址：{url}")
    import webbrowser

    webbrowser.open(url)


def _open_window(app_url: str, title: str, status: StartupStatus, icon_png: Optional[Path]) -> None:
    del icon_png
    from iopaint.local_url import is_loopback_url

    if not is_loopback_url(app_url):
        raise RuntimeError(f"拒绝打开非本机地址：{app_url}")
    httpd = _serve_status(status, title)
    splash_url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        import webview

        webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = False
        window = webview.create_window(title, splash_url, width=1440, height=920, text_select=True)

        def _on_closed():
            os._exit(0)

        try:
            window.events.closed += _on_closed
        except Exception:
            pass
        webview.start()
        os._exit(0)
    except Exception:
        _open_loopback(app_url if status.snapshot().get("ready") else splash_url)
        while True:
            time.sleep(0.5)


def _run_server(argv: list, status: StartupStatus, log_path: Path) -> None:
    from loguru import logger

    logger.remove()
    logger.add(str(log_path), encoding="utf-8", rotation="5 MB", retention=3)
    from iopaint.progress import install_gui_tqdm, report, set_progress_callback

    install_gui_tqdm()

    def on_progress(message, percent):
        status.update(message, percent)
        if message:
            logger.info(message)

    set_progress_callback(on_progress)
    report(status.message, None)
    try:
        from iopaint.cli import typer_app

        logger.info("desktop argv: {}", argv)
        typer_app(argv)
    except SystemExit as exc:
        code = exc.code
        if code not in (0, None):
            status.set_error(f"启动失败（退出码 {code}）。日志：{log_path}")
            logger.error(status.error)
    except Exception as exc:
        logger.error(traceback.format_exc())
        status.set_error(f"启动失败：{exc}\n日志：{log_path}")


def main() -> None:
    from iopaint.brand import load_brand

    brand = load_brand()
    name = brand["name"]
    root = _app_root()
    log_path = root / "logs" / "zhitu.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    parser = argparse.ArgumentParser(prog="zhitu-mofang", description=name)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=17356)
    parser.add_argument("--model", default="lama")
    parser.add_argument("--device", default=None)
    parser.add_argument("--server-only", action="store_true")
    args = parser.parse_args()

    user_config = _load_user_config(root)
    variant = _read_variant(root)
    device = args.device or user_config.get("device")
    if not device:
        device = "cuda" if variant == "cuda" else "cpu"
    port = _pick_port(int(user_config.get("port", args.port)))
    host = str(user_config.get("host", args.host))
    model = str(user_config.get("model", args.model))
    os.environ["ZHITU_DESKTOP"] = "1"
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")

    app_url = f"http://{host}:{port}/"
    status = StartupStatus(_status_path(root), app_url)
    argv = _build_argv(host, port, model, device, user_config)

    if args.server_only:
        _run_server(argv, status, log_path)
        return

    thread = threading.Thread(
        target=_run_server, args=(argv, status, log_path), name="zhitu-server", daemon=False
    )
    thread.start()
    icon_png = root / "assets" / "brand" / "icon-256.png"
    _open_window(app_url, name, status, icon_png if icon_png.exists() else None)
    while thread.is_alive():
        time.sleep(0.5)


if __name__ == "__main__":
    main()
