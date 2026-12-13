"""Fail if a headline number in README.md does not match results/summary.json."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
S = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
readme = (ROOT / "README.md").read_text(encoding="utf-8")
P, HC, T = S["pool"], S["llm_high_conf"]["complete"], S["test24_brier"]
need = [f"{P[k]['brier']:.3f}" for k in P] + [f"{P[k]['ci95'][0]:.3f}–{P[k]['ci95'][1]:.3f}" for k in P]
need += [f"{P['llm']['auc']['funded']:.2f}", f"{P['llm']['auc']['complete']:.2f}", f"{P['word_count']['auc']['funded']:.2f}"]
need += [f"{HC['mean_forecast']:.0%}", f"{HC['observed']:.0%}", str(HC["n"]), str(S["n_pool"])]
need += [f"{v:.3f}" for v in T.values()]
missing = [n for n in need if n not in readme]
if missing:
    sys.exit(f"README is missing or contradicts results/summary.json: {missing}")
print(f"README numbers match results/summary.json ({len(need)} checked)")
