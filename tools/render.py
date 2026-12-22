"""Make the files that need a real browser: the CV as a PDF, the social
preview images and the icons. Run python build.py first, then this:

    pip install playwright pypdf && playwright install chromium
    python tools/render.py

Set CHROME=/path/to/chrome to use a browser you already have. Rerun it after
changing the CV, or a project's name or one-line description.
"""

import functools
import http.server
import os
import struct
import sys
import threading
import tomllib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets/img"
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{ground}<g fill="none" stroke="{ink}" stroke-width="{w}"><circle cx="12" cy="12" r="{r1}"/><circle cx="12" cy="12" r="{r2}"/><circle cx="12" cy="12" r="{r3}"/></g></svg>
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def png_to_ico(png):
    """An .ico file can simply wrap one PNG."""
    return struct.pack("<3H4B2H2I", 0, 1, 1, 32, 32, 0, 0, 1, 32, len(png), 22) + png


def main():
    config = tomllib.loads((ROOT / "src/site.toml").read_text(encoding="utf-8"))
    env = Environment(loader=FileSystemLoader(ROOT / "src"), autoescape=True)
    card = env.get_template("templates/og.html")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"

    small = ICON.format(ground="", ink="#1F6B4A", w=2.4, r1=10.4, r2=6.2, r3=2)
    touch = ICON.format(ground='<path fill="#F7F3EA" d="M0 0h24v24H0z"/>', ink="#1F6B4A", w=1.5, r1=8, r2=5, r3=2)
    (IMG / "icon.svg").write_text(small)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME"))

        page = browser.new_page()
        page.goto(f"{base}/cv.html")
        page.evaluate("document.fonts.ready")
        raw = page.pdf(prefer_css_page_size=True, print_background=True, tagged=True)
        pdf = ROOT / config["site"]["cv_pdf"].lstrip("/")
        pdf.write_bytes(raw)
        writer = PdfWriter(clone_from=PdfReader(pdf))
        writer.add_metadata({"/Title": "Kenneth Mensah: CV", "/Author": "Kenneth Mensah"})
        writer.write(pdf)
        print(f"{pdf.name}: {len(writer.pages)} pages")

        page = browser.new_page(viewport={"width": 1200, "height": 630}, bypass_csp=True)
        cards = {"og": None} | {f"og-{x['id']}": x for x in config["projects"]}
        for name, project in cards.items():
            page.goto(f"{base}/404.html")  # same origin, so fonts and art load
            page.set_content(card.render(project=project, **{"site": config["site"]}), wait_until="load")
            page.evaluate("document.fonts.ready")
            page.screenshot(path=IMG / f"{name}.png")

        for svg, size, name in ((touch, 180, "apple-touch-icon.png"), (small, 32, None)):
            page = browser.new_page(viewport={"width": size, "height": size})
            page.set_content(f"<style>*{{margin:0}}svg{{display:block;width:{size}px}}</style>{svg}")
            png = page.screenshot(omit_background=True)
            if name:
                (IMG / name).write_bytes(png)
            else:
                (ROOT / "favicon.ico").write_bytes(png_to_ico(png))
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    sys.exit(main())
