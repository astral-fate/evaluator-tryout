"""Evaluator Tryout pitch deck: nine slides that tell the project as a story.

    python src/figures/build_visuals.py # illustrated panels (figures/vis_*.png)
    python slides/build_pitch_deck.py   # -> slides/Evaluator_Tryout_Pitch.pptx + .pdf + _render/

Story: hook -> 01 setup & twist -> 02 discovery -> 03 solution -> 04 the tool & data -> 05 proof 1 (the bar)
-> 06 proof 2 (calibration + limits) -> 07 takeaways -> thank you. Every number is read from data/ and results/.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = ROOT / "figures"
sys.path.insert(0, str(HERE / "kit"))
from pitch_kit import (AMBER, BLUE, BLUE_LT, BORDER, GREEN, INK, LIGHT, MONO, MUTED, NAVY, NAVY_CARD, PURPLE, RED,  # noqa: E402
                       SOFT_BLUE, TEAL, WHITE, F, Deck, contact_sheets, text)
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402

J = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))  # noqa: E731
POOL = J("data/pool_train.json") + J("data/test_items.json")
TEST = J("data/test_items.json")
SC = J("results/summary.json")
S = SC["pool"]
HC = SC["llm_high_conf"]["complete"]
BP = J("results/test_predictions.json")
RAW_N = J("data/raw/MANIFEST.json")["n_projects"]
LLMP = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "results/e3_pool_baselines/llm_pool_qwen3.8-27b.jsonl").read_text(encoding="utf-8").splitlines()}
APOLLO = next(p for p in POOL if p["slug"].startswith("apollo-research-scale-up"))
N = len(POOL)


def test_brier(m):
    e = [(BP[t["id"]][m][q] - t["outcomes"][q]) ** 2 for t in TEST for q in ("funded", "complete")]
    return sum(e) / len(e)


TB = {m: test_brier(m) for m in ("base_rate", "word_count", "llm", "llm_recal")}
BR, LR, LRAW, WC = S["base_rate"], S["llm_recalibrated"], S["llm"], S["word_count"]
GAIN = 1 - LR["brier"] / BR["brier"]
assert N == 189 and RAW_N == 2287 and len(TEST) == 24
assert f"{LR['brier']:.3f}" == "0.175" and f"{LRAW['brier']:.3f}" == "0.210" and f"{BR['brier']:.3f}" == "0.211"
assert f"{HC['mean_forecast']:.0%}" == "84%" and f"{HC['observed']:.0%}" == "38%" and APOLLO["raised_usd"] == 339409

D = Deck(15, "Evaluator Tryout  ·  Mangrove Grantmaking 50x Hackathon (Dec 2026)  ·  Track B: Evaluate",
         qr_dir=HERE / "_qr")
D.add_qr("demo", "https://evaluator-tryout.vercel.app")
D.add_qr("hack", "https://mangrove.one/hackathon/grantmaking-50x")
D.add_qr("hazell", "https://forum.effectivealtruism.org/posts/AsxgoXZsuEEX6br6f")
D.add_qr("api", "https://manifund.org/api/v0/projects")
D.add_qr("hf", "https://huggingface.co/datasets/FatimahEmadEldin/evaluator-tryout")
D.add_qr("gh", "https://github.com/astral-fate/evaluator-tryout")
D.add_qr("apollo", "https://manifund.org/projects/" + APOLLO["slug"])
POS = RGBColor(0x34, 0xD3, 0x99)
NEG = RGBColor(0xF8, 0x71, 0x71)

# ==== 1 · title ====================================================================================================
D.title_slide(
    ["TRACK B  ·  EVALUATE", "MANGROVE  ·  GRANTMAKING 50x  ·  DEC 2026"],
    "Evaluator Tryout",
    "Who can we trust to give\naway AI safety money?",
    "A one-sitting test: candidates forecast real past grant proposals whose outcomes are already known, "
    "and are scored against a recalibrated LLM, years before a live track record could exist.",
    "Fatimah Emad Eldin  ·  Cairo University",
    "Data: Manifund public API  ·  LLM baseline via the Adaption API  ·  live: evaluator-tryout.vercel.app",
    [(f"{N}", POS, "resolved AI safety proposals\nwith known outcomes"),
     (f"{HC['mean_forecast']:.0%} → {HC['observed']:.0%}", NEG, "the LLM said they'd finish /\nhow often they did"),
     (f"{LR['brier']:.3f}", BLUE_LT, "the bar a person must beat:\na recalibrated LLM's Brier")])

# ==== 2 · setup & twist ============================================================================================
s = D.content(2, "01 · The setup & the twist", "Willing evaluators exist; a funder has no quick way to trust one")
D.pic(s, FIG / "vis_story.png", 0.45, 1.2, w=8.55)
a = APOLLO
lp = LLMP[a["id"]]["probs"]
D.log_card(s, 9.2, 1.2, 3.68, 3.65, "What the archive already knows", "real Manifund record, posted 2023",
           [("posted ", a["created_at"], False), ("goal   ", f"${a['funding_goal']:,.0f}", False),
            ("minimum", f"${a['min_funding']:,.0f}", False), ("raised ", f"${a['raised_usd']:,.0f}", True),
            ("stage  ", "complete", True), ("LLM    ", f"funded {lp['funded']:.0%} · done {lp['complete']:.0%}", False),
            ("", "", False), ("Q1     ", "reached minimum?  yes", True), ("Q2     ", "completed?        yes", True)],
           note="Apollo Research: Scale up interpretability & behavioral model evals")
D.text(s, 0.45, 5.0, 8.6, 0.35, "The twist: the answers to thousands of past calls are already public. Nobody uses them to test people.",
       size=12, color=INK, bold=True)
D.qr_card(s, 0.45, 5.55, 6.15, 1.35, "hazell", "Hazell (2026), EA Forum",
          "About 30 to 60 people do AI safety grantmaking full time,\nwhile funding passes $1B a year.")
D.qr_card(s, 6.75, 5.55, 6.13, 1.35, "hack", "The brief: Grantmaking 50x, Track B",
          "Evaluate: distinguish promising solutions from the pool\nof proposals grantmakers receive. mangrove.one")

# ==== 3 · discovery ================================================================================================
s = D.content(3, "02 · The discovery", "The outcomes are already known, and an LLM shows the text holds signal")
D.pic(s, FIG / "vis_discovery.png", 0.45, 1.2, w=12.43)
D.text(s, 0.45, 6.15, 12.4, 0.75,
       f"{N} AI safety & governance grants on Manifund, posted Jan 2023 – May 2025 (fetched 13 Dec 2026 from the public API, "
       f"{RAW_N:,} projects in total). AUC = how often a funded proposal is ranked above an unfunded one (0.5 = chance). "
       f"All forecasts out of sample; LLM = Qwen 3.8 27B, temperature 0.", size=9.5, color=MUTED)

# ==== 4 · solution =================================================================================================
s = D.content(4, "03 · Our solution", "Evaluator Tryout: forecast the past, get scored in one sitting")
D.pic(s, FIG / "vis_arch.png", 0.45, 1.25, w=8.6)
D.numbered_card(s, 9.3, 1.25, 3.58, 1.75, 1, "Same test for everyone",
                "Two fixed questions on the same proposals, so scores compare across people. Nobody picks easy milestones.", NAVY)
D.numbered_card(s, 9.3, 3.15, 3.58, 1.75, 2, "Scored against a machine",
                "Four baselines on the same items. The bar is a recalibrated LLM, not a coin flip.", BLUE)
D.numbered_card(s, 9.3, 5.05, 3.58, 1.75, 3, "An hour, not two years",
                "8- or 24-item tryouts. A funder swaps in its own private archive for real screening.", TEAL)
cx = 0.45
for lab in ("static web app", "no accounts, no server", "calibration card (JSON)", "live on Vercel"):
    w = 0.3 + 0.075 * len(lab)
    D.pill(s, cx, 4.85, w, lab, NAVY_CARD, WHITE, size=9.5)
    cx += w + 0.12
D.text(s, 0.45, 5.35, 8.6, 1.5, [[("Why this fits the bottleneck. ", {"bold": True, "color": INK}),
                                  ("The constraint is trust in new evaluators, not the number of willing people. A track record from live grants "
                                   "takes about two years; a contest judge suggested scoring reviewers on past proposals with hidden outcomes instead. "
                                   "This is that test, built and running.", {})]], size=11.5, color=MUTED, spacing=1.1)

# ==== 5 · the dataset ==============================================================================================
s = D.content(5, "04 · The dataset", "Every number traces to one public source and two mirrors you can scan")
steps5 = [(f"{RAW_N:,}", "projects in the Manifund\npublic API snapshot", NAVY),
          (f"{N}", "AI safety & governance grants,\nposted 2023 – May 2025, resolved", GREEN),
          ("24 + 165", "tryout items (stratified) +\nproposals that fit the baselines", BLUE),
          ("4", "experiments: e1 items, e2 test,\ne3 pool, e4 recalibration", TEAL)]
for i, (big, lab, col) in enumerate(steps5):
    x = 0.45 + i * 3.14
    D.box(s, x, 1.2, 2.85, 1.35, fill=WHITE, line=BORDER)
    D.bar(s, x, 1.2, 2.85, 0.07, col)
    D.text(s, x + 0.18, 1.32, 2.6, 0.55, big, size=24, color=col, bold=True)
    D.text(s, x + 0.18, 1.86, 2.6, 0.65, lab, size=9.5, color=MUTED, spacing=1.05)
    if i < 3:
        D.text(s, x + 2.86, 1.62, 0.28, 0.4, "\u2192", size=18, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
yb = D.browser(s, HERE / "shots/apollo_crop.png", 0.45, 2.8, 6.1, "manifund.org/projects/apollo-research-scale-up-\u2026",
               cap="One source record: a public Manifund page and its outcome ($339,409 raised, complete)")
rec = [r for r in json.loads((ROOT / "data/raw/manifund_projects.json").read_text(encoding="utf-8")) if r["id"] == APOLLO["id"]][0]
D.log_card(s, 6.75, 2.8, 6.13, 2.2, "The same record in data/raw (API fields kept)", "creator ids, profile names and bids dropped",
           [("stage       ", str(rec["stage"]), True), ("created_at  ", rec["created_at"][:10], False),
            ("funding_goal", f"{rec['funding_goal']:,.0f}", False), ("min_funding ", f"{rec['min_funding']:,.0f}", False),
            ("txns (sum)  ", f"{sum(t['amount'] for t in rec['txns'] if t.get('token') == 'USD'):,.0f} USD", True)])
qrs5 = [("api", "Source: Manifund API", "manifund.org/api/v0/projects"),
        ("hf", "Data mirror (HF)", "datasets/FatimahEmadEldin/\nevaluator-tryout \u00b7 private until review"),
        ("gh", "Code + results", "github.com/astral-fate/\nevaluator-tryout \u00b7 private until review")]
for i, (k, h, sub) in enumerate(qrs5):
    D.qr_card(s, 0.45 + i * 4.18, 5.55, 4.0, 1.35, k, h, sub)

# ==== 6-11 · demo walkthrough on the live site =====================================================================
WB = json.loads((HERE / "walkthrough/boxes.json").read_text(encoding="utf-8"))
CARD = json.loads((HERE / "walkthrough/calibration_card.json").read_text(encoding="utf-8"))
assert CARD["n_proposals"] == 8 and abs(CARD["baselines_same_items"]["llm_recal"] - 0.0958) < 1e-4
STEPS = ["Open", "Read", "Forecast", "Score", "Calibrate", "Card"]
RED_BOX = RGBColor(0xE1, 0x1D, 0x48)


def tracker(s, k, x=8.3, y=1.2, w=4.58):
    D.box(s, x, y, w, 0.95, fill=WHITE, line=BORDER)
    step = w / len(STEPS)
    for i, lab in enumerate(STEPS):
        cx = x + step * i + step / 2
        col = RED_BOX if i == k else (NAVY if i < k else BORDER)
        if i < len(STEPS) - 1:
            D.bar(s, cx + 0.16, y + 0.32, step - 0.32, 0.035, NAVY if i < k else BORDER)
        D.box(s, cx - 0.15, y + 0.19, 0.3, 0.3, fill=col, r=0.5, shape=MSO_SHAPE.OVAL)
        D.text(s, cx - 0.15, y + 0.2, 0.3, 0.28, str(i + 1), size=9.5, color=WHITE if i <= k else MUTED, bold=True,
               align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        D.text(s, cx - 0.5, y + 0.55, 1.0, 0.3, lab, size=8.5, color=INK if i == k else MUTED, bold=i == k, align=PP_ALIGN.CENTER)


def walk_slide(n, k, title, name, callouts, caption, extra=None):
    """Live screenshot in a browser frame, numbered red boxes on the real element positions, callouts on the right."""
    s = D.content(n, f"05 \u00b7 Live demo, step {k + 1} of 6", title)
    info = WB[name]; cw, ch = info["size"]
    h = 5.3; w = h * cw / ch; x, y = 0.45, 1.2
    D.box(s, x, y, w, h + 0.3, fill=WHITE, line=BORDER, r=0.02)
    D.bar(s, x, y, w, 0.3, RGBColor(0xE9, 0xEE, 0xF3))
    for i, c in enumerate((RGBColor(0xF8, 0x71, 0x71), RGBColor(0xFB, 0xBF, 0x24), RGBColor(0x34, 0xD3, 0x99))):
        D.box(s, x + 0.12 + i * 0.17, y + 0.1, 0.1, 0.1, fill=c, r=0.5, shape=MSO_SHAPE.OVAL)
    D.box(s, x + 0.7, y + 0.06, w - 0.85, 0.19, fill=WHITE, r=0.5)
    D.text(s, x + 0.82, y + 0.065, w - 1.0, 0.18, "evaluator-tryout.vercel.app", size=7.5, color=MUTED, font=MONO)
    D.pic(s, HERE / f"walkthrough/{name}.png", x, y + 0.3, w, h)
    sc = w / cw
    for i, (key, head, body) in enumerate(callouts):
        bx, by, bw, bh = info["boxes"][key]
        pad = 4
        X, Y, Wd, Hd = x + (bx - pad) * sc, y + 0.3 + (by - pad) * sc, (bw + 2 * pad) * sc, (bh + 2 * pad) * sc
        D.box(s, X, Y, Wd, Hd, fill=None, line=RED_BOX, lw=2.5, r=0.08)
        bxl, byl = max(x + 0.02, X - 0.16), max(y + 0.32, Y - 0.16)
        D.box(s, bxl, byl, 0.32, 0.32, fill=RED_BOX, r=0.5, shape=MSO_SHAPE.OVAL)
        D.text(s, bxl, byl + 0.01, 0.32, 0.3, str(i + 1), size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE)
    xr = x + w + 0.3; wr = 12.88 - xr
    tracker(s, k, xr, 1.2, wr)
    yy = 2.35
    per = (4.55 if extra is None else 2.0) / max(len(callouts), 1)
    for i, (key, head, body) in enumerate(callouts):
        D.box(s, xr, yy + 0.04, 0.32, 0.32, fill=RED_BOX, r=0.5, shape=MSO_SHAPE.OVAL)
        D.text(s, xr, yy + 0.05, 0.32, 0.3, str(i + 1), size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE)
        D.text(s, xr + 0.45, yy, wr - 0.45, 0.32, head, size=12, color=INK, bold=True)
        D.text(s, xr + 0.45, yy + 0.32, wr - 0.45, per - 0.36, body, size=10, color=MUTED, spacing=1.05)
        yy += per
    if extra:
        extra(s, xr, yy + 0.05, wr)
    D.text(s, x, y + h + 0.36, w, 0.3, caption, size=9, color=MUTED)
    return s


B24 = SC["test24_brier"]
walk_slide(6, 0, "Open the tryout: the bar is on screen before you start", "w1_landing",
           [("bar", "The bar to beat", f"Same 24 proposals: base rate {B24['base_rate']:.3f}, raw LLM {B24['llm']:.3f}, "
                                        f"recalibrated LLM {B24['llm_recal']:.3f} (lower is better)."),
            ("quick", "Quick tryout", "8 proposals, about 15 minutes. An optional alias goes on the calibration card.")],
           "Live site, 13 Dec 2026. No account, no server: everything runs in the browser.")
walk_slide(7, 1, "Read a real proposal exactly as it was posted", "w2_proposal",
           [("meta", "What the funder saw", "Posting date, funding goal and minimum ask."),
            ("desc", "A real Manifund proposal", "Full text as posted, scrollable; its outcome is hidden until the end."),
            ("q", "Fixed questions", "Q1 reached minimum funding? Q2 finished and closed out? Same for everyone."),
            ("context", "Base rates on screen", "46% funded, 22% completed across 189 similar proposals.")],
           "Proposal 1 of 8: 'Enable whistleblowers at AI companies' (2025).")
walk_slide(8, 2, "Forecast two probabilities and leave one line of reasoning", "w3_forecast",
           [("q1", "Q1 \u00b7 funded?", "Drag to a probability, here 85%."),
            ("q2", "Q2 \u00b7 completed?", "Here 45%. Capped at Q1: unfunded work cannot finish."),
            ("note", "One line on why", "Optional; kept on the calibration card for the funder."),
            ("next", "Next", "Proposal 2 of 8; answers are saved if the tab closes, then the score.")],
           "Demo inputs: the recalibrated LLM's forecasts rounded to 5%, typed in to show the flow (not a human result).")
walk_slide(9, 3, "Get scored at once against four baselines on the same proposals", "w4_score",
           [("head", "The verdict", "Beat the base rate and the raw LLM; the recalibrated LLM is the next bar."),
            ("tiles", "Your numbers", f"Brier {CARD['brier']:.3f}, skill {CARD['skill_vs_base_rate']:+.0%} vs the base rate, "
                                      f"{CARD['n_proposals']} proposals."),
            ("compare", "Same items, four bars", f"Recalibrated LLM {CARD['baselines_same_items']['llm_recal']:.3f}, "
                                                 f"base rate {CARD['baselines_same_items']['base_rate']:.3f}, "
                                                 f"raw LLM {CARD['baselines_same_items']['llm']:.3f}.")],
           "Scores from the demo run above; 8 items is noisy, which the page itself says.")
walk_slide(10, 4, "See where you were over- or under-confident, then every answer", "w5_calibration",
           [("calib", "Calibration table", "When you said X%, how often it happened: 'too confident' is the newcomer's usual mistake."),
            ("reveal", "Every proposal revealed", "Real outcome, raised amount, your call, the LLM's call and your reason, "
                                                  "with a link to the Manifund page.")],
           "Example: 'Keep Apart Research Going' was funded ($135,076 of $954,800) but not marked complete.")


def card_json(s, x, y, w):
    rows = [("alias       ", CARD["alias"], False), ("n_proposals ", str(CARD["n_proposals"]), False),
            ("brier       ", f"{CARD['brier']}", True), ("skill       ", f"{CARD['skill_vs_base_rate']}", True),
            ("llm_recal   ", f"{CARD['baselines_same_items']['llm_recal']}", False),
            ("forecasts   ", f"{len(CARD['forecasts'])} with outcomes, notes", False)]
    D.log_card(s, x, y, w, 2.3, "calibration-card-Demo_run.json", "the file the funder receives (real download)", rows)


walk_slide(11, 5, "Hand the funder a calibration card they can compare across people", "w6_card",
           [("download", "Download the card", "A JSON file: score, skill, baselines on the same items, every forecast."),
            ("copy", "Copy a summary", "One paragraph to paste into an application or an email to a funder.")],
           "A funder ranks candidates by their cards, then tries the best on paired reviews of live applications.", extra=card_json)

# ==== 6 · proof 1 ==================================================================================================
s = D.content(12, "06 · Proof 1: the bar", "Corrected for overconfidence, an LLM becomes the bar a person must beat")
D.pic(s, FIG / "vis_results.png", 0.45, 1.25, w=8.6)
D.stat(s, 9.3, 1.25, 3.58, 1.7, f"{LR['brier']:.3f}", "LLM, recalibrated",
       f"{GAIN:.0%} lower error than the base rate; interval {LR['ci95'][0]:.3f}–{LR['ci95'][1]:.3f}", GREEN)
D.stat(s, 9.3, 3.1, 3.58, 1.7, f"{LRAW['brier']:.3f}", "LLM, raw forecasts",
       f"no better than guessing the base rate ({BR['brier']:.3f}) for every proposal", RED)
D.stat(s, 9.3, 4.95, 3.58, 1.7, f"{WC['auc']['funded']:.2f}", "proposal length, AUC",
       "longer proposals are not more likely to be funded", NAVY)
D.box(s, 0.45, 4.6, 8.6, 2.05, fill=WHITE, line=BORDER)
D.bar(s, 0.45, 4.6, 0.07, 2.05, AMBER)
D.text(s, 0.7, 4.72, 8.2, 0.3, "READING IT", size=10, color=AMBER, bold=True)
D.text(s, 0.7, 5.02, 8.2, 1.6, [
    [("The text carries signal: ", {"bold": True, "color": INK}), (f"the LLM ranks funded above unfunded {LRAW['auc']['funded']:.0%} of the time.", {})],
    [("Confidence is the skill: ", {"bold": True, "color": INK}), ("raw, it scores like a constant guess; corrected, it is clearly better.", {})],
    [("So a person who beats 0.175 ", {"bold": True, "color": INK}), ("is adding judgement a machine does not have. That is who a funder should try first.", {})]],
    size=12.5, color=MUTED, spacing=1.12, space_after=10)

# ==== 7 · proof 2 ==================================================================================================
s = D.content(13, "07 · Proof 2: what it catches", "It catches the confident newcomer's mistake, and names its own limits")
D.pic(s, FIG / "vis_calib.png", 0.45, 1.2, h=4.35)
xr = 0.45 + 4.35 * 900 / 640 + 0.3
end = D.table(s, xr, 1.2, [("On the 24 tryout items", 3.1), ("Brier", 1.15), ("All 189", 1.2)],
              [["Historical base rate", f"{TB['base_rate']:.3f}", f"{BR['brier']:.3f}"],
               ["Proposal length model", f"{TB['word_count']:.3f}", f"{WC['brier']:.3f}"],
               ["LLM, raw", f"{TB['llm']:.3f}", f"{LRAW['brier']:.3f}"],
               ["LLM, recalibrated (the bar)", f"{TB['llm_recal']:.3f}", f"{LR['brier']:.3f}"]],
              colours={(3, 1): GREEN, (3, 2): GREEN}, row_h=0.4)
lim = [("Proxies, not impact", "funding partly measures what other funders like; 'complete' measures execution"),
       ("Small samples", "24 items: base-rate interval 0.163–0.259, so one sitting flags only big gaps"),
       ("Public data", "answers can be looked up; real screening uses a funder's private archive")]
for i, (h, b) in enumerate(lim):
    y = end + 0.2 + i * 0.86
    D.box(s, xr, y, 5.45, 0.76, fill=WHITE, line=BORDER)
    D.bar(s, xr, y, 0.07, 0.76, AMBER)
    D.text(s, xr + 0.2, y + 0.08, 5.1, 0.3, h, size=11.5, color=INK, bold=True)
    D.text(s, xr + 0.2, y + 0.38, 5.15, 0.36, b, size=9.5, color=MUTED)
D.text(s, 0.45, 5.75, 6.2, 1.1,
       f"On the {HC['n']} proposals where the raw LLM gave ≥ 70% for completion (mean {HC['mean_forecast']:.0%}), "
       f"{HC['observed']:.0%} were completed. The tryout's calibration table shows each candidate the same picture of their own calls.",
       size=10.5, color=MUTED, spacing=1.08)

# ==== 8 · takeaways ================================================================================================
s = D.content(14, "08 · Takeaways", "Three things a funder can do this month, with the pass line set first")
cards = [("Screen before you trust", "Send the 8-item tryout to every would-be evaluator. Read their calibration cards side by side; "
          "try the top scorers on paired reviews of live applications.", BLUE),
         ("Use your own archive", "Swap in your past applications: private, so answers can't be looked up. "
          "Add outcomes you trust more, such as blinded expert ratings of the final work.", TEAL),
         ("Set the pass line first", "Pilot: 30 people, 3 groups. Pass if grantmakers beat the base rate by ≥ 10%, "
          "split-half scores correlate r ≥ 0.4, and ≥ 3 of 20 outsiders match the median grantmaker.", GREEN)]
for i, (h, b, col) in enumerate(cards):
    D.numbered_card(s, 0.45 + i * 4.18, 1.25, 4.0, 2.0, i + 1, h, b, col)
D.box(s, 0.45, 3.5, 8.3, 3.2, fill=NAVY, r=0.04)
D.text(s, 0.75, 3.67, 7.8, 0.35, "WHAT'S NEXT", size=10.5, color=BLUE_LT, bold=True)
D.text(s, 0.75, 4.05, 7.8, 2.6, [
    [("Run the 30-person pilot ", {"bold": True, "color": WHITE}), ("in one week, at close to no cost: the tool is live.", {})],
    [("Grow to 48+ items ", {"bold": True, "color": WHITE}), ("so one score is precise enough to rank individuals.", {})],
    [("Partner with a funder that holds an archive ", {"bold": True, "color": WHITE}),
     ("(Manifund regrantor selection, part-time evaluator hiring at larger funders).", {})],
    [("If experienced grantmakers can't beat the base rate, ", {"bold": True, "color": NEG}),
     ("the platform outcomes are too noisy: switch to blinded expert ratings before going further.", {})]],
    size=12.5, color=LIGHT, spacing=1.1, space_after=9)
D.qr_card(s, 8.95, 3.5, 3.93, 1.5, "demo", "Try it now", "evaluator-tryout.vercel.app\n8 proposals, about 15 minutes")
D.qr_card(s, 8.95, 5.2, 3.93, 1.5, "gh", "Code, data, results", "github.com/astral-fate/evaluator-tryout\nprivate until review")

# ==== 9 · thank you ================================================================================================
D.thanks_slide("TRACK B  ·  EVALUATE",
               ["Who can we trust to give away AI safety money?",
                "Ask them to forecast the past. Score them against a recalibrated LLM. Know in an hour, not in two years."],
               "Fatimah Emad Eldin  ·  Cairo University", None,
               [("demo", "Live demo", "evaluator-tryout.vercel.app"), ("hf", "The dataset", "HF · private until review"),
                ("gh", "Code + results", "GitHub · private until review"), ("api", "The source", "Manifund public API")])

pngs = D.save_and_verify(HERE / "Evaluator_Tryout_Pitch.pptx")
contact_sheets(pngs, HERE / "_render")
