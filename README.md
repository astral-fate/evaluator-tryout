<div align="center">

# Evaluator Tryout

**A one-sitting test that tells an AI safety funder whether a new grant evaluator can judge proposals, years before a real track record would.**

<img src="docs/screens/3_results.png" alt="Results page of Evaluator Tryout: the candidate's Brier score compared with a base-rate guess, a proposal-length model and an LLM on the same proposals, a calibration table, and every proposal revealed with its real outcome." width="760">

[![Live demo](https://img.shields.io/badge/Live%20demo-evaluator--tryout.vercel.app-0F6E63)](https://evaluator-tryout.vercel.app)
[![Hackathon](https://img.shields.io/badge/Mangrove-Grantmaking%2050x%20Hackathon%20·%20Track%20B-1D4ED8)](https://mangrove.one/hackathon/grantmaking-50x)
[![Slides](https://img.shields.io/badge/Slides-PDF-2563EB)](slides/Evaluator_Tryout_Pitch.pdf)
[![Cost](https://img.shields.io/badge/LLM%20cost-under%20%240.35-059669)](experiments/README.md)
[![Data](https://img.shields.io/badge/Data-Manifund%20public%20API-64748B)](https://manifund.org/api/v0/projects)
[![Results](https://img.shields.io/badge/Results-results%2F-C2410C)](results)
[![AI disclosure](https://img.shields.io/badge/AI%20use-disclosed-lightgrey)](docs/AI_DISCLOSURE.md)

</div>

## The problem

About 30 to 60 people do AI safety grantmaking full time ([Hazell 2026](https://forum.effectivealtruism.org/posts/AsxgoXZsuEEX6br6f)). Coefficient Giving expects to commit more than $1 billion this year and names staff time as its main constraint. New evaluators exist: people from finance, research and operations want to help. What's missing is a quick, credible way for a funder to decide which of them to trust.

Today that trust comes from reputation, or from watching someone make real grants for years. In the Grantmaking 50x writing contest, two finalist essays point at the same gap. One proposed a $96,000 pilot in which finance analysts review past applications with the decisions removed. The other argued that grantmaking has no feedback loop between what a reviewer predicted and what happened. My own contest entry proposed scoring reviewers' live forecasts, and a judge pointed out that this would take about two years to produce a first signal. The judge suggested scoring reviewers on past proposals whose outcomes are already known. That is what this project builds.

## What it does

1. A candidate reads a real Manifund proposal from 2023–2025 exactly as it was posted: title, summary, funding goal and full text.
2. They give two probabilities: **did it reach its minimum funding**, and **was it later finished and closed out** (marked complete)? A one-line reason is optional.
3. After 8 or 24 proposals they get a Brier score (lower is better), their skill against a base-rate guess, a calibration table, and every proposal revealed with its outcome.
4. They download a **calibration card** (JSON) that a funder can read and compare across candidates.

Everyone answers the same fixed questions on the same proposals, so scores can be compared between people. Nobody writes their own milestones, and nobody can pick easy questions.

## The bar to beat

Before asking whether people can do this, I checked how cheap predictors do on the same task, using all 189 resolved proposals. The base-rate, length and recalibration models are fitted with 10-fold cross-validation, so every forecast is out of sample.

| Predictor | Brier (lower is better) | 95% interval | AUC funded | AUC completed |
|---|---|---|---|---|
| Historical base rate (same guess for every proposal) | 0.211 | 0.193–0.230 | – | – |
| Proposal length model (logistic on log word count) | 0.213 | 0.193–0.232 | 0.46 | 0.44 |
| LLM reading the full proposal (Qwen 3.8 27B), raw | 0.210 | 0.187–0.235 | 0.80 | 0.71 |
| **Same LLM, recalibrated** (Platt scaling, cross-validated) | **0.175** | **0.152–0.198** | 0.80 | 0.71 |

<img src="figures/vis_results.png" alt="Brier score with 95% bootstrap intervals on all 189 proposals: base rate 0.211, proposal length 0.213, raw LLM 0.210, recalibrated LLM 0.175." width="820">

AUC measures ranking only: 0.5 is chance, and 1 means every positive outcome was ranked above every negative one. Three findings:

1. **The proposal text carries real signal.** The LLM ranks funded above unfunded proposals 80% of the time. Length alone carries none.
2. **The LLM's problem is confidence, not insight.** On the 29 proposals where it gave 70% or more for completion (84% on average), 38% were completed. Its raw forecasts therefore score no better than the base rate.
3. **Calibration is the skill being tested.** Correcting the overconfidence drops the error from 0.210 to 0.175. That corrected LLM is the bar. A candidate who beats the base rate is showing judgement; one who beats the recalibrated LLM is showing judgement a machine does not have.

On the 24 tryout items the four scores are 0.207, 0.205, 0.206 and 0.135. Small samples swing: the interval on the base rate alone is 0.163–0.259.

## Why this addresses the bottleneck, not a symptom

- **It turns years into an hour.** The constraint is trust in new evaluators, not the number of willing people. A funder can screen 30 candidates in a week instead of waiting two years for live grants to resolve.
- **It measures judgement, not confidence or polish.** Brier scoring rewards both ranking and calibration. The raw LLM shows why that matters: good ranking with overconfident numbers is no better than a constant guess.
- **It is cheap enough to adopt.** It is a static web page with no accounts. A funder can load its own past applications, which are private and so cannot be looked up, by replacing one JSON file (`src/data/build_items.py` shows the format).
- **The people who would use it:**
  - Manifund, when choosing regrantors.
  - Coefficient Giving and Longview, when hiring or trialling part-time evaluators.
  - grantmaking.ai, for its proposed grantmaker cohorts.
  - The finance-analyst pilot proposed in the writing contest, which needs exactly this scoring step.

## A pilot that costs almost nothing, with thresholds set now

**Who.** 30 people take the full 24-item tryout in one week, in three groups of 10:
- current grantmakers or regrantors;
- finance or due-diligence analysts;
- interested newcomers.

**The test works if all three hold:**
1. Current grantmakers average at least **10% skill over the base rate**. If experienced people can't beat it, these outcomes are too noisy to measure judgement. Whether anyone beats the recalibrated LLM is reported, but it is not a pass condition.
2. Scores on items 1–12 and 13–24 correlate at **r ≥ 0.4** for the same person. Skill should be stable, not luck.
3. At least **3 of the 20** non-grantmakers score as well as the median grantmaker. Otherwise the tryout finds no hidden talent.

**If test 1 fails,** the next version swaps the platform outcomes for blinded expert ratings of each project's final output. **If all three pass,** a funder repeats the tryout on its own archive and gives the top scorers paired reviews on live applications.

## Where this could be wrong

- **The outcomes are proxies.** "Reached minimum funding" partly measures whether a candidate can predict what other funders like. That could reward herding rather than good judgement. "Marked complete" measures execution, not impact. Funders who use their own archives can add better outcomes, such as blinded expert ratings of the final work.
- **Small samples.** With 24 proposals the 95% interval on a score is about ±0.05, so one tryout can only flag large differences. Real use should take 48 or more items, or two sittings.
- **Public data can be looked up.** A candidate could search Manifund for the answer. The public demo is for showing how it works; real screening should use a funder's private archive.
- **Manifund is not the whole field.** These are mostly small, public, self-posted asks. The proposals that most need evaluators, $250k–$5M organisational grants, look different.
- **The LLM may have seen some of these projects** in training. That would flatter its score, so the bar is if anything set too high.

## Reproduce

Every number above comes from the committed `results/`. Nothing needs an API key unless you rerun the LLM baselines.

| Key | Needed for | Where |
|---|---|---|
| `ADAPTION_API_KEY` | e2 and e3 only (LLM baseline, Qwen 3.8 27B) | `.env` (see `.env.example`) or the environment |

```bash
pip install -r requirements.txt
bash experiments/e1_build_items.sh        # 1. pool of 189 resolved grants + 24-item test set (REFETCH=1 for a fresh pull)
bash experiments/e2_test_baselines.sh     # 2. base rate, length model, LLM on the 24 items     (resumable)
bash experiments/e3_pool_baselines.sh     # 3. same on all 189, 10-fold CV, bootstrap intervals   (resumable)
bash experiments/e4_recalibration.sh      # 4. cross-validated recalibration of the LLM: the bar
bash experiments/analyze_and_build.sh     # 5. summary -> web/items.js -> figures -> slides -> README number check
cd web && python -m http.server           #    open http://localhost:8000
```

`experiments/README.md` lists each script's outputs, cost (under $0.35 for all LLM calls) and resume behaviour.

## Repository layout

```
data/raw/manifund_projects.json   Manifund API snapshot, 2,287 projects, fetched 13 Dec 2026
                                  (creator ids, profile names and bids dropped; see MANIFEST.json)
data/pool_train.json              165 resolved grants used to fit the baselines
data/test_items.json              the 24 tryout items (stratified to the pool's base rates)
src/data/                         fetch_manifund.py, build_items.py
src/baselines/                    baselines.py (e2), eval_pool.py (e3), recalibrate_llm.py (e4)
src/analysis/                     summarize.py -> results/summary.json; check_readme_numbers.py
src/export/                       export_web.py -> web/items.js
src/figures/                      build_visuals.py -> figures/vis_*.{svg,png}
experiments/                      e1..e4 + analyze_and_build.sh, one script per experiment
results/e2_test_baselines/        LLM log (JSONL) and baseline forecasts on the 24 items
results/e3_pool_baselines/        LLM log (JSONL) and scores on all 189
results/e4_recalibration/         recalibrated scores and per-proposal forecasts
results/summary.json              merged headline numbers (read by the app, figures, slides and README check)
figures/                          generated figures, never hand-edited
web/                              the static app deployed at evaluator-tryout.vercel.app
slides/                           pitch deck (PPTX + PDF, 15 slides), build_pitch_deck.py, kit/, shots/
slides/capture_walkthrough.py     drives the live site end to end -> slides/walkthrough/ (screenshots + highlight boxes)
docs/                             app screenshots, AI disclosure, demo video script
```

## Citation

```bibtex
@misc{emadeldin2026evaluatortryout,
  title  = {Evaluator Tryout: Scoring New AI Safety Grant Evaluators on Past Proposals with Known Outcomes},
  author = {Emad Eldin, Fatimah},
  year   = {2026},
  note   = {Mangrove Grantmaking 50x Hackathon, Track B (Evaluate)},
  url    = {https://evaluator-tryout.vercel.app}
}
```

## Disclosure

AI tools were used to build this project; see [docs/AI_DISCLOSURE.md](docs/AI_DISCLOSURE.md). Proposal text belongs to its authors on Manifund, and each revealed proposal links back to its Manifund page.

## License

MIT for code (see `LICENSE`). Proposal text belongs to its authors and comes from Manifund's public API (see `NOTICE`).
