"""Write web/items.js: the test items (with outcomes, for client-side scoring) plus baseline forecasts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
test = json.loads((ROOT / "data/test_items.json").read_text(encoding="utf-8"))
base = json.loads((ROOT / "results/test_predictions.json").read_text(encoding="utf-8"))
items = [{
    "id": it["id"], "slug": it["slug"], "title": it["title"], "blurb": it["blurb"],
    "description": it["description"][:15000], "created_at": it["created_at"],
    "funding_goal": it["funding_goal"], "min_funding": it["min_funding"],
    "raised_usd": it["raised_usd"],
    "outcomes": {q: it["outcomes"][q] for q in ("funded", "complete")},
    "baselines": base[it["id"]],
} for it in test]
(ROOT / "web/items.js").write_text("window.TRYOUT_ITEMS = " + json.dumps(items) + ";\n", encoding="utf-8")
print(len(items), "items written")
