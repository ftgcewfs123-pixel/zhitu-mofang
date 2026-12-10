"""Windows portable launcher.

This process owns the window (and therefore the taskbar icon). The embedded
runtime starts the local server and writes logs/startup_status.json.
"""

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

CREATE_NO_WINDOW = 0x08000000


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
        return {"message": "正在启动智图魔方…", "percent": None, "ready": False, "url": "", "error": None}


def _probe(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=1.5) as response:
            return response.status == 200
    except Exception:
        return False


SPLASH_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>智图魔方</title>
  <style>
    html, body { margin: 0; height: 100%; background: #1c212b; color: #f8fafc;
      font-family: "Segoe UI", "Microsoft YaHei", sans-serif; }
    .wrap { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    h1 { font-size: 32px; margin: 0 0 8px; letter-spacing: 0.04em; }
    .sub { color: #93c5fd; margin-bottom: 28px; }
    .msg { min-height: 24px; margin: 12px 24px; text-align: center; }
    .track { width: 360px; height: 8px; background: #2a3140; border-radius: 999px; overflow: hidden; }
    .bar { height: 100%; width: 0; background: #3b82f6; }
    .pct { margin-top: 8px; color: #93c5fd; height: 18px; }
    button { margin-top: 22px; background: transparent; color: #cbd5e1; border: 1px solid #334155;
      border-radius: 8px; padding: 6px 14px; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>智图魔方</h1>
    <div class="sub">本地运行，图片不会上传</div>
    <div class="msg" id="msg">正在启动…</div>
    <div class="track"><div class="bar" id="bar"></div></div>
    <div class="pct" id="pct"></div>
    <button id="quit" type="button">退出</button>
  </div>
  <script>
    async function tick() {
      try {
        const data = await (await fetch("/startup-status")).json();
        if (data.message) document.getElementById("msg").textContent = data.message;
        if (typeof data.percent === "number") {
          document.getElementById("bar").style.width = Math.max(0, Math.min(100, data.percent)) + "%";
          document.getElementById("pct").textContent = Math.round(data.percent) + "%";
        }
        if (data.error) { document.getElementById("msg").textContent = data.error; return; }
        if (data.ready && data.url) { window.location.replace(data.url); return; }
      } catch (err) {}
      setTimeout(tick, 400);
    }
    document.getElementById("quit").onclick = () => fetch("/shutdown", {method: "POST"});
    tick();
  </script>
</body>
</html>
"""


def _serve_status(status_file: Path, proc: subprocess.Popen):
    html = SPLASH_HTML.encode("utf-8")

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
                data = _read_status(status_file)
                url = data.get("url") or ""
                if url and _probe(url + "api/v1/server-config"):
                    data["ready"] = True
                    data["percent"] = 100
                    data["message"] = "界面已就绪"
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
                self._send(200, body, "application/json; charset=utf-8")
                return
            self._send(200, html, "text/html; charset=utf-8")

        def do_POST(self):
            if self.path.startswith("/shutdown"):
                self._send(200, b"ok", "text/plain")
                _stop(proc)
                os._exit(0)
            self._send(404, b"not found", "text/plain")

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def _stop(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()


def _open_ui(status_file: Path, proc: subprocess.Popen) -> None:
    httpd = _serve_status(status_file, proc)
    splash_url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        import webview

        window = webview.create_window("智图魔方", splash_url, width=1440, height=920, text_select=True)

        def _on_closed():
            _stop(proc)
            os._exit(0)

        try:
            window.events.closed += _on_closed
        except Exception:
            pass
        webview.start()
        _stop(proc)
        return
    except Exception:
        webbrowser.open(splash_url)
        proc.wait()


def main() -> int:
    root = _root()
    pythonw = root / "runtime" / "pythonw.exe"
    if not pythonw.exists():
        _message("未找到内置 Python 运行时（runtime\\pythonw.exe）。请确认压缩包已完整解压，并且是从解压后的文件夹启动，而不是直接打开压缩包。")
        return 1
    status_file = root / "logs" / "startup_status.json"
    status_file.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root)
    env["PYTHONIOENCODING"] = "utf-8"
    env["ZHITU_ROOT"] = str(root)
    env["ZHITU_DESKTOP"] = "1"
    proc = subprocess.Popen(
        [str(pythonw), "-m", "iopaint.desktop", "--server-only"],
        cwd=str(root),
        env=env,
        creationflags=CREATE_NO_WINDOW,
    )
    try:
        _open_ui(status_file, proc)
    finally:
        _stop(proc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
