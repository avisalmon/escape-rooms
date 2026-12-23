r"""Build the companion book from its Markdown chapters.

Usage:  .\env\Scripts\python.exe scripts\build_book.py
Reads the chapters listed in book/chapters.txt (in that order) and writes
book/index.html (read on the site) and book/pdf/escape-rooms-book.pdf (print).
The Markdown files are the source; never edit the HTML or PDF by hand.
"""
import datetime
import html
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
TITLE = "חדרי בריחה מנייר"
SUBTITLE = "הספר המלווה למורה"
PAGE_W, PAGE_H = "170mm", "240mm"
SITE = "https://avisalmon.github.io/escape-rooms/"

CSS = """
@page { size: %(w)s %(h)s; margin: 20mm 18mm 22mm; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: #f6f2ea; color: #111; font-family: Rubik, sans-serif; font-size: 11pt; line-height: 1.65; }
main { max-width: 46rem; margin: 0 auto; padding: 2rem 1.4rem 5rem; }
h1, h2, h3 { font-family: "Suez One", serif; font-weight: 400; line-height: 1.2; }
h1 { font-size: 2.3rem; margin: 0 0 1rem; padding-bottom: .4rem; border-bottom: 6px solid #111; }
h2 { font-size: 1.45rem; margin: 2rem 0 .6rem; }
h2.ops { margin-top: 3rem; padding-top: 1rem; border-top: 6px solid #111; }
h2.adv { margin-top: 3rem; padding-top: 1rem; border-top: 6px solid #0078bf; }
h2.adv::after { content: "  ·  העשרה"; font-size: .55em; color: #0078bf; }
pre { direction: ltr; text-align: left; background: #111; color: #f6f2ea; padding: .8rem 1rem; overflow-x: auto; font-size: .85em; border-radius: 4px; }
pre code { color: inherit; }
h2::before { content: ""; display: inline-block; width: .7rem; height: .7rem; background: #ff48b0; margin-inline-end: .5rem; }
h3 { font-size: 1.1rem; margin: 1.4rem 0 .4rem; color: #0078bf; }
blockquote { margin: 1rem 0; padding: .8rem 1rem; background: #ffe800; border: 3px solid #111; }
blockquote p { margin: .2rem 0; }
table { border-collapse: collapse; margin: 1rem 0; }
td, th { border: 2px solid #111; padding: .3rem .6rem; }
code { font-family: Consolas, monospace; direction: ltr; unicode-bidi: isolate; }
bdi { white-space: nowrap; }
a { color: #0078bf; }
.cover { min-height: 70vh; display: flex; flex-direction: column; justify-content: center; border-bottom: 6px solid #111; margin-bottom: 2rem; }
.cover .t { font-family: "Suez One"; font-size: 3.4rem; line-height: 1; }
.cover .t span { background: #ff48b0; color: #fff; padding: 0 .5rem; box-shadow: 6px 6px 0 #111; }
.cover .s { font-family: Karantina; font-size: 2.4rem; color: #0078bf; margin-top: 1.2rem; }
.cover .d { margin-top: 1rem; color: #555; }
nav.toc ol { padding-inline-start: 1.4rem; font-size: 1.1rem; }
.toolbar { position: sticky; top: 0; background: #111; color: #fff; padding: .6rem 1.2rem; display: flex; gap: 1.2rem; z-index: 5; }
.toolbar a { color: #ffe800; font-weight: 800; }
section.chapter { margin-top: 3rem; }
div.footnote li { overflow-wrap: anywhere; word-break: break-word; }
.en { white-space: nowrap; unicode-bidi: isolate; direction: ltr; }
figure { margin: 1.4rem 0 1.6rem; padding: .8rem; background: #fff; border: 2px solid #111; text-align: center; }
figcaption { margin-top: .5rem; font-size: .85em; color: #444; }
figcaption::before { content: ""; display: inline-block; width: .55rem; height: .55rem; background: #0078bf; margin-inline-end: .4rem; }
div.try, div.sum, div.say { margin: 1.2rem 0; padding: .7rem 1rem; border: 3px solid #111; }
div.try { background: #e4f3ff; border-style: dashed; border-color: #0078bf; }
div.sum { background: #ffe3f2; }
div.say { background: #fff; border-inline-start: 10px solid #ff48b0; }
div.try::before, div.sum::before, div.say::before { display: block; font-family: Karantina; font-size: 1.5rem; line-height: 1; margin-bottom: .3rem; }
div.try::before { content: "נסו בעצמכם"; color: #0078bf; }
div.sum::before { content: "בקצרה"; color: #ff48b0; }
div.say::before { content: "בכיתה אפשר להגיד"; color: #111; }
div.try p, div.sum p, div.say p { margin: .3rem 0; }
div.sum ul, div.try ol { margin: .2rem 0; }
sup a.footnote-ref { text-decoration: none; font-size: .75em; font-weight: 800; color: #0078bf; padding: 0 .1em; }
sup a.footnote-ref::before { content: "["; } sup a.footnote-ref::after { content: "]"; }
div.footnote { margin-top: 2.5rem; border-top: 6px solid #111; padding-top: .6rem; font-size: .85em; }
div.footnote hr { display: none; }
div.footnote::before { content: "מקורות"; display: block; font-family: "Suez One", serif; font-size: 1.45rem; margin-bottom: .4rem; }
div.footnote ol { padding-inline-start: 1.6rem; }
div.footnote li { margin-bottom: .35rem; }
div.footnote li p { unicode-bidi: plaintext; text-align: start; }
div.footnote a { word-break: break-all; }
a.footnote-backref { text-decoration: none; }
p.print-sources { display: none; }
@media screen {
  body { background: #e9e3d6; }
  main { background: #f6f2ea; border: 6px solid #111; box-shadow: 10px 10px 0 #111; margin: 2.5rem auto; padding: 2.2rem 2.6rem 4rem; }
}
@media screen and (max-width: 640px) {
  main { margin: 0; border: 0; box-shadow: none; padding: 1.4rem 1.1rem 4rem; }
  table { display: block; overflow-x: auto; font-size: .85rem; }
  td, th { padding: .25rem .4rem; }
  .cover .t { font-size: 2.4rem; }
  h1 { font-size: 1.9rem; }
}
@media print {
  body { background: #fff; font-size: 10.5pt; }
  main { max-width: none; padding: 0; }
  .cover .t span { color: black; background: white; box-shadow: none; border-bottom: 5px solid black; }
  .cover .s, h3, h2.adv::after, div.try::before, div.sum::before { color: black; }
  h2::before, figcaption::before { background: black; }
  div.try, div.say, h2.adv { border-color: black; }
  blockquote, div.sum { background: #eee; }
  div.try, pre { background: white; color: black; }
  #ch-05-nafa .adv ~ figure { margin: .55rem 0; padding: .35rem; }
  #ch-05-nafa .adv ~ p { line-height: 1.5; }
  #ch-05-nafa pre { break-inside: avoid; font-size: .78em; }
  #ch-05-nafa td, #ch-05-nafa th { padding: .18rem .32rem; }
  figure svg { filter: grayscale(1); }
  figure svg text[fill="#0078bf"], figure svg text[fill="#ff48b0"] { fill: #222; }
  .toolbar { display: none; }
  .cover { min-height: 190mm; border: 0; break-after: page; }
  nav.toc { break-after: page; }
  section.chapter { margin: 0; break-before: page; }
  h2, h3 { break-after: avoid; }
  h2.ops, h2.adv { break-before: page; }
  blockquote, table, figure, div.try, div.sum, div.say { break-inside: avoid; }
  a { color: #111; text-decoration: none; }
  div.footnote, sup[id^="fnref"] { display: none; }
  p.print-sources { display: block; margin-top: 2rem; padding-top: .5rem; border-top: 2px solid #111; font-size: .85em; }
}
""" % {"w": PAGE_W, "h": PAGE_H}


