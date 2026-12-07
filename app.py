"""Mermaid Forge: a pixel-styled visual Mermaid flowchart editor.

Runs a tiny local server (static web/) and shows it in a pywebview window.
  python app.py                 window
  python app.py --serve         server only, prints URL (for tests / a browser)

The page works on its own too: open web/index.html in a browser.
"""
import json
import mimetypes
import os
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "1.1"
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
WEB = BASE / "web"
MAX_LOAD = 4 * 1024 * 1024
AUTOSAVE = Path(os.environ.get("LOCALAPPDATA", str(BASE))) / "MermaidForge" / "autosave.json"
OPEN_FILES = []  # paths passed on the command line are allowed to be read


def allowed(p: Path) -> bool:
    p = p.resolve()
    return any(p == f.resolve() for f in OPEN_FILES)


class H(BaseHTTPRequestHandler):
    server_version = "MermaidForge/" + VERSION

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="text/plain; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        try:
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            if u.path == "/api/autosave":
                try:
                    if AUTOSAVE.is_file() and AUTOSAVE.stat().st_size <= MAX_LOAD:
                        return self._send(200, AUTOSAVE.read_bytes(), "application/json; charset=utf-8")
                except Exception:
                    pass
                return self._send(200, b"{}", "application/json; charset=utf-8")
            if u.path == "/api/load":
                p = Path(q.get("path", [""])[0])
                try:
                    if not allowed(p) or not p.is_file() or p.stat().st_size > MAX_LOAD:
                        return self._send(404, b"not allowed")
                    raw = p.read_bytes()
                    try:
                        text = raw.decode("utf-8-sig")
                    except UnicodeDecodeError:
                        text = raw.decode("cp1252", "replace")
                    import json

                    return self._send(
                        200,
                        json.dumps({"name": p.name, "text": text, "path": str(p)}).encode("utf-8"),
                        "application/json; charset=utf-8",
                    )
                except Exception as e:
                    return self._send(500, str(e).encode("utf-8", "replace"))
            rel = urllib.parse.unquote(u.path).lstrip("/") or "index.html"
            f = (WEB / rel).resolve()
            if WEB.resolve() not in f.parents or not f.is_file():
                return self._send(404, b"not found")
            ctype = {
                ".js": "text/javascript; charset=utf-8",
                ".html": "text/html; charset=utf-8",
                ".ttf": "font/ttf",
                ".css": "text/css; charset=utf-8",
                ".png": "image/png",
                ".svg": "image/svg+xml",
            }.get(f.suffix) or mimetypes.guess_type(str(f))[0] or "application/octet-stream"
            self._send(200, f.read_bytes(), ctype)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            self._send(500, str(e).encode("utf-8", "replace"))

    def do_POST(self):
        try:
            u = urllib.parse.urlparse(self.path)
            if u.path != "/api/autosave":
                return self._send(404, b"not found")
            n = int(self.headers.get("Content-Length", "0") or 0)
            if n <= 0 or n > MAX_LOAD:
                return self._send(400, b"bad size")
            raw = self.rfile.read(n)
            try:
                d = json.loads(raw.decode("utf-8"))
                if not isinstance(d, dict) or not isinstance(d.get("nodes"), list):
                    raise ValueError("not a diagram")
            except Exception:
                return self._send(400, b"bad json")
            AUTOSAVE.parent.mkdir(parents=True, exist_ok=True)
            tmp = AUTOSAVE.with_suffix(".tmp")
            tmp.write_bytes(raw)
            os.replace(tmp, AUTOSAVE)
            return self._send(200, b'{"ok":true}', "application/json; charset=utf-8")
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            self._send(500, str(e).encode("utf-8", "replace"))


