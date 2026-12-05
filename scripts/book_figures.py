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
    cards = [("7 ביטים", "תקן ישראלי, כמו בחדר", "96"), ("8 ביטים", "Windows-1255", "224"),
             ("היום", "Unicode", "U+05D0")]
    for k, (h, name, v) in enumerate(cards):
        x = 470 - k * 225
        s += rect(x, 120, 200, 100, PAPER if k != 0 else YEL, INK, 2.5)
        s += t(x + 100, 142, h, 13, weight=800)
        s += t(x + 100, 162, name, 12, fill="#555", rtl=(k == 0))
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
    ev = [("50 לפנה״ס", "קיסר", "הזזה של 3"), ("המאה ה-9", "אל־כנדי", "ניתוח תדירות"), ("1844", "מורס", "טלגרף, טורי"),
          ("1939-45", "אניגמה", "גלגלים מסתובבים"), ("1948", "שנון", "מידע ורעש"), ("1950", "המינג", "תיקון שגיאות"),
          ("1963", "ASCII", "טבלה משותפת"), ("1991", "Unicode", "כל השפות")]
    y = 95
    s = line(20, y, 660, y, INK, 4)
    for i, (d, h, sub) in enumerate(ev):
        x = 635 - i * 82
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


FIGS = {
    "01-chain": f_chain, "01-bit": f_bit, "01-noise": f_noise, "01-guards": f_guards,
    "01-serial": f_serial_parallel, "01-tape": f_tape, "01-parity": f_parity, "01-grid": f_grid2d,
    "01-cases": f_cases, "01-stencil": f_stencil, "01-doubling": f_doubling, "01-codes": f_codes,
    "01-mojibake": f_mojibake, "01-wheel": f_wheel, "01-mod": f_mod, "01-timeline": f_timeline,
    "01-kit": f_kit, "01-lesson": f_lesson,
}


NO_SCALE = {"01-chain", "01-wheel", "01-bit"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    global SCALE
    for name, fn in FIGS.items():
        SCALE = 1.0 if name in NO_SCALE else 1.18
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(FIGS)} figures in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