FIG_RE = re.compile(r'<p>\s*<img alt="([^"]*)" src="(img/[^"]+\.svg)"\s*/?>\s*</p>')


def inline_figure(m: re.Match) -> str:
    """Put the SVG itself in the page (so it uses the page fonts) with its caption."""
    svg = (BOOK / m.group(2)).read_text(encoding="utf-8")
    return f'<figure>{svg}<figcaption>{m.group(1)}</figcaption></figure>'


TEACHER_FIG_RE = re.compile(r"<!--fig:([\w-]+)-->.*?<!--/fig-->", re.S)
CAPTION_RE = re.compile(r"!\[איור [\d.]+: ([^\]]*)\]\(img/([\w-]+)\.svg\)")


def inject_teacher_figures() -> None:
    """Put the book's figures into each room's teacher page, between <!--fig:NAME--> and <!--/fig-->.

    The book is the single source: same SVG, same caption (without the figure number).
    """
    captions = {}
    for path in chapters():
        for cap, name in CAPTION_RE.findall(path.read_text(encoding="utf-8")):
            captions[name] = cap
    for page in sorted((ROOT / "rooms").glob("*/*.html")):
        text = page.read_text(encoding="utf-8")

        def fill(m: re.Match) -> str:
            name = m.group(1)
            svg = (BOOK / "img" / f"{name}.svg").read_text(encoding="utf-8")
            return (f'<!--fig:{name}--><figure class="fig">{svg}'
                    f'<figcaption>{captions.get(name, "")}</figcaption></figure><!--/fig-->')

        new = wrap_english(TEACHER_FIG_RE.sub(fill, text))
        if new != text:
            page.write_text(new, encoding="utf-8")
            print(f"{page.relative_to(ROOT)}  {len(TEACHER_FIG_RE.findall(new))} figures")


