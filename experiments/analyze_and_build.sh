#!/usr/bin/env bash
# Rebuild everything downstream of results/ without any API call:
# summary -> web/items.js -> figures -> slides (PPTX + PDF, needs LibreOffice) -> README number check.
set -euo pipefail
cd "$(dirname "$0")/.."
python src/analysis/summarize.py
python src/export/export_web.py
python src/figures/build_visuals.py
if [ "${SKIP_SLIDES:-0}" != "1" ]; then python slides/build_pitch_deck.py && python src/export/add_speaker_notes.py; fi
python src/analysis/check_readme_numbers.py
