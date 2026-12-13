"""Drive the live Evaluator Tryout end to end and capture one screenshot per step, with the bounding boxes of the
elements each slide highlights. Output: slides/walkthrough/wN_<step>.png + boxes.json + calibration_card.json.

The demo forecasts are the recalibrated LLM's out-of-fold forecasts (results/test_predictions.json) rounded to 5%,
typed in to show the flow. They are labelled as demo inputs on the slides; they are not a human result.
usage: python slides/capture_walkthrough.py [--url https://evaluator-tryout.vercel.app]
"""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "walkthrough"
W, H = 1440, 1010


def r5(p):
    return int(min(95, max(5, round(p * 100 / 5) * 5)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--url", default="https://evaluator-tryout.vercel.app"); a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    items = json.loads((ROOT / "web/items.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";"))
    preds = json.loads((ROOT / "results/test_predictions.json").read_text(encoding="utf-8"))
    boxes = {}

    def shot(page, name, sels):
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUT / f"{name}.png"))
        bb = {}
        for key, sel in sels.items():
            b = page.locator(sel).first.bounding_box()
            assert b, (name, sel)
            bb[key] = [round(b["x"], 1), round(b["y"], 1), round(b["width"], 1), round(b["height"], 1)]
        boxes[name] = {"size": [W, H], "boxes": bb}

    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="msedge")
        except Exception:
            b = p.chromium.launch(channel="chrome")
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, accept_downloads=True)
        page = ctx.new_page()
        page.goto(a.url); page.evaluate("localStorage.clear()"); page.reload()
        # 1 landing
        shot(page, "w1_landing", {"bar": ".bar-box", "quick": "button[data-n='8']"})
        page.fill("#alias", "Demo run")
        page.click("button[data-n='8']")
        # 2 first proposal, untouched
        shot(page, "w2_proposal", {"meta": "#p-meta", "desc": "#p-desc", "q": ".forecast .q >> nth=0", "context": ".context"})
        # 3 forecasts entered with a reason
        for i in range(8):
            it = items[i]; pr = preds[it["id"]]["llm_recal"]
            f, c = r5(pr["funded"]), r5(pr["complete"])
            page.eval_on_selector("#q-funded", "(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", f)
            page.eval_on_selector("#q-complete", "(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", min(c, f))
            if i == 1:
                page.fill("#q-note", "Established org and a small minimum; completion depends on a long research agenda.")
                shot(page, "w3_forecast", {"q1": ".forecast .q >> nth=0", "q2": ".forecast .q >> nth=1",
                                           "note": "#q-note", "next": "#next", "counter": "#counter"})
            page.click("#next")
        # 4 results: score and comparison
        page.evaluate("window.scrollTo(0,0)")
        shot(page, "w4_score", {"head": "#r-head", "tiles": "#score-row", "compare": "#compare"})
        # 5 calibration and reveal
        page.locator("#calib").scroll_into_view_if_needed()
        page.evaluate("document.querySelector('#calib').previousElementSibling.scrollIntoView({block:'start'})")
        shot(page, "w5_calibration", {"calib": "#calib", "reveal": ".rv >> nth=1"})
        # 6 the calibration card a funder receives
        with page.expect_download() as dl:
            page.click("#download")
        dl.value.save_as(str(OUT / "calibration_card.json"))
        page.locator(".actions").scroll_into_view_if_needed()
        shot(page, "w6_card", {"download": "#download", "copy": "#copy"})
        b.close()
    (OUT / "boxes.json").write_text(json.dumps(boxes, indent=1), encoding="utf-8")
    card = json.loads((OUT / "calibration_card.json").read_text(encoding="utf-8"))
    print("captured", len(boxes), "steps; demo Brier", card["brier"], "baselines", card["baselines_same_items"])


if __name__ == "__main__":
    main()
