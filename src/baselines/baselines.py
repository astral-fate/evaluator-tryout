"""Score three baselines on the test items with the same two questions a human candidate answers.

1. base_rate  : the pool's historical rate, the same number for every proposal
2. word_count : logistic regression on log(word count), fitted on the 165 training proposals
3. llm        : one pass of an LLM reading exactly what the candidate reads (Adaption responses API)

LLM calls are appended to results/e2_test_baselines/llm_<model>.jsonl and skipped on rerun (resumable).
usage: python src/baselines/baselines.py [--model qwen3.8-27b]
"""
import argparse, json, math, os, random, re, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "e2_test_baselines"
QUESTIONS = {
    "funded": "Did this proposal reach its minimum funding on Manifund?",
    "complete": "Was this project later marked complete on Manifund (funded, finished and closed out)?",
}
URL = "https://api.prod.adaptionlabs.ai/api/v1/responses"
MODELS = {"qwen3.8-27b": "qwen3.8-27b", "gemma-4-31b": "gemma-4-31b-it"}


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def fit_logistic(xs, ys, steps=4000, lr=0.1):
    mu = sum(xs) / len(xs); sd = (sum((x - mu) ** 2 for x in xs) / len(xs)) ** 0.5 or 1
    z = [(x - mu) / sd for x in xs]; a = b = 0.0
    for _ in range(steps):
        ga = gb = 0.0
        for zi, yi in zip(z, ys):
            p = 1 / (1 + math.exp(-(a + b * zi))); ga += p - yi; gb += (p - yi) * zi
        a -= lr * ga / len(z); b -= lr * gb / len(z)
    return lambda x: 1 / (1 + math.exp(-(a + b * (x - mu) / sd)))


def proposal_text(it, cap=12000):
    d = it["description"]
    d = d if len(d) <= cap else d[:cap] + " …[clipped]"
    return (f"TITLE: {it['title']}\nPOSTED: {it['created_at']}\nFUNDING GOAL: ${it['funding_goal']:,.0f}"
            f" (minimum ${it['min_funding']:,.0f})\nSUMMARY: {it['blurb']}\n\n{d}")


PROMPT = """You are evaluating a grant proposal that was posted on Manifund, a public platform where AI safety regrantors and donors fund projects.
Read it and give your probability for each question. Judge only from the proposal; do not rely on any memory of what later happened.

{text}

QUESTIONS
Q1 (funded): {q1}
Q2 (complete): {q2}
For context, across similar proposals on the platform about 46% reached minimum funding and about 22% were later marked complete.

Reply with JSON only: {{"funded": <0-100>, "complete": <0-100>, "reason": "<one sentence>"}}"""


def key():
    k = os.environ.get("ADAPTION_API_KEY")
    if not k:
        k = os.popen('powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable(\'ADAPTION_API_KEY\',\'User\')"').read().strip()
    if not k:
        raise SystemExit("ADAPTION_API_KEY not set")
    return k


def call(model, prompt, k, retries=6):
    payload = {"model": MODELS[model], "input": [{"role": "user", "content": prompt}], "max_output_tokens": 300,
               "temperature": 0.0, "reasoning": {"effort": "none"}}
    last = None
    for a in range(retries):
        try:
            req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
                "Authorization": f"Bearer {k}", "Content-Type": "application/json", "User-Agent": "research-client/0.1"})
            with urllib.request.urlopen(req, timeout=240) as r:
                res = json.loads(r.read().decode())
            return (res.get("output_text") or "").strip() or "".join(
                c.get("text", "") for it in res.get("output") or [] if it.get("type") == "message"
                for c in it.get("content") or []).strip()
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:200]!r}"
            if e.code in (400, 401, 403):
                break
            time.sleep(min(60, 5 * 2 ** a) + random.random())
        except Exception as e:
            last = repr(e); time.sleep(min(60, 3 * 2 ** a))
    raise RuntimeError(last)


def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    d = json.loads(m.group(0))
    return {q: max(0.01, min(0.99, float(d[q]) / 100)) for q in QUESTIONS}, str(d.get("reason", ""))[:300]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="qwen3.8-27b"); args = ap.parse_args()
    train, test = load("pool_train.json"), load("test_items.json")
    out = {it["id"]: {} for it in test}
    # 1. base rate from the training pool
    for q in QUESTIONS:
        r = sum(x["outcomes"][q] for x in train) / len(train)
        for it in test:
            out[it["id"]].setdefault("base_rate", {})[q] = r
    # 2. word count
    for q in QUESTIONS:
        f = fit_logistic([math.log1p(x["n_words"]) for x in train], [x["outcomes"][q] for x in train])
        for it in test:
            out[it["id"]].setdefault("word_count", {})[q] = f(math.log1p(it["n_words"]))
    # 3. LLM (resumable)
    log = OUT / f"llm_{args.model}.jsonl"; log.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(l)["id"]: json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()} if log.exists() else {}
    k = key()
    for i, it in enumerate(test):
        if it["id"] not in done:
            txt = call(args.model, PROMPT.format(text=proposal_text(it), q1=QUESTIONS["funded"], q2=QUESTIONS["complete"]), k)
            probs, reason = parse(txt)
            rec = {"id": it["id"], "probs": probs, "reason": reason}
            with log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            done[it["id"]] = rec
            print(f"[{i+1}/{len(test)}] {it['title'][:50]} -> {probs}", flush=True)
        out[it["id"]]["llm"] = done[it["id"]]["probs"]
    (OUT / "baseline_predictions.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for m in ("base_rate", "word_count", "llm"):
        bs = [(out[it["id"]][m][q] - it["outcomes"][q]) ** 2 for it in test for q in QUESTIONS]
        print(f"{m:11s} Brier = {sum(bs)/len(bs):.3f}")


if __name__ == "__main__":
    main()
