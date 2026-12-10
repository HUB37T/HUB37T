"""Self-check: every local file the site points at exists."""
import pathlib, re, sys

site = pathlib.Path(__file__).resolve().parent.parent / "site"
js = (site / "common.js").read_text(encoding="utf-8")
missing = [n for n in re.findall(r'(?:img: |cover: \[)"([^"]+)"', js) if not (site / "img" / f"{n}.webp").is_file()]
for page in site.rglob("*.html"):
    for ref in re.findall(r'(?:src|href)="([^"#:]+)"', page.read_text(encoding="utf-8")):
        if not (page.parent / ref).exists():
            missing.append(f"{page.relative_to(site)} -> {ref}")
sys.exit("missing: " + ", ".join(missing) if missing else None)
