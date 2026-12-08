#!/usr/bin/env python3
"""Build the whole profile as ONE blueprint sheet: assets/profile.svg.

Stdlib only; runs the same locally and in GitHub Actions. Live data (activity) comes from the GitHub API; the header, project diagrams and field map are static.
"""
import datetime as dt
import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as esc

USER = "HUB37T"
OUT = Path(__file__).resolve().parent.parent / "assets"
W = 840
PAPER, INK, COBALT, MUTED, EDGE, GRID, TRACK = "#F5F0E6", "#171A20", "#2549C4", "#4A4F5A", "#CFC7B3", "#ECE6D6", "#E3DCC9"
HEAT = [TRACK, "#C3CFF0", "#8FA5E3", "#5272D3", COBALT]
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


def head(fig, heading, x0=40, x1=W - 40):
    """Section heading: FIG label, serif title, ink rule."""
    return (t(x0, 40, fig, 14, COBALT, MONO, "700", ls=2) + t(x0 + 88, 41, heading, 21, INK, SERIF)
            + f'<path d="M{x0} 56H{x1}" stroke="{INK}" stroke-width="1"/>')


def node(x, y, fill, dashed=False):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="{fill}" stroke="{COBALT}" stroke-width="3"'
            + (' stroke-dasharray="4 3"' if dashed else "") + "/>")


