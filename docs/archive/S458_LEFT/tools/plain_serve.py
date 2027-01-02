"""Serves a folder made by scripts/plain_pages.py as a web host would: packed (gzip), /market from market.html, what _headers and _redirects say. For readings on this machine only.

    python plain_serve.py FOLDER PORT
"""
import gzip
import hashlib
import mimetypes
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT, PORT = Path(sys.argv[1]).resolve(), int(sys.argv[2])
RULES = [(m[1], m[2], m[3]) for m in re.finditer(r"^(/\S*)\n  ([\w-]+): (.+)$", (ROOT / "_headers").read_text(), re.M)]
MOVES = {a: (b, int(c)) for a, b, c in (line.split() for line in (ROOT / "_redirects").read_text().splitlines())}
PACKED: dict[Path, tuple[float, bytes]] = {}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):  # noqa: N802
        path, _, query = self.path.partition("?")
        if path in MOVES:
            return self._answer(MOVES[path][1], b"", {"Location": MOVES[path][0] + (f"?{query}" if query else "")})
        at = (ROOT / (path.lstrip("/") or "index.html")).resolve()
        at = at if at.is_file() else at.with_name(at.name + ".html")
        if not at.is_relative_to(ROOT) or not at.is_file():
            return self._answer(404, b"not here", {})
        body, kind = at.read_bytes(), mimetypes.guess_type(at.name)[0] or "application/octet-stream"
        head = {"Content-Type": kind + ("; charset=utf-8" if kind.startswith("text/") else ""), "ETag": f'"{hashlib.sha256(body).hexdigest()[:20]}"', "Cache-Control": "public, max-age=0, must-revalidate"}
        head |= {k: v for rule, k, v in RULES if path.startswith(rule.rstrip("*"))}
        if self.headers.get("If-None-Match") == head["ETag"]:
            return self._answer(304, b"", head)
        if kind.startswith("text/") or "javascript" in kind or "json" in kind:
            stamp = at.stat().st_mtime
            if PACKED.get(at, (0,))[0] != stamp:
                PACKED[at] = (stamp, gzip.compress(body, 6))
            body, head["Content-Encoding"] = PACKED[at][1], "gzip"
        return self._answer(200, body, head)

    def _answer(self, code, body, head):
        self.send_response(code)
        for k, v in {**head, "Content-Length": str(len(body))}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
