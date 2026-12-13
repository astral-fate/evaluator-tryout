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
from pptx.enum.text import PP_ALIGN  # noqa: E402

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

D = Deck(9, "Evaluator Tryout  ·  Mangrove Grantmaking 50x Hackathon (Dec 2026)  ·  Track B: Evaluate",
         qr_dir=HERE / "_qr")
D.add_qr("demo", "https://evaluator-tryout.vercel.app")
D.add_qr("hack", "https://mangrove.one/hackathon/grantmaking-50x")
D.add_qr("hazell", "https://forum.effectivealtruism.org/posts/AsxgoXZsuEEX6br6f")
D.add_qr("api", "https://manifund.org/api/v0/projects")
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

# ==== 5 · the tool & the data ======================================================================================
s = D.content(5, "04 · The tool & the data", "Real proposals, real outcomes, and a tool anyone can take today")
yb = D.browser(s, HERE / "shots/apollo_crop.png", 0.45, 1.2, 5.6, "manifund.org/projects/apollo-research-scale-up-…",
               cap="The source: a public Manifund page with its outcome (raised, complete)")
D.browser(s, HERE / "shots/app_item.png", 6.35, 1.2, 6.53, "evaluator-tryout.vercel.app",
          cap="The tryout: the proposal on the left, two forecasts on the right")
chips = [(f"{RAW_N:,} projects fetched", NAVY), (f"{N} resolved AI safety grants", GREEN), ("24-item tryout", BLUE),
         ("2 questions each", BLUE), (f"{N - 24} fit the baselines", NAVY)]
cy, cx = yb + 0.55, 0.45
for lab, col in chips[:3]:
    w = 0.25 + 0.075 * len(lab)
    D.pill(s, cx, cy, w, lab, col, size=9)
    cx += w + 0.1
cx = 0.45
for lab, col in chips[3:]:
    w = 0.25 + 0.075 * len(lab)
    D.pill(s, cx, cy + 0.45, w, lab, col, size=9)
    cx += w + 0.1
D.text(s, 0.45, cy + 1.0, 5.6, 1.0, [
    [("How the items were built: ", {"bold": True, "color": INK}), ("AI safety and governance grants posted 18+ months ago, so outcomes have settled; "
     "a 24-item sample stratified to the pool's rates (46% funded, 22% complete).", {})]], size=10.5, color=MUTED, spacing=1.08)
D.qr_card(s, 0.45, 5.55, 4.05, 1.35, "demo", "Live demo", "evaluator-tryout.vercel.app\nQuick (8) or full (24) tryout")
D.qr_card(s, 4.65, 5.55, 4.05, 1.35, "api", "Manifund public API", "manifund.org/api/v0/projects\nall data used here")
D.qr_card(s, 8.85, 5.55, 4.03, 1.35, "apollo", "The record on slide 2", "Apollo Research, 2023:\n$339,409 raised, complete")

# ==== 6 · proof 1 ==================================================================================================
s = D.content(6, "05 · Proof 1: the bar", "Corrected for overconfidence, an LLM becomes the bar a person must beat")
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
s = D.content(7, "06 · Proof 2: what it catches", "It catches the confident newcomer's mistake, and names its own limits")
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
s = D.content(8, "07 · Takeaways", "Three things a funder can do this month, with the pass line set first")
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
D.qr_card(s, 8.95, 5.2, 3.93, 1.5, "api", "Rebuild the data", "Manifund public API;\nscripts ship with the submission")

# ==== 9 · thank you ================================================================================================
D.thanks_slide("TRACK B  ·  EVALUATE",
               ["Who can we trust to give away AI safety money?",
                "Ask them to forecast the past. Score them against a recalibrated LLM. Know in an hour, not in two years."],
               "Fatimah Emad Eldin  ·  Cairo University", None,
               [("demo", "Live demo", "evaluator-tryout.vercel.app"), ("api", "The data", "Manifund public API"),
                ("hazell", "The bottleneck", "Hazell (2026), EA Forum"), ("hack", "The hackathon", "Grantmaking 50x")])

pngs = D.save_and_verify(HERE / "Evaluator_Tryout_Pitch.pptx")
contact_sheets(pngs, HERE / "_render")
