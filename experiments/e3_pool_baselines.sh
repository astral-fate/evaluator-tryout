#!/usr/bin/env bash
# e3: the same three baselines on all 189 resolved proposals; base rate and length model 10-fold cross-validated;
# 95% bootstrap intervals and AUCs. Needs ADAPTION_API_KEY. Resumable (results/e3_pool_baselines/llm_pool_<model>.jsonl).
set -euo pipefail
cd "$(dirname "$0")/.."
cd src/baselines && python eval_pool.py --model "${MODEL:-qwen3.8-27b}" --workers "${WORKERS:-6}"
