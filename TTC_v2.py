"""
====================================================================
TTC v2.0 Next-Gen — Interfaz GPU-Acelerada (Edge WebView2 + pywebview)
Coexiste en paralelo con TarkovScope.py (v1.5.1) compartiendo el 100%
de core/, DataStore RAM y tarkov_data.db sin riesgo de regresión.
====================================================================
"""
import functools
import http.server
import logging
import mimetypes
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("font/woff2", ".woff2")
import os
import socketserver
import sys
import threading
import urllib.parse
from typing import Optional

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import webview

from core.config import APP_VERSION, BASE_DIR, BUNDLE_DIR, CACHE_DIR
from core.database import init_db, is_db_populated
from core.datastore import get_datastore
from core.global_hotkey import WindowsGlobalHotkey
from core.web_api import TTCWebAPI, resolve_web_asset_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TarkovScope.WebUI")


def _resolve_web_ui_dir() -> str:
    for base in (BASE_DIR, BUNDLE_DIR, current_dir):
        cand = os.path.join(base, "web_ui")
        if os.path.isdir(cand):
            return cand
    return os.path.join(current_dir, "web_ui")


class _QuietThreadedTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class _TTCAssetHandler(http.server.BaseHTTPRequestHandler):
    web_ui_dir: str = ""

    def log_message(self, format: str, *args) -> None:
        return  # Silenciar logs de cada PNG en consola

    def _send_file(self, file_path: str, cache_max_age: int = 0) -> None:
        if not file_path or not os.path.isfile(file_path):
            self.send_error(404, "Not Found")
            return
        ctype, _ = mimetypes.guess_type(file_path)
        ctype = ctype or "application/octet-stream"
        try:
            with open(file_path, "rb") as f:
                data = f.read()
        except OSError:
            self.send_error(500, "Read Error")
            return

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if cache_max_age > 0:
            self.send_header("Cache-Control", f"public, max-age={cache_max_age}")
        else:
            self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        rel = urllib.parse.unquote(parsed.path)

        if rel.startswith("/cache/"):
            asset_path = resolve_web_asset_path(rel[len("/cache/"):])
            self._send_file(asset_path or "", cache_max_age=86400)
            return

        if rel in ("", "/"):
            rel = "/index.html"

        clean_rel = rel.lstrip("/").replace("/", os.sep)
        target = os.path.realpath(os.path.join(self.web_ui_dir, clean_rel))
        root = os.path.realpath(self.web_ui_dir)
        try:
            if os.path.commonpath([target, root]) != root:
                self.send_error(403, "Forbidden")
                return
        except ValueError:
            self.send_error(403, "Forbidden")
            return

        cache_max_age = 86400 if rel.startswith("/fonts/") else 0
        self._send_file(target, cache_max_age=cache_max_age)


def _start_local_server(web_ui_dir: str) -> tuple[_QuietThreadedTCPServer, str]:
    handler_cls = type(
        "_BoundTTCAssetHandler",
        (_TTCAssetHandler,),
        {"web_ui_dir": web_ui_dir},
    )
    httpd = _QuietThreadedTCPServer(("127.0.0.1", 0), handler_cls)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{port}/index.html"


_APP_MUTEX_HANDLE = None


def _register_windows_appid() -> None:
    global _APP_MUTEX_HANDLE
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TTC.TacticalTarkovCompanion.V2")
            _APP_MUTEX_HANDLE = ctypes.windll.kernel32.CreateMutexW(
                None, False, "TTC_TacticalTarkovCompanion_Mutex"
            )
        except Exception:
            pass


def _get_monitor_work_area(px: int = 0, py: int = 0) -> Optional[tuple[int, int, int, int]]:
    """Retorna (left, top, width, height) del área útil del monitor actual sin tapar la barra de tareas."""
    if not sys.platform.startswith("win"):
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class MONITORINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD),
            ]

        user32 = ctypes.windll.user32
        pt = wintypes.POINT(int(px), int(py))
        hmon = user32.MonitorFromPoint(pt, 2)  # MONITOR_DEFAULTTONEAREST
        if hmon:
            mi = MONITORINFO()
            mi.cbSize = ctypes.sizeof(MONITORINFO)
            if user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                r = mi.rcWork
                w, h = r.right - r.left, r.bottom - r.top
                if w >= 640 and h >= 480:
                    return (int(r.left), int(r.top), int(w), int(h))

        rect = wintypes.RECT()
        if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):  # SPI_GETWORKAREA
            w, h = rect.right - rect.left, rect.bottom - rect.top
            if w >= 640 and h >= 480:
                return (int(rect.left), int(rect.top), int(w), int(h))
    except Exception:
        pass
    return None


