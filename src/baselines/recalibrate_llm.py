"""e4: is the LLM's problem ranking or calibration? Platt-recalibrate its probabilities with 10-fold
cross-validation on the 189 resolved proposals and re-score.

Reads  results/e3_pool_baselines/llm_pool_<model>.jsonl
Writes results/e4_recalibration/recal_scores.json        (Brier, 95% CI, AUC; raw-LLM high-confidence check)
       results/e4_recalibration/llm_recal_pool.json      (raw and out-of-fold recalibrated forecast per proposal)
       results/e4_recalibration/test_predictions_recal.json  (out-of-fold forecasts for the 24 test items)
usage: python src/baselines/recalibrate_llm.py [--model qwen3.8-27b]
"""
import argparse, json, math, random
from pathlib import Path
import baselines as B
from eval_pool import auc

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "e4_recalibration"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="qwen3.8-27b"); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pool = B.load("pool_train.json") + B.load("test_items.json")
    src = ROOT / "results" / "e3_pool_baselines" / f"llm_pool_{a.model}.jsonl"
    llm = {json.loads(l)["id"]: json.loads(l)["probs"] for l in src.read_text(encoding="utf-8").splitlines()}
    lg = lambda p: math.log(p / (1 - p))  # noqa: E731
    rng = random.Random(7); idx = list(range(len(pool))); rng.shuffle(idx)
    folds = [idx[i::10] for i in range(10)]          # same folds as e3
    pred = {q: [None] * len(pool) for q in B.QUESTIONS}
    for f in folds:
        fs = set(f); tr = [i for i in idx if i not in fs]
        for q in B.QUESTIONS:
            g = B.fit_logistic([lg(llm[pool[i]["id"]][q]) for i in tr], [pool[i]["outcomes"][q] for i in tr], steps=1500)
            for i in f:
                pred[q][i] = g(lg(llm[pool[i]["id"]][q]))
    per = [sum((pred[q][i] - pool[i]["outcomes"][q]) ** 2 for q in B.QUESTIONS) / 2 for i in range(len(pool))]
    bri = sum(per) / len(per); br = random.Random(11)
    boots = sorted(sum(per[br.randrange(len(per))] for _ in per) / len(per) for _ in range(2000))
    out = {"model": a.model, "n": len(pool),
           "llm_recalibrated": {"brier": bri, "ci95": [boots[50], boots[1949]],
                                "auc": {q: auc(pred[q], [x["outcomes"][q] for x in pool]) for q in B.QUESTIONS}},
           "llm_high_conf": {}}
    for q in B.QUESTIONS:   # raw LLM overconfidence: forecasts >= 70% vs how often they came true
        hi = [(llm[x["id"]][q], x["outcomes"][q]) for x in pool if llm[x["id"]][q] >= 0.7]
        out["llm_high_conf"][q] = {"n": len(hi), "mean_forecast": sum(p for p, _ in hi) / len(hi),
                                   "observed": sum(y for _, y in hi) / len(hi)}
    (OUT / "recal_scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (OUT / "llm_recal_pool.json").write_text(json.dumps([
        {"id": x["id"], "outcomes": {q: x["outcomes"][q] for q in B.QUESTIONS},
         "raw": llm[x["id"]], "recal": {q: pred[q][i] for q in B.QUESTIONS}} for i, x in enumerate(pool)], indent=0), encoding="utf-8")
    pos = {x["id"]: i for i, x in enumerate(pool)}
    (OUT / "test_predictions_recal.json").write_text(json.dumps(
        {t["id"]: {q: pred[q][pos[t["id"]]] for q in B.QUESTIONS} for t in B.load("test_items.json")}, indent=1), encoding="utf-8")
    print(f"llm_recalibrated Brier {bri:.3f} [{boots[50]:.3f}, {boots[1949]:.3f}]")


if __name__ == "__main__":
    main()
