"""Illustrated panels for the Evaluator Tryout pitch deck (vector SVG -> PNG).

    python src/figures/build_visuals.py   -> figures/vis_{story,discovery,arch,results,calib}.{svg,png}

Every number is read from data/ and results/; the trust timeline on vis_story is schematic and labelled so.
"""
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIG = os.path.join(ROOT, "figures")
sys.path.insert(0, os.path.join(ROOT, "slides", "kit"))
import illus as I  # noqa: E402
from illus import AMBER, BLUE, GREEN, GREY, INK, LINE, NAVY, PAGE, PURPLE, RED, SUB, TEAL, TINT, Svg  # noqa: E402

MONO = "Consolas, 'Cascadia Mono', monospace"
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))  # noqa: E731
POOL = J("data/pool_train.json") + J("data/test_items.json")
SC = J("results/summary.json")
S = SC["pool"]
HC = SC["llm_high_conf"]["complete"]
REC = J("results/e4_recalibration/llm_recal_pool.json")
N = len(POOL)
RATE_F = sum(x["outcomes"]["funded"] for x in POOL) / N
RATE_C = sum(x["outcomes"]["complete"] for x in POOL) / N
assert N == 189 and round(S["llm_recalibrated"]["brier"], 3) == 0.175
LR = S["llm_recalibrated"]
T, card, arrow = I.T, I.card, I.arrow


def header_bar(x, y, w, h, col, title, sub):
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{col}"/><rect x="{x}" y="{y + h - 16}" width="{w}" height="16" fill="{col}"/>')
    T(x + 24, y + 40, title, 25, "#FFFFFF", 700)
    T(x + w - 24, y + 40, sub, 17, "#E2E8F0", 400, "end")


def tile(x, y, w, h, big, l1, l2, col):
    card(x, y, w, h, fill=TINT[col], stroke=col, sw=2, shadow=None)
    T(x + 18, y + 52, big, 38, col, 800)
    T(x + 18, y + 86, l1, 16, INK, 600)
    T(x + 18, y + 108, l2, 16, INK, 600)


# =====================================================================================================================
# 1 · the story: people who want to help, a funder who cannot yet trust them
# =====================================================================================================================
W, H = 1500, 640
s = Svg(W, H, bg=PAGE)
I.bind(s)
people = [(TEAL, "Finance analyst", "8 years of buy-side diligence;", "never made a grant"),
          (NAVY, "Alignment researcher", "knows the field; has", "5 hours a week to give"),
          (GREY, "Career switcher", "finished an AI safety course;", "wants to help fund work")]
for i, (col, head, l1, l2) in enumerate(people):
    y = 20 + i * 205
    card(10, y, 450, 180)
    s.add(f'<rect x="10" y="{y}" width="8" height="180" rx="4" fill="{col}"/>')
    I.avatar(98, y + 90, 56, col, "person")
    I.badge(140, y + 132, col, "chat")
    T(180, y + 70, head, 25, col, 700)
    T(180, y + 106, l1, 18, SUB)
    T(180, y + 132, l2, 18, SUB)
    arrow(f"M460,{y + 90} C540,{y + 90} 540,320 600,320", col="#94A3B8", w=2.6)
# the funder
card(605, 190, 260, 260)
I.shield(735, 285, 62, NAVY)
T(735, 385, "AI safety funder", 22, INK, 700, "middle")
T(735, 413, "30–60 full-time", 17, SUB, 400, "middle")
T(735, 437, "grantmakers in the field", 17, SUB, 400, "middle")
arrow("M865,320 L905,320", w=3)
# today's only route to trust (schematic)
card(910, 40, 580, 560, fill="#FFFFFF", stroke=RED, sw=2.5)
s.add('<rect x="910" y="40" width="580" height="62" rx="14" fill="#B91C1C"/><rect x="910" y="80" width="580" height="22" fill="#B91C1C"/>')
T(935, 81, "TODAY: TRUST NEEDS A TRACK RECORD", 19, "#FFFFFF", 700)
rows = [("year 0", "review live applications", "10–15 h each, 5–8 a year"),
        ("+ 6–12 mo", "milestones resolve", "only then can calls be scored"),
        ("~ year 2", "first usable track record", "after the new money arrives")]
for k, (t, what, sub) in enumerate(rows):
    y = 128 + k * 92
    hot = k == 2
    card(935, y, 530, 76, fill="#FEF2F2" if hot else "#F8FAFC", stroke=RED if hot else LINE, shadow=None, sw=1.6 if hot else 1)
    T(955, y + 32, t, 16, SUB, 600, fam=MONO)
    T(1085, y + 32, what, 20, RED if hot else INK, 700)
    T(1085, y + 58, sub, 16, SUB)