def main() -> None:
    _register_windows_appid()
    init_db()
    if is_db_populated():
        get_datastore().ensure_loaded()

    web_ui_dir = _resolve_web_ui_dir()
    httpd, url = _start_local_server(web_ui_dir)

    window_holder: list[Optional[webview.Window]] = [None]
    is_maximized = [False]
    restore_bounds = {"x": None, "y": None, "width": 1440, "height": 900}
    saved_geometry = {
        "width": 1440,
        "height": 900,
        "x": None,
        "y": None,
        "was_maximized": False,
    }

    def _set_topmost(enabled: bool) -> None:
        win = window_holder[0]
        if win is not None:
            win.on_top = bool(enabled)

    def _apply_custom_maximize(win: webview.Window) -> None:
        try:
            cx = int(win.x or 0) + max(0, int(win.width or 1440)) // 2
            cy = int(win.y or 0) + max(0, int(win.height or 900)) // 2
        except Exception:
            cx, cy = 0, 0
        wa = _get_monitor_work_area(cx, cy)
        if wa is not None:
            wx, wy, ww, wh = wa
            win.move(wx, wy)
            win.resize(ww, wh)
        else:
            win.maximize()
        is_maximized[0] = True

    def _apply_custom_restore(win: webview.Window) -> None:
        tw = max(1160, int(restore_bounds["width"] or 1440))
        th = max(740, int(restore_bounds["height"] or 900))
        win.resize(tw, th)
        if restore_bounds["x"] is not None and restore_bounds["y"] is not None:
            win.move(int(restore_bounds["x"]), int(restore_bounds["y"]))
        is_maximized[0] = False

    def _on_window_action(action: str, payload: dict) -> Optional[dict]:
        win = window_holder[0]
        if win is None:
            return None
        try:
            if action == "minimize":
                win.minimize()
                return {"ok": True}
            if action == "toggle_maximize":
                if is_maximized[0]:
                    _apply_custom_restore(win)
                else:
                    try:
                        restore_bounds["x"] = int(win.x) if win.x is not None else None
                        restore_bounds["y"] = int(win.y) if win.y is not None else None
                        restore_bounds["width"] = max(1160, int(win.width or 1440))
                        restore_bounds["height"] = max(740, int(win.height or 900))
                    except Exception:
                        pass
                    _apply_custom_maximize(win)
                return {"maximized": is_maximized[0]}
            if action == "close":
                win.destroy()
                return {"ok": True}
            if action == "set_compact_hud":
                enabled = bool((payload or {}).get("enabled"))
                if enabled:
                    saved_geometry["was_maximized"] = bool(is_maximized[0])
                    if not is_maximized[0]:
                        try:
                            saved_geometry["width"] = max(1160, int(win.width or 1440))
                            saved_geometry["height"] = max(740, int(win.height or 900))
                            saved_geometry["x"] = win.x
                            saved_geometry["y"] = win.y
                        except Exception:
                            pass
                    else:
                        saved_geometry["width"] = restore_bounds["width"]
                        saved_geometry["height"] = restore_bounds["height"]
                        saved_geometry["x"] = restore_bounds["x"]
                        saved_geometry["y"] = restore_bounds["y"]
                        is_maximized[0] = False
                    win.resize(430, 780)
                else:
                    target_w = max(1160, int(saved_geometry["width"] or 1440))
                    target_h = max(740, int(saved_geometry["height"] or 900))
                    restore_bounds["width"] = target_w
                    restore_bounds["height"] = target_h
                    restore_bounds["x"] = saved_geometry.get("x")
                    restore_bounds["y"] = saved_geometry.get("y")
                    if saved_geometry.get("was_maximized"):
                        _apply_custom_maximize(win)
                    else:
                        _apply_custom_restore(win)
                return {"ok": True, "maximized": is_maximized[0]}
        except Exception as exc:
            logger.warning("Error ejecutando acción de ventana '%s': %s", action, exc)
        return None

    api = TTCWebAPI(
        on_toggle_topmost=_set_topmost,
        on_window_action=_on_window_action,
        frameless=True,
    )

    window = webview.create_window(
        title=f"TTC — Tactical Tarkov Companion v{APP_VERSION}",
        url=url,
        js_api=api,
        width=1440,
        height=900,
        min_size=(380, 560),
        frameless=True,
        easy_drag=False,
        resizable=True,
        shadow=True,
        background_color="#101210",
    )
    window_holder[0] = window
    window_visible = [True]

    def _toggle_window_visibility() -> None:
        win = window_holder[0]
        if win is None:
            return
        try:
            if window_visible[0]:
                win.hide()
                window_visible[0] = False
            else:
                win.show()
                try:
                    win.restore()
                except Exception:
                    pass
                if not api.always_on_top:
                    win.on_top = True
                    win.on_top = False
                window_visible[0] = True
        except Exception as exc:
            logger.warning("No se pudo alternar visibilidad con atajo global: %s", exc)

    hotkey = WindowsGlobalHotkey("Ctrl+Alt+T", _toggle_window_visibility)
    hotkey.start()

    wv_cache_dir = os.path.join(CACHE_DIR, "webview2_cache")
    os.makedirs(wv_cache_dir, exist_ok=True)
    try:
        webview.start(
            gui="edgechromium",
            debug=False,
            private_mode=False,
            storage_path=wv_cache_dir,
        )
    finally:
        hotkey.stop()
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
