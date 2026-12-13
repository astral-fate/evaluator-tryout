#!/usr/bin/env bash
# e4: cross-validated Platt recalibration of the e3 LLM forecasts (no API calls). This is the bar a person must beat.
set -euo pipefail
cd "$(dirname "$0")/.."
cd src/baselines && python recalibrate_llm.py --model "${MODEL:-qwen3.8-27b}"