T(1200, 470, "?", 78, RED, 800, "middle")
T(1200, 508, "Which of these people can judge?", 22, INK, 700, "middle")
T(1200, 538, "Nothing a funder can check says so,", 17, SUB, 400, "middle")
T(1200, 562, "so the money waits.", 17, SUB, 400, "middle")
T(1200, 588, "schematic, from contest-judge feedback on live scoring", 13, "#94A3B8", 400, "middle")
s.save(os.path.join(FIG, "vis_story.svg"))

# =====================================================================================================================
# 2 · the discovery: the answers already exist, and the text carries signal
# =====================================================================================================================
W, H = 1500, 560
s = Svg(W, H, bg=PAGE)
I.bind(s)
# --- panel 1: outcomes already known
card(10, 10, 725, 540)
header_bar(10, 10, 725, 62, NAVY, "1 · The answers already exist", "Manifund archive")
x0, x1 = 60, 690
d0, d1 = date(2023, 1, 1).toordinal(), date(2026, 12, 13).toordinal()
X = lambda d: x0 + (x1 - x0) * (date.fromisoformat(d).toordinal() - d0) / (d1 - d0)  # noqa: E731
s.add(f'<line x1="{x0}" y1="215" x2="{x1}" y2="215" stroke="{LINE}" stroke-width="3"/>')
for yr in (2023, 2024, 2025, 2026):
    xx = X(f"{yr}-01-01")
    s.add(f'<line x1="{xx:.0f}" y1="205" x2="{xx:.0f}" y2="225" stroke="#94A3B8" stroke-width="2"/>')
    T(xx, 250, str(yr), 15, SUB, 400, "middle")
import random  # noqa: E402
rj = random.Random(3)
for x in POOL:
    col = GREEN if x["outcomes"]["complete"] else (TEAL if x["outcomes"]["funded"] else "#94A3B8")
    s.add(f'<circle cx="{X(x["created_at"]):.1f}" cy="{150 + rj.uniform(-34, 34):.1f}" r="5" fill="{col}" opacity="0.85"/>')
cut = X("2025-06-01")
s.add(f'<rect x="{cut:.0f}" y="100" width="{x1 - cut:.0f}" height="125" fill="#EFF6FF"/>')
T((cut + x1) / 2, 128, "18+ months to resolve", 15, BLUE, 600, "middle")
T((cut + x1) / 2, 150, "outcomes now public", 15, BLUE, 600, "middle")
I.step_icon((cut + x1) / 2, 186, "funnel", BLUE)
T(60, 96, f"{N} AI safety & governance grants posted Jan 2023 – May 2025", 16, INK, 600)
for k, (col, lab) in enumerate([("#94A3B8", "not funded"), (TEAL, "funded"), (GREEN, "funded and completed")]):
    s.add(f'<circle cx="{70 + k * 180}" cy="285" r="6" fill="{col}"/>')
    T(84 + k * 180, 291, lab, 15, SUB)
T(40, 352, "Rule: hide the outcome, ask for a forecast, score it now", 19, NAVY, 700)
tile(40, 380, 210, 150, f"{N}", "resolved", "proposals", GREEN)
tile(268, 380, 210, 150, f"{RATE_F:.0%}", "reached minimum", "funding", TEAL)
tile(496, 380, 210, 150, f"{RATE_C:.0%}", "marked complete", "(proxy, not impact)", AMBER)
# --- panel 2: signal yes, confidence no
card(765, 10, 725, 540)
header_bar(765, 10, 725, 62, PURPLE, "2 · Signal yes, confidence no", "LLM reading every proposal")
I.avatar(840, 180, 52, PURPLE, "robot")
T(840, 258, "Qwen 3.8 27B", 15, SUB, 600, "middle")
T(915, 128, f"On the {HC['n']} proposals it gave ≥ 70% to finish:", 17, INK, 600)
bw = 420
for k, (lab, v, col) in enumerate([("it said", HC["mean_forecast"], PURPLE), ("it happened", HC["observed"], RED)]):
    y = 152 + k * 56
    T(915, y + 26, lab, 16, SUB)
    s.add(f'<rect x="1020" y="{y + 6}" width="{bw}" height="28" rx="6" fill="#F1F5F9"/>')
    s.add(f'<rect x="1020" y="{y + 6}" width="{bw * v * 0.92:.0f}" height="28" rx="6" fill="{col}"/>')
    T(1020 + bw * v * 0.92 + 10 if v < 0.8 else 1020 + bw * v * 0.92 - 10, y + 27, f"{v:.0%}", 18, INK if v < 0.8 else "#FFFFFF", 800,
      "start" if v < 0.8 else "end")
