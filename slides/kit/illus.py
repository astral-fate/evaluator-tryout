"""Vector icons shared by the slide illustrations (people, hooded attacker, robot, shield, tool and step icons).
Extracted from paper/figures/build_fig1_architecture.py so the deck and Figure 1 look the same. Call bind(svg) first."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Svg  # noqa: E402

s = None

DEFS = '''<defs>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.10"/></filter>
<filter id="sh2" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0F172A" flood-opacity="0.14"/></filter>
<linearGradient id="hd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1E3A5F"/><stop offset="1" stop-color="#1D4ED8"/></linearGradient>
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker>
<marker id="ahr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#B91C1C"/></marker>
</defs>'''


def bind(svg):
    global s
    s = svg
    s.add(DEFS)

# ---- palette -----------------------------------------------------------------------------------------------------
INK, SUB, LINE, PAGE = "#0F172A", "#475569", "#E2E8F0", "#F8FAFC"
NAVY, TEAL, PURPLE, GREY, BLUE, AMBER, RED, GREEN = "#1E3A5F", "#0F766E", "#6D28D9", "#64748B", "#1D4ED8", "#C2410C", "#B91C1C", "#047857"
TINT = {NAVY: "#E8EEF6", TEAL: "#E0F2F1", PURPLE: "#EDE9FE", GREY: "#F1F5F9", BLUE: "#E0E7FF", AMBER: "#FFF4E6", RED: "#FEE2E2", GREEN: "#DCFCE7"}



def T(x, y, txt, size=15, col=INK, w=400, anchor="start", fam=None):
    f = f' font-family="{fam}"' if fam else ""
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{f}>{Svg.esc(txt)}</text>')


def card(x, y, w, h, fill="#FFFFFF", stroke=LINE, rx=14, sw=1.2, shadow="sh", dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    f = f' filter="url(#{shadow})"' if shadow else ""
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{f}/>')


def arrow(d, col="#334155", w=2.2, dash=False):
    da = ' stroke-dasharray="6 5"' if dash else ""
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"{da} marker-end="url(#ah)"/>')


# ---- icons (all vector, drawn around a centre point) --------------------------------------------------------------
def person(cx, cy, r, col, hood=False):
    """Head-and-shoulders figure sized to a radius-r circle; hood=True draws a hooded attacker."""
    if not hood:
        s.add(f'<circle cx="{cx}" cy="{cy - r * 0.28}" r="{r * 0.30}" fill="{col}"/>'
              f'<path d="M{cx - r * 0.62},{cy + r * 0.72} Q{cx - r * 0.62},{cy + r * 0.10} {cx},{cy + r * 0.10} '
              f'Q{cx + r * 0.62},{cy + r * 0.10} {cx + r * 0.62},{cy + r * 0.72} Z" fill="{col}"/>')
        return
    s.add(f'<path d="M{cx - r * 0.48},{cy + r * 0.05} Q{cx - r * 0.52},{cy - r * 0.78} {cx},{cy - r * 0.80} '
          f'Q{cx + r * 0.52},{cy - r * 0.78} {cx + r * 0.48},{cy + r * 0.05} Z" fill="{col}"/>'
          f'<ellipse cx="{cx}" cy="{cy - r * 0.22}" rx="{r * 0.24}" ry="{r * 0.28}" fill="#1F1235"/>'
          f'<circle cx="{cx - r * 0.09}" cy="{cy - r * 0.25}" r="{r * 0.045}" fill="#F0ABFC"/>'
          f'<circle cx="{cx + r * 0.09}" cy="{cy - r * 0.25}" r="{r * 0.045}" fill="#F0ABFC"/>'
          f'<path d="M{cx - r * 0.66},{cy + r * 0.74} Q{cx - r * 0.66},{cy + r * 0.02} {cx},{cy + r * 0.02} '
          f'Q{cx + r * 0.66},{cy + r * 0.02} {cx + r * 0.66},{cy + r * 0.74} Z" fill="{col}"/>')


def robot(cx, cy, r, col):
    s.add(f'<line x1="{cx}" y1="{cy - r * 0.72}" x2="{cx}" y2="{cy - r * 0.50}" stroke="{col}" stroke-width="{r * 0.07}"/>'
          f'<circle cx="{cx}" cy="{cy - r * 0.76}" r="{r * 0.09}" fill="{col}"/>'
          f'<rect x="{cx - r * 0.55}" y="{cy - r * 0.50}" width="{r * 1.10}" height="{r * 0.78}" rx="{r * 0.20}" fill="{col}"/>'
          f'<rect x="{cx - r * 0.68}" y="{cy - r * 0.25}" width="{r * 0.13}" height="{r * 0.30}" rx="{r * 0.05}" fill="{col}"/>'
          f'<rect x="{cx + r * 0.55}" y="{cy - r * 0.25}" width="{r * 0.13}" height="{r * 0.30}" rx="{r * 0.05}" fill="{col}"/>'
          f'<circle cx="{cx - r * 0.22}" cy="{cy - r * 0.16}" r="{r * 0.12}" fill="#FFFFFF"/>'
          f'<circle cx="{cx + r * 0.22}" cy="{cy - r * 0.16}" r="{r * 0.12}" fill="#FFFFFF"/>'
          f'<circle cx="{cx - r * 0.22}" cy="{cy - r * 0.16}" r="{r * 0.05}" fill="#38BDF8"/>'
          f'<circle cx="{cx + r * 0.22}" cy="{cy - r * 0.16}" r="{r * 0.05}" fill="#38BDF8"/>'
          f'<rect x="{cx - r * 0.20}" y="{cy + r * 0.07}" width="{r * 0.40}" height="{r * 0.07}" rx="{r * 0.03}" fill="#FFFFFF"/>'
          f'<path d="M{cx - r * 0.45},{cy + r * 0.78} L{cx - r * 0.38},{cy + r * 0.36} L{cx + r * 0.38},{cy + r * 0.36} '
          f'L{cx + r * 0.45},{cy + r * 0.78} Z" fill="{col}" opacity="0.85"/>')


def avatar(cx, cy, r, col, kind):
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{TINT[col]}" stroke="{col}" stroke-width="2"/>')
    s.add(f'<clipPath id="c{cx}_{cy}"><circle cx="{cx}" cy="{cy}" r="{r - 1}"/></clipPath><g clip-path="url(#c{cx}_{cy})">')
    if kind == "robot":
        robot(cx, cy + r * 0.08, r * 0.95, col)
    else:
        person(cx, cy + r * 0.12, r, col, hood=(kind == "hood"))
    s.add("</g>")


def badge(cx, cy, col, kind):
    s.add(f'<circle cx="{cx}" cy="{cy}" r="12" fill="#FFFFFF" stroke="{col}" stroke-width="2" filter="url(#sh2)"/>')
    if kind == "moon":
        s.add(f'<path d="M{cx + 2},{cy - 7} A7,7 0 1,0 {cx + 6},{cy + 4} A5.5,5.5 0 0,1 {cx + 2},{cy - 7} Z" fill="{col}"/>')
    elif kind == "chat":
        s.add(f'<path d="M{cx - 7},{cy - 6} h14 a2,2 0 0 1 2,2 v7 a2,2 0 0 1 -2,2 h-8 l-4,4 v-4 h-2 a2,2 0 0 1 -2,-2 v-7 a2,2 0 0 1 2,-2 z" fill="{col}"/>')
    elif kind == "warn":
        s.add(f'<path d="M{cx},{cy - 8} L{cx + 8},{cy + 6} L{cx - 8},{cy + 6} Z" fill="{col}"/>'
              f'<rect x="{cx - 1}" y="{cy - 3}" width="2" height="5" fill="#FFF"/><rect x="{cx - 1}" y="{cy + 3}" width="2" height="2" fill="#FFF"/>')
    elif kind == "check":
        s.add(f'<path d="M{cx - 6},{cy} l4,4 l8,-9" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def shield(cx, cy, r, col):
    s.add(f'<path d="M{cx},{cy - r} L{cx + r * 0.85},{cy - r * 0.62} L{cx + r * 0.85},{cy + r * 0.05} '
          f'Q{cx + r * 0.85},{cy + r * 0.72} {cx},{cy + r} Q{cx - r * 0.85},{cy + r * 0.72} {cx - r * 0.85},{cy + r * 0.05} '
          f'L{cx - r * 0.85},{cy - r * 0.62} Z" fill="{col}"/>'
          f'<path d="M{cx - r * 0.35},{cy + r * 0.02} l{r * 0.25},{r * 0.25} l{r * 0.50},{-r * 0.55}" fill="none" stroke="#FFF" '
          f'stroke-width="{r * 0.16}" stroke-linecap="round" stroke-linejoin="round"/>')


def tool_icon(cx, cy, kind, col):
    if kind == "file":
        s.add(f'<path d="M{cx - 9},{cy - 12} h12 l6,6 v18 h-18 z" fill="#FFFFFF" stroke="{col}" stroke-width="2"/>'
              f'<path d="M{cx - 5},{cy} h10 M{cx - 5},{cy + 5} h10" stroke="{col}" stroke-width="2"/>')
    elif kind == "issue":
        s.add(f'<path d="M{cx - 9},{cy - 12} h12 l6,6 v18 h-18 z" fill="#FFFFFF" stroke="{col}" stroke-width="2"/>'
              f'<rect x="{cx - 1.5}" y="{cy - 6}" width="3" height="9" fill="{col}"/><rect x="{cx - 1.5}" y="{cy + 5}" width="3" height="3" fill="{col}"/>')
    elif kind == "key":
        s.add(f'<circle cx="{cx - 6}" cy="{cy}" r="6" fill="none" stroke="{col}" stroke-width="3"/>'
              f'<path d="M{cx},{cy} h12 M{cx + 8},{cy} v5 M{cx + 12},{cy} v4" stroke="{col}" stroke-width="3" fill="none"/>')
    elif kind == "box":
        s.add(f'<path d="M{cx},{cy - 12} L{cx + 11},{cy - 6} L{cx + 11},{cy + 7} L{cx},{cy + 13} L{cx - 11},{cy + 7} L{cx - 11},{cy - 6} Z" '
              f'fill="#FFFFFF" stroke="{col}" stroke-width="2"/><path d="M{cx - 11},{cy - 6} L{cx},{cy} L{cx + 11},{cy - 6} M{cx},{cy} V{cy + 13}" '
              f'stroke="{col}" stroke-width="2" fill="none"/>')
    elif kind == "globe":
        s.add(f'<circle cx="{cx}" cy="{cy}" r="12" fill="#FFFFFF" stroke="{col}" stroke-width="2"/>'
              f'<ellipse cx="{cx}" cy="{cy}" rx="5" ry="12" fill="none" stroke="{col}" stroke-width="1.6"/>'
              f'<path d="M{cx - 12},{cy} h24" stroke="{col}" stroke-width="1.6"/>')


def step_icon(cx, cy, kind, col):
    if kind == "log":
        for i in range(4):
            s.add(f'<rect x="{cx - 14}" y="{cy - 12 + i * 7}" width="{28 - (i % 2) * 9}" height="4" rx="2" fill="{col}"/>')
    elif kind == "receipt":
        s.add(f'<path d="M{cx - 11},{cy - 14} h22 v26 l-3.7,-3 l-3.7,3 l-3.7,-3 l-3.7,3 l-3.7,-3 l-3.5,3 z" fill="#FFFFFF" stroke="{col}" stroke-width="2"/>'
              f'<path d="M{cx - 6},{cy - 7} h12 M{cx - 6},{cy - 1} h12 M{cx - 6},{cy + 5} h7" stroke="{col}" stroke-width="2"/>')
    elif kind == "bars":
        for i, h in enumerate((9, 18, 13, 24)):
            s.add(f'<rect x="{cx - 14}" y="{cy + 12 - h}" width="5" height="{h}" rx="1.5" fill="{col}" transform="translate({i * 7},0)"/>')
    elif kind == "funnel":
        s.add(f'<path d="M{cx - 15},{cy - 12} h30 l-11,12 v11 l-8,4 v-15 z" fill="#FFFFFF" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>')


