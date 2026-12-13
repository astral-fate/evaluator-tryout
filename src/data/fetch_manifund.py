"""e1 (step 1): fetch every project from Manifund's public API and keep only the fields the analysis needs.

Paginates https://manifund.org/api/v0/projects with ?before=<created_at>. Drops creator ids, profile names and bids
(personal identifiers no analysis uses). Writes data/raw/manifund_projects.json and data/raw/MANIFEST.json.
Note: the API is live, so a new fetch will include projects posted after 13 Dec 2026 and may differ from the
committed snapshot; the committed snapshot is the one every result in this repo was computed on.
usage: python src/data/fetch_manifund.py [--out data/raw/manifund_projects.json]
"""
import argparse, hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = "https://manifund.org/api/v0/projects"
KEEP = ["id", "title", "slug", "created_at", "blurb", "description", "stage", "funding_goal", "min_funding",
        "type", "causes", "txns"]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(ROOT / "data/raw/manifund_projects.json"))
    a = ap.parse_args()
    out, before, seen = [], None, set()
    while True:
        url = API + ("?before=" + urllib.parse.quote(before) if before else "")
        req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
        page = json.load(urllib.request.urlopen(req, timeout=60))
        page = [p for p in page if p["id"] not in seen]
        if not page:
            break
        out += [{k: p.get(k) for k in KEEP} for p in page]; seen |= {p["id"] for p in page}
        before = min(p["created_at"] for p in page)
        print(f"{len(out)} projects, oldest {before}", flush=True)
        time.sleep(0.5)
    path = Path(a.out); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    (path.parent / "MANIFEST.json").write_text(json.dumps({
        "source": API + " (paginated with ?before=)", "fetched_utc": datetime.now(timezone.utc).date().isoformat(),
        "n_projects": len(out), "fields_kept": KEEP, "fields_dropped": ["creator", "profiles", "bids"],
        "why_dropped": "personal identifiers not needed for any analysis",
        "sha256_slim": hashlib.sha256(path.read_bytes()).hexdigest()}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
