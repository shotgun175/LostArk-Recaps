"""Make a link preview picture (1200 by 630), the image shown when a page's address is shared.

Usage, from the project's folder: python tools/preview.py             the front page's picture
                                  python tools/preview.py kr-part2    one guide's picture
Needs Chrome (set CHROME to its path if it is not found) and Pillow.
"""
import html
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parent.parent
SITE = PROJECT / "site"  # what visitors see
GUIDES = PROJECT / "tools" / "guides.json"
FRONT = {"title": "Lost Ark<br>Recaps", "line": "Streams, showcases and patch notes in plain English", "art": "img/gate.webp", "size": 138, "at": "40% 30%"}
PAGE = """<!DOCTYPE html><html lang="en"><meta charset="utf-8"><link rel="stylesheet" href="styles.css"><style>
.top{{width:1200px;height:630px;display:grid;align-content:center;padding-left:72px}}
.top h1{{font-size:{size}px;line-height:.92;max-width:6.4em}}.top p{{max-width:20ch;margin-top:32px;font-size:38px;line-height:1.3}}
.top img{{object-position:{at}}}</style>
<div class="top"><img src="{art}" alt=""><h1>{title}</h1><p>{line}</p></div></html>"""


def chrome() -> str:
    """Path to Chrome."""
    roots = [os.environ.get(v, "") for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    places = [os.environ.get("CHROME", ""), *(os.path.join(r, "Google", "Chrome", "Application", "chrome.exe") for r in roots if r),
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    found = next((p for p in places if p and os.path.exists(p)), None) or shutil.which("google-chrome") or shutil.which("chromium")
    if not found:
        sys.exit("Chrome was not found. Set CHROME to its full path.")
    return found


def shoot(page: str) -> Image.Image:
    """Serve the site with `page` at /preview-source and return Chrome's 1200 by 630 screenshot of it."""
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path != "/preview-source":
                return super().do_GET()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page.encode())

        def log_message(self, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        shot = Path(tmp, "shot.png")
        subprocess.run([chrome(), "--headless", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
                        "--virtual-time-budget=5000", f"--user-data-dir={tmp}/profile", f"--screenshot={shot}",
                        f"http://127.0.0.1:{server.server_port}/preview-source"], check=True, capture_output=True, timeout=60)
        for _ in range(60):  # Chrome can return before the picture is fully written
            try:
                picture = Image.open(io.BytesIO(shot.read_bytes())).convert("RGB")
                break
            except (OSError, SyntaxError):
                time.sleep(0.5)
        else:
            sys.exit("Chrome made no picture.")
    server.shutdown()
    return picture.crop((0, 0, 1200, 630))


def make(address: str | None = None) -> Path:
    """Write the front page's picture, or the picture of the guide at `address`."""
    if address is None:
        view, out = FRONT, SITE / "assets" / "og-image.jpg"
    else:
        guide = next(g for g in json.loads(GUIDES.read_text(encoding="utf-8")) if g["address"] == address)
        view = {"title": guide.get("preview_title") or html.escape(guide["title"]), "line": html.escape(guide["preview_line"]), "art": guide["art"], "size": 104,
                "at": guide.get("art_position", "50% 20%")}
        out = SITE / address / "preview.jpg"
    shoot(PAGE.format(**view)).save(out, quality=86, optimize=True)
    return out


if __name__ == "__main__":
    print("wrote", make(sys.argv[1] if len(sys.argv) > 1 else None).relative_to(PROJECT))