def start_server(port=0, fallback=True):
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    except OSError:
        if not fallback:
            raise
        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class Api:
    """Native dialogs. An HTML <input type=file> can freeze WebView2, so the page calls this."""

    def _dialog(self, kind, **kw):
        import webview

        return webview.windows[0].create_file_dialog(kind, **kw)

    def open_text(self):
        import webview

        try:
            r = self._dialog(
                webview.OPEN_DIALOG,
                file_types=("Mermaid (*.mmd;*.mermaid;*.txt)", "All files (*.*)"),
            )
        except Exception as e:
            return {"error": str(e)}
        if not r:
            return None
        p = Path(r[0] if isinstance(r, (list, tuple)) else r)
        try:
            if p.stat().st_size > MAX_LOAD:
                return {"error": "That file is larger than 4 MB."}
            raw = p.read_bytes()
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("cp1252", "replace")
            return {"name": p.name, "text": text, "path": str(p)}
        except Exception as e:
            return {"error": "Could not read that file: %s" % e}

    def save_text(self, text, name="diagram.mmd"):
        import webview

        if not isinstance(name, str) or not name.lower().endswith((".mmd", ".mermaid", ".txt")):
            name = "diagram.mmd"
        try:
            r = self._dialog(
                webview.SAVE_DIALOG,
                save_filename=name,
                file_types=("Mermaid (*.mmd)", "Text (*.txt)", "All files (*.*)"),
            )
        except Exception as e:
            return {"ok": False, "error": str(e)}
        if not r:
            return {"ok": False}
        p = Path(r[0] if isinstance(r, (list, tuple)) else r)
        try:
            p.write_text(text, encoding="utf-8", newline="\n")
            return {"ok": True, "path": str(p)}
        except Exception as e:
            return {"ok": False, "error": "Could not save that file: %s" % e}

    def version(self):
        return VERSION


def register_file_types():
    """Register .mmd / .mermaid for this EXE (per-user, no admin)."""
    try:
        if not getattr(sys, "frozen", False):
            return
        root = Path(os.environ.get("LOCALAPPDATA", str(BASE))) / "MermaidForge"
        marker = root / "registered.v1"
        exe = sys.executable
        if marker.exists() and marker.read_text("utf-8", "ignore").strip() == exe:
            return
        import winreg

        for ext in (".mmd", ".mermaid"):
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes" + "\\" + ext) as k:
                winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "MermaidForge.Diagram")
        base = r"Software\Classes\MermaidForge.Diagram"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "Mermaid Diagram")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\DefaultIcon") as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, '"%s",0' % exe)
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\shell\open\command") as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, '"%s" "%%1"' % exe)
        root.mkdir(parents=True, exist_ok=True)
        marker.write_text(exe, "utf-8")
    except Exception:
        pass


def dark_title():
    """Ask Windows 11 for a dark title bar after the window exists."""
    import time

    time.sleep(1.2)
    try:
        import ctypes
        import ctypes.wintypes as wt

        user32 = ctypes.windll.user32
        pid = os.getpid()
        found = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
        def cb(hwnd, _):
            p = wt.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
            if p.value == pid and user32.IsWindowVisible(hwnd):
                found.append(hwnd)
            return True

        user32.EnumWindows(cb, 0)
        on = ctypes.c_int(1)
        for hwnd in found:
            for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (new, old)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(on), 4)
    except Exception:
        pass


def main():
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass
    args = sys.argv[1:]
    serve_only = "--serve" in args
    for a in args:
        if a.startswith("--"):
            continue
        p = Path(a)
        if p.is_file():
            OPEN_FILES.append(p.resolve())
    port = 8768 if serve_only else 8769
    port = start_server(port).server_address[1]
    url = "http://127.0.0.1:%d/index.html" % port
    if OPEN_FILES:
        url += "?path=" + urllib.parse.quote(str(OPEN_FILES[0]))
    if serve_only:
        print(url, flush=True)
        threading.Event().wait()
        return
    register_file_types()
    import webview

    webview.create_window(
        "MERMAID FORGE",
        url,
        width=1380,
        height=880,
        min_size=(340, 150),
        background_color="#160f21",
        js_api=Api(),
    )
    threading.Thread(target=dark_title, daemon=True).start()
    webview.start()


if __name__ == "__main__":
    main()
