#!/usr/bin/env bash
# e2: base rate, proposal-length model and LLM (Qwen 3.8 27B via Adaption) on the 24 test items.
# Needs ADAPTION_API_KEY. Resumable: finished LLM calls are kept in results/e2_test_baselines/llm_<model>.jsonl.
set -euo pipefail
cd "$(dirname "$0")/.."
cd src/baselines && python baselines.py --model "${MODEL:-qwen3.8-27b}"
