#!/usr/bin/env python3
"""Headless Chrome (CDP) cross-viewport & light/dark visual verification for _site/."""

import argparse
import base64
import functools
import hashlib
import http.server
import json
import os
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SITE_DIR = REPO_ROOT / "_site"
DEFAULT_SCREENSHOT_DIR = Path(tempfile.gettempdir()) / "site_screenshots"

ROUTES = [
    "/",
    "/projects/",
    "/repositories/",
    "/cv/",
    "/projects/Search_and_Recommendations/",
]

VIEWPORTS = {
    "desktop": (1440, 900),
    "tablet": (768, 1024),
    "mobile": (375, 812),
}

THEMES = ["light", "dark"]

SCREENSHOT_TARGETS = {
    ("/", "desktop", "light"): "about_desktop_light.png",
    ("/", "desktop", "dark"): "about_desktop_dark.png",
    ("/", "mobile", "light"): "about_mobile_light.png",
    ("/", "mobile", "dark"): "about_mobile_dark.png",
    ("/projects/", "desktop", "light"): "projects_desktop_light.png",
    ("/cv/", "desktop", "light"): "cv_desktop_light.png",
}


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class MinimalCDPClient:
    """Minimal zero-dependency RFC 6455 WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 20.0):
        parsed = urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")

        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = bytearray()
        self._msg_id = 0
        self.events: list[dict] = []

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))

        header_end = b"\r\n\r\n"
        while header_end not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake failed: connection closed")
            self._buf.extend(chunk)

        idx = self._buf.index(header_end)
        headers_raw = bytes(self._buf[:idx]).decode("latin1")
        del self._buf[: idx + 4]
        if "101" not in headers_raw.splitlines()[0]:
            raise RuntimeError(f"WebSocket handshake failed: {headers_raw}")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket connection closed")
            self._buf.extend(chunk)
        data = bytes(self._buf[:n])
        del self._buf[:n]
        return data

    def _send_frame(self, payload: bytes, opcode: int = 0x1):
        mask = os.urandom(4)
        length = len(payload)
        header = bytearray([0x80 | opcode])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> str:
        fragments = bytearray()
        while True:
            b1, b2 = self._read_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else None
            payload = self._read_exact(length)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:
                raise EOFError("WebSocket closed by server")
            if opcode == 0x9:
                self._send_frame(payload, opcode=0xA)
                continue
            if opcode == 0xA:
                continue
            fragments.extend(payload)
            if fin:
                return fragments.decode("utf-8")

    def call(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        req_id = self._msg_id
        msg = {"id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        self._send_frame(json.dumps(msg).encode("utf-8"))
        while True:
            raw = self._recv_message()
            data = json.loads(raw)
            if data.get("id") == req_id:
                if "error" in data:
                    raise RuntimeError(f"CDP error for {method}: {data['error']}")
                return data.get("result", {})
            self.events.append(data)

    def drain_events(self, wait_seconds: float = 0.5):
        end = time.time() + wait_seconds
        old_timeout = self.sock.gettimeout()
        while time.time() < end:
            rem = max(0.05, end - time.time())
            self.sock.settimeout(rem)
            try:
                raw = self._recv_message()
                self.events.append(json.loads(raw))
            except socket.timeout:
                break
        self.sock.settimeout(old_timeout)

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def start_http_server(site_dir: Path):
    handler = functools.partial(QuietHandler, directory=str(site_dir))
    server = ThreadedHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Headless Chrome verification for built Jekyll site.")
    parser.add_argument("--site-dir", type=Path, default=DEFAULT_SITE_DIR, help="Path to built _site directory")
    parser.add_argument(
        "--screenshots-dir",
        type=Path,
        default=DEFAULT_SCREENSHOT_DIR,
        help="Directory to write verification screenshots",
    )
    args = parser.parse_args(argv)
    site_dir = args.site_dir.resolve()
    screenshot_dir = args.screenshots_dir.resolve()

    if not site_dir.exists():
        print(f"ERROR: {site_dir} does not exist. Run Jekyll build first.")
        return 1

    screenshot_dir.mkdir(parents=True, exist_ok=True)
    http_server_obj, http_port = start_http_server(site_dir)
    base_url = f"http://127.0.0.1:{http_port}"

    # Verify PDF directly via HTTP 200
    pdf_url = f"{base_url}/assets/pdf/Suraj_Shourie_Resume.pdf"
    with urllib.request.urlopen(pdf_url, timeout=10) as resp:
        pdf_status = resp.status
        pdf_len = len(resp.read())
    if pdf_status != 200 or pdf_len < 1000:
        print(f"ERROR: PDF check failed: status={pdf_status}, bytes={pdf_len}")
        http_server_obj.shutdown()
        return 1
    print(f"PDF HTTP check: {pdf_url} -> HTTP {pdf_status} ({pdf_len} bytes)")

    cdp_port = find_free_port()
    with tempfile.TemporaryDirectory() as user_data_dir:
        chrome_proc = subprocess.Popen(
            [
                "/usr/bin/google-chrome",
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                f"--remote-debugging-port={cdp_port}",
                f"--user-data-dir={user_data_dir}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        ws_url = None
        for _ in range(50):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2) as r:
                    targets = json.loads(r.read().decode("utf-8"))
                    for t in targets:
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.2)

        if not ws_url:
            chrome_proc.terminate()
            http_server_obj.shutdown()
            print("ERROR: Could not connect to Chrome DevTools Protocol")
            return 1

        cdp = MinimalCDPClient(ws_url)
        errors: list[str] = []
        external_warnings: list[str] = []
        checks_run = 0
        screenshots_saved: list[str] = []

        try:
            cdp.call("Page.enable")
            cdp.call("Runtime.enable")
            cdp.call("Network.enable")
            cdp.call("Log.enable")

            for route in ROUTES:
                for vp_name, (width, height) in VIEWPORTS.items():
                    for theme in THEMES:
                        checks_run += 1
                        cdp.events.clear()

                        cdp.call(
                            "Emulation.setDeviceMetricsOverride",
                            {
                                "width": width,
                                "height": height,
                                "deviceScaleFactor": 1,
                                "mobile": vp_name == "mobile",
                            },
                        )

                        url = f"{base_url}{route}"
                        cdp.call("Page.navigate", {"url": url})
                        cdp.drain_events(1.2)

                        # Apply requested theme cleanly (localStorage + data-theme + theme setter if present)
                        theme_js = f"""
                        (() => {{
                            try {{
                                localStorage.setItem('theme', '{theme}');
                                if (typeof setTheme === 'function') {{
                                    setTheme('{theme}');
                                }} else {{
                                    document.documentElement.setAttribute('data-theme', '{theme}');
                                }}
                            }} catch (e) {{
                                document.documentElement.setAttribute('data-theme', '{theme}');
                            }}
                            return document.documentElement.getAttribute('data-theme') || 'light';
                        }})()
                        """
                        cdp.call("Runtime.evaluate", {"expression": theme_js, "returnByValue": True})
                        cdp.drain_events(0.5)

                        # Inspect console errors & failed network responses
                        req_urls: dict[str, str] = {}
                        for ev in cdp.events:
                            m = ev.get("method")
                            p = ev.get("params", {})
                            if m == "Network.requestWillBeSent":
                                req_urls[p.get("requestId", "")] = p.get("request", {}).get("url", "")
                            elif m == "Network.responseReceived":
                                resp_obj = p.get("response", {})
                                status = resp_obj.get("status", 200)
                                r_url = resp_obj.get("url", "")
                                if status >= 400:
                                    if r_url.startswith(base_url):
                                        errors.append(f"[{route} {vp_name} {theme}] Local HTTP {status}: {r_url}")
                                    else:
                                        external_warnings.append(f"[{route} {vp_name} {theme}] External HTTP {status}: {r_url}")
                            elif m == "Network.loadingFailed":
                                r_url = req_urls.get(p.get("requestId", ""), "")
                                err_txt = p.get("errorText", "")
                                if r_url.startswith(base_url) and err_txt != "net::ERR_ABORTED":
                                    errors.append(f"[{route} {vp_name} {theme}] Local load failed ({err_txt}): {r_url}")
                                elif r_url and not r_url.startswith(base_url):
                                    external_warnings.append(f"[{route} {vp_name} {theme}] External load failed ({err_txt}): {r_url}")
                            elif m == "Runtime.exceptionThrown":
                                detail = p.get("exceptionDetails", {})
                                errors.append(f"[{route} {vp_name} {theme}] JS exception: {detail.get('text', detail)}")
                            elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                                args_txt = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))
                                # Ignore generic console errors caused solely by blocked external network resources
                                if "127.0.0.1" in args_txt or ("Failed to load resource" not in args_txt):
                                    errors.append(f"[{route} {vp_name} {theme}] Console error: {args_txt}")

                        # DOM checks: overflow, broken local images, overlapping skill pills
                        dom_check_js = f"""
                        (() => {{
                            const baseUrl = '{base_url}';
                            const scrollW = document.documentElement.scrollWidth;
                            const innerW = window.innerWidth;
                            const overflow = scrollW - innerW;

                            const brokenImgs = [];
                            for (const img of document.querySelectorAll('img')) {{
                                const src = img.currentSrc || img.src || '';
                                if (src.startsWith(baseUrl)) {{
                                    if (!img.complete || img.naturalWidth === 0) {{
                                        brokenImgs.push(src);
                                    }}
                                }}
                            }}

                            const pills = Array.from(document.querySelectorAll('.skill_btn')).map(el => {{
                                const r = el.getBoundingClientRect();
                                return {{ text: el.textContent.trim(), left: r.left, right: r.right, top: r.top, bottom: r.bottom }};
                            }});
                            const overlaps = [];
                            for (let i = 0; i < pills.length; i++) {{
                                for (let j = i + 1; j < pills.length; j++) {{
                                    const a = pills[i], b = pills[j];
                                    const xOverlap = Math.min(a.right, b.right) - Math.max(a.left, b.left);
                                    const yOverlap = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
                                    if (xOverlap > 1 && yOverlap > 1) {{
                                        overlaps.push(a.text + ' <-> ' + b.text);
                                    }}
                                }}
                            }}

                            return {{
                                scrollW,
                                innerW,
                                overflow,
                                brokenImgs,
                                pillCount: pills.length,
                                overlaps,
                                docHeight: Math.max(document.body.scrollHeight, document.documentElement.scrollHeight),
                            }};
                        }})()
                        """
                        res = cdp.call("Runtime.evaluate", {"expression": dom_check_js, "returnByValue": True})
                        val = res.get("result", {}).get("value", {})

                        if val.get("overflow", 0) > 0:
                            errors.append(
                                f"[{route} {vp_name} {theme}] Horizontal overflow: "
                                f"scrollWidth={val.get('scrollW')} > innerWidth={val.get('innerW')}"
                            )
                        for bimg in val.get("brokenImgs", []):
                            errors.append(f"[{route} {vp_name} {theme}] Broken local <img>: {bimg}")
                        for ov in val.get("overlaps", []):
                            errors.append(f"[{route} {vp_name} {theme}] Overlapping .skill_btn: {ov}")

                        # Save screenshots for target combinations
                        shot_name = SCREENSHOT_TARGETS.get((route, vp_name, theme))
                        if shot_name:
                            full_h = min(max(height, int(val.get("docHeight", height))), 4000)
                            cdp.call(
                                "Emulation.setDeviceMetricsOverride",
                                {
                                    "width": width,
                                    "height": full_h,
                                    "deviceScaleFactor": 1,
                                    "mobile": vp_name == "mobile",
                                },
                            )
                            time.sleep(0.25)
                            shot = cdp.call(
                                "Page.captureScreenshot",
                                {"format": "png", "captureBeyondViewport": True},
                            )
                            shot_path = screenshot_dir / shot_name
                            shot_path.write_bytes(base64.b64decode(shot["data"]))
                            screenshots_saved.append(str(shot_path))

        finally:
            cdp.close()
            chrome_proc.terminate()
            try:
                chrome_proc.wait(timeout=5)
            except Exception:
                chrome_proc.kill()
            http_server_obj.shutdown()

    print(f"Browser checks completed: {checks_run} route/viewport/theme combinations tested.")
    print(f"Screenshots saved ({len(screenshots_saved)}):")
    for sp in screenshots_saved:
        print(f"  - {sp}")
    if external_warnings:
        unique_ext = sorted(set(external_warnings))
        print(f"External resource notes ({len(unique_ext)} unique, non-blocking):")
        for w in unique_ext[:10]:
            print(f"  - {w}")

    if errors:
        print("\nBROWSER VERIFICATION FAILURES:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\nALL BROWSER VERIFICATION CHECKS PASSED (0 local errors, 0 overflow, 0 overlaps, 0 broken images).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
