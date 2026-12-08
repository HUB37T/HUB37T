#!/usr/bin/env python3
"""Build every profile SVG into assets/. Stdlib only; runs the same locally and in GitHub Actions.

Live data (activity, languages, recent repos) comes from the GitHub API. The project diagrams
and the field map are static. The banner assets/hero.png is built separately by scripts/hero.py.
"""
import datetime as dt
import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape as esc

USER = "HUB37T"
OUT = Path(__file__).resolve().parent.parent / "assets"
W = 840
PAPER, INK, COBALT, MUTED, EDGE, GRID = "#F5F0E6", "#171A20", "#2549C4", "#4A4F5A", "#CFC7B3", "#ECE6D6"
HEAT = ["#E3DCC9", "#C3CFF0", "#8FA5E3", "#5272D3", COBALT]
# GitHub draws SVGs inside <img>: no web fonts, so use system fonts.
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', system-ui, -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------- GitHub API ----------
_token = None


def token():
    global _token
    if _token is None:
        _token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not _token:  # shortcut: local runs borrow the gh CLI login; in Actions GITHUB_TOKEN is always set
            _token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    return _token


def api(path, query=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps({"query": query}).encode() if query else None,
        headers={"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json",
                 "User-Agent": "profile-readme-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


# ---------- SVG pieces ----------
def t(x, y, s, size=16, fill=INK, family=SANS, weight="400", anchor="start", ls=None):
    extra = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{esc(str(s))}</text>')


def frame(name, w, h, title, desc, fig, heading, body):
    """Blueprint-sheet card: opaque cream background (safe in dark mode), grid, corner marks."""
    marks = "".join(
        f'<path d="M{x + 14 * dx} {y}H{x}V{y + 14 * dy}" fill="none" stroke="{COBALT}" stroke-width="2"/>'
        for x, y, dx, dy in [(14, 14, 1, 1), (w - 14, 14, -1, 1), (14, h - 14, 1, -1), (w - 14, h - 14, -1, -1)]
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f'<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24 0H0V24" fill="none" stroke="{GRID}" stroke-width="1"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" rx="8" fill="{PAPER}"/>'
        f'<rect width="{w}" height="{h}" rx="8" fill="url(#g)"/>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="7" fill="none" stroke="{EDGE}" stroke-width="2"/>'
        f'{marks}'
        + t(40, 40, fig, 14, COBALT, MONO, "700", ls=2)
        + t(128, 41, heading, 21, INK, SERIF)
        + f'<path d="M40 56H{w - 40}" stroke="{INK}" stroke-width="1"/>'
        + body + "</svg>"
    )
    ET.fromstring(svg)  # self-check: must be valid XML, otherwise the build fails
    (OUT / name).write_text(svg, encoding="utf-8")


def flow(nodes, xs, y, lines):
    """Cobalt route with nodes; first hollow, last filled, like the route on the banner."""
    out = [f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{COBALT}" stroke-width="3" fill="none"/>']
    for i, (name, sub) in enumerate(nodes):
        x = xs[i]
        last = i == len(nodes) - 1
        out.append(t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle"))
        out.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{COBALT if last else PAPER}" stroke="{COBALT}" stroke-width="3"/>')
        for j, line in enumerate(name.split("\n")):
            out.append(t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle"))
        out.append(t(x, y + 42 + lines * 21, sub, 14, MUTED, MONO, "400", "middle"))
    return "".join(out)


# ---------- static cards ----------
def project_cards():
    xs6 = [80 + 136 * i for i in range(6)]
    rain = [("Open-Meteo", "hourly weather"), ("Ingestion", "timestamped"), ("Validation", "+ quarantine"),
            ("Training", "MLflow · DVC"), ("FastAPI", "predictions"), ("Dashboard", "React · Vite")]
    lane = (f'<path d="M{xs6[3]} 200V228" stroke="{COBALT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<rect x="40" y="228" width="{W - 80}" height="68" rx="6" fill="none" stroke="{COBALT}" '
            f'stroke-width="1.5" stroke-dasharray="6 5"/>'
            + t(58, 253, "GITHUB ACTIONS", 14, COBALT, MONO, "700", ls=1)
            + t(58, 280, "pytest → DVC pull → retrain → validate metrics → register as Staging", 15, MUTED))
    frame("project-rain.svg", W, 326, "MLOps Rain Prediction pipeline",
          "From Open-Meteo through ingestion, validation, training with MLflow and DVC, and FastAPI to a React dashboard. "
          "A GitHub Actions workflow reruns training and registers candidate models as Staging.",
          "FIG. 01", "MLOps Rain Prediction: data flow", flow(rain, xs6, 126, 1) + lane)

    waste = [("Photo", "object image"), ("YOLO11", "candidate objects"), ("Confirmation", "by the user"),
             ("Guides +\nGemini", "evidence-checked"), ("One method", "reason + steps")]
    xs5 = [84 + 168 * i for i in range(5)]
    tags = t(W - 40, 252, "Reduce · Reuse · Recycle · Trash", 14, COBALT, MONO, "700", "end")
    frame("project-wastenot.svg", W, 284, "WasteNot AI pipeline",
          "YOLO11 finds candidate objects in a photo, the user confirms one, then reviewed guides and "
          "Gemini produce a single method: Reduce, Reuse, Recycle, or Trash.",
          "FIG. 02", "WasteNot AI: from photo to recommendation", flow(waste, xs5, 126, 2) + tags)

    traq = [("Video", "fixed camera"), ("YOLO", "detection"), ("ByteTrack", "track IDs"),
            ("Counting\nline", "A→B · B→A"), ("Congestion\nindicator", "zone + motion"), ("Streamlit", "interface")]
    frame("project-traq.svg", W, 248, "TRAQ Vehicle Tracking pipeline",
          "Fixed-camera video is detected by YOLO, tracked by ByteTrack, counted as vehicles cross a two-way virtual line, "
          "checked for congestion, and shown through Streamlit.",
          "FIG. 03", "TRAQ: from footage to counts", flow(traq, xs6, 126, 2))


def pillars():
    # (name, caption, shown in the projects above?) Captions for the last three come from the owner's own bio.
    items = [("AI/ML", "Rain Prediction", True), ("Computer\nVision", "WasteNot AI · TRAQ", True),
             ("Network\nInfrastructure", "deployment, config", False), ("5G", "infrastructure", False),
             ("AI-RAN", "Edge AI", False)]
    xs = [84 + 168 * i for i in range(5)]
    y = 122
    body = (f'<path d="M{xs[0]} {y}H{xs[1]}" stroke="{COBALT}" stroke-width="3"/>'
            f'<path d="M{xs[1]} {y}H{xs[-1]}" stroke="{COBALT}" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>')
    for i, (name, cap, solid) in enumerate(items):
        x = xs[i]
        body += t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle")
        body += (f'<circle cx="{x}" cy="{y}" r="9" fill="{COBALT if solid else PAPER}" stroke="{COBALT}" stroke-width="3"'
                 + ('' if solid else ' stroke-dasharray="4 3"') + '/>')
        for j, line in enumerate(name.split("\n")):
            body += t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle")
        body += t(x, y + 88, cap, 14, MUTED, MONO, "400", "middle")
    body += (f'<circle cx="46" cy="236" r="6" fill="{COBALT}"/>' + t(60, 241, "shown in the projects above", 14, MUTED)
             + f'<circle cx="336" cy="236" r="6" fill="{PAPER}" stroke="{COBALT}" stroke-width="2" stroke-dasharray="3 2"/>'
             + t(350, 241, "hands-on experience", 14, MUTED))
    frame("focus.svg", W, 268, "Areas of focus",
          "Five areas: AI/ML, Computer Vision, Network Infrastructure, 5G, and AI-RAN. AI/ML and Computer Vision "
          "appear in the projects above; the other three are hands-on experience outside them.",
          "FIG. 04", "Areas of focus", body)


# ---------- cards with live data ----------
def activity():
    q = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
         'weeks{contributionDays{date contributionCount}}}}}}' % USER)
    cal = api("/graphql", q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    rev = days[::-1]
    if rev and rev[0][1] == 0:  # today is not over yet, so do not break the streak
        rev = rev[1:]
    cur = 0
    for _, c in rev:
        if c == 0:
            break
        cur += 1
    best = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    active = sum(1 for _, c in days if c)

    nz = sorted(c for _, c in days if c) or [1]
    cuts = [nz[len(nz) // 4], nz[len(nz) // 2], nz[3 * len(nz) // 4]]

    def level(c):
        return 0 if c == 0 else min(4, 1 + sum(c > k for k in cuts))

    x0, y0, pitch = 40, 204, 14
    body = (t(40, 134, cal["totalContributions"], 64, COBALT, SERIF)
            + t(40, 160, "contributions in the last 12 months", 16, MUTED))
    for x, val, label in [(430, cur, "current streak"), (560, best, "longest streak"), (690, active, "active days")]:
        body += t(x, 120, val, 36, INK, SERIF) + t(x, 142, label, 14, MUTED)
    last_month_x = -99
    for i, w in enumerate(weeks):
        if w and w[0][0].day <= 7 and i * pitch - last_month_x >= 42:
            body += t(x0 + i * pitch, 194, MONTHS[w[0][0].month - 1], 14, MUTED, MONO)
            last_month_x = i * pitch
        for d, c in w:
            row = (d.weekday() + 1) % 7  # Sunday on the top row, like GitHub
            body += (f'<rect x="{x0 + i * pitch}" y="{y0 + row * pitch}" width="11" height="11" rx="2" '
                     f'fill="{HEAT[level(c)]}"/>')
    ly = y0 + 7 * pitch + 24
    body += t(40, ly + 11, "Contributions on the " + USER + " account", 14, MUTED)
    body += t(654, ly + 11, "less", 14, MUTED, anchor="end")
    for k in range(5):
        body += f'<rect x="{664 + k * 16}" y="{ly}" width="11" height="11" rx="2" fill="{HEAT[k]}"/>'
    body += t(W - 40, ly + 11, "more", 14, MUTED, anchor="end")
    h = ly + 40
    frame("activity.svg", W, h, "GitHub activity, 12 months",
          f"{cal['totalContributions']} contributions in the last 12 months; current streak {cur} days, "
          f"longest streak {best} days, {active} active days.",
          "FIG. 05", "Activity, 12 months", body)


def public_repos():
    repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
    return [r for r in repos if not r["fork"] and r["name"] != USER and r["size"] > 0]


def languages(repos):
    # Count per repo, not per byte: bytes let notebooks (embedded outputs) dominate the chart.
    count = Counter(r["language"] for r in repos if r["language"])
    rows = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    top = rows[0][1]
    body = ""
    for i, (lang, n) in enumerate(rows):
        y = 100 + i * 38
        body += t(40, y + 14, lang, 17, INK, SANS, "600")
        body += f'<rect x="250" y="{y}" width="{max(8, 440 * n // top)}" height="18" rx="3" fill="{COBALT}"/>'
        body += t(250 + max(8, 440 * n // top) + 12, y + 14, f"{n} repo" + ("s" if n > 1 else ""), 14, MUTED, MONO)
    h = 100 + len(rows) * 38 + 44
    body += t(40, h - 22, "Primary language per GitHub, one vote per public repo; not lines of code.", 14, MUTED)
    frame("languages.svg", W, h, "Primary language per repo",
          "Public repos by primary language: " + ", ".join(f"{l} {n}" for l, n in rows) + ".",
          "FIG. 06", "Primary language per repo", body)


def recent(repos):
    rows = sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:5]
    body = ""
    for i, r in enumerate(rows):
        y = 84 + i * 46
        body += f'<path d="M40 {y + 18}H{W - 40}" stroke="{EDGE}" stroke-width="1"/>'
        body += t(40, y + 6, r["name"], 17, INK, SANS, "600")
        body += t(470, y + 6, r["language"] or "", 14, MUTED, MONO)
        body += t(W - 40, y + 6, r["pushed_at"][:10], 14, MUTED, MONO, anchor="end")
    h = 84 + len(rows) * 46 + 14
    frame("recent-repos.svg", W, h, "Recently updated repos",
          "The five most recently updated public repos: " + ", ".join(r["name"] for r in rows) + ".",
          "FIG. 07", "Recent repos", body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    project_cards()
    pillars()
    activity()
    repos = public_repos()
    languages(repos)
    recent(repos)
    print("ok:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