T(795, 352, "Rule: ranking is easy, honest probabilities are the skill", 19, PURPLE, 700)
tile(795, 380, 210, 150, f"{S['llm']['auc']['funded']:.2f}", "AUC: ranks funded", "above unfunded", GREEN)
tile(1023, 380, 210, 150, f"{S['llm']['brier']:.3f}", "raw Brier: same as", f"base rate {S['base_rate']['brier']:.3f}", RED)
tile(1251, 380, 210, 150, f"{S['word_count']['auc']['funded']:.2f}", "AUC of proposal", "length: no signal", AMBER)
s.save(os.path.join(FIG, "vis_discovery.svg"))

# =====================================================================================================================
# 3 · the solution as a flow
# =====================================================================================================================
W, H = 1500, 600
s = Svg(W, H, bg=PAGE)
I.bind(s)
T(20, 40, "One sitting: read, forecast, get scored against outcomes that already happened", 24, INK, 700)
steps = [("log", NAVY, "Past proposals", ["189 resolved", "Manifund grants"]),
         ("funnel", NAVY, "Outcome hidden", ["funding and", "completion masked"]),
         ("person", TEAL, "Candidate reads", ["the proposal", "as it was posted"]),
         ("bars", TEAL, "Two forecasts", ["funded?", "completed?"]),
         ("receipt", BLUE, "Brier score", ["vs 4 baselines", "on the same items"]),
         ("shield", BLUE, "Calibration card", ["a file a funder", "can compare"])]
cw, gap = 215, 30
for k, (ic, col, head, sub) in enumerate(steps):
    x = 20 + k * (cw + gap)
    card(x, 80, cw, 230)
    s.add(f'<rect x="{x}" y="80" width="{cw}" height="8" rx="4" fill="{col}"/>')
    cx = x + cw / 2
    s.add(f'<circle cx="{cx}" cy="150" r="40" fill="{TINT[col]}"/>')
    if ic == "person":
        I.person(cx, 152, 40, col)
    elif ic == "shield":
        I.shield(cx, 150, 26, col)
    else:
        s.add(f'<g transform="translate({cx},150) scale(1.5) translate({-cx},-150)">')
        I.step_icon(cx, 150, ic, col)
        s.add("</g>")
    T(cx, 228, head, 20, INK, 700, "middle")
    T(cx, 260, sub[0], 16, SUB, 400, "middle")
    T(cx, 284, sub[1], 16, SUB, 400, "middle")
    if k < len(steps) - 1:
        arrow(f"M{x + cw + 3},195 L{x + cw + gap - 3},195", w=3)
# baselines strip
card(20, 345, 1460, 120, fill="#FFFFFF")
T(44, 382, "The four bars a candidate is scored against (Brier on all 189 proposals, lower is better)", 17, INK, 700)
bl = [("Historical base rate", S["base_rate"]["brier"], GREY), ("Proposal length model", S["word_count"]["brier"], GREY),
      ("LLM, raw", S["llm"]["brier"], PURPLE), ("LLM, recalibrated = the bar", LR["brier"], BLUE)]
for k, (lab, v, col) in enumerate(bl):
    x = 44 + k * 360
    s.add(f'<rect x="{x}" y="400" width="340" height="46" rx="23" fill="{TINT[col]}" stroke="{col}" stroke-width="{2.5 if col == BLUE else 1.5}"/>')
    T(x + 22, 430, lab, 16, INK, 600)
    T(x + 318, 430, f"{v:.3f}", 18, col, 800, "end")
card(20, 495, 1460, 80, fill="#FFFFFF", dash=True, shadow=None)
I.tool_icon(64, 535, "key", AMBER)
T(100, 530, "Real screening swaps in a funder's own past applications: private, so answers cannot be looked up.", 18, INK, 600)
T(100, 556, "Same page, same scoring; only the item file changes (format in src/data/build_items.py).", 16, SUB)
s.save(os.path.join(FIG, "vis_arch.svg"))

# =====================================================================================================================
# 4 · results: Brier with 95% intervals on all 189
# =====================================================================================================================
W, H = 1500, 520
s = Svg(W, H, bg="#FFFFFF")
I.bind(s)
T(30, 44, f"Brier score on all {N} resolved proposals, out of sample (lower is better; bars show 95% bootstrap intervals)", 19, INK, 700)
rows = [("Historical base rate", "base_rate", GREY), ("Proposal length model", "word_count", GREY),
        ("LLM, raw forecasts", "llm", PURPLE), ("LLM, recalibrated", "llm_recalibrated", BLUE)]
lo, hi, xa, xb = 0.13, 0.25, 380, 1440
XX = lambda v: xa + (xb - xa) * (v - lo) / (hi - lo)  # noqa: E731
for v in (0.14, 0.16, 0.18, 0.20, 0.22, 0.24):
    s.add(f'<line x1="{XX(v):.0f}" y1="80" x2="{XX(v):.0f}" y2="430" stroke="#E2E8F0" stroke-dasharray="3 4"/>')
    T(XX(v), 460, f"{v:.2f}", 15, SUB, 400, "middle")
