"""Slide kit for storytelling pitch decks (13.333 x 7.5 in, 16:9), Invariant-SOO / CounterTrace style.

    import sys; sys.path.insert(0, "<this folder>")
    from pitch_kit import *
    D = Deck(n_slides=9, footer="Project · Sprint (Mon YYYY) · Track N")
    s = D.title_slide(...);  s = D.content(2, "01 · The setup & the twist", "One-line claim as the title")
    D.pic(s, "panel.png", 0.45, 1.2, w=8.55);  D.stat(s, ...);  D.qr_card(s, ...)
    D.save_and_verify("Deck.pptx")   # renders PNGs + PDF with LibreOffice and decode-checks every QR

Layout grid: margins 0.45 in; content area x 0.45..12.88, y 1.15..7.0; footer at y 7.14.
"""
import pathlib
import shutil

from deck_helpers import decode_qr, make_qr, render_to_pngs, text  # noqa: F401
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---- palette (one colour, one job) -------------------------------------------------------------------------------
NAVY, NAVY_CARD = RGBColor(0x0F, 0x17, 0x2A), RGBColor(0x1E, 0x29, 0x3B)      # dark slides / dark cards
PAGE, WHITE, INK = RGBColor(0xF8, 0xFA, 0xFC), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x0F, 0x17, 0x2A)
MUTED, LIGHT = RGBColor(0x47, 0x55, 0x69), RGBColor(0xCB, 0xD5, 0xE1)           # body on light / body on dark
BLUE, BLUE_LT = RGBColor(0x25, 0x63, 0xEB), RGBColor(0x93, 0xC5, 0xFD)          # accent = "ours / the new thing"
GREEN, RED, AMBER = RGBColor(0x05, 0x96, 0x69), RGBColor(0xDC, 0x26, 0x26), RGBColor(0xD9, 0x77, 0x06)  # holds / fails / caution
PURPLE, TEAL = RGBColor(0x6D, 0x28, 0xD9), RGBColor(0x0F, 0x76, 0x6E)            # extra categorical (actors, classes)
SOFT_BLUE, SOFT_GRN, SOFT_RED = RGBColor(0xEF, 0xF6, 0xFF), RGBColor(0xEC, 0xFD, 0xF5), RGBColor(0xFE, 0xF2, 0xF2)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)
POS_DARK, NEG_DARK = RGBColor(0x34, 0xD3, 0x99), RGBColor(0xF8, 0x71, 0x71)      # green / red numbers on navy
F, MONO = "Segoe UI", "Consolas"
SW, SH = 13.333, 7.5


