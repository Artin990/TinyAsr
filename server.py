#!/usr/bin/env python3
"""
Local server for TinyASR Web UI.
- Serves COOP/COEP/CORP headers so multi-threaded WebAssembly (SharedArrayBuffer) works locally.
- Serves cached models from ./models/; downloads missing models on first use from Hugging Face
  (falling back to GitHub) and caches them locally for offline use.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json
import os
import re
import sys

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "web"
MODELS_DIR = ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

HOST = os.environ.get("TINYASR_HOST", "127.0.0.1")
PORT = int(os.environ.get("TINYASR_PORT", "8080"))

REMOTE_BASES = [
    "https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/",
    "https://raw.githubusercontent.com/dkaraush/tinyasr/main/models/",
]

SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9._-]+$")

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".wasm": "application/wasm",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".gz": "application/octet-stream",
    ".tzf": "application/octet-stream",
    ".bin": "application/octet-stream",
    ".onnx": "application/octet-stream",
    ".tpar": "application/octet-stream",
}


class TinyASRHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        # Required for SharedArrayBuffer / multi-threaded WASM
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "cross-origin")
        self.send_header("Cache-Control", "no-store" if self.path.startswith("/api/") else "public, max-age=3600")
        super().end_headers()

    def guess_type(self, path):
        ext = Path(path).suffix.lower()
        return MIME_TYPES.get(ext, super().guess_type(path))

    def send_json(self, payload, status=200):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        clean_path = self.path.split("?", 1)[0]

        if clean_path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/web/")
            self.end_headers()
            return

        if clean_path == "/api/cached-models":
            files = {}
            for p in sorted(MODELS_DIR.iterdir()):
                if p.is_file() and not p.name.endswith(".part"):
                    files[p.name] = p.stat().st_size
            self.send_json({"models": files})
            return

        if clean_path.startswith("/models/"):
            name = clean_path[len("/models/"):]
            if not SAFE_NAME_RE.match(name) or ".." in name:
                self.send_json({"error": "Invalid model name"}, status=400)
                return
            self.serve_model(name)
            return

        super().do_GET()

    def serve_model(self, name: str):
        local_path = MODELS_DIR / name
        if local_path.is_file():
            self.stream_local_file(local_path, cache_status="HIT")
            return

        # Only auto-fetch .gz model files from upstream
        if not name.endswith(".gz"):
            self.send_response(404)
            self.end_headers()
            return

        part_path = MODELS_DIR / (name + ".part")
        last_err = None
        for base in REMOTE_BASES:
            url = base + name
            try:
                req = Request(url, headers={"User-Agent": "TinyASR-Local/1.0"})
                with urlopen(req, timeout=30) as resp:
                    if resp.status != 200:
                        continue
                    total = resp.headers.get("Content-Length")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/octet-stream")
                    if total:
                        self.send_header("Content-Length", total)
                    self.send_header("X-Cache", "MISS")
                    self.end_headers()
                    with open(part_path, "wb") as f:
                        while True:
                            chunk = resp.read(65536)
                            if not chunk:
                                break
                            f.write(chunk)
                            self.wfile.write(chunk)
                part_path.replace(local_path)
                print(f"[cache] saved {name} ({local_path.stat().st_size / 1e6:.2f} MB)")
                return
            except (HTTPError, URLError, OSError) as exc:
                last_err = exc
                if part_path.exists():
                    try:
                        part_path.unlink()
                    except OSError:
                        pass

        self.send_json({"error": f"Failed to fetch {name}: {last_err}"}, status=502)

    def stream_local_file(self, path: Path, cache_status="HIT"):
        size = path.stat().st_size
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("X-Cache", cache_status)
        self.end_headers()
        with open(path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)

    def log_message(self, format, *args):
        sys.stderr.write(f"[tinyasr] {self.address_string()} - {format % args}\n")


def main():
    addr = (HOST, PORT)
    server = ThreadingHTTPServer(addr, TinyASRHandler)
    print(f"TinyASR Local Web UI running at http://{HOST}:{PORT}/web/")
    print(f"Models cache directory: {MODELS_DIR}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
