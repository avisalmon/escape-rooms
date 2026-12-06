r"""Draw the book's figures as SVG, from the same data as the rooms.

Usage:  .\env\Scripts\python.exe scripts\book_figures.py
Writes book/img/<chapter>-<name>.svg. build_book.py inlines each SVG into the
HTML (so the page fonts apply) and the PDF follows from the HTML.
Room data here must match rooms/shidur/room.js (checked by the asserts below).
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "book" / "img"

PINK, BLUE, YEL, PAPER, INK = "#ff48b0", "#0078bf", "#ffe800", "#f6f2ea", "#111"
LBLUE, LPINK, GREY = "#bfe3ff", "#ffe3f2", "#bbb"
FONT = "Rubik, sans-serif"
SCALE = 1.0  # set per figure in main()
HEAD = "'Suez One', serif"

# ---- room 1 data (port of rooms/shidur/room.js) ----
PLAIN, KEY = "כל הכבוד", 7
ERR_ROW, ERR_COL = 3, 5
WHEEL = list("אבגדהוזחטיכלמנסעפצקרשת") + [" "]
HEB = list("אבגדהוזחטיךכלםמןנסעףפץצקרשת")
code_of = lambda ch: 32 if ch == " " else 96 + HEB.index(ch)
to_bits = lambda n: [1 if n & v else 0 for v in (64, 32, 16, 8, 4, 2, 1)]
CIPHER = [WHEEL[(WHEEL.index(c) + KEY) % 23] for c in PLAIN]
CODES = [code_of(c) for c in CIPHER]
WORDS = [b + [sum(b) % 2] for b in map(to_bits, CODES)]
PARW = [sum(w[i] for w in WORDS) % 2 for i in range(8)]
CORRECT = WORDS + [PARW]
RECEIVED = [w[:] for w in CORRECT]
RECEIVED[ERR_ROW][ERR_COL] ^= 1
STREAM = [b for w in RECEIVED for b in w]
assert "".join(CIPHER) == "צקזלצטמכ" and CODES == [118, 119, 102, 108, 118, 104, 110, 107]


# ---- drawing helpers ----
def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" '
            f'font-family="{FONT}" style="width:100%;height:auto;max-width:{w}px">{body}</svg>')


def t(x, y, s, size=14, anchor="middle", weight=400, fill=INK, font=None, rtl=True, extra=""):
    f = f' font-family="{font}"' if font else ""
    # anchor is physical: "end" = right edge at x, "start" = left edge at x.
    if rtl and anchor != "middle":
        anchor = "start" if anchor == "end" else "end"
    d = ' direction="rtl"' if rtl else ' direction="ltr"'
    size = round(size * SCALE, 1)
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}"{f}{d} {extra}>{s}</text>')


def rect(x, y, w, h, fill="#fff", stroke=INK, sw=2, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=2, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def arrow(x1, y1, x2, y2, stroke=INK, sw=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    h = 9
    p1 = (x2 - h * math.cos(a - 0.45), y2 - h * math.sin(a - 0.45))
    p2 = (x2 - h * math.cos(a + 0.45), y2 - h * math.sin(a + 0.45))
    return (line(x1, y1, x2, y2, stroke, sw) +
            f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{stroke}"/>')


def cell(x, y, b, c=22, mark=False, par=False, ghost=False):
    s = rect(x, y, c, c, INK if b else "#fff", INK, 1.6)
    if b:
        s += rect(x + 2.5, y + 2.5, c - 5, c - 5, "none", "#fff", 1.4)
    if par:
        s += rect(x + 4, y + 4, c - 8, c - 8, "none", BLUE, 1.5, 'stroke-dasharray="3 2"')
    if mark:
        s += rect(x - 3, y - 3, c + 6, c + 6, "none", PINK, 3.5)
    if ghost:
        s += rect(x, y, c, c, "#fff", "none", 0, 'opacity="0.6"')
    return s


def bits(x, y, bs, c=22, mark=None, par=True, ghost_par=False):
    s = "".join(cell(x + i * c, y, b, c, False, par and i == 7, ghost_par and i == 7) for i, b in enumerate(bs))
    if mark is not None:
        s += rect(x + mark * c - 3, y - 3, c + 6, c + 6, "none", PINK, 3.5)
    return s


def lightning(x, y, s=1.0):
    pts = [(0, 0), (14, 0), (8, 14), (18, 14), (2, 38), (6, 20), (-4, 20)]
    return '<polygon points="' + " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in pts) + f'" fill="{YEL}" stroke="{INK}" stroke-width="2"/>'


# ---- figures ----
def f_chain():
    steps = [("שידור", "סרט של 72 ביטים", "1110110111…"), ("זיכרון", "9 מילים בכתובות", "כתובות 0 עד 8"),
             ("תיקון", "ביט אחד מתהפך", "כתובת 3"), ("מספרים", "8 מספרים", "118, 119…"),
             ("אותיות", "ג'יבריש", "צקזלצטמכ"), ("פענוח", "ההודעה", "כל הכבוד")]
    W, bw, bh, gap = 640, 170, 96, 50
    xs = [W - 10 - bw - k * (bw + gap) for k in range(3)]
    s = ""
    for i, (h, sub, ex) in enumerate(steps):
        row = i // 3
        x = xs[i % 3] if row == 0 else xs[2 - i % 3]
        y = 14 + row * (bh + 60)
        fill = YEL if i == 5 else (LBLUE if i % 2 else "#fff")
        s += rect(x, y, bw, bh, fill, INK, 2.5)
        s += t(x + bw / 2, y + 30, h, 22, font=HEAD)
        s += t(x + bw / 2, y + 56, sub, 15)
        s += t(x + bw / 2, y + 82, ex, 16, weight=800, fill=PINK if i < 5 else INK, rtl=i != 0 and i != 3)
    # arrows: row 0 right to left, down, row 1 left to right
    for k in range(2):
        a, b = xs[k], xs[k + 1] + bw
        s += arrow(a - 4, 14 + bh / 2, b + 6, 14 + bh / 2) + t((a + b) / 2, 14 + bh / 2 - 10, str(k + 1), 15, weight=800, fill=BLUE)
    cx = xs[2] + bw / 2
    s += arrow(cx, 14 + bh + 4, cx, 14 + bh + 56) + t(cx + 16, 14 + bh + 36, "3", 15, weight=800, fill=BLUE)
    y2 = 14 + bh + 60 + bh / 2
    for k in range(2):
        a, b = xs[2 - k] + bw, xs[1 - k]
        s += arrow(a + 4, y2, b - 6, y2) + t((a + b) / 2, y2 - 10, str(k + 4), 15, weight=800, fill=BLUE)
    return svg(W, 2 * bh + 76, s, "שרשרת החדר מהשידור להודעה")


def f_bit():
    W = 520
    s = t(330, 28, "0", 26, weight=800, font=HEAD) + t(170, 28, "1", 26, weight=800, font=HEAD)
    rows = ["מתג", "נורה", "משבצת", "תשובה"]
    for r, name in enumerate(rows):
        y = 50 + r * 62
        s += t(500, y + 30, name, 15, anchor="end", weight=800)
        for k, cx in enumerate((330, 170)):
            if r == 0:
                s += f'<circle cx="{cx - 26}" cy="{y + 32}" r="5" fill="{INK}"/><circle cx="{cx + 26}" cy="{y + 32}" r="5" fill="{INK}"/>'
                s += line(cx - 26, y + 32, cx + 22, y + 32 if k else y + 10, INK, 4)
            elif r == 1:
                s += f'<circle cx="{cx}" cy="{y + 26}" r="18" fill="{YEL if k else "#fff"}" stroke="{INK}" stroke-width="2.5"/>'
                s += rect(cx - 8, y + 44, 16, 9, GREY, INK, 2)
                if k:
                    for a in range(0, 360, 45):
                        r1, r2 = 23, 31
                        s += line(cx + r1 * math.cos(math.radians(a)), y + 26 + r1 * math.sin(math.radians(a)),
                                  cx + r2 * math.cos(math.radians(a)), y + 26 + r2 * math.sin(math.radians(a)), INK, 2)
            elif r == 2:
                s += cell(cx - 16, y + 12, k, 32)
            else:
                s += t(cx, y + 36, "כן" if k else "לא", 20, weight=800)
    return svg(W, 300, s, "ביט: שני מצבים, 0 ו-1")


def f_noise():
    sent, got = CORRECT[ERR_ROW], RECEIVED[ERR_ROW]
    W = 640
    s = t(620, 40, "נשלח", 16, anchor="end", weight=800) + bits(380, 22, sent)
    s += t(620, 150, "התקבל", 16, anchor="end", weight=800) + bits(380, 132, got, mark=ERR_COL)
    s += line(560, 34, 560, 140, GREY, 2, 'stroke-dasharray="5 4"')
    s += lightning(290, 60, 1.3)
    s += t(235, 90, "רעש בקו", 15, weight=800, fill=PINK)
    s += arrow(468, 50, 468, 125, INK, 2)
    mx = 380 + ERR_COL * 22 + 11
    s += arrow(mx, 190, mx, 162, PINK, 2)
    s += t(mx + 14, 200, "ביט אחד התהפך", 14, anchor="end", weight=800, fill=PINK)
    return svg(W, 210, s, "ביט שהתהפך בגלל רעש")


def f_serial_parallel():
    W, word = 680, CORRECT[0]
    s = t(510, 24, "במקביל: 8 חוטים, מילה שלמה בבת אחת", 15, weight=800)
    s += rect(640, 36, 30, 176, PAPER, INK, 2) + t(655, 230, "שולח", 12)
    s += rect(350, 36, 30, 176, PAPER, INK, 2) + t(365, 230, "מקלט", 12)
    for i, b in enumerate(word):
        y = 44 + i * 21
        s += line(380, y + 8, 640, y + 8, GREY, 2)
        s += cell(500, y, b, 17)
    s += t(170, 24, "בטור: חוט אחד, ביט אחרי ביט", 15, weight=800)
    s += rect(300, 110, 30, 40, PAPER, INK, 2) + t(315, 168, "שולח", 12)
    s += rect(10, 110, 30, 40, PAPER, INK, 2) + t(25, 168, "מקלט", 12)
    s += line(40, 130, 300, 130, GREY, 2)
    for i, b in enumerate(word):
        s += cell(268 - i * 26, 121, b, 18)
    s += arrow(250, 100, 90, 100, BLUE, 2) + t(170, 92, "כיוון התנועה", 11, fill=BLUE)
    s += line(340, 20, 340, 240, INK, 1, 'stroke-dasharray="2 4"')
    return svg(W, 245, s, "תקשורת במקביל ובטור")


def f_tape():
    W, c = 680, 18
    s = t(660, 22, "הסרט כפי שהוא מגיע (24 הביטים הראשונים מתוך 72)", 13, anchor="end", weight=800)
    x0 = 120
    s += rect(x0 - 70, 32, 66, c, YEL, INK, 1.5) + t(x0 - 37, 45, "התחלה ▶", 11, weight=800)
    for i in range(24):
        s += cell(x0 + i * c, 32, STREAM[i], c)
        if i % 8 == 7 and i < 23:
            xx = x0 + (i + 1) * c
            s += line(xx, 24, xx, 58, PINK, 2.5, 'stroke-dasharray="4 3"')
            s += t(xx, 70, "✂", 14, fill=PINK, rtl=False)
    s += t(x0 + 24 * c + 18, 46, "…", 18, rtl=False)
    s += t(660, 108, "אחרי הגזירה: כל רצועה של 8 היא מילה, וכל מילה בכתובת משלה", 13, anchor="end", weight=800)
    for r in range(3):
        y = 124 + r * 28
        s += t(x0 - 20, y + 15, f"כתובת {r}", 12, weight=800)
        s += bits(x0 + 20, y, RECEIVED[r], c)
    s += t(x0 - 20, 124 + 3 * 28 + 10, "⋮", 16, rtl=False) + t(x0 + 92, 124 + 3 * 28 + 10, "⋮", 16, rtl=False)
    s += t(470, 170, "9 רצועות × 8 ביטים = 72", 14, fill=BLUE, weight=800)
    return svg(W, 225, s, "מסרט טורי לזיכרון של מילים")


def f_parity():
    W = 660
    s = ""
    ex = [(CORRECT[ERR_ROW], "4 משבצות שחורות: כבר זוגי", "ביט הבדיקה: 0 (לבן)"),
          (CORRECT[0], "5 משבצות שחורות: אי זוגי", "ביט הבדיקה: 1 (שחור), ויש 6")]
    for k, (w, a, b) in enumerate(ex):
        y = 30 + k * 95
        s += bits(330, y, w, 26)
        s += t(330 + 7 * 26 + 13, y - 8, "בדיקה", 11, fill=BLUE, weight=800)
        s += t(300, y + 12, a, 14, anchor="end", weight=800)
        s += t(300, y + 34, b, 14, anchor="end", fill=BLUE)
        s += t(330 + 3.5 * 26, y + 48, "7 ביטים של מידע", 11, fill="#555")
        s += line(330, y + 33, 330 + 7 * 26, y + 33, "#555", 1)
    return svg(W, 210, s, "איך בוחרים ביט זוגיות")


def f_grid2d():
    W, c = 640, 26
    x0, y0 = 210, 58
    s = t(x0 + 4 * c, 20, "הלוח אחרי שלב 1: 8 מילים ומילת זוגיות", 14, weight=800)
    for r, w in enumerate(RECEIVED):
        y = y0 + r * c
        s += bits(x0, y, w, c, mark=ERR_COL if r == ERR_ROW else None)
        s += t(x0 - 12, y + 18, str(r), 13, anchor="end", weight=800, rtl=False)
        ones = sum(w)
        bad = ones % 2
        s += t(x0 + 8 * c + 14, y + 18, f"{ones}", 13, anchor="start", rtl=False)
        s += t(x0 + 8 * c + 40, y + 19, "✗" if bad else "✓", 16, anchor="start", weight=800, fill=PINK if bad else "#2a8a2a", rtl=False)
    s += line(x0 - 4, y0 + 8 * c, x0 + 8 * c + 4, y0 + 8 * c, BLUE, 2.5)
    s += rect(x0 + ERR_COL * c - 4, y0 - 6, c + 8, 9 * c + 12, "none", BLUE, 3, 'stroke-dasharray="6 3"')
    s += rect(x0 - 7, y0 + ERR_ROW * c - 4, 8 * c + 14, c + 8, "none", PINK, 3, 'stroke-dasharray="6 3"')
    s += t(x0 - 30, y0 + 8 * c + 18, "זוגיות", 10, anchor="end", fill=BLUE)
    yb = y0 + 9 * c + 22
    for i in range(8):
        ones = sum(w[i] for w in RECEIVED)
        bad = ones % 2
        s += t(x0 + i * c + c / 2, yb, str(ones), 13, rtl=False)
        s += t(x0 + i * c + c / 2, yb + 20, "✗" if bad else "✓", 16, weight=800, fill=PINK if bad else "#2a8a2a", rtl=False)
    s += t(x0 - 12, y0 - 10, "כתובת", 11, anchor="end")
    s += t(x0 + 8 * c + 14, y0 - 10, "שחורים", 11, anchor="start", rtl=False)
    ex, ey = x0 + ERR_COL * c + c / 2, y0 + ERR_ROW * c + c / 2
    s += f'<circle cx="{ex}" cy="{ey}" r="{c * 0.85}" fill="none" stroke="{PINK}" stroke-width="4"/>'
    s += t(150, y0 + ERR_ROW * c + 4, "השורה השבורה", 13, anchor="end", weight=800, fill=PINK)
    s += t(150, y0 + ERR_ROW * c + 22, "(5 שחורים)", 12, anchor="end", fill=PINK)
    s += arrow(425, yb + 50, x0 + ERR_COL * c + c / 2 + 4, yb + 28, BLUE, 2)
    s += t(630, yb + 56, "העמודה השבורה, זו ששווה 2", 13, anchor="end", weight=800, fill=BLUE)
    s += t(560, y0 + ERR_ROW * c + 18, "← הביט בהצטלבות", 13, weight=800, fill=PINK)
    return svg(W, yb + 70, s, "זוגיות דו ממדית: השורה והעמודה השבורות נפגשות בביט השגוי")


def f_cases():
    W, c = 680, 20
    cases = [([(1, 2)], "ביט אחד", "מוצאים ומתקנים"),
             ([(1, 0), (1, 3)], "שניים באותה שורה", "יודעים, לא מתקנים"),
             ([(0, 0), (2, 3)], "שניים באלכסון", "4 חשודים, לא מתקנים"),
             ([(0, 0), (0, 3), (2, 0), (2, 3)], "ארבעה במלבן", "לא רואים כלום")]
    s = ""
    for k, (flips, h, sub) in enumerate(cases):
        x0 = W - 30 - 4 * c - k * 168
        y0 = 34
        rows = {r for r, _ in flips}
        cols = {cc for _, cc in flips}
        brow = [r for r in range(4) if sum(1 for f in flips if f[0] == r) % 2]
        bcol = [cc for cc in range(4) if sum(1 for f in flips if f[1] == cc) % 2]
        for r in range(4):
            for cc in range(4):
                fl = (r, cc) in flips
                s += rect(x0 + cc * c, y0 + r * c, c, c, LPINK if fl else "#fff", INK, 1.3)
                if fl:
                    s += t(x0 + cc * c + c / 2, y0 + r * c + 15, "✕", 13, weight=800, fill=PINK, rtl=False)
        for r in range(4):
            s += t(x0 + 4 * c + 12, y0 + r * c + 15, "✗" if r in brow else "✓", 13, weight=800, fill=PINK if r in brow else "#2a8a2a", rtl=False)
        for cc in range(4):
            s += t(x0 + cc * c + c / 2, y0 + 4 * c + 16, "✗" if cc in bcol else "✓", 13, weight=800, fill=PINK if cc in bcol else "#2a8a2a", rtl=False)
        s += t(x0 + 2 * c, 22, h, 13, weight=800)
        s += t(x0 + 2 * c, y0 + 4 * c + 40, sub, 11.5)
        _ = rows, cols
    return svg(W, 170, s, "ארבעה מקרים של שגיאות בזוגיות דו ממדית")


def f_stencil():
    W, c = 640, 40
    w = CORRECT[ERR_ROW]
    x0 = 150
    vals = [64, 32, 16, 8, 4, 2, 1]
    s = t(x0 + 4 * c, 20, "השבלונה מונחת מעל השורה", 14, weight=800)
    for i, v in enumerate(vals):
        s += rect(x0 + i * c, 32, c, 30, YEL if w[i] else PAPER, INK, 2) + t(x0 + i * c + c / 2, 53, str(v), 15, weight=800, rtl=False)
    s += rect(x0 + 7 * c, 32, c, 30, "#ddd", INK, 2) + t(x0 + 7 * c + c / 2, 52, "בדיקה", 10)
    s += bits(x0, 66, w, c)
    picked = [v for v, b in zip(vals, w) if b]
    for i, v in enumerate(vals):
        if w[i]:
            s += arrow(x0 + i * c + c / 2, 112, x0 + i * c + c / 2, 140, PINK, 2)
            s += t(x0 + i * c + c / 2, 160, str(v), 16, weight=800, fill=PINK, rtl=False)
    s += t(x0 + 3.5 * c, 200, " + ".join(map(str, picked)) + f" = {sum(picked)}", 22, weight=800, rtl=False, font=HEAD)
    s += t(x0 + 7 * c + c / 2, 130, "לא סופרים", 11, fill="#555")
    s += t(610, 92, "שורה 3", 13, anchor="end", weight=800)
    s += t(610, 112, "(אחרי תיקון)", 11, anchor="end")
    return svg(W, 215, s, "השבלונה: מחברים את ערכי המשבצות השחורות")


def f_doubling():
    W = 640
    s = t(620, 20, "כמה מספרים שונים אפשר לכתוב?", 14, anchor="end", weight=800)
    for n in range(1, 9):
        y = 34 + (n - 1) * 24
        v = 2 ** n
        bw = max(3, v * 1.6)
        s += t(620, y + 14, f"{n} {'ביט' if n == 1 else 'ביטים'}", 12, anchor="end")
        s += rect(540 - bw, y, bw, 17, PINK if n == 7 else (BLUE if n == 8 else LBLUE), INK, 1.2)
        s += t(540 - bw - 8, y + 14, str(v), 13, anchor="end", weight=800, rtl=False)
    s += t(620, 248, "כל ביט נוסף מכפיל פי 2", 13, anchor="end", fill=BLUE, weight=800)
    return svg(W, 258, s, "כל ביט מכפיל את מספר האפשרויות")


def f_codes():
    W = 680
    x0, x1 = 20, 660
    sc = (x1 - x0) / 128
    X = lambda n: x1 - n * sc  # right to left: 0 on the right
    segs = [(0, 31, "#ddd", "תווי בקרה"), (32, 32, YEL, "רווח 32"), (48, 57, LBLUE, "ספרות"),
            (65, 90, LBLUE, "A עד Z"), (96, 122, PINK, "א עד ת")]
    s = t(x1, 22, "הטבלה שבדף התלמידים: 128 מקומות, מ-0 עד 127", 14, anchor="end", weight=800)
    s += rect(x0, 40, x1 - x0, 30, "#fff", INK, 2)
    for a, b, col, name in segs:
        xa, xb = X(b + 1), X(a)
        s += rect(xa, 40, max(xb - xa, 4), 30, col, INK, 1.2)
        s += t((xa + xb) / 2, 92, name, 12, weight=800)
        s += t(xb, 36, str(a), 10, rtl=False) if a not in (32,) else t(xb - 2, 36, "32", 10, rtl=False)
    s += t(X(122), 36, "122", 10, rtl=False) + t(X(127), 36, "127", 10, rtl=False)
    cards = [("7 ביטים", "Hebrew-7, כמו בחדר", "96"), ("8 ביטים", "Windows-1255", "224"),
             ("היום", "Unicode", "U+05D0")]
    for k, (h, name, v) in enumerate(cards):
        x = 470 - k * 225
        s += rect(x, 120, 200, 100, PAPER if k != 0 else YEL, INK, 2.5)
        s += t(x + 100, 142, h, 13, weight=800)
        s += t(x + 100, 162, name, 12, fill="#555", rtl=True)
        s += t(x + 100, 200, f"א = {v}", 22, font=HEAD)
    return svg(W, 228, s, "טבלת התווים והאות א בשלושה תקנים")


def f_mojibake():
    W = 660
    word = "שלום"
    b = [ch.encode("cp1255")[0] for ch in word]
    latin = "".join(bytes([x]).decode("cp1252") for x in b)
    s = rect(470, 60, 170, 60, YEL, INK, 2.5) + t(555, 98, word, 24, font=HEAD) + t(555, 50, "כתבו", 12)
    s += arrow(465, 90, 400, 90)
    s += rect(220, 60, 175, 60, "#fff", INK, 2.5) + t(307, 98, "  ".join(map(str, b)), 16, weight=800, rtl=False)
    s += t(307, 50, "נשמר בקובץ כמספרים", 12)
    s += arrow(215, 80, 170, 40) + arrow(215, 100, 170, 140)
    s += rect(10, 12, 155, 50, LBLUE, INK, 2) + t(87, 45, word, 20, font=HEAD) + t(87, 78, "נקרא בטבלה עברית", 11)
    s += rect(10, 120, 155, 50, LPINK, INK, 2) + t(87, 153, latin, 20, rtl=False, font=HEAD) + t(87, 186, "נקרא בטבלה מערבית", 11)
    return svg(W, 195, s, "אותם מספרים, שתי טבלאות: עברית או ג'יבריש")


def f_wheel():
    W, cx, cy = 640, 220, 200
    R1, R2 = 170, 118
    s = f'<circle cx="{cx}" cy="{cy}" r="{R1 + 18}" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R2 + 24}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="6" fill="{INK}"/>'
    for p in range(23):
        a = math.radians(-90 + p * 360 / 23)
        ox, oy = cx + R1 * math.cos(a), cy + R1 * math.sin(a)
        ix, iy = cx + R2 * math.cos(a), cy + R2 * math.sin(a)
        outer, inner = WHEEL[p], WHEEL[(p - KEY) % 23]
        hl = outer == "צ"
        if hl:
            s += f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="13" fill="{PINK}"/><circle cx="{ix:.1f}" cy="{iy:.1f}" r="13" fill="{YEL}" stroke="{INK}"/>'
        s += t(f"{ox:.1f}", f"{oy + 6:.1f}", outer if outer != " " else "␣", 17, weight=800, fill="#fff" if hl else INK, rtl=False)
        s += t(f"{ix:.1f}", f"{iy + 6:.1f}", inner if inner != " " else "␣", 17, weight=800, fill=PINK if inner == "א" else INK, rtl=False)
        if inner == "א":
            ax, ay = cx + (R2 - 30) * math.cos(a), cy + (R2 - 30) * math.sin(a)
            s += arrow(cx, cy, round(ax, 1), round(ay, 1), PINK, 3)
    s += t(620, 60, "הגלגל הגדול: הג'יבריש", 14, anchor="end", weight=800)
    s += t(620, 82, "הגלגל הקטן: ההודעה", 14, anchor="end", weight=800)
    s += t(620, 130, "מכוונים: ה-א הקטנה מול ח", 14, anchor="end", fill=PINK, weight=800)
    s += t(620, 152, "המקום ה-7 הוא המפתח", 13, anchor="end", fill=PINK)
    s += t(620, 210, "קוראים: מחפשים בגדול צ,", 14, anchor="end")
    s += t(620, 232, "ומולה בקטן כתוב כ", 14, anchor="end")
    s += t(620, 290, "␣ הוא הרווח", 12, anchor="end", fill="#555")
    return svg(W, 400, s, "גלגל ההזזה מכוון למפתח 7")


def f_mod():
    W, cx, cy, R = 640, 200, 150, 110
    s = f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="2"/>'
    pos = lambda p, r=R: (cx + r * math.cos(math.radians(-90 + p * 360 / 23)), cy + r * math.sin(math.radians(-90 + p * 360 / 23)))
    for p in range(23):
        x, y = pos(p)
        hl = p in (20, 4)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{11 if hl else 4}" fill="{PINK if p == 20 else (BLUE if p == 4 else INK)}"/>'
        lx, ly = pos(p, R + 22)
        s += t(f"{lx:.1f}", f"{ly + 5:.1f}", str(p), 12, weight=800 if hl else 400, rtl=False)
    for k in range(7):
        a0, a1 = 20 + k, 21 + k
        x0, y0 = pos(a0, R - 22)
        x1, y1 = pos(a1, R - 22)
        s += arrow(round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), PINK, 2)
    s += t(610, 80, "מתחילים במקום 20", 15, anchor="end", weight=800, fill=PINK)
    s += t(610, 105, "וזזים 7 צעדים קדימה", 15, anchor="end")
    s += t(610, 150, "אחרי 22 חוזרים ל-0", 15, anchor="end")
    s += t(610, 200, "20 + 7 = 27", 18, anchor="end", weight=800, rtl=False)
    s += t(610, 228, "27 − 23 = 4", 18, anchor="end", weight=800, fill=BLUE, rtl=False)
    return svg(W, 290, s, "חשבון מודולו 23: הזזה מסביב לגלגל")


def f_timeline():
    W = 680
    ev = [("המאה ה-1 לפנה״ס", "קיסר", "הזזה של 3"), ("המאה ה-9", "אל־כנדי", "ניתוח תדירות"), ("1844", "מורס", "טלגרף, טורי"),
          ("1939-45", "אניגמה", "גלגלים מסתובבים"), ("1948", "שנון", "מידע ורעש"), ("1950", "המינג", "תיקון שגיאות"),
          ("1963", "ASCII", "טבלה משותפת"), ("1991", "Unicode", "כל השפות")]
    y = 95
    s = line(20, y, 660, y, INK, 4)
    for i, (d, h, sub) in enumerate(ev):
        x = 615 - i * 82
        up = i % 2 == 0
        s += f'<circle cx="{x}" cy="{y}" r="9" fill="{PINK if i % 2 else BLUE}" stroke="{INK}" stroke-width="2"/>'
        yy = y - 62 if up else y + 34
        s += t(x, yy, d, 12, weight=800, fill=BLUE)
        s += t(x, yy + 18, h, 15, font=HEAD)
        s += t(x, yy + 34, sub, 11, fill="#555")
    return svg(W, 190, s, "ציר זמן: מקיסר ועד Unicode")


def f_guards():
    W = 660
    s = ""
    for k in range(2):
        x = 340 - k * 330
        s += rect(x, 10, 310, 170, PAPER, INK, 2.5)
        s += line(x + 30, 100, x + 280, 100, GREY, 3)
        s += rect(x + 250, 85, 40, 30, "#fff", INK, 2) + t(x + 270, 135, "שולח", 11)
        s += rect(x + 20, 85, 40, 30, "#fff", INK, 2) + t(x + 40, 135, "מקלט", 11)
    s += lightning(510, 55, 1.2)
    s += t(495, 40, "האיום: רעש", 16, weight=800, font=HEAD)
    s += t(495, 165, "ההגנה: ביט זוגיות ותיקון שגיאות", 13, weight=800, fill=BLUE)
    ex, ey = 175, 70
    s += f'<ellipse cx="{ex}" cy="{ey}" rx="26" ry="14" fill="#fff" stroke="{INK}" stroke-width="2.5"/><circle cx="{ex}" cy="{ey}" r="7" fill="{INK}"/>'
    s += line(ex, ey + 14, ex, 96, INK, 1.5, 'stroke-dasharray="3 3"')
    s += t(165, 40, "האיום: מישהו מקשיב", 16, weight=800, font=HEAD)
    s += rect(110, 145, 18, 14, YEL, INK, 2) + '<path d="M113 145 v-6 a6 6 0 0 1 12 0 v6" fill="none" stroke="#111" stroke-width="2"/>'
    s += t(220, 157, "ההגנה: הצפנה", 13, weight=800, fill=BLUE)
    return svg(W, 190, s, "שתי הגנות: מפני רעש ומפני מאזין")


def f_kit():
    W = 680
    s = t(660, 22, "לכל קבוצה", 16, anchor="end", weight=800, font=HEAD)
    for i in range(6):
        x = 600 - i * 22
        s += rect(x, 40 + i * 4, 52, 72, "#fff", INK, 1.8)
    s += t(560, 150, "דפי תלמידים", 13, weight=800) + t(560, 168, "6 דפים, A4 רגיל", 12)
    for i in range(3):
        x = 400 - i * 16
        s += rect(x - 40, 52 + i * 5, 80, 56, LBLUE, INK, 1.8)
    s += t(370, 150, "בריסטול", 13, weight=800) + t(370, 168, "3 דפים, לרוחב, 100%", 12)
    env = lambda x, y, col: rect(x, y, 110, 70, col, INK, 2) + f'<path d="M{x} {y} L{x + 55} {y + 38} L{x + 110} {y}" fill="none" stroke="{INK}" stroke-width="2"/>'
    s += env(170, 45, PAPER) + t(225, 140, "מעטפה 1", 13, weight=800) + t(225, 158, "דפים 1-6, בריסטול 1", 11.5)
    s += env(20, 45, YEL) + t(75, 140, "מעטפה 2: אצלכם", 13, weight=800, fill=PINK) + t(75, 158, "בריסטול 2-3 (גלגלים)", 11.5) + t(75, 174, "ניתנת עם המפתח", 11.5)
    s += t(660, 205, "ציוד: מספריים, סלוטייפ, סיכה מתפצלת, עט, עיפרון, טוש שחור", 12.5, anchor="end")
    return svg(W, 215, s, "מה מכינים לכל קבוצה")


def f_lesson():
    W = 680
    parts = [("פתיחה", 2, "#ddd"), ("1 · טורי", 12, LBLUE), ("2 · תיקון", 18, YEL), ("3 · בינארי", 18, LBLUE),
             ("4 · ASCII", 10, YEL), ("5 · פענוח", 12, LBLUE), ("סיכום", 6, "#ddd")]
    total = sum(p[1] for p in parts)
    sc = 640 / total
    x = 660
    s = t(660, 22, "שיעור של כ-80 דקות (זמנים ממוצעים)", 14, anchor="end", weight=800)
    for i, (name, m, col) in enumerate(parts):
        w = m * sc
        s += rect(x - w, 40, w, 46, col, INK, 2)
        if m > 5:
            s += t(x - w / 2, 60, name, 12, weight=800) + t(x - w / 2, 78, f"{m} דק׳", 11)
        else:
            s += t(x - w / 2, 106, name, 10.5)
        if i in (2, 3, 4):
            s += t(x - w + 8, 124, "▲", 12, fill=BLUE, rtl=False)
        if i == 4:
            s += line(x - w, 30, x - w, 96, PINK, 4)
            s += t(x - w, 146, "מפתח 7 + מעטפה 2", 12, weight=800, fill=PINK)
        x -= w
    s += t(660, 146, "▲ הסבר קצר לכל הכיתה בסוף השלב", 11.5, anchor="end", fill=BLUE)
    return svg(W, 160, s, "מהלך השיעור")


# ---- advanced: a real UART frame (the room's first word, 'צ' = 118, sent as 7E1) ----
BAUD = 115200
BIT_US = 1e6 / BAUD                      # 8.68 microseconds
UART_CODE = CODES[0]                     # 118, the first letter of the room's cipher
UART_DATA = [(UART_CODE >> i) & 1 for i in range(7)]   # least significant bit first
UART_PAR = sum(UART_DATA) % 2            # even parity: total number of 1s is even
UART_FRAME = [0] + UART_DATA + [UART_PAR] + [1]        # start, D0..D6, P, stop
UART_NAMES = ["התחלה"] + [f"D{i}" for i in range(7)] + ["P", "עצירה"]
assert UART_CODE == 118 and UART_DATA == [0, 1, 1, 0, 1, 1, 1] and UART_PAR == 1


def wave(x0, y_hi, y_lo, w, frame, idle_before=1.0, idle_after=0.6):
    """Logic waveform as a polyline: idle high, then each bit w wide."""
    pts = [(x0 - idle_before * w, y_hi), (x0, y_hi)]
    level = 1
    for i, b in enumerate(frame):
        x = x0 + i * w
        if b != level:
            pts += [(x, y_hi if level else y_lo), (x, y_hi if b else y_lo)]
            level = b
    xe = x0 + len(frame) * w
    pts += [(xe, y_hi if level else y_lo)]
    if level == 0:
        pts += [(xe, y_hi)]
    pts += [(xe + idle_after * w, y_hi)]
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def f_uart_frame():
    W = 690
    w = 52
    x0 = 112
    s = ""
    # the room's word, as on the paper strip (most significant bit on the left)
    s += t(W - 20, 26, "בחדר: המילה של צ (118), השמאלי שווה 64", 13, "end", 700)
    vals = [64, 32, 16, 8, 4, 2, 1, "P"]
    word = to_bits(UART_CODE) + [UART_PAR]
    bx = W - 20 - 8 * 24
    for i, v in enumerate(vals):
        s += t(bx + i * 24 + 12, 46, str(v), 10, fill="#666", rtl=False)
    s += bits(bx, 52, word, 24)
    # waveform
    yh, yl = 132, 182
    for i, name in enumerate(UART_NAMES):
        x = x0 + i * w
        fill = {0: "#ffe3f3", 8: "#dff0ff", 9: "#fff6b3"}.get(i, "#fff")
        s += rect(x, 104, w, 96, fill, "#bbb", 1)
        s += t(x + w / 2, 98, name, 11 if i in (0, 9) else 12, weight=700, rtl=name in ("התחלה", "עצירה"))
        s += t(x + w / 2, 218, str(UART_FRAME[i]), 14, weight=800, rtl=False, fill=PINK if i == 0 else INK)
        if 1 <= i <= 7:
            s += t(x + w / 2, 236, f"×{2 ** (i - 1)}", 10, fill="#666", rtl=False)
    s += f'<polyline points="{wave(x0, yh, yl, w, UART_FRAME, 1.3, 0.9)}" fill="none" stroke="{BLUE}" stroke-width="3.5"/>'
    s += t(x0 - 40, yh - 8, "מנוחה", 11, fill="#555")
    s += t(x0 + 10 * w + 24, yh - 8, "מנוחה", 11, fill="#555")
    s += t(x0 - 70, yh + 4, "1", 13, weight=800, rtl=False)
    s += t(x0 - 70, yl + 4, "0", 13, weight=800, rtl=False)
    # time axis
    ya = 262
    s += line(x0, ya, x0 + 10 * w, ya, INK, 1.5)
    for i in range(11):
        s += line(x0 + i * w, ya - 4, x0 + i * w, ya + 4, INK, 1.5)
    s += t(x0 + w / 2, ya + 20, f"{BIT_US:.2f} µs", 11, rtl=False, fill=BLUE, weight=700)
    s += t(x0 + 5 * w, ya + 38, f"מסגרת שלמה: 10 ביטים, {10 * BIT_US:.1f} מיליוניות שנייה, בקצב {BAUD:,} ביטים לשנייה", 12, weight=700)
    s += t(20, 70, "על החוט: הביט ששווה 1 יוצא ראשון", 12, "start", 700, PINK)
    return svg(W, 310, s, "מסגרת UART של האות צ")


def f_scope():
    W, H = 700, 470
    sx, sy, sw_, sh = 50, 56, 600, 320          # screen
    dx, dy = sw_ / 10, sh / 8                    # one division
    tdiv_us, vdiv = 10.0, 1.0                   # 10 µs/div, 1 V/div
    VHI = 3.3
    t0_div = 1.0                                # trigger at 1 div from the left
    gnd_y = sy + sh - 2 * dy                    # 0 V two divisions above the bottom
    X = lambda us: sx + (t0_div + us / tdiv_us) * dx
    Y = lambda v: gnd_y - v / vdiv * dy
    s = f'<rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="#2b2f36" stroke="{INK}" stroke-width="3"/>'
    s += f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh}" fill="#0a0e13" stroke="#556" stroke-width="2"/>'
    for i in range(1, 10):
        s += line(sx + i * dx, sy, sx + i * dx, sy + sh, "#26323c", 1, 'stroke-dasharray="2 4"')
    for j in range(1, 8):
        s += line(sx, sy + j * dy, sx + sw_, sy + j * dy, "#26323c", 1, 'stroke-dasharray="2 4"')
    s += line(sx + 5 * dx, sy, sx + 5 * dx, sy + sh, "#3a4a56", 1)
    s += line(sx, sy + 4 * dy, sx + sw_, sy + 4 * dy, "#3a4a56", 1)
    # trace: idle high, frame, idle; small overshoot at each edge and a little noise
    import random
    rnd = random.Random(7)
    edges = [(0.0, 0)]
    level = 0
    for i, b in enumerate(UART_FRAME[1:], start=1):
        if b != level:
            edges.append((i * BIT_US, b))
            level = b
    pts = []
    t_us = -t0_div * tdiv_us
    lev = 1
    k = 0
    last_edge = -99
    while t_us <= (10 - t0_div) * tdiv_us:
        while k < len(edges) and edges[k][0] <= t_us:
            lev = edges[k][1]
            last_edge = edges[k][0]
            k += 1
        v = VHI if lev else 0.0
        dt = t_us - last_edge
        if 0 <= dt < 1.2:
            v += (0.28 if lev else -0.28) * math.exp(-dt / 0.35) * math.cos(dt * 9)
        v += rnd.uniform(-0.035, 0.035)
        pts.append(f"{X(t_us):.1f},{Y(v):.1f}")
        t_us += 0.12
    s += f'<polyline points="{" ".join(pts)}" fill="none" stroke="#ffd400" stroke-width="2.2"/>'
    # markers: channel ground, trigger position and level
    s += f'<polygon points="{sx - 2},{gnd_y - 7} {sx + 10},{gnd_y} {sx - 2},{gnd_y + 7}" fill="#ffd400"/>'
    s += t(sx - 10, gnd_y + 4, "1", 11, "end", 800, "#ffd400", rtl=False)
    tx_ = X(0)
    s += f'<polygon points="{tx_ - 6},{sy - 9} {tx_ + 6},{sy - 9} {tx_},{sy - 1}" fill="#ff8c1a"/>'
    tl = Y(1.65)
    s += f'<polygon points="{sx + sw_ + 2},{tl - 7} {sx + sw_ - 10},{tl} {sx + sw_ + 2},{tl + 7}" fill="#ff8c1a"/>'
    # cursors on the start bit
    for us in (0.0, BIT_US):
        s += line(X(us), sy, X(us), sy + sh, "#3fd0ff", 1.5, 'stroke-dasharray="6 4"')
    s += rect(sx + sw_ - 178, sy + 10, 168, 46, "#0a0e13", "#3fd0ff", 1.5)
    s += t(sx + sw_ - 168, sy + 29, f"ΔX = {BIT_US:.2f} µs", 13, "start", 700, "#3fd0ff", rtl=False)
    s += t(sx + sw_ - 168, sy + 48, f"1/ΔX = {BAUD / 1000:.1f} kHz", 13, "start", 700, "#3fd0ff", rtl=False)
    # protocol decode bus
    by = sy + sh - 34
    xa, xb = X(BIT_US), X(8 * BIT_US)
    s += f'<polygon points="{xa},{by + 12} {xa + 8},{by} {xb - 8},{by} {xb},{by + 12} {xb - 8},{by + 24} {xa + 8},{by + 24}" fill="#123a2a" stroke="#3ddc84" stroke-width="1.5"/>'
    s += t((xa + xb) / 2, by + 17, "0x76", 13, weight=800, fill="#3ddc84", rtl=False)
    xp, xq = X(8 * BIT_US), X(9 * BIT_US)
    s += rect(xp + 2, by, xq - xp - 4, 24, "#123a2a", "#3ddc84", 1.5)
    s += t((xp + xq) / 2, by + 17, "P", 12, weight=800, fill="#3ddc84", rtl=False)
    s += t(sx + 10, by + 17, "UART", 11, "start", 700, "#3ddc84", rtl=False)
    # readouts
    s += t(sx, 32, "CH1  1.00 V/div  DC", 13, "start", 700, "#ffd400", rtl=False)
    s += t(sx + sw_ / 2, 32, "10.0 µs/div", 13, weight=700, fill="#e8e8e8", rtl=False)
    s += t(sx + sw_, 32, "Trig CH1 ↓ 1.65 V  SINGLE", 13, "end", 700, "#ff8c1a", rtl=False)
    s += t(sx, sy + sh + 26, "UART 115200 7E1  ·  TX", 13, "start", 700, "#3ddc84", rtl=False)
    s += t(sx + sw_, sy + sh + 26, "1 GS/s", 13, "end", 700, "#e8e8e8", rtl=False)
    # numbered callouts explained in the text
    def bub(x, y, n):
        return (f'<circle cx="{x}" cy="{y}" r="11" fill="{PINK}" stroke="#fff" stroke-width="1.5"/>' +
                t(x, y + 5, str(n), 13, weight=800, fill="#fff", rtl=False))
    s += bub(sx + 0.45 * dx, Y(VHI) - 18, 1)
    s += bub(X(BIT_US / 2), Y(0) + 22, 2)
    s += bub(X(4.5 * BIT_US), Y(VHI) - 18, 3)
    s += bub(X(9.5 * BIT_US), Y(VHI) - 18, 4)
    s += bub((xa + xb) / 2 + 70, by - 14, 5)
    s += t(W / 2, H - 22, "כך נראית האות צ בסקופ: 3.3 וולט, 115,200 ביטים לשנייה", 13, weight=700, fill="#e8e8e8")
    return svg(W, H, s, "מסך של סקופ עם שידור UART")


def f_sampling():
    W = 690
    w = 54
    x0 = 70
    s = ""
    rows = [("שעון המקלט מדויק", 1.00, 40), ("שעון המקלט איטי ב-6 אחוזים", 1.06, 170)]
    for label, k, y in rows:
        yh, yl = y + 30, y + 70
        s += t(W - 16, y + 12, label, 13, "end", 800)
        for i in range(10):
            s += rect(x0 + i * w, y + 20, w, 60, "#fff" if i % 2 else "#f4f4f4", "#ccc", 1)
        s += f'<polyline points="{wave(x0, yh, yl, w, UART_FRAME, 0.6, 0.4)}" fill="none" stroke="{BLUE}" stroke-width="3"/>'
        shown = False
        for n in range(10):
            ts = (n + 0.5) * k                         # sample time, in bit times
            xs = x0 + ts * w
            wrong = int(ts) != n
            near = abs(ts - round(ts)) < 0.12
            col = PINK if (wrong or near) else "#1a9e4b"
            s += line(xs, y + 18, xs, y + 84, col, 1.6, 'stroke-dasharray="3 3"')
            lev = UART_FRAME[min(int(ts), 9)]
            s += f'<circle cx="{xs:.1f}" cy="{yh if lev else yl}" r="5.5" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
            if wrong and not shown:
                s += t(xs, y + 100, "מכאן נדגם בביט הבא", 11, weight=700, fill=PINK)
                shown = True
    s += t(x0 + 5 * w, 24, "המקלט מחכה לירידה של ביט ההתחלה, ואז דוגם באמצע כל ביט", 13, weight=700)
    for i, name in enumerate(UART_NAMES):
        s += t(x0 + i * w + w / 2, 156, name, 10, fill="#666", rtl=name in ("התחלה", "עצירה"))
    return svg(W, 290, s, "דגימה באמצע הביט, ומה קורה כשהשעונים לא מסכימים")


def f_uart_wires():
    W = 690
    s = ""
    s += rect(20, 40, 210, 130, "#fff", INK, 3)
    s += t(125, 72, "מחשב", 16, weight=800, font=HEAD)
    s += t(125, 94, "(מתאם USB לטורי)", 12, fill="#555")
    s += rect(460, 40, 210, 130, "#fff", INK, 3)
    s += t(565, 72, "מיקרו־בקר", 16, weight=800, font=HEAD)
    s += t(565, 94, "(למשל Arduino)", 12, fill="#555")
    pins_l = [("TX", 115), ("RX", 140), ("GND", 162)]
    pins_r = [("RX", 115), ("TX", 140), ("GND", 162)]
    for name, y in pins_l:
        s += t(222, y + 4, name, 12, "end", 800, rtl=False)
    for name, y in pins_r:
        s += t(468, y + 4, name, 12, "start", 800, rtl=False)
    s += arrow(232, 115, 456, 115, BLUE, 3)
    s += arrow(456, 140, 232, 140, PINK, 3)
    s += line(232, 162, 456, 162, INK, 3)
    s += t(300, 106, "TX של אחד ל-RX של השני", 11, fill=BLUE, weight=700)
    s += t(270, 184, "אדמה משותפת (GND), ואין חוט של שעון", 11, weight=700)
    # scope probe on the blue line
    s += line(410, 115, 410, 222, "#555", 2)
    s += f'<circle cx="410" cy="115" r="5" fill="#ffd400" stroke="{INK}" stroke-width="1.5"/>'
    s += rect(372, 222, 76, 30, "#2b2f36", INK, 2)
    s += t(410, 242, "סקופ", 12, weight=800, fill="#ffd400")
    s += t(362, 241, "הגשש של הסקופ על קו TX, והאדמה שלו על GND", 11, "end", 400, "#555")
    return svg(W, 270, s, "חיבור UART בין שני רכיבים")


# =====================================================================
# Chapter 9: the slide rule (סרגל החישוב)
# =====================================================================
LOG = math.log10


def log_ticks():
    """Tick values for a C/D scale: (value, size) with size 3=major, 2=half, 1=minor."""
    out = []
    v = 1.0
    while v <= 10.0001:
        r = round(v, 2)
        if abs(r - round(r)) < 1e-6:
            size = 3
        elif abs(r * 2 - round(r * 2)) < 1e-6:
            size = 2
        else:
            size = 1
        out.append((r, size))
        v += 0.1 if r < 5 - 1e-6 else 0.2
    return out


def scale(x0, y, L, up=False, label=None, fill="#fff", h=34, color=INK):
    """A logarithmic scale 1..10 of length L. up=True: ticks hang up from the bottom edge (a slide's C scale)."""
    s = rect(x0 - 14, y, L + 28, h, fill, INK, 2)
    for v, size in log_ticks():
        x = x0 + L * LOG(v)
        tl = {3: 14, 2: 9, 1: 5}[size]
        if up:
            s += line(x, y + h, x, y + h - tl, color, 1.4 if size == 3 else 1)
        else:
            s += line(x, y, x, y + tl, color, 1.4 if size == 3 else 1)
        if size == 3:
            ty = y + h - 17 if up else y + 28
            s += t(x, ty, str(int(round(v))), 12, weight=700, rtl=False, fill=color)
    if label:
        s += t(x0 - 24, y + h / 2 + 5, label, 13, "end", 800, BLUE, rtl=False)
    return s


def f9_chain():
    W = 690
    steps = [("בונים", "גוזרים גוף ולשון"), ("2×3", "הכפל הראשון"), ("כפל", "מספרים לא עגולים"),
             ("הנקודה", "הערכה וחילוק"), ("הצתה", "ארבעה חישובים"), ("קוד", "4 ספרות")]
    s = ""
    n = len(steps)
    bw, gap = 92, 18
    x = W - 20
    for i, (h, sub) in enumerate(steps):
        fill = YEL if i == n - 1 else (LBLUE if i % 2 else "#fff")
        s += rect(x - bw, 30, bw, 70, fill, INK, 2.5)
        s += t(x - bw / 2, 60, h, 16, weight=800, font=HEAD, rtl=h != "2×3")
        s += t(x - bw / 2, 84, sub, 10.5, fill="#444")
        if i < n - 1:
            s += arrow(x - bw - 2, 65, x - bw - gap + 2, 65, INK, 2.5)
        x -= bw + gap
    s += t(W - 20, 20, "סרגל אחד לכל קבוצה, מבריסטול", 12, "end", 700, BLUE)
    return svg(W, 115, s, "המסלול של החדר")


def f9_growth():
    W, H = 690, 300
    x0, y0, pw, ph = 70, 250, 560, 200
    s = line(x0, y0, x0 + pw, y0, INK, 2) + line(x0, y0, x0, y0 - ph, INK, 2)
    steps = 10
    dx = pw / steps
    mx = 1024
    lin = [2 * k for k in range(steps + 1)]
    dbl = [2 ** k for k in range(steps + 1)]
    pts_l = " ".join(f"{x0 + k * dx:.1f},{y0 - v / mx * ph:.1f}" for k, v in enumerate(lin))
    pts_d = " ".join(f"{x0 + k * dx:.1f},{y0 - v / mx * ph:.1f}" for k, v in enumerate(dbl))
    s += f'<polyline points="{pts_l}" fill="none" stroke="{BLUE}" stroke-width="3.5"/>'
    s += f'<polyline points="{pts_d}" fill="none" stroke="{PINK}" stroke-width="3.5"/>'
    for k in range(steps + 1):
        s += t(x0 + k * dx, y0 + 18, str(k), 11, rtl=False)
        s += f'<circle cx="{x0 + k * dx:.1f}" cy="{y0 - dbl[k] / mx * ph:.1f}" r="3.5" fill="{PINK}"/>'
    s += t(x0 + pw / 2, y0 + 38, "מספר הצעדים", 12, fill="#555")
    s += t(x0 + pw - 6, y0 - ph + 6, "מכפילים ב-2 בכל צעד: 1024", 13, "end", 800, PINK)
    s += t(x0 + 20, y0 - 26, "מוסיפים 2 בכל צעד: 20", 13, "start", 800, BLUE)
    s += t(x0 - 10, y0 - ph + 4, "1024", 10, "end", rtl=False, fill="#666")
    s += t(x0 - 10, y0 + 4, "0", 10, "end", rtl=False, fill="#666")
    s += t(x0 + 10, 30, "אחרי 4 צעדים הם כמעט שווים (8 מול 16). אחרי 10 אין מה להשוות.", 12, "start", 700)
    return svg(W, H, s, "גדילה בחיבור מול גדילה בכפל")


def f9_napier():
    W = 690
    s = ""
    x_e, x_p, top, rh = 470, 560, 48, 22
    s += t(x_e, top - 8, "כמה פעמים", 11, weight=800)
    s += t(x_p + 10, top - 8, "המספר", 11, weight=800)
    for k in range(11):
        y = top + k * rh
        hi = k in (4, 6, 10)
        fill = YEL if hi else "#fff"
        s += rect(x_e - 40, y, 80, rh, fill, INK, 1.3) + rect(x_p - 30, y, 80, rh, fill, INK, 1.3)
        s += t(x_e, y + 16, str(k), 12, weight=800 if hi else 400, rtl=False)
        s += t(x_p + 10, y + 16, f"{2 ** k:,}", 12, weight=800 if hi else 400, rtl=False)
    s += t(380, 70, "רוצים לדעת כמה זה 16 × 64", 14, "end", 800)
    s += t(380, 100, "1. מוצאים בטבלה: 16 הוא 4 הכפלות, 64 הוא 6", 12.5, "end")
    s += t(380, 128, "2. מחברים: 4 + 6 = 10", 12.5, "end", 800, PINK)
    s += t(380, 156, "3. חוזרים לטבלה: 10 הכפלות הן 1,024", 12.5, "end")
    s += t(380, 196, "כפל הפך לחיבור", 15, "end", 800, BLUE, font=HEAD)
    s += t(380, 222, "זה הרעיון של נאפייר, 1614", 12, "end", fill="#555")
    return svg(W, 300, s, "טבלה של הכפלות: כפל הופך לחיבור")


def f9_logmeaning():
    W = 690
    s = ""
    x = 90
    for i, v in enumerate([1, 10, 100, 1000]):
        s += rect(x, 60, 110, 56, YEL if i == 3 else "#fff", INK, 2.5)
        s += t(x + 55, 96, f"{v:,}", 20, weight=800, rtl=False, font=HEAD)
        s += t(x + 55, 140, f"{i} הכפלות", 12, fill="#555")
        if i < 3:
            s += arrow(x + 114, 88, x + 160, 88, PINK, 3)
            s += t(x + 137, 76, "×10", 12, weight=800, fill=PINK, rtl=False)
        x += 165
    s += t(W / 2, 30, "לוגריתם עונה על שאלה אחת: כמה פעמים צריך לכפול?", 15, weight=800)
    s += t(W / 2, 180, "log 1000 = 3: כופלים את 10 בעצמו 3 פעמים ומגיעים ל-1000", 13, weight=700)
    s += t(W / 2, 204, "ובאותה דרך log 2 ≈ 0.301, כי 10 בחזקת 0.301 הוא בערך 2", 12, fill="#555")
    return svg(W, 222, s, "מה זה לוגריתם")


def f9_gunter():
    W = 690
    L, x0 = 560, 70
    s = scale(x0, 90, L)
    a, b, c = x0 + L * LOG(2), x0 + L * LOG(6), x0 + L * LOG(3)
    s += f'<path d="M{x0},88 L{(x0 + a) / 2:.1f},36 L{a:.1f},88" fill="none" stroke="{BLUE}" stroke-width="3"/>'
    s += f'<path d="M{c:.1f},126 L{(c + b) / 2:.1f},178 L{b:.1f},126" fill="none" stroke="{PINK}" stroke-width="3"/>'
    s += t((x0 + a) / 2, 28, "1. מחוגה פתוחה מ-1 עד 2", 12, weight=800, fill=BLUE)
    s += t((c + b) / 2, 198, "2. אותה פתיחה, מ-3 והלאה: נוחתים על 6", 12, weight=800, fill=PINK)
    s += t(W - 20, 28, "הסקאלה של גנטר (בערך 1620)", 13, "end", 800)
    return svg(W, 212, s, "כפל בסקאלה אחת ובמחוגה")


def f9_anatomy():
    W = 690
    L, x0 = 520, 100
    s = rect(x0 - 40, 50, L + 80, 140, "#efe8da", INK, 3)
    s += scale(x0, 112, L, up=True, label="C", fill="#fff")
    s += scale(x0, 146, L, label="D", fill="#f8f4ea")
    s += rect(x0 - 30, 110, L + 60, 38, "none", PINK, 2.5, 'stroke-dasharray="6 4"')
    cx = x0 + L * LOG(3.3)
    s += rect(cx - 18, 40, 36, 160, "#cfe8ff", BLUE, 2, 'opacity="0.55"')
    s += line(cx, 40, cx, 200, PINK, 2)
    s += t(x0 - 34, 100, "לשון (slide)", 12, "start", 800, PINK)
    s += t(x0 - 34, 70, "גוף (body)", 12, "start", 800)
    s += t(cx + 24, 30, "סמן שקוף (cursor)", 12, "start", 800, BLUE)
    s += t(W / 2, 222, "C על הלשון, D על הגוף: שתי סקאלות זהות, מ-1 עד 10", 12.5, weight=700)
    return svg(W, 236, s, "חלקי סרגל החישוב")


def slide_pair(x0, L, off_val, y=60):
    """D on the body, C on the slide moved so its 1 sits over off_val on D."""
    off = L * LOG(off_val)
    return scale(x0, y + 34, L, label="D", fill="#f8f4ea") + scale(x0 + off, y, L, up=True, label="C"), off


def f9_multiply():
    W = 690
    L, x0 = 420, 60
    s, off = slide_pair(x0, L, 2)
    x1, x3 = x0 + off, x0 + off + L * LOG(3)
    s += line(x1, 44, x1, 150, PINK, 2.5) + line(x3, 44, x3, 150, BLUE, 2.5)
    s += t(x1, 36, "1. ה-1 של הלשון מול 2 של הגוף", 12, weight=800, fill=PINK)
    s += t(x3, 168, "2. מתחת ל-3 של הלשון קוראים 6", 12, weight=800, fill=BLUE)
    s += t(W - 20, 202, "האורך של 2 ועוד האורך של 3 הוא האורך של 6", 13, "end", 800)
    return svg(W, 215, s, "2 כפול 3 בסרגל")


def f9_divide():
    W = 690
    L, x0 = 420, 60
    s, off = slide_pair(x0, L, 2)
    x6, x1 = x0 + L * LOG(6), x0 + off
    s += line(x6, 44, x6, 150, BLUE, 2.5) + line(x1, 44, x1, 150, PINK, 2.5)
    s += t(x6, 36, "1. מעמידים 3 של הלשון מעל 6 של הגוף", 12, weight=800, fill=BLUE)
    s += t(x1, 168, "2. מתחת ל-1 של הלשון קוראים 2", 12, weight=800, fill=PINK)
    s += t(W - 20, 202, "חילוק: האורך של 6 פחות האורך של 3 הוא האורך של 2", 13, "end", 800)
    return svg(W, 215, s, "חילוק בסרגל")


def f9_why():
    W = 690
    L, x0 = 600, 50
    s = scale(x0, 70, L, fill="#f8f4ea")
    pos = [x0 + L * LOG(v) for v in (1, 2, 4, 8)]
    for a, b in zip(pos, pos[1:]):
        s += arrow(a + 2, 56, b - 2, 56, PINK, 2.5)
        s += t((a + b) / 2, 46, "×2", 12, weight=800, fill=PINK, rtl=False)
    for x in pos:
        s += f'<circle cx="{x:.1f}" cy="70" r="5" fill="{PINK}"/>'
    s += t(W / 2, 140, "1, 2, 4 ו-8 עומדים במרחקים שווים: כל צעד הוא כפל ב-2", 13.5, weight=800)
    s += t(W / 2, 164, "בסרגל, מרחק הוא כמה פעמים כפלנו. לכן לחבר מרחקים זה לכפול מספרים", 12.5, fill="#444")
    return svg(W, 180, s, "למה הסרגל כופל")


def f9_build():
    W = 690
    L, x0 = 600, 50
    s = scale(x0, 60, L, fill="#f8f4ea")
    for v in range(1, 11):
        x = x0 + L * LOG(v)
        mm = 250 * LOG(v)
        s += line(x, 100, x, 112 + (v % 2) * 16, "#999", 1)
        s += t(x, 126 + (v % 2) * 16, f"{mm:.0f}", 10, rtl=False, fill=BLUE, weight=700)
    s += t(W - 20, 30, "איפה שמים כל מספר בסקאלה באורך 250 מ\"מ: 250 × log של המספר", 13, "end", 800)
    s += t(W - 20, 170, "מ\"מ מהקצה השמאלי (מעוגל)", 11, "end", fill=BLUE)
    return svg(W, 185, s, "איך בונים סקאלה לוגריתמית")


def f9_shrink():
    W = 690
    x0, L = 60, 580
    s = ""
    for d in range(1, 10):
        a, b = x0 + L * LOG(d), x0 + L * LOG(d + 1)
        fill = PINK if d == 1 else (BLUE if d == 9 else ("#ddd" if d % 2 else "#bbb"))
        s += rect(a, 50, b - a, 40, fill, INK, 1.5)
        s += t((a + b) / 2, 112, f"{100 * LOG(1 + 1 / d):.1f}%", 10.5 if d < 6 else 8.5, rtl=False, weight=700)
        s += t(a, 44, str(d), 11, rtl=False)
    s += t(x0 + L, 44, "10", 11, rtl=False)
    s += t(W - 20, 22, "כמה מהאורך תופס כל קטע: מ-1 עד 2 כמעט שליש, מ-9 עד 10 פחות מ-5%", 13, "end", 800)
    return svg(W, 130, s, "הקטעים בסקאלה הולכים וקטנים")


def f9_decimal():
    W = 690
    s = rect(400, 30, 270, 120, "#fff", INK, 2.5)
    s += t(535, 62, "23 × 41", 22, weight=800, rtl=False, font=HEAD)
    s += t(535, 92, "הסרגל נותן את הספרות 943", 13, weight=700)
    s += t(535, 120, "אבל זה 9.43, 94.3, 943 או 9430?", 12, fill=PINK, weight=700)
    s += rect(20, 30, 340, 120, LBLUE, INK, 2.5)
    s += t(190, 62, "הערכה בראש", 15, weight=800, font=HEAD)
    s += t(190, 92, "20 × 40 = 800", 15, weight=800, rtl=False)
    s += t(190, 120, "התשובה קרובה ל-800, לכן 943", 13, weight=700, fill=BLUE)
    s += arrow(396, 90, 364, 90, INK, 2.5)
    s += t(W / 2, 178, "(בדיקה: 23 × 41 = 943 בדיוק)", 11.5, fill="#555")
    return svg(W, 190, s, "הסרגל נותן ספרות, הראש נותן את מקום הנקודה")


def f9_precision():
    W = 690
    s = rect(20, 30, 300, 120, "#fff", INK, 2.5)
    s += rect(40, 50, 260, 46, "#1d2a1d", INK, 2)
    s += t(285, 82, "943.00000", 22, "end", 700, "#9cff9c", rtl=False, extra='font-family="Consolas, monospace"')
    s += t(170, 126, "מחשבון: כל הספרות, תמיד", 12.5, weight=700)
    s += rect(370, 30, 300, 120, LBLUE, INK, 2.5)
    s += t(520, 70, "943", 22, weight=800, rtl=False, font=HEAD)
    s += t(520, 100, "בסרגל קוראים בערך 3 ספרות", 12.5, weight=700)
    s += t(520, 126, "ומי שקורא יודע את זה", 12, fill=BLUE)
    s += t(W / 2, 178, "ספרות שהמכשיר מציג הן לא בהכרח ספרות שהחישוב יודע", 13, weight=800)
    return svg(W, 192, s, "דיוק אמיתי ודיוק מדומה")


def f9_timeline():
    W = 690
    ev = [("1614", "נאפייר", "לוגריתמים"), ("1617", "בריגס", "טבלאות בבסיס 10"), ("1620", "גנטר", "סקאלה ומחוגה"),
          ("~1622", "אוטרד", "שתי סקאלות"), ("1798", "לפלס", "\"מכפיל את החיים\""),
          ("1970", "אפולו 13", "סרגל על הסיפון"), ("1972", "HP-35", "המחשבון"), ("1976", "K&amp;E", "הסרגל האחרון")]
    y = 95
    s = line(20, y, 670, y, INK, 4)
    for i, (d, h, sub) in enumerate(ev):
        x = 625 - i * 82
        yy = y - 62 if i % 2 == 0 else y + 34
        s += f'<circle cx="{x}" cy="{y}" r="9" fill="{PINK if i % 2 else BLUE}" stroke="{INK}" stroke-width="2"/>'
        s += t(x, yy, d, 12, weight=800, fill=BLUE, rtl=False)
        s += t(x, yy + 18, h, 14.5, font=HEAD)
        s += t(x, yy + 34, sub, 10.5, fill="#555")
    return svg(W, 190, s, "ציר זמן של הלוגריתמים וסרגל החישוב")


def f9_newcomb():
    W = 690
    s = ""
    for k in range(9):
        x = 650 - k * 68
        wear = max(0.0, 1 - k / 6)
        shade = int(246 - 70 * wear)
        col = f"#{shade:02x}{shade - 8:02x}{shade - 22:02x}"
        s += rect(x - 58, 44, 58, 80, col, INK, 1.6)
        s += t(x - 29, 92, str(k + 1), 16, weight=800, rtl=False, font=HEAD)
        if wear > 0.3:
            s += f'<path d="M{x - 56},118 q7,-6 14,0 t14,0 t14,0" fill="none" stroke="#8a6d3b" stroke-width="1.5"/>'
    s += t(650, 28, "עמודי טבלת הלוגריתמים, לפי הספרה הראשונה של המספר", 13, "end", 800)
    s += t(650, 152, "\"העמודים הראשונים נשחקים הרבה יותר מהר מהאחרונים\" (ניוקומב, 1881)", 12.5, "end", 700, PINK)
    return svg(W, 166, s, "העמודים השחוקים של ניוקומב")


def f9_benford():
    W, H = 690, 330
    x0, base, bw, gap = 80, 210, 50, 14
    s = ""
    for d in range(1, 10):
        p = LOG(1 + 1 / d)
        h = p * 480
        x = x0 + (d - 1) * (bw + gap)
        s += rect(x, base - h, bw, h, PINK if d == 1 else LBLUE, INK, 1.8)
        s += t(x + bw / 2, base - h - 8, f"{100 * p:.1f}%", 11, weight=700, rtl=False)
        s += t(x + bw / 2, base + 20, str(d), 13, weight=800, rtl=False)
    s += line(x0 - 10, base, x0 + 9 * (bw + gap), base, INK, 2)
    s += t(W - 20, 24, "כמה מהמספרים מתחילים בכל ספרה (חוק בנפורד)", 14, "end", 800)
    s += t(W - 20, 46, "אילו כל הספרות היו שוות, כל עמודה הייתה 11.1%", 11.5, "end", fill="#555")
    L = 560
    s += t(W - 20, 262, "ואותם יחסים בדיוק, על הסקאלה של הסרגל:", 12.5, "end", 800, BLUE)
    for d in range(1, 10):
        a, b = 65 + L * LOG(d), 65 + L * LOG(d + 1)
        s += rect(a, 276, b - a, 24, PINK if d == 1 else ("#eee" if d % 2 else "#ccc"), INK, 1.2)
        s += t(a, 316, str(d), 10, rtl=False)
    s += t(65 + L, 316, "10", 10, rtl=False)
    return svg(W, H, s, "חוק בנפורד והסקאלה הלוגריתמית")


def f9_scales():
    W = 690
    rows = [("רעש", "דציבל", "עוד 10 דציבל הם פי 10 בהספק"),
            ("רעידת אדמה", "מגניטודה", "מדרגה אחת: פי 10 בתנודה, כפי 32 באנרגיה"),
            ("בהירות כוכבים", "מגניטודה", "מדרגה: פי 2.512 באור, 5 מדרגות הן פי 100")]
    s = t(W - 20, 26, "מכשירי מדידה מודדים בסקאלה לוגריתמית, כי העולם משתנה בכפל", 13.5, "end", 800)
    for i, (what, unit, meaning) in enumerate(rows):
        y = 46 + i * 58
        s += rect(20, y, 650, 48, "#fff" if i % 2 else LBLUE, INK, 2)
        s += t(655, y + 30, what, 15, "end", 800, font=HEAD)
        s += t(510, y + 30, unit, 12.5, "end", 700, BLUE)
        s += t(410, y + 30, meaning, 12, "end")
    return svg(W, 226, s, "סקאלות לוגריתמיות במדידה")


def f9_numberline():
    W = 690
    x0, L = 70, 560
    s = ""
    vals = [10, 100, 300, 600, 900]
    rows = [("לינארי: כמו שמסדרים אחרי שנים בבית הספר", lambda v: v / 1000, BLUE),
            ("לוגריתמי: כמו שילדים צעירים מסדרים", lambda v: LOG(v) / 3, PINK)]
    for row, (label, f, col) in enumerate(rows):
        y = 70 + row * 90
        s += line(x0, y, x0 + L, y, INK, 2.5)
        s += t(x0, y + 22, "1" if row else "0", 11, rtl=False) + t(x0 + L, y + 22, "1000", 11, rtl=False)
        s += t(W - 20, y - 30, label, 13, "end", 800, col)
        for v in vals:
            x = x0 + L * f(v)
            s += f'<circle cx="{x:.1f}" cy="{y}" r="6" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
            s += t(x, y - 12, str(v), 10.5, weight=700, rtl=False)
    s += t(W / 2, 228, "סכמה: איפה אותם מספרים נופלים בכל אחת משתי הדרכים", 11.5, fill="#555")
    return svg(W, 240, s, "ציר מספרים לינארי ולוגריתמי")


def f9_kit():
    W = 680
    s = t(660, 22, "לכל קבוצה", 16, anchor="end", weight=800, font=HEAD)
    for i in range(6):
        x = 600 - i * 22
        s += rect(x, 40 + i * 4, 52, 72, "#fff", INK, 1.8)
    s += t(560, 150, "דפי תלמידים 1-6", 13, weight=800) + t(560, 168, "A4 רגיל", 12)
    s += rect(318, 50, 110, 62, "#fff6a8", INK, 1.8) + rect(318, 66, 110, 10, LBLUE, INK, 1)
    s += t(373, 150, "בריסטול אחד", 13, weight=800) + t(373, 168, "לרוחב, 100%", 12)
    env = lambda x, y, col: rect(x, y, 110, 70, col, INK, 2) + f'<path d="M{x} {y} L{x + 55} {y + 38} L{x + 110} {y}" fill="none" stroke="{INK}" stroke-width="2"/>'
    s += env(170, 45, YEL) + t(225, 140, "מעטפה 2: אצלכם", 13, weight=800, fill=PINK) + t(225, 158, "דף 7, כרטיס ההצתה", 11.5) + t(225, 174, "ניתנת עם המילה", 11.5)
    s += env(20, 45, YEL) + t(75, 140, "מעטפה 3: אצלכם", 13, weight=800, fill=PINK) + t(75, 158, "דף 8, הסוף", 11.5) + t(75, 174, "ניתנת עם הקוד", 11.5)
    s += t(660, 205, "ציוד: מספריים, עט, סרגל רגיל למדידה, נייר טיוטה", 12.5, anchor="end")
    return svg(W, 215, s, "מה מכינים לכל קבוצה")


def f9_lesson():
    W = 680
    parts = [("פתיחה", 2, "#ddd"), ("1 · בונים", 12, LBLUE), ("2 · כפל ראשון", 12, YEL), ("3 · כפל", 13, LBLUE),
             ("4 · נקודה", 17, YEL), ("5 · הצתה", 12, LBLUE), ("סיכום", 5, "#ddd")]
    total = sum(p[1] for p in parts)
    sc = 640 / total
    x = 660
    s = t(660, 22, f"שיעור של כ-{total} דקות (זמנים ממוצעים)", 14, anchor="end", weight=800)
    for i, (name, m, col) in enumerate(parts):
        w = m * sc
        s += rect(x - w, 40, w, 46, col, INK, 2)
        if m > 5:
            s += t(x - w / 2, 60, name, 12, weight=800) + t(x - w / 2, 78, f"{m} דק׳", 11)
        else:
            s += t(x - w / 2, 106, name, 10.5)
        if i in (2, 4):
            s += t(x - w + 8, 124, "▲", 12, fill=BLUE, rtl=False)
        if i in (4, 5):
            s += line(x - w, 30, x - w, 96, PINK, 4)
            s += t(x - w, 146 if i == 4 else 166, "המילה + מעטפה 2" if i == 4 else "הקוד + מעטפה 3", 12, weight=800, fill=PINK)
        x -= w
    s += t(660, 146, "▲ הסבר קצר לכל הכיתה", 11.5, anchor="end", fill=BLUE)
    return svg(W, 178, s, "מהלך השיעור")


FIGS = {
    "01-chain": f_chain, "01-bit": f_bit, "01-noise": f_noise, "01-guards": f_guards,
    "01-serial": f_serial_parallel, "01-tape": f_tape, "01-parity": f_parity, "01-grid": f_grid2d,
    "01-cases": f_cases, "01-stencil": f_stencil, "01-doubling": f_doubling, "01-codes": f_codes,
    "01-mojibake": f_mojibake, "01-wheel": f_wheel, "01-mod": f_mod, "01-timeline": f_timeline,
    "01-kit": f_kit, "01-lesson": f_lesson,
    "01-uart-frame": f_uart_frame, "01-scope": f_scope, "01-sampling": f_sampling, "01-uart-wires": f_uart_wires,
    "09-chain": f9_chain, "09-growth": f9_growth, "09-napier": f9_napier, "09-logmeaning": f9_logmeaning,
    "09-gunter": f9_gunter, "09-anatomy": f9_anatomy, "09-multiply": f9_multiply, "09-why": f9_why,
    "09-build": f9_build, "09-shrink": f9_shrink, "09-decimal": f9_decimal, "09-divide": f9_divide,
    "09-precision": f9_precision, "09-timeline": f9_timeline, "09-newcomb": f9_newcomb, "09-benford": f9_benford,
    "09-scales": f9_scales, "09-numberline": f9_numberline, "09-kit": f9_kit, "09-lesson": f9_lesson,
}


# ---- chapter 12: the dark room ----
def box_cam(x, y, w, h, hole_y, sw=2.5):
    """A pinhole box seen from the side: screen on the left at x, hole on the right at x+w."""
    s = rect(x, y, w, h, "#2a2a2a", INK, sw)
    s += rect(x + w - 3, hole_y - 2.5, 6, 5, "#2a2a2a", "none", 0)
    s += rect(x - 3, y, 5, h, "#f4f1ea", INK, 1.5)
    s += f'<circle cx="{x + w}" cy="{hole_y}" r="3" fill="{YEL}" stroke="{INK}" stroke-width="1"/>'
    return s


def candle(x, base, hgt, up=True, color=PINK):
    """A candle with a flame. up=False draws it upside down (an image of one)."""
    d = 1 if up else -1
    top = base - d * hgt
    s = rect(x - 5, min(base, top + d * 14), 10, abs(base - (top + d * 14)), "#fff", INK, 1.5)
    fl = f'M{x} {top} q {7} {10 * d} 0 {16 * d} q {-7} {-6 * d} 0 {-16 * d} z'
    return s + f'<path d="{fl}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>'


def f12_chain():
    steps = [("בונים", "קופסת נעליים"), ("קווים ישרים", "שרטוט, 5 אותיות"), ("מעטפה 2", "נייר הצילום"),
             ("כמה רחוק", "משולשים דומים"), ("מי זה היה", "גובה הדמות"), ("הסוף", "ויטרינה ושם")]
    W, bw, gap = 690, 96, 18
    s = ""
    for i, (h, sub) in enumerate(steps):
        x = W - 10 - bw - i * (bw + gap)
        fill = YEL if i == 5 else (LBLUE if i % 2 else "#fff")
        s += rect(x, 30, bw, 70, fill, INK, 2.5)
        s += t(x + bw / 2, 60, h, 15, weight=800, font=HEAD) + t(x + bw / 2, 84, sub, 10.5, fill="#444")
        if i < 5:
            s += arrow(x - 2, 65, x - gap + 3, 65)
    s += t(W - 10, 20, "מצלמה אחת לכל קבוצה, מקופסת נעליים", 13, anchor="end", weight=700, fill=BLUE)
    return svg(W, 115, s, "המסלול של החדר")


def f12_straight():
    W, y0, xh, xs = 680, 125, 300, 70
    s = box_cam(xs, 45, xh - xs, 160, y0)
    tip, base, xc = 45, 205, 580
    s += candle(xc, base, base - tip)
    k = (xh - xs) / (xc - xh)
    yt, yb = y0 + (y0 - tip) * k, y0 - (base - y0) * k
    s += line(xc, tip, xh, y0, PINK, 2.5) + line(xh, y0, xs + 2, yt, PINK, 2.5)
    s += line(xc, base, xh, y0, BLUE, 2.5) + line(xh, y0, xs + 2, yb, BLUE, 2.5)
    s += candle(xs + 16, yb, yt - yb, up=False)
    s += t(xc, 228, "הנר", 15, weight=800) + t(xh, 228, "החריר", 15, weight=800) + t(xs, 228, "המסך", 15, weight=800)
    s += t(460, 24, "הקרן מלמעלה ממשיכה ישר, ונוחתת למטה", 13, weight=700, fill=PINK)
    s += t(460, 250, "הקרן מלמטה נוחתת למעלה", 13, weight=700, fill=BLUE)
    return svg(W, 262, s, "קרני אור דרך חריר")


def house(k=1.0):
    """A small asymmetric scene, centred on 0,0: a house, a tree on its right, the sun up on its left."""
    s = f'<g transform="scale({k})">'
    s += rect(-40, -10, 50, 40, "#fff", INK, 2) + f'<polygon points="-46,-10 -15,-36 16,-10" fill="{PINK}" stroke="{INK}" stroke-width="2"/>'
    s += rect(-22, 8, 12, 22, BLUE, INK, 1.5)
    s += line(38, 30, 38, 4, INK, 4) + f'<circle cx="38" cy="-6" r="14" fill="#5bb36a" stroke="{INK}" stroke-width="2"/>'
    s += f'<circle cx="-56" cy="-42" r="9" fill="{YEL}" stroke="{INK}" stroke-width="1.5"/>'
    s += line(-66, 30, 62, 30, INK, 2) + "</g>"
    return s


def f12_rotate(three=True):
    panels = [("באולם", "", ""), ("על המסך, מבט מאחור", "rotate(180)", "סיבוב של חצי סיבוב")]
    if three:
        panels.append(("על הנייר, מבט מהצד של החריר", "scale(1,-1)", "הפוך רק למעלה ולמטה"))
    W = 228 * len(panels)
    s = ""
    for i, (title, tr, sub) in enumerate(panels):
        x = W - 114 - i * 228
        s += rect(x - 100, 40, 200, 150, "#fff" if i == 0 else "#efe8da", INK, 2)
        s += t(x, 26, title, 13.5, weight=800)
        s += f'<g transform="translate({x} 115) {tr}">' + house() + "</g>"
        if sub:
            s += t(x, 212, sub, 13, weight=700, fill=BLUE)
    return svg(W, 222, s, "מה החריר עושה לתמונה")


def f12_turn():
    return f12_rotate(three=False)


def f12_similar():
    W, hx, y0 = 680, 230, 110
    s = line(30, y0, 660, y0, GREY, 1.5, 'stroke-dasharray="5 5"')
    s += rect(600, 20, 22, 180, YEL, INK, 2) + rect(60, y0 - 47, 12, 94, YEL, INK, 2)
    s += line(611, 20, hx, y0, PINK, 2.5) + line(611, 200, hx, y0, PINK, 2.5)
    s += line(hx, y0, 66, y0 + 47, PINK, 2.5) + line(hx, y0, 66, y0 - 47, PINK, 2.5)
    s += rect(hx - 3, 20, 6, y0 - 26, INK, "none", 0) + rect(hx - 3, y0 + 6, 6, 94, INK, "none", 0)
    s += line(hx, 224, 611, 224, BLUE, 2) + t((hx + 611) / 2, 246, "המרחק", 15, weight=800, fill=BLUE)
    s += line(66, 224, hx, 224, BLUE, 2) + t((66 + hx) / 2, 246, "עומק המצלמה", 15, weight=800, fill=BLUE)
    s += t(648, 106, "הגובה", 14, weight=800, fill=BLUE) + t(648, 124, "האמיתי", 14, weight=800, fill=BLUE)
    s += t(32, 106, "גובה", 14, weight=800, fill=BLUE) + t(32, 124, "התמונה", 14, weight=800, fill=BLUE)
    s += t(345, 282, "גובה התמונה ÷ עומק המצלמה = הגובה האמיתי ÷ המרחק", 15, weight=800)
    return svg(W, 295, s, "משולשים דומים")


def f12_holesize():
    W = 680
    s = ""
    for i, (title, hole, sub) in enumerate([("חור קטן", 4, "כל נקודה נעשית כתם קטן: חד, אבל חשוך"),
                                           ("חור גדול", 22, "כל נקודה נעשית כתם גדול: בהיר, אבל מטושטש")]):
        x0, y0 = 350 - i * 340, 92
        xh, xs = x0 + 160, x0 + 12
        s += t(x0 + 160, 24, title, 16, weight=800, font=HEAD)
        s += rect(xs, 40, xh - xs, 104, "#2a2a2a", INK, 2)
        s += rect(xh - 3, 40, 6, y0 - 40 - hole / 2, INK, "none", 0) + rect(xh - 3, y0 + hole / 2, 6, 144 - y0 - hole / 2, INK, "none", 0)
        s += rect(xs - 4, 40, 5, 104, "#f4f1ea", INK, 1.2)
        px, py = x0 + 305, 56
        s += f'<circle cx="{px}" cy="{py}" r="6" fill="{YEL}" stroke="{INK}" stroke-width="1.5"/>'
        k = (xh - xs) / (px - xh)
        ys = []
        for e in (-hole / 2, hole / 2):
            yb = y0 + e + (y0 + e - py) * k
            ys.append(yb)
            s += line(px, py, xh, y0 + e, PINK, 1.5) + line(xh, y0 + e, xs, yb, PINK, 1.5)
        s += rect(xs - 6, min(ys), 9, abs(ys[1] - ys[0]), PINK, INK, 1.2)
        s += t(x0 + 160, 170, sub, 12, weight=700, fill=BLUE)
    return svg(W, 182, s, "גודל החור")


def f12_eye():
    W = 680
    s = f'<ellipse cx="300" cy="125" rx="170" ry="95" fill="#fff" stroke="{INK}" stroke-width="3"/>'
    s += f'<path d="M466 85 q 30 40 0 80" fill="{LBLUE}" stroke="{INK}" stroke-width="2"/>'
    s += f'<ellipse cx="440" cy="125" rx="14" ry="38" fill="{LBLUE}" stroke="{INK}" stroke-width="2"/>'
    s += f'<path d="M150 55 q -40 70 0 140" fill="none" stroke="{PINK}" stroke-width="7"/>'
    s += candle(630, 170, 90)
    k = (440 - 143) / (630 - 440)
    s += line(630, 80, 440, 125, PINK, 2) + line(440, 125, 143, 125 + 45 * k, PINK, 2)
    s += line(630, 170, 440, 125, BLUE, 2) + line(440, 125, 143, 125 - 45 * k, BLUE, 2)
    s += t(470, 24, "קרנית ועדשה", 14, weight=800) + line(450, 32, 442, 84, INK, 1)
    s += t(150, 24, "הרשתית: התמונה הפוכה", 14, weight=800, fill=PINK)
    s += line(140, 240, 440, 240, BLUE, 2) + t(290, 258, "בערך 2 ס״מ", 13, weight=800, fill=BLUE)
    return svg(W, 266, s, "העין כמצלמה")


def f12_timeline():
    ev = [("המאות ה-4 עד ה-3 לפנה״ס", "הכתבים המוהיסטיים"), ("יוון העתיקה", "\"בעיות\": למה עיגולים?"),
          ("1011 עד 1021", "אבן אל-היית׳ם"), ("בערך 1500", "לאונרדו"),
          ("1544", "פריסיוס והליקוי"), ("1558", "דלה פורטה"), ("1604", "קפלר: השם, והעין"),
          ("1826 עד 1827", "ניאפס"), ("1838", "דאגר"), ("1969", "חיישן CCD")]
    W, y = 690, 92
    s = line(20, y, 670, y, INK, 3)
    step = 560 / (len(ev) - 1)
    for i, (yr, txt) in enumerate(ev):
        x = 610 - i * step
        up = i % 2 == 0
        s += f'<circle cx="{x:.1f}" cy="{y}" r="6" fill="{PINK if i in (2, 6, 8) else YEL}" stroke="{INK}" stroke-width="2"/>'
        s += line(x, y + (-8 if up else 8), x, y + (-24 if up else 24), INK, 1.2)
        ty = y - 50 if up else y + 42
        s += t(x, ty, yr, 10.5, weight=800, fill=BLUE) + t(x, ty + 15, txt, 10)
    return svg(W, 172, s, "ציר הזמן של מצלמת החריר")


def f12_blur():
    W, x0, y0, w, h = 680, 70, 40, 560, 160
    pts = lambda f: " ".join(f"{x0 + i * 7:.1f},{y0 + h - min(h, f(i)):.1f}" for i in range(1, 81))
    geo, dif = (lambda i: i * 1.6), (lambda i: 1500 / i)
    s = line(x0, y0 + h, x0 + w, y0 + h, INK, 2) + line(x0, y0, x0, y0 + h, INK, 2)
    s += f'<polyline points="{pts(geo)}" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-dasharray="7 4"/>'
    s += f'<polyline points="{pts(dif)}" fill="none" stroke="{PINK}" stroke-width="2.5" stroke-dasharray="7 4"/>'
    s += f'<polyline points="{pts(lambda i: geo(i) + dif(i))}" fill="none" stroke="{INK}" stroke-width="3.5"/>'
    bx = x0 + (1500 / 1.6) ** 0.5 * 7
    s += line(bx, y0 + 8, bx, y0 + h, YEL, 6) + t(bx, y0 - 2, "הכי חד", 13, weight=800)
    s += t(x0 + w, y0 + h + 22, "חור גדול יותר ←", 12, anchor="end", weight=700) + t(x0 + 6, y0 - 12, "כמה מטושטש", 12, anchor="start", weight=700)
    s += t(x0 + 470, y0 + 40, "צל החור: גדל עם החור", 12, weight=700, fill=BLUE)
    s += t(x0 + 230, y0 + 75, "עקיפה: גדלה כשהחור קטן", 12, weight=700, fill=PINK)
    return svg(W, 228, s, "החור הטוב ביותר")


def f12_eclipse():
    W = 680
    s = f'<circle cx="575" cy="48" r="30" fill="{YEL}" stroke="{INK}" stroke-width="2"/><circle cx="594" cy="38" r="27" fill="#fff" stroke="none"/>'
    s += t(575, 100, "השמש בליקוי חלקי", 12.5, weight=800)
    s += f'<path d="M40 70 q 120 -50 260 0 q 110 -45 200 10" fill="none" stroke="#3d8f4b" stroke-width="22" stroke-linecap="round" stroke-dasharray="30 9"/>'
    s += t(270, 24, "פתחים קטנים בין העלים", 12.5, weight=800, fill="#3d8f4b")
    for x in (120, 280, 440):
        s += line(560, 60, x, 196, "#e0b000", 1, 'stroke-dasharray="4 4"')
    s += line(30, 214, 650, 214, INK, 2)
    for x in (110, 200, 290, 380, 470):
        s += f'<circle cx="{x}" cy="198" r="13" fill="{YEL}" stroke="{INK}" stroke-width="1.2"/><circle cx="{x - 8}" cy="{205}" r="12" fill="#fff"/>'
    s += t(290, 244, "על הקרקע: הרבה ליקויים קטנים, הפוכים", 13, weight=800, fill=PINK)
    return svg(W, 256, s, "ליקוי חמה מתחת לעץ")


def f12_kit():
    W = 680
    s = t(660, 22, "לכל קבוצה", 16, anchor="end", weight=800, font=HEAD)
    for i in range(7):
        x = 612 - i * 16
        s += rect(x, 40 + i * 3, 48, 68, "#fff", INK, 1.8)
    s += t(560, 150, "דפי תלמידים 1-7", 13, weight=800) + t(560, 168, "A4 רגיל", 12)
    s += f'<polygon points="330,70 350,52 450,52 430,70" fill="#8a6d4b" stroke="{INK}" stroke-width="1.8"/>'
    s += rect(330, 70, 100, 44, "#a88660", INK, 1.8) + f'<polygon points="430,70 450,52 450,96 430,114" fill="#7a5f40" stroke="{INK}" stroke-width="1.8"/>'
    s += rect(438, 76, 6, 6, "#c9cdd2", INK, 1)
    s += t(390, 150, "קופסת נעליים", 13, weight=800) + t(390, 168, "התלמידים מביאים", 12)
    env = lambda x, y, col: rect(x, y, 100, 66, col, INK, 2) + f'<path d="M{x} {y} L{x + 50} {y + 36} L{x + 100} {y}" fill="none" stroke="{INK}" stroke-width="2"/>'
    s += env(190, 45, YEL) + t(240, 140, "מעטפה 2: אצלכם", 13, weight=800, fill=PINK) + t(240, 158, "דף 8, נייר הצילום", 11.5) + t(240, 174, "ניתנת עם המילה", 11.5)
    s += env(40, 45, YEL) + t(90, 140, "מעטפה 3: אצלכם", 13, weight=800, fill=PINK) + t(90, 158, "דף 9, הסוף", 11.5) + t(90, 174, "ניתנת עם ויטרינה ושם", 11.5)
    s += t(660, 205, "ציוד: בריסטול שחור, נייר כסף, נייר פרגמנט, יריעה כהה, סלוטייפ, סיכה, מספריים, סרגל. אצלכם: מנורה", 12, anchor="end")
    return svg(W, 215, s, "מה מכינים לכל קבוצה")


def f12_lesson():
    W = 680
    parts = [("פתיחה", 2, "#ddd"), ("1 · בונים", 15, LBLUE), ("2 · קווים", 12, YEL), ("3 · כמה רחוק", 18, LBLUE),
             ("4 · מי", 8, YEL), ("סיכום", 5, "#ddd")]
    total = sum(p[1] for p in parts)
    sc = 640 / total
    x = 660
    s = t(660, 22, f"שיעור של כ-{total} דקות (זמנים ממוצעים)", 14, anchor="end", weight=800)
    for i, (name, m, col) in enumerate(parts):
        w = m * sc
        s += rect(x - w, 40, w, 46, col, INK, 2)
        if m > 5:
            s += t(x - w / 2, 60, name, 12, weight=800) + t(x - w / 2, 78, f"{m} דק׳", 11)
        else:
            s += t(x - w / 2, 106, name, 10.5)
        if i in (1, 3):
            s += t(x - w + 8, 124, "▲", 12, fill=BLUE, rtl=False)
        if i in (2, 4):
            s += line(x - w, 30, x - w, 96, PINK, 4)
            s += t(x - w, 146 if i == 2 else 166, "המילה + מעטפה 2" if i == 2 else "ויטרינה ושם + מעטפה 3", 12, weight=800, fill=PINK)
        x -= w
    s += t(660, 146, "▲ הסבר קצר לכל הכיתה", 11.5, anchor="end", fill=BLUE)
    return svg(W, 178, s, "מהלך השיעור")


FIGS.update({
    "12-chain": f12_chain, "12-straight": f12_straight, "12-turn": f12_turn, "12-rotate": f12_rotate,
    "12-similar": f12_similar, "12-holesize": f12_holesize, "12-blur": f12_blur, "12-eye": f12_eye,
    "12-timeline": f12_timeline, "12-eclipse": f12_eclipse, "12-kit": f12_kit, "12-lesson": f12_lesson,
})


NO_SCALE = {"01-chain", "01-wheel", "01-bit", "01-scope"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    global SCALE
    for name, fn in FIGS.items():
        SCALE = 1.0 if name in NO_SCALE else 1.18
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(FIGS)} figures in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