class Deck:
    def __init__(self, n_slides, footer, qr_dir="_qr"):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(SW), Inches(SH)
        self.n, self.footer, self.qr_dir = n_slides, footer, pathlib.Path(qr_dir)
        self.qr, self.urls = {}, {}

    # ---- primitives ------------------------------------------------------------------------------------------
    def new(self, bg=PAGE):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = bg
        return s

    def box(self, s, x, y, w, h, fill=WHITE, line=None, lw=1.0, r=0.06, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
        sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        if fill is None:
            sp.fill.background()
        else:
            sp.fill.solid()
            sp.fill.fore_color.rgb = fill
        if line is None:
            sp.line.fill.background()
        else:
            sp.line.color.rgb = line
            sp.line.width = Pt(lw)
        sp.shadow.inherit = False
        try:
            sp.adjustments[0] = r
        except Exception:
            pass
        return sp

    def bar(self, s, x, y, w, h, col):
        return self.box(s, x, y, w, h, fill=col, shape=MSO_SHAPE.RECTANGLE)

    def pic(self, s, path, x, y, w=None, h=None):
        return s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)

    def text(self, s, *a, **k):
        k.setdefault("font", F)
        return text(s, *a, **k)

    def pill(self, s, x, y, w, label, fill, col=WHITE, size=10):
        self.box(s, x, y, w, 0.34, fill=fill, r=0.5)
        text(s, x, y + 0.02, w, 0.3, label, size=size, color=col, bold=True, font=F, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)

    # ---- slide shells ----------------------------------------------------------------------------------------
    def content(self, n, kicker, title):
        """Light content slide: blue top rule, numbered kicker ('03 · Our solution'), claim title, footer, n / N."""
        s = self.new()
        self.bar(s, 0, 0, SW, 0.07, BLUE)
        text(s, 0.45, 0.24, 12, 0.3, kicker.upper(), size=10.5, color=BLUE, bold=True, font=F)
        text(s, 0.45, 0.46, 12.4, 0.6, title, size=25, color=INK, bold=True, font=F)
        text(s, 0.45, 7.14, 11, 0.25, self.footer, size=8, color=MUTED, font=F)
        text(s, 11.9, 7.14, 1.0, 0.25, f"{n} / {self.n}", size=8.5, color=MUTED, font=F, bold=True, align=PP_ALIGN.RIGHT)
        return s

    def title_slide(self, pills, title, hook, summary, author, credits, glance):
        """Navy title: pills, big title, hook question (light blue), summary box, author; right: 3 'at a glance'
        tiles as (big, colour, two-line label)."""
        s = self.new(NAVY)
        self.bar(s, 0, 0, 0.12, SH, BLUE)
        x = 0.75
        for i, p in enumerate(pills):
            w = 0.35 + 0.085 * len(p)
            self.pill(s, x, 0.75, w, p, BLUE if i == 0 else NAVY_CARD, WHITE if i == 0 else LIGHT)
            x += w + 0.15
        text(s, 0.75, 1.45, 8, 0.9, title, size=44, color=WHITE, bold=True, font=F)
        text(s, 0.75, 2.4, 8, 1.3, hook, size=27, color=BLUE_LT, bold=True, font=F, spacing=1.05)
        self.box(s, 0.75, 4.0, 7.6, 1.2, fill=NAVY_CARD, line=BLUE, lw=1.25, r=0.04)
        text(s, 1.0, 4.14, 7.1, 1.0, summary, size=13.5, color=WHITE, font=F, spacing=1.12, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 0.75, 6.05, 8, 0.35, author, size=13, color=WHITE, bold=True, font=F)
        text(s, 0.75, 6.45, 8, 0.3, credits, size=10, color=MUTED, font=F)
        for i, (big, col, lab) in enumerate(glance[:3]):
            y = 1.0 + i * 1.85
            self.box(s, 9.0, y, 3.75, 1.6, fill=NAVY_CARD, r=0.06)
            text(s, 9.25, y + 0.12, 3.3, 0.7, big, size=32, color=col, bold=True, font=F)
            text(s, 9.25, y + 0.85, 3.3, 0.7, lab, size=11, color=LIGHT, font=F, spacing=1.05)
        return s

    def thanks_slide(self, pill, lines, author, notice, qr_keys):
        """Navy closing slide: green bar, 'Thank you!', 1-2 takeaway sentences, up to 4 QR cards (key, head, sub)."""
        s = self.new(NAVY)
        self.bar(s, 0, 0, 0.12, SH, GREEN)
        self.pill(s, 0.75, 0.75, 0.35 + 0.085 * len(pill), pill, GREEN)
        text(s, 0.75, 1.5, 7.5, 1.0, "Thank you!", size=48, color=WHITE, bold=True, font=F)
        text(s, 0.75, 2.75, 7.4, 2.2, [[(ln, {})] for ln in lines], size=16, color=BLUE_LT, font=F, spacing=1.12,
             space_after=12)
        text(s, 0.75, 6.1, 7.5, 0.35, author, size=13, color=WHITE, bold=True, font=F)
        if notice:
            text(s, 0.75, 6.48, 7.5, 0.3, notice, size=7.5, color=MUTED, font=MONO)
        for i, (k, head, sub) in enumerate(qr_keys[:4]):
            x, y = 8.75 + (i % 2) * 2.15, 0.9 + (i // 2) * 3.0
            self.box(s, x, y, 2.0, 2.8, fill=WHITE, r=0.05)
            self.pic(s, self.qr[k], x + 0.2, y + 0.15, 1.6, 1.6)
            text(s, x, y + 1.85, 2.0, 0.3, head, size=11, color=INK, bold=True, font=F, align=PP_ALIGN.CENTER)
            text(s, x, y + 2.18, 2.0, 0.5, sub, size=8.5, color=MUTED, font=F, align=PP_ALIGN.CENTER)
        return s

    # ---- components ------------------------------------------------------------------------------------------
    def stat(self, s, x, y, w, h, big, head, sub, fill, bigc=WHITE, txtc=WHITE):
        """Solid coloured stat tile: big number (34 pt), bold label, one-line caption. Needs w >= 3.3 in for
        numbers like '0 / 1,750' to stay on one line."""
        self.box(s, x, y, w, h, fill=fill, r=0.05)
        text(s, x + 0.22, y + 0.12, w - 0.4, 0.75, big, size=34, color=bigc, bold=True, font=F)
        text(s, x + 0.22, y + 0.9, w - 0.4, 0.35, head, size=13, color=txtc, bold=True, font=F)
        text(s, x + 0.22, y + 1.24, w - 0.4, h - 1.3, sub, size=10, color=txtc, font=F, spacing=1.05)

    def numbered_card(self, s, x, y, w, h, n, head, body, col):
        """White card, coloured left edge, numbered circle, title and body (solution steps, takeaways)."""
        self.box(s, x, y, w, h, fill=WHITE, line=BORDER)
        self.bar(s, x, y, 0.07, h, col)
        self.box(s, x + 0.22, y + 0.2, 0.42, 0.42, fill=col, r=0.5, shape=MSO_SHAPE.OVAL)
        text(s, x + 0.22, y + 0.22, 0.42, 0.38, str(n), size=13, color=WHITE, bold=True, font=F, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 0.75, y + 0.22, w - 0.9, 0.4, head, size=13.5, color=INK, bold=True, font=F)
        text(s, x + 0.22, y + 0.75, w - 0.4, h - 0.8, body, size=10.5, color=MUTED, font=F, spacing=1.08)

    def add_qr(self, key, url):
        self.qr[key] = make_qr(url, self.qr_dir / f"{key}.png")
        self.urls[key] = url
        return self.qr[key]

    def qr_card(self, s, x, y, w, h, key, head, sub, dark=False):
        """QR on the left, title + 2-line description on the right (prior work, benchmark, repo). h 0.9-1.6 in."""
        self.box(s, x, y, w, h, fill=NAVY_CARD if dark else WHITE, line=None if dark else BORDER)
        q = h - 0.2
        self.pic(s, self.qr[key], x + 0.1, y + 0.1, q, q)
        text(s, x + q + 0.25, y + 0.14, w - q - 0.35, 0.32, head, size=11.5, color=WHITE if dark else INK, bold=True, font=F)
        text(s, x + q + 0.25, y + 0.46, w - q - 0.35, h - 0.5, sub, size=9, color=LIGHT if dark else MUTED, font=F,
             spacing=1.05)

    def browser(self, s, path, x, y, w, url, cap=None):
        """Real screenshot in a browser frame (traffic lights + address bar). Returns the bottom y."""
        from PIL import Image
        iw, ih = Image.open(path).size
        h = w * ih / iw
        self.box(s, x, y, w, h + 0.32, fill=WHITE, line=BORDER, r=0.03)
        self.bar(s, x, y, w, 0.3, RGBColor(0xE9, 0xEE, 0xF3))
        for i, c in enumerate((RGBColor(0xF8, 0x71, 0x71), RGBColor(0xFB, 0xBF, 0x24), RGBColor(0x34, 0xD3, 0x99))):
            self.box(s, x + 0.12 + i * 0.17, y + 0.1, 0.1, 0.1, fill=c, r=0.5, shape=MSO_SHAPE.OVAL)
        self.box(s, x + 0.7, y + 0.06, w - 0.85, 0.19, fill=WHITE, r=0.5)
        text(s, x + 0.82, y + 0.065, w - 1.0, 0.18, url, size=7.5, color=MUTED, font=MONO)
        self.pic(s, path, x, y + 0.3, w, h)
        if cap:
            text(s, x, y + h + 0.38, w, 0.3, cap, size=9.5, color=MUTED, font=F)
        return y + h + 0.32

    def log_card(self, s, x, y, w, h, head, sub, rows, note=None):
        """Dark terminal card with a REAL log excerpt. rows = [(time_str, label, hot_bool)]."""
        self.box(s, x, y, w, h, fill=NAVY, r=0.04)
        text(s, x + 0.2, y + 0.12, w - 0.4, 0.3, head.upper(), size=9.5, color=BLUE_LT, bold=True, font=F)
        text(s, x + 0.2, y + 0.38, w - 0.4, 0.3, sub, size=8.5, color=LIGHT, font=F)
        lines = [[(f"{t}  ", {"color": LIGHT}), (lab, {"color": RGBColor(0xFC, 0xA5, 0xA5) if hot else WHITE, "bold": hot})]
                 for t, lab, hot in rows]
        text(s, x + 0.2, y + 0.75, w - 0.4, h - 1.2, lines, size=10, font=MONO, spacing=1.12)
        if note:
            text(s, x + 0.2, y + h - 0.45, w - 0.4, 0.4, note, size=8.5, color=LIGHT, font=F)

    def table(self, s, x, y, cols, rows, colours=None, row_h=0.46, mono_from=1):
        """cols = [(header, width)], rows = [[cell,...]], colours = {(r, c): RGBColor} for good/bad cells."""
        W = sum(w for _, w in cols)
        self.box(s, x, y, W, 0.42, fill=NAVY, r=0.0, shape=MSO_SHAPE.RECTANGLE)
        cx = x
        for name, w in cols:
            text(s, cx + 0.12, y + 0.07, w - 0.2, 0.3, name, size=10.5, color=WHITE, bold=True, font=F)
            cx += w
        for r, row in enumerate(rows):
            ry = y + 0.42 + r * row_h
            self.box(s, x, ry, W, row_h, fill=SOFT_BLUE if r % 2 else WHITE, line=BORDER, lw=0.5, r=0.0,
                     shape=MSO_SHAPE.RECTANGLE)
            cx = x
            for c, v in enumerate(row):
                col = (colours or {}).get((r, c), INK)
                text(s, cx + 0.12, ry + 0.1, cols[c][1] - 0.2, 0.3, v, size=11.5, color=col,
                     bold=c == 0 or col == GREEN, font=MONO if c >= mono_from else F)
                cx += cols[c][1]
        return y + 0.42 + len(rows) * row_h

    # ---- output ----------------------------------------------------------------------------------------------
    def save_and_verify(self, pptx_path, render_dir=None, dpi=150):
        pptx_path = pathlib.Path(pptx_path)
        assert len(self.prs.slides) == self.n, (len(self.prs.slides), self.n)
        self.prs.save(pptx_path)
        rd = pathlib.Path(render_dir or pptx_path.parent / "_render")
        pngs = render_to_pngs(pptx_path, rd, dpi=dpi)
        shutil.copy(rd / (pptx_path.stem + ".pdf"), pptx_path.with_suffix(".pdf"))
        for k, u in self.urls.items():
            assert decode_qr(self.qr[k]) == u, f"QR {k} does not decode to {u}"
        print(f"slides {len(pngs)}  qr ok {len(self.urls)}  -> {pptx_path}")
        return pngs


def contact_sheets(pngs, out_dir, per=4):
    """2x2 sheets of rendered slides, to READ every slide (the render is the only truth)."""
    from PIL import Image
    out = []
    for g in range(0, len(pngs), per):
        ims = [Image.open(p) for p in pngs[g:g + per]]
        w, h = ims[0].size
        sheet = Image.new("RGB", (w * 2, h * 2), "white")
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % 2) * w, (k // 2) * h))
        p = pathlib.Path(out_dir) / f"sheet_{g // per + 1}.png"
        sheet.save(p)
        out.append(p)
    return out
