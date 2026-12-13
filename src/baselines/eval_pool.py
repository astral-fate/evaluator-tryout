"""Robustness check: score the baselines on all 189 resolved proposals, not just the 24 test items.

- base rate and word-count model: 10-fold cross-validation (fit on 9 folds, predict the held-out fold)
- LLM: same prompt as the test, one pass per proposal; resumable log results/e3_pool_baselines/llm_pool_<model>.jsonl
Writes results/e3_pool_baselines/pool_scores.json with Brier scores, 95% bootstrap intervals and AUCs.
usage: python src/baselines/eval_pool.py [--model qwen3.8-27b] [--workers 6]
"""
import argparse, json, math, random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import baselines as B

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "e3_pool_baselines"


def auc(p, y):
    pos = [a for a, b in zip(p, y) if b]; neg = [a for a, b in zip(p, y) if not b]
    if not pos or not neg: return float("nan")
    return sum((a > c) + 0.5 * (a == c) for a in pos for c in neg) / (len(pos) * len(neg))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="qwen3.8-27b"); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    pool = B.load("pool_train.json") + B.load("test_items.json")
    rng = random.Random(7); idx = list(range(len(pool))); rng.shuffle(idx)
    folds = [idx[i::10] for i in range(10)]
    pred = {m: {q: [None] * len(pool) for q in B.QUESTIONS} for m in ("base_rate", "word_count", "llm")}
    for f in folds:
        tr = [pool[i] for i in idx if i not in set(f)]
        for q in B.QUESTIONS:
            r = sum(x["outcomes"][q] for x in tr) / len(tr)
            g = B.fit_logistic([math.log1p(x["n_words"]) for x in tr], [x["outcomes"][q] for x in tr], steps=1500)
            for i in f:
                pred["base_rate"][q][i] = r; pred["word_count"][q][i] = g(math.log1p(pool[i]["n_words"]))
    OUT.mkdir(parents=True, exist_ok=True)
    log = OUT / f"llm_pool_{a.model}.jsonl"
    done = {json.loads(l)["id"]: json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()} if log.exists() else {}
    k = B.key()

    def run(it):
        txt = B.call(a.model, B.PROMPT.format(text=B.proposal_text(it), q1=B.QUESTIONS["funded"], q2=B.QUESTIONS["complete"]), k)
        probs, reason = B.parse(txt)
        return {"id": it["id"], "probs": probs, "reason": reason}

    todo = [it for it in pool if it["id"] not in done]
    with ThreadPoolExecutor(a.workers) as ex, log.open("a", encoding="utf-8") as fh:
        for n, rec in enumerate(ex.map(run, todo)):
            fh.write(json.dumps(rec) + "\n"); fh.flush(); done[rec["id"]] = rec
            if n % 20 == 0: print(f"llm {n+1}/{len(todo)}", flush=True)
    for i, it in enumerate(pool):
        for q in B.QUESTIONS: pred["llm"][q][i] = done[it["id"]]["probs"][q]
    out = {"n": len(pool), "model": a.model, "scores": {}}
    brng = random.Random(11)
    for m in pred:
        errs = [[(pred[m][q][i] - pool[i]["outcomes"][q]) ** 2 for q in B.QUESTIONS] for i in range(len(pool))]
        per = [sum(e) / 2 for e in errs]; bri = sum(per) / len(per)
        boots = sorted(sum(per[brng.randrange(len(per))] for _ in per) / len(per) for _ in range(2000))
        out["scores"][m] = {"brier": bri, "ci95": [boots[50], boots[1949]],
                            "auc": {q: auc(pred[m][q], [x["outcomes"][q] for x in pool]) for q in B.QUESTIONS}}
        print(f"{m:11s} Brier {bri:.3f} [{boots[50]:.3f}, {boots[1949]:.3f}]  AUC funded {out['scores'][m]['auc']['funded']:.2f}  complete {out['scores'][m]['auc']['complete']:.2f}")
    (OUT / "pool_scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