bx = XX(S["base_rate"]["brier"])
s.add(f'<line x1="{bx:.0f}" y1="80" x2="{bx:.0f}" y2="430" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 5"/>')
T(bx + 8, 96, "base rate", 14, SUB, 600)
for k, (lab, key, col) in enumerate(rows):
    y = 130 + k * 82
    v, (c0, c1) = S[key]["brier"], S[key]["ci95"]
    T(30, y + 8, lab, 20, INK, 700 if key == "llm_recalibrated" else 600)
    s.add(f'<line x1="{XX(c0):.0f}" y1="{y}" x2="{XX(c1):.0f}" y2="{y}" stroke="{col}" stroke-width="6" stroke-linecap="round" opacity="0.35"/>')
    s.add(f'<circle cx="{XX(v):.0f}" cy="{y}" r="12" fill="{col}"/>')
    T(XX(c1) + 18, y + 7, f"{v:.3f}", 19, col, 800)
T(30, 500, "Base-rate, length and recalibration models fitted with 10-fold cross-validation; LLM = Qwen 3.8 27B via the Adaption API, temperature 0.", 14, SUB)
s.save(os.path.join(FIG, "vis_results.svg"))

# =====================================================================================================================
# 5 · calibration: raw vs recalibrated LLM
# =====================================================================================================================
W, H = 900, 640
s = Svg(W, H, bg="#FFFFFF")
I.bind(s)
T(30, 40, "When the LLM said X%, how often did it happen?", 21, INK, 700)
px0, py0, pw, ph = 110, 80, 520, 470
s.add(f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="#F8FAFC" stroke="{LINE}"/>')
s.add(f'<line x1="{px0}" y1="{py0 + ph}" x2="{px0 + pw}" y2="{py0}" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 5"/>')
T(px0 + pw * 0.56, py0 + ph * 0.36, "perfect calibration", 14, SUB, 400, "end")
for v in (0, 0.25, 0.5, 0.75, 1.0):
    T(px0 + pw * v, py0 + ph + 26, f"{v:.0%}", 14, SUB, 400, "middle")
    T(px0 - 12, py0 + ph - ph * v + 5, f"{v:.0%}", 14, SUB, 400, "end")
T(px0 + pw / 2, py0 + ph + 56, "forecast", 15, SUB, 600, "middle")
s.add(f'<text x="40" y="{py0 + ph / 2}" font-size="15" font-weight="600" fill="{SUB}" text-anchor="middle" transform="rotate(-90 40 {py0 + ph / 2})">observed rate</text>')
bins = [(0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)]
for key, col in (("raw", PURPLE), ("recal", BLUE)):
    pts = []
    for b0, b1 in bins:
        xs = [(r[key][q], r["outcomes"][q]) for r in REC for q in ("funded", "complete") if b0 <= r[key][q] < b1]
        if len(xs) >= 8:
            pts.append((sum(a for a, _ in xs) / len(xs), sum(b for _, b in xs) / len(xs), len(xs)))
    path = " ".join(f"{'M' if i == 0 else 'L'}{px0 + pw * a:.0f},{py0 + ph - ph * b:.0f}" for i, (a, b, _) in enumerate(pts))
    s.add(f'<path d="{path}" fill="none" stroke="{col}" stroke-width="3"/>')
    for a, b, n in pts:
        s.add(f'<circle cx="{px0 + pw * a:.0f}" cy="{py0 + ph - ph * b:.0f}" r="{6 + min(n, 120) / 12:.0f}" fill="{col}" opacity="0.85"/>')
lx = 660
s.add(f'<circle cx="{lx + 10}" cy="150" r="9" fill="{PURPLE}"/>')
T(lx + 28, 156, "LLM, raw", 17, PURPLE, 700)
T(lx + 28, 180, "too confident at", 15, SUB)
T(lx + 28, 200, "the top end", 15, SUB)
s.add(f'<circle cx="{lx + 10}" cy="250" r="9" fill="{BLUE}"/>')
T(lx + 28, 256, "LLM, recalibrated", 17, BLUE, 700)
T(lx + 28, 280, "close to the line", 15, SUB)
T(lx + 28, 300, "after correction", 15, SUB)
T(lx, 360, "dot size = number", 14, SUB)
T(lx, 380, "of forecasts in bin", 14, SUB)
T(lx, 420, f"{N} proposals × 2 questions", 14, SUB)
T(lx, 440, "out-of-fold forecasts", 14, SUB)
s.save(os.path.join(FIG, "vis_calib.svg"))
