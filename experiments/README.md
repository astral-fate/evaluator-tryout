# Experiments

Run from the repository root. Each script is safe to rerun; names match `results/e<N>_*/`.

| Script | What it runs | Outputs | API calls / cost | Resume behaviour |
|---|---|---|---|---|
| `e1_build_items.sh` | Builds the pool of 189 resolved AI safety and governance grants (Jan 2023 – May 2025) and the 24-item stratified test set from the committed Manifund snapshot; `REFETCH=1` pulls a fresh snapshot first | `data/pool_train.json`, `data/test_items.json` | none (fetch: public API, free) | deterministic (seed 20261213) |
| `e2_test_baselines.sh` | Base rate, proposal-length model, LLM on the 24 test items | `results/e2_test_baselines/` | 24 LLM calls, under $0.05 | finished calls kept in the JSONL and skipped |
| `e3_pool_baselines.sh` | Same baselines on all 189 proposals, 10-fold CV, bootstrap CIs, AUCs | `results/e3_pool_baselines/` | 189 LLM calls, under $0.30 | as above |
| `e4_recalibration.sh` | Cross-validated Platt recalibration of the e3 LLM forecasts | `results/e4_recalibration/` | none | deterministic (seed 7, same folds as e3) |
| `analyze_and_build.sh` | `results/summary.json` → `web/items.js` → `figures/` → `slides/` → README number check | as listed | none | full rebuild; `SKIP_SLIDES=1` skips the LibreOffice step |
