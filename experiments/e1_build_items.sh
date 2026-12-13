#!/usr/bin/env bash
# e1: build the 189-proposal pool and the 24-item stratified test set from the committed Manifund snapshot.
# Set REFETCH=1 to pull a fresh snapshot first (the live API will differ from the committed one).
set -euo pipefail
cd "$(dirname "$0")/.."
if [ "${REFETCH:-0}" = "1" ]; then python src/data/fetch_manifund.py; fi
python src/data/build_items.py
