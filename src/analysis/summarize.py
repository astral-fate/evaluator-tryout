"""Merge the experiment outputs into the two files every consumer reads (web app, figures, slides, README check).

    results/summary.json           pool scores for all predictors (e3 + e4), raw-LLM high-confidence check, 24-item scores
    results/test_predictions.json  per test item: base_rate, word_count, llm (e2) and llm_recal (e4)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "results"
J = lambda p: json.loads((R / p).read_text(encoding="utf-8"))  # noqa: E731
QS = ("funded", "complete")

e2 = J("e2_test_baselines/baseline_predictions.json")
e3 = J("e3_pool_baselines/pool_scores.json")
e4 = J("e4_recalibration/recal_scores.json")
e4t = J("e4_recalibration/test_predictions_recal.json")
test = json.loads((ROOT / "data/test_items.json").read_text(encoding="utf-8"))

preds = {tid: {**{m: e2[tid][m] for m in ("base_rate", "word_count", "llm")}, "llm_recal": e4t[tid]} for tid in e2}
test24 = {}
for m in ("base_rate", "word_count", "llm", "llm_recal"):
    e = [(preds[t["id"]][m][q] - t["outcomes"][q]) ** 2 for t in test for q in QS]
    test24[m] = sum(e) / len(e)
summary = {"n_pool": e3["n"], "n_test": len(test), "model": e3["model"],
           "pool": {**{k: e3["scores"][k] for k in ("base_rate", "word_count", "llm")},
                    "llm_recalibrated": e4["llm_recalibrated"]},
           "llm_high_conf": e4["llm_high_conf"], "test24_brier": test24}
(R / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
(R / "test_predictions.json").write_text(json.dumps(preds, indent=1), encoding="utf-8")
for k, v in summary["pool"].items():
    print(f"pool  {k:17s} Brier {v['brier']:.3f}  [{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}]")
for k, v in test24.items():
    print(f"test24 {k:16s} Brier {v:.3f}")