EN_RE = re.compile(r"(?<![\w>])\(([A-Za-z][A-Za-z0-9 .,'+-]*)\)")
SKIP_RE = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>|<[^>]+>)", re.S)


def wrap_english(text: str) -> str:
    """Keep "(English term)" in one left-to-right piece, so it never breaks or flips in right-to-left text."""
    parts = SKIP_RE.split(text)
    out = []
    for i, pt in enumerate(parts):
        if i % 2 == 0 and not (i > 0 and parts[i - 1] == '<span class="en">'):   # skip what a build already wrapped
            pt = EN_RE.sub(r'<span class="en">(\1)</span>', pt)
        out.append(pt)
    return "".join(out)


def chapters() -> list[Path]:
    names = [l.strip() for l in (BOOK / "chapters.txt").read_text(encoding="utf-8").splitlines()]
    return [BOOK / n for n in names if n and not n.startswith("#")]


def build_html() -> str:
    parts, toc = [], []
    for i, path in enumerate(chapters()):
        text = path.read_text(encoding="utf-8")
        m = re.search(r"^# (.+)$", text, re.M)
        title = m.group(1).strip() if m else path.stem
        cid = f"ch-{path.stem}"
        toc.append(f'<li><a href="#{cid}">{html.escape(title)}</a></li>')
        body = markdown.markdown(text, extensions=["tables", "attr_list", "sane_lists", "md_in_html", "footnotes", "fenced_code"],
                                 extension_configs={"footnotes": {"BACKLINK_TEXT": "↩", "SEPARATOR": "-", "UNIQUE_IDS": True}})
        body = FIG_RE.sub(inline_figure, body)
        body = wrap_english(body)
        # Sources live on the site only: the printed book gets one line pointing to them.
        if '<div class="footnote">' in body:
            sid = f"sources-{path.stem}"
            body = body.replace('<div class="footnote">', f'<div class="footnote" id="{sid}">', 1)
            body += (f'<p class="print-sources">כל העובדות בפרק מגובות במקורות. רשימת המקורות המלאה נמצאת באתר: '
                     f'{SITE}book/#{sid}</p>')
        parts.append(f'<section class="chapter" id="{cid}">{body}</section>')
    today = datetime.date.today().strftime("%d.%m.%Y")
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{TITLE}: {SUBTITLE}</title>
<link href="https://fonts.googleapis.com/css2?family=Suez+One&family=Karantina:wght@700&family=Rubik:wght@400;500;800&display=swap" rel="stylesheet" />
<style>{CSS}</style>
</head>
<body>
<div class="toolbar"><a href="../">לאתר החדרים</a><a href="pdf/escape-rooms-book.pdf">הורדת הספר ב-PDF</a></div>
<main>
<div class="cover"><div class="t"><span>{TITLE}</span></div><div class="s">{SUBTITLE}</div><div class="d">מהדורה מתהווה, {today}</div></div>
<nav class="toc"><h2>תוכן העניינים</h2><ol>{''.join(toc)}</ol></nav>
{''.join(parts)}
</main>
</body>
</html>
"""


def main() -> None:
    import runpy
    runpy.run_path(str(ROOT / "scripts" / "book_figures.py"), run_name="__main__")  # figures first
    out_html = BOOK / "index.html"
    out_html.write_text(build_html(), encoding="utf-8")
    inject_teacher_figures()
    out_pdf = BOOK / "pdf" / "escape-rooms-book.pdf"
    out_pdf.parent.mkdir(exist_ok=True)
    footer = '<div style="width:100%;text-align:center;font-size:8pt;color:#666;"><span class="pageNumber"></span></div>'
    gs = shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")
    if not gs:
        raise RuntimeError("Install Ghostscript to build the grayscale print edition")
    with TemporaryDirectory() as tmp, sync_playwright() as p:
        proof = Path(tmp) / "proof.pdf"
        browser = p.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page()
        page.route('http://book.test/**', lambda r: r.fulfill(path=BOOK / r.request.url.split('book.test/')[1]))
        page.goto('http://book.test/index.html', wait_until='networkidle')
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)
        page.emulate_media(media="print")
        # Preserve vector artwork and selectable Hebrew in the press PDF.
        # Browser print previews use the CSS grayscale filter instead.
        page.add_style_tag(content="figure svg {filter:none}")
        page.pdf(path=str(proof), prefer_css_page_size=True, print_background=True,
                 display_header_footer=True, header_template="<span></span>", footer_template=footer)
        browser.close()
        subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                        "-sColorConversionStrategy=Gray", "-dProcessColorModel=/DeviceGray",
                        "-dAutoRotatePages=/None", f"-sOutputFile={out_pdf}", str(proof)], check=True)
    print(f"{out_html.relative_to(ROOT)}")
    print(f"{out_pdf.relative_to(ROOT)}  {out_pdf.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
