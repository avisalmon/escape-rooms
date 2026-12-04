"""Build the printable PDFs for every room from its HTML print pages.

Usage:  .\\env\\Scripts\\python.exe scripts\\build_pdfs.py
For each rooms/<slug>/ that has students.html or bristol.html, writes
rooms/<slug>/pdf/<slug>-students.pdf and rooms/<slug>/pdf/<slug>-bristol.pdf.
Page size and orientation come from each page's @page rule.
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PARTS = ["students", "bristol"]


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for room in sorted((ROOT / "rooms").iterdir()):
            for part in PARTS:
                src = room / f"{part}.html"
                if not src.exists():
                    continue
                out = room / "pdf" / f"{room.name}-{part}.pdf"
                out.parent.mkdir(exist_ok=True)
                page = browser.new_page()
                page.goto(src.as_uri(), wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(500)
                page.emulate_media(media="print")
                page.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
                page.close()
                print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")
        browser.close()


if __name__ == "__main__":
    main()
