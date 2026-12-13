"""Real screenshots of pages for "browser" frames on slides (benchmark paper, dataset repo, our own tool/UI).

    python screenshot.py out_dir name=url [name=url ...] [--crop name=x0,y0,x1,y1 ...]

Uses headless Edge (or Chrome) with a SEPARATE --user-data-dir: without it, headless Chrome hangs forever when the
user's own browser is open. Each page has a 45 s timeout. Only screenshot public pages or local tools you run;
never pages behind the user's login.
"""
import os
import subprocess
import sys
import tempfile

CANDIDATES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/usr/bin/chromium", "/usr/bin/google-chrome",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def browser():
    for c in [os.environ.get("SHOT_BROWSER", "")] + CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("no Edge/Chrome found; set SHOT_BROWSER")


def shoot(out_dir, pages, size="1440,900", wait_ms=6000):
    os.makedirs(out_dir, exist_ok=True)
    prof = os.path.join(tempfile.gettempdir(), "pitch_shot_profile")
    for name, url in pages.items():
        out = os.path.abspath(os.path.join(out_dir, f"{name}.png"))
        try:
            subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                            f"--user-data-dir={prof}", f"--window-size={size}", f"--virtual-time-budget={wait_ms}",
                            f"--screenshot={out}", url], timeout=45, capture_output=True)
        except subprocess.TimeoutExpired:
            print("timeout", name)
        print(name, "ok" if os.path.exists(out) else "MISSING")


def crop(out_dir, name, box):
    from PIL import Image
    p = os.path.join(out_dir, f"{name}.png")
    Image.open(p).crop(box).save(os.path.join(out_dir, f"{name}_crop.png"))


if __name__ == "__main__":
    out, args = sys.argv[1], sys.argv[2:]
    crops = args[args.index("--crop") + 1:] if "--crop" in args else []
    pages = dict(a.split("=", 1) for a in (args[:args.index("--crop")] if crops else args))
    shoot(out, pages)
    for c in crops:
        n, b = c.split("=")
        crop(out, n, tuple(int(v) for v in b.split(",")))
