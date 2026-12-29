"""A loopback-only, memory-only web app."""
import html
import io
import json
import re
import secrets
import subprocess
import sys
import threading
import time
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

from . import __version__
from .core import FORMATS, MAX_BYTES, MAX_TEXT, DocumentError, check

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "ui"
KEY = secrets.token_urlsafe(32)
GATE = threading.BoundedSemaphore(2)
P_LIMIT = 240000
ASSETS = {
    "/tools.js": ("tools.js", "text/javascript"),
    "/tools.css": ("tools.css", "text/css"),
    "/": ("index.html", "text/html"),
    "/app.css": ("app.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/mark.svg": ("mark.svg", "image/svg+xml"),
    "/sheets.svg": ("sheets.svg", "image/svg+xml"),
}


def preview(source):
    from markdown_it import MarkdownIt
    check(len(source.encode("utf8")) <= P_LIMIT, "previewLimit")
    md = MarkdownIt("commonmark", {"html": False, "linkify": False, "maxNesting": 16})
    md.enable(["table", "strikethrough"])
    # No fetches, embedded HTML or clickable destinations, even in imported Markdown.
    md.renderer.rules["link_open"] = lambda *args: '<span class="ref">'
    md.renderer.rules["link_close"] = lambda *args: "</span>"
    md.renderer.rules["image"] = lambda tokens, i, *_: html.escape(tokens[i].content)
    rendered = md.render(source)
    check(len(rendered) <= 1500000, "previewLimit")
    return rendered


def make_archive(entries):
    check(isinstance(entries, list) and 1 <= len(entries) <= 20, "limit")
    buf = io.BytesIO()
    seen = set()
    total = 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for row in entries:
            check(isinstance(row, dict), "invalid")
            name, text = row["name"], row["text"]
            check(isinstance(name, str) and isinstance(text, str), "invalid")
            check(re.fullmatch(r'[^\\/<>:"|?*\x00-\x1f]{1,140}\.md', name), "filename")
            check(not name.startswith((".", " ")) and name.casefold() not in seen, "filename")
            check(not re.match(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])\.", name, re.I), "filename")
            seen.add(name.casefold())
            raw = text.encode("utf8")
            total += len(raw)
            check(total <= MAX_BYTES, "bundleLimit")
            z.writestr(name, raw)
    return buf.getvalue()


def isolated(data, ext, lang, engine="local"):
    check(ext in FORMATS, "format")
    check(engine in ("local","compat","pictures"),"invalid")
    worker={"compat":"--second","local":"--worker","pictures":"--pictures"}[engine]
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "mozhou", worker, ext, lang],
            input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), cwd=ROOT, timeout=45)
    except subprocess.TimeoutExpired:
        raise DocumentError("timeout") from None
    check(result.returncode == 0 and result.stdout, "invalid")
    body = json.loads(result.stdout)
    if body.get("error"):
        raise DocumentError(body["error"])
    return body


class App(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False
    request_queue_size = 12

    def __init__(self, port):
        super().__init__(("127.0.0.1", port), Handler)
        self.host = "127.0.0.1:" + str(self.server_address[1])
        self.url = "http://" + self.host
        self.last = time.monotonic()

    def handle_error(self, *args):
        pass


class Handler(BaseHTTPRequestHandler):
    server_version = "Mozhou"
    sys_version = ""
    timeout = 30

    def send_error(self, code, message=None, explain=None):
        self.respond({"error": "invalid"}, code)

    def log_message(self, *args):
        pass

    def local(self):
        return (self.headers.get("Host") == self.server.host
                and self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin")
                and self.headers.get("Origin", self.server.url) == self.server.url)

    def respond(self, value, status=200, mime="application/json"):
        payload = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime + ("" if mime.startswith("application/zip") else "; charset=utf-8"))
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if not self.local():
            return self.respond({"error": "blocked"}, 403)
        self.server.last = time.monotonic()
        if self.path in ASSETS:
            filename, mime = ASSETS[self.path]
            return self.respond((STATIC / filename).read_bytes(), mime=mime)
        if self.path == "/api/info":
            from .compatibility import installed,TYPES
            return self.respond({"app": "mozhou-docs", "version": __version__, "nonce": KEY,
                                 "second":TYPES if installed() else [],
                                 "formats": FORMATS, "max": MAX_BYTES, "preview": P_LIMIT})
        self.respond({"error": "missing"}, 404)

    def do_POST(self):
        if (not self.local() or self.headers.get("Origin") != self.server.url
                or self.headers.get("X-Mozhou") != KEY):
            return self.respond({"error": "blocked"}, 403)
        if not GATE.acquire(blocking=False):
            return self.respond({"error": "busy"}, 429)
        try:
            self.server.last = time.monotonic()
            caps = {"/api/convert": MAX_BYTES, "/api/preview": P_LIMIT, "/api/bundle": 32 * 1024**2,
                    "/api/link": 16384, "/api/assist": 35*1024**2}
            check(self.path in caps, "missing")
            size = int(self.headers.get("Content-Length", -1))
            check(0 < size <= caps[self.path], "large" if size else "empty")
            raw = self.rfile.read(size)
            check(len(raw) == size, "invalid")
            if self.path == "/api/convert":
                lang = "en" if self.headers.get("X-Language") == "en" else "zh"
                self.respond(isolated(raw, self.headers.get("X-Format", ""), lang, self.headers.get("X-Engine","local")))
            elif self.path == "/api/preview":
                self.respond({"html": preview(raw.decode("utf8"))})
            elif self.path == "/api/link":
                from .services import fetch_url
                args=json.loads(raw)
                self.respond(fetch_url(args["url"],args.get("lang","zh")))
            elif self.path == "/api/assist":
                from .services import assist
                self.respond(assist(json.loads(raw)))
            else:
                self.respond(make_archive(json.loads(raw)), mime="application/zip")
        except DocumentError as exc:
            self.respond({"error": str(exc)}, 422)
        except Exception:
            self.respond({"error": "invalid"}, 400)
        finally:
            GATE.release()


def serve(port=18756, launch=False):
    url = f"http://127.0.0.1:{port}"
    try:
        app = App(port)
    except OSError:
        try:
            with build_opener(ProxyHandler({})).open(url + "/api/info", timeout=2) as response:
                available = json.load(response).get("app") == "mozhou-docs"
        except Exception:
            available = False
        if available and launch:
            webbrowser.open(url + "/")
            return 0
        if sys.stderr:
            print("Port unavailable. Try --port with another local port.", file=sys.stderr)
        return 1
    with app:
        if sys.stdout:
            print(app.url, flush=True)
        if launch:
            threading.Timer(.2, webbrowser.open, args=(app.url + "/",)).start()
        app.timeout = 4
        try:
            while not launch or time.monotonic() - app.last < 1800:
                app.handle_request()
        except KeyboardInterrupt:
            pass
    return 0

