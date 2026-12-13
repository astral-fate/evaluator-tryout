"""Build the resolved-proposal pool and the 20-item test set from the Manifund API dump.

Outcomes are read only from public fields: stage and the sum of USD transactions.
"""
import json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AI = {"tais", "ai-gov", "ais-fieldbuilding", "ais-advocacy"}
CUTOFF = "2025-06-01"  # created at least 18 months before the test date


def causes(p):
    return {c["slug"] if isinstance(c, dict) else c for c in (p.get("causes") or [])}


def words(text):
    return len(re.findall(r"\w+", text or ""))


def main():
    raw = json.loads((ROOT / "data/raw/manifund_projects.json").read_text(encoding="utf-8"))
    pool = []
    for p in raw:
        if p["type"] != "grant" or p["created_at"] >= CUTOFF:
            continue
        if p["stage"] not in {"not funded", "active", "complete"}:
            continue
        if not (causes(p) & AI):
            continue
        goal = float(p.get("funding_goal") or 0)
        minf = float(p.get("min_funding") or 0)
        if goal <= 0 or minf <= 0:
            continue
        raised = sum(float(t["amount"]) for t in (p.get("txns") or []) if t.get("token") == "USD")
        funded = p["stage"] != "not funded"
        pool.append({
            "id": p["id"], "slug": p["slug"], "title": p["title"], "blurb": p.get("blurb") or "",
            "description": p.get("description") or "", "created_at": p["created_at"][:10],
            "funding_goal": goal, "min_funding": minf,
            "causes": sorted(causes(p)),
            "n_words": words((p.get("blurb") or "") + " " + (p.get("description") or "")),
            "outcomes": {
                "funded": int(funded),
                "full_goal": int(funded and raised >= goal),
                "complete": int(p["stage"] == "complete"),
            },
            "raised_usd": raised,
        })
    rng = random.Random(20261213)
    # Proportional stratified sample (24 items) so the test set keeps the pool's base rates:
    # not funded / funded but not complete / funded and complete.
    strata = {k: [x for x in pool if (x["outcomes"]["funded"], x["outcomes"]["complete"]) == k]
              for k in [(0, 0), (1, 0), (1, 1)]}
    test = []
    for k, n in zip(strata, (13, 6, 5)):
        test += rng.sample(strata[k], n)
    rng.shuffle(test)
    test_ids = {x["id"] for x in test}
    train = [x for x in pool if x["id"] not in test_ids]
    out = ROOT / "data"
    (out / "pool_train.json").write_text(json.dumps(train, indent=1), encoding="utf-8")
    (out / "test_items.json").write_text(json.dumps(test, indent=1), encoding="utf-8")
    rate = lambda xs, k: sum(x["outcomes"][k] for x in xs) / len(xs)
    print(f"pool={len(pool)} train={len(train)} test={len(test)}")
    for k in ("funded", "full_goal", "complete"):
        print(f"  {k}: pool base rate {rate(pool, k):.2f}, test {rate(test, k):.2f}")


if __name__ == "__main__":
    main()