def flow(nodes, xs, y, lines):
    """Cobalt route with nodes; first hollow, last filled, like the route in the header."""
    out = [f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{COBALT}" stroke-width="3" fill="none"/>']
    for i, (name, sub) in enumerate(nodes):
        x = xs[i]
        out.append(t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle"))
        out.append(node(x, y, COBALT if i == len(nodes) - 1 else PAPER))
        for j, line in enumerate(name.split("\n")):
            out.append(t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle"))
        out.append(t(x, y + 42 + lines * 21, sub, 14, MUTED, MONO, "400", "middle"))
    return "".join(out)


# ---------- static sections: each returns (height, fragment) ----------
def header():
    y1, y2, x1, r = 226, 84, 752, 26
    route = (f'<path d="M40 {y1}H{x1 - r}A{r} {r} 0 0 0 {x1} {y1 - r}V{y2 + r}A{r} {r} 0 0 1 {x1 + r} {y2}H{W - 40}" '
             f'fill="none" stroke="{COBALT}" stroke-width="3"/>' + node(40, y1, PAPER) + node(W - 40, y2, COBALT))
    return 262, (t(40, 62, "HUB37T", 15, COBALT, SANS, "700", ls=6)
                 + t(38, 148, "Hubert Cendana", 76, INK, SERIF)
                 + t(40, 190, "AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN", 19, MUTED) + route)


def rain():
    xs = [80 + 136 * i for i in range(6)]
    nodes = [("Open-Meteo", "hourly weather"), ("Ingestion", "timestamped"), ("Validation", "+ quarantine"),
             ("Training", "MLflow · DVC"), ("FastAPI", "predictions"), ("Dashboard", "React · Vite")]
    lane = (f'<path d="M{xs[3]} 200V228" stroke="{COBALT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<rect x="40" y="228" width="{W - 80}" height="68" rx="6" fill="none" stroke="{COBALT}" '
            f'stroke-width="1.5" stroke-dasharray="6 5"/>'
            + t(58, 253, "GITHUB ACTIONS", 14, COBALT, MONO, "700", ls=1)
            + t(58, 280, "pytest → DVC pull → retrain → validate metrics → register as Staging", 15, MUTED))
    return 326, head("FIG. 01", "MLOps Rain Prediction: data flow") + flow(nodes, xs, 126, 1) + lane


def waste():
    xs = [84 + 168 * i for i in range(5)]
    nodes = [("Photo", "object image"), ("YOLO11", "candidate objects"), ("Confirmation", "by the user"),
             ("Guides +\nGemini", "evidence-checked"), ("One method", "reason + steps")]
    tags = t(W - 40, 252, "Reduce · Reuse · Recycle · Trash", 14, COBALT, MONO, "700", "end")
    return 284, head("FIG. 02", "WasteNot AI: from photo to recommendation") + flow(nodes, xs, 126, 2) + tags


def traq():
    xs = [80 + 136 * i for i in range(6)]
    nodes = [("Video", "fixed camera"), ("YOLO", "detection"), ("ByteTrack", "track IDs"),
             ("Counting\nline", "A→B · B→A"), ("Congestion\nindicator", "zone + motion"), ("Streamlit", "interface")]
    return 248, head("FIG. 03", "TRAQ: from footage to counts") + flow(nodes, xs, 126, 2)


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
        body += t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle") + node(x, y, COBALT if solid else PAPER, not solid)
        for j, line in enumerate(name.split("\n")):
            body += t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle")
        body += t(x, y + 88, cap, 14, MUTED, MONO, "400", "middle")
    body += (f'<circle cx="46" cy="236" r="6" fill="{COBALT}"/>' + t(60, 241, "shown in the projects above", 14, MUTED)
             + f'<circle cx="336" cy="236" r="6" fill="{PAPER}" stroke="{COBALT}" stroke-width="2" stroke-dasharray="3 2"/>'
             + t(350, 241, "hands-on experience", 14, MUTED))
    return 268, head("FIG. 04", "Areas of focus") + body


# ---------- sections with live data ----------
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
    body = (head("FIG. 05", "Activity, 12 months") + t(40, 134, cal["totalContributions"], 64, COBALT, SERIF)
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
    body += t(40, ly + 11, "Contributions on the " + USER + " account", 14, MUTED) + t(654, ly + 11, "less", 14, MUTED, anchor="end")
    for k in range(5):
        body += f'<rect x="{664 + k * 16}" y="{ly}" width="11" height="11" rx="2" fill="{HEAT[k]}"/>'
    body += t(W - 40, ly + 11, "more", 14, MUTED, anchor="end")
    return ly + 44, body


def bottom():
    """Two columns, like a drawing's lower zone: toolbox on the left, the open question on the right."""
    lx0, lx1, rx0, rx1 = 40, 400, 440, W - 40
    body = head("FIG. 06", "Toolbox", lx0, lx1) + head("FIG. 07", "Open question", rx0, rx1)
    # Every tool below appears in the READMEs of the three projects above.
    groups = [("ML + VISION", "scikit-learn · YOLO · ByteTrack · Gemini"),
              ("MLOPS", "MLflow · DVC · GitHub Actions · Docker"),
              ("BACKEND + WEB", "FastAPI · Streamlit · React · Vite"),
              ("LANGUAGES", "Python · TypeScript")]
    for i, (label, items) in enumerate(groups):
        y = 90 + i * 58
        body += (t(lx0, y + 12, label, 14, COBALT, MONO, "700", ls=1) + t(lx0, y + 38, items, 16, INK, SANS, "600")
                 + f'<path d="M{lx0} {y + 50}H{lx1}" stroke="{EDGE}" stroke-width="1"/>')
    for j, line in enumerate(["What does it take to", "run AI reliably at", "the network edge?"]):
        body += t(rx0, 100 + j * 36, line, 29, INK, SERIF)
    # (label, optional second line); the KV-cache thread comes from the owner's own description
    threads = [("Network deployment, system config", ""), ("5G infrastructure", ""),
               ("KV cache transfer between gNBs", "in 5G infrastructure"), ("Edge AI through AI-RAN", "")]
    ty, step = 226, 46
    body += (t(rx0, ty - 14, "THREADS I'M PULLING ON", 14, COBALT, MONO, "700", ls=1)
             + f'<path d="M{rx0 + 9} {ty + 14}V{ty + 14 + step * (len(threads) - 1)}" stroke="{COBALT}" stroke-width="3"/>')
    for k, (label, sub) in enumerate(threads):
        y = ty + 14 + k * step
        body += node(rx0 + 9, y, COBALT if k == len(threads) - 1 else PAPER) + t(rx0 + 32, y + 5, label, 16, INK, SANS, "600")
        if sub:
            body += t(rx0 + 32, y + 23, sub, 14, MUTED)
    return 422, body


# ---------- assemble ----------
def sheet():
    parts = [header(), rain(), waste(), traq(), pillars(), activity(), bottom()]
    y, out = 0, []
    for i, (h, frag) in enumerate(parts):
        if i:
            out.append(f'<path d="M0 {y}H{W}" stroke="{EDGE}" stroke-width="1.5"/>')
        out.append(f'<g transform="translate(0 {y})">{frag}</g>')
        y += h
    out.append(f'<rect x="40" y="{y + 6}" width="{W - 80}" height="40" fill="none" stroke="{INK}" stroke-width="1"/>'
               + t(56, y + 32, "HUB37T / README.md", 14, INK, MONO, "700")
               + t(W - 56, y + 32, "rebuilt daily by GitHub Actions", 14, MUTED, MONO, anchor="end"))
    h = y + 70
    marks = "".join(
        f'<path d="M{x + 14 * dx} {yy}H{x}V{yy + 14 * dy}" fill="none" stroke="{COBALT}" stroke-width="2"/>'
        for x, yy, dx, dy in [(14, 14, 1, 1), (W - 14, 14, -1, 1), (14, h - 14, 1, -1), (W - 14, h - 14, -1, -1)])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
           f'aria-labelledby="t d"><title id="t">Hubert Cendana (HUB37T): profile sheet</title>'
           f'<desc id="d">Header, three project pipelines (MLOps Rain Prediction, WasteNot AI, TRAQ), areas of focus, '
           f'GitHub activity, toolbox and an open question about running AI at the network edge.</desc>'
           f'<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse">'
           f'<path d="M24 0H0V24" fill="none" stroke="{GRID}" stroke-width="1"/></pattern></defs>'
           f'<rect width="{W}" height="{h}" rx="8" fill="{PAPER}"/><rect width="{W}" height="{h}" rx="8" fill="url(#g)"/>'
           f'{"".join(out)}<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="7" fill="none" stroke="{EDGE}" stroke-width="2"/>'
           f'{marks}</svg>')
    ET.fromstring(svg)  # self-check: must be valid XML, otherwise the build fails
    (OUT / "profile.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    sheet()
    print("ok: profile.svg")
