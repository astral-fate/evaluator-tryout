"""Copy the per-slide voiceover from docs/VOICEOVER.md into the deck's speaker notes (for Presenter View)."""
import re, sys
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]
deck = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "slides/Evaluator_Tryout_Pitch.pptx"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else deck
text = (ROOT / "docs/VOICEOVER.md").read_text(encoding="utf-8").split("---", 1)[1]
blocks = re.findall(r"\*\*Slide (\d+) · (.*?)\*\* \((.*?)\)\n(.*?)(?=\n\*\*Slide |\Z)", text, flags=re.S)
prs = Presentation(deck)
assert len(blocks) == len(prs.slides) == 15, (len(blocks), len(prs.slides))
for n, head, t, body in blocks:
    body = " ".join(body.split())
    prs.slides[int(n) - 1].notes_slide.notes_text_frame.text = f"{head}  ({t})\n\n{body}"
prs.save(out)
print("notes added to", len(blocks), "slides ->", out)
