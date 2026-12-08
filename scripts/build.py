#!/usr/bin/env python3
"""Build the profile sheet as five stacked SVG slices, in a light and a dark theme.

Stdlib only; runs the same locally and in GitHub Actions. Slices butt against each other so they
read as one sheet, and each project slice can be wrapped in a link in the README. Live data
(activity) comes from the GitHub API; the rest is static. Animations are CSS inside the SVG and
switch off under prefers-reduced-motion. Also writes site/data.json for the Pages site.
"""
import datetime as dt
import functools
import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as esc

USER = "HUB37T"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
W = 840
THEMES = {
    "light": dict(PAPER="#F5F0E6", INK="#171A20", COBALT="#2549C4", MUTED="#4A4F5A", EDGE="#CFC7B3", GRID="#ECE6D6",
                  TRACK="#E3DCC9", PULSE="#9FB3F0", HEAT=["#E3DCC9", "#C3CFF0", "#8FA5E3", "#5272D3", "#2549C4"]),
    "dark": dict(PAPER="#0E1424", INK="#E9E5DA", COBALT="#7C9BFF", MUTED="#A3ACBF", EDGE="#2B3654", GRID="#141C32",
                 TRACK="#1E2844", PULSE="#E3EAFF", HEAT=["#1E2844", "#27407F", "#3558BF", "#5577EE", "#8FA9FF"]),
}
# GitHub draws SVGs inside <img>: no web fonts, so use system fonts.
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', system-ui, -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def apply_theme(name):
    globals().update(THEMES[name])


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


@functools.cache  # both themes and the site share one API call
def calendar():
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
    nz = sorted(c for _, c in days if c) or [1]
    cuts = [nz[len(nz) // 4], nz[len(nz) // 2], nz[3 * len(nz) // 4]]
    return dict(total=cal["totalContributions"], cur=cur, best=best, active=sum(1 for _, c in days if c),
                weeks=weeks, cuts=cuts)


def level(c, cuts):
    return 0 if c == 0 else min(4, 1 + sum(c > k for k in cuts))


# ---------- SVG pieces ----------
def t(x, y, s, size=16, fill=None, family=SANS, weight="400", anchor="start", ls=None):
    extra = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill or INK}" text-anchor="{anchor}"{extra}>{esc(str(s))}</text>')


def head(fig, heading, x0=40, x1=W - 40):
    """Section heading: FIG label, serif title, ink rule."""
    return (t(x0, 40, fig, 14, COBALT, MONO, "700", ls=2) + t(x0 + 88, 41, heading, 21, INK, SERIF)
            + f'<path d="M{x0} 56H{x1}" stroke="{INK}" stroke-width="1"/>')


def node(x, y, fill, dashed=False, ping=None):
    """Route node. ping=(delay, duration) adds a ripple; it is hidden under reduced motion."""
    ring = (f'<circle class="ping" cx="{x}" cy="{y}" r="9" style="animation-delay:{ping[0]}s;animation-duration:{ping[1]}s"/>'
            if ping else "")
    return ring + (f'<circle cx="{x}" cy="{y}" r="9" fill="{fill}" stroke="{COBALT}" stroke-width="3"'
                   + (' stroke-dasharray="4 3"' if dashed else "") + "/>")


def flow(nodes, xs, y, lines):
    """Cobalt route with a light pulse travelling along it; first node hollow, last filled with a ripple."""
    d = f"M{xs[0]} {y}H{xs[-1]}"
    out = [f'<path d="{d}" stroke="{COBALT}" stroke-width="3" fill="none"/><path class="pulse" d="{d}"/>']
    for i, (name, sub) in enumerate(nodes):
        x, last = xs[i], i == len(nodes) - 1
        out.append(t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle"))
        out.append(node(x, y, COBALT if last else PAPER, ping=(0, 2.4) if last else None))
        for j, line in enumerate(name.split("\n")):
            out.append(t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle"))
        out.append(t(x, y + 42 + lines * 21, sub, 14, MUTED, MONO, "400", "middle"))
    return "".join(out)


def style():
    return (f'<style>.pulse{{fill:none;stroke:{PULSE};stroke-width:3;stroke-linecap:round;stroke-dasharray:8 56;'
            f'animation:flow 2.8s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-64}}}}'
            f'.march{{animation:march 1.6s linear infinite}}@keyframes march{{to{{stroke-dashoffset:-12}}}}'
            f'.ping{{fill:none;stroke:{COBALT};stroke-width:2;transform-box:fill-box;transform-origin:center;'
            f'animation:ping 2.4s ease-out infinite;opacity:0}}'
            f'@keyframes ping{{0%{{transform:scale(1);opacity:.8}}100%{{transform:scale(2.8);opacity:0}}}}'
            f'.scan{{fill:{COBALT};opacity:0;animation:scan 7s linear infinite}}'
            f'@keyframes scan{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:.16}}94%{{opacity:.16}}'
            f'100%{{transform:translateX(728px);opacity:0}}}}'
            f'@media (prefers-reduced-motion:reduce){{.pulse,.ping,.scan{{display:none}}.march{{animation:none}}}}</style>')


# ---------- sections: each returns (height, fragment) ----------
def header():
    y1, y2, x1, r = 226, 84, 752, 26
    d = f"M40 {y1}H{x1 - r}A{r} {r} 0 0 0 {x1} {y1 - r}V{y2 + r}A{r} {r} 0 0 1 {x1 + r} {y2}H{W - 40}"
    route = (f'<path d="{d}" fill="none" stroke="{COBALT}" stroke-width="3"/><path class="pulse" d="{d}"/>'
             + node(40, y1, PAPER) + node(W - 40, y2, COBALT, ping=(0, 2.4)))
    return 262, (t(40, 62, "HUB37T", 15, COBALT, SANS, "700", ls=6) + t(38, 148, "Hubert Cendana", 76, INK, SERIF)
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
    solid = f"M{xs[0]} {y}H{xs[1]}"
    body = (f'<path d="{solid}" stroke="{COBALT}" stroke-width="3"/><path class="pulse" d="{solid}"/>'
            f'<path class="march" d="M{xs[1]} {y}H{xs[-1]}" stroke="{COBALT}" stroke-width="3" '
            f'stroke-dasharray="3 9" stroke-linecap="round"/>')
    for i, (name, cap, shown) in enumerate(items):
        x = xs[i]
        body += t(x, y - 30, f"{i + 1:02d}", 14, COBALT, MONO, "700", "middle") + node(x, y, COBALT if shown else PAPER, not shown)
        for j, line in enumerate(name.split("\n")):
            body += t(x, y + 38 + j * 21, line, 17, INK, SANS, "600", "middle")
        body += t(x, y + 88, cap, 14, MUTED, MONO, "400", "middle")
    body += (f'<circle cx="46" cy="236" r="6" fill="{COBALT}"/>' + t(60, 241, "shown in the projects above", 14, MUTED)
             + f'<circle cx="336" cy="236" r="6" fill="{PAPER}" stroke="{COBALT}" stroke-width="2" stroke-dasharray="3 2"/>'
             + t(350, 241, "hands-on experience", 14, MUTED))
    return 268, head("FIG. 04", "Areas of focus") + body


def activity():
    c = calendar()
    x0, y0, pitch = 40, 204, 14
    body = (head("FIG. 05", "Activity, 12 months") + t(40, 134, c["total"], 64, COBALT, SERIF)
            + t(40, 160, "contributions in the last 12 months", 16, MUTED))
    for x, val, label in [(430, c["cur"], "current streak"), (560, c["best"], "longest streak"), (690, c["active"], "active days")]:
        body += t(x, 120, val, 36, INK, SERIF) + t(x, 142, label, 14, MUTED)
    last_month_x = -99
    for i, w in enumerate(c["weeks"]):
        if w and w[0][0].day <= 7 and i * pitch - last_month_x >= 42:
            body += t(x0 + i * pitch, 194, MONTHS[w[0][0].month - 1], 14, MUTED, MONO)
            last_month_x = i * pitch
        for d, n in w:
            row = (d.weekday() + 1) % 7  # Sunday on the top row, like GitHub
            body += (f'<rect x="{x0 + i * pitch}" y="{y0 + row * pitch}" width="11" height="11" rx="2" '
                     f'fill="{HEAT[level(n, c["cuts"])]}"/>')
    body += f'<rect class="scan" x="{x0}" y="{y0 - 3}" width="14" height="{7 * pitch + 3}" rx="3"/>'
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
    # Every tool below appears in the READMEs of the three projects.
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
        body += (node(rx0 + 9, y, COBALT if k == len(threads) - 1 else PAPER, ping=(round(k * 0.9, 1), 3.6))
                 + t(rx0 + 32, y + 5, label, 16, INK, SANS, "600"))
        if sub:
            body += t(rx0 + 32, y + 23, sub, 14, MUTED)
    return 422, body


def footer():
    return 52, (f'<rect x="40" y="6" width="{W - 80}" height="40" fill="none" stroke="{INK}" stroke-width="1"/>'
                + t(56, 32, "HUB37T / README.md", 14, INK, MONO, "700")
                + t(W - 56, 32, "rebuilt daily by GitHub Actions", 14, MUTED, MONO, anchor="end"))


# ---------- slices ----------
SLICES = [
    ("header", "Hubert Cendana (HUB37T): AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN.", [header]),
    ("rain", "MLOps Rain Prediction pipeline: Open-Meteo, ingestion, validation, training with MLflow and DVC, FastAPI, "
             "React dashboard. A GitHub Actions workflow reruns training and registers candidate models as Staging.", [rain]),
    ("waste", "WasteNot AI pipeline: photo, YOLO11 detection, user confirmation, guides and Gemini, one handling method "
              "(Reduce, Reuse, Recycle, or Trash).", [waste]),
    ("traq", "TRAQ pipeline: fixed-camera video, YOLO detection, ByteTrack tracking, two-way counting line, congestion "
             "indicator, Streamlit interface.", [traq]),
    ("lower", "Areas of focus, GitHub activity for the last 12 months, toolbox, and an open question about running AI "
              "reliably at the network edge.", [pillars, activity, bottom, footer]),
]


def border(h, top, bottom, r=8):
    """Closed outline for the fill, plus an open stroke path that skips the edges where slices join."""
    tl, bl = (r if top else 0), (r if bottom else 0)
    fill = (f"M{tl} 0H{W - tl}" + (f"A{r} {r} 0 0 1 {W} {r}" if top else "") + f"V{h - bl}"
            + (f"A{r} {r} 0 0 1 {W - r} {h}" if bottom else "") + f"H{bl}"
            + (f"A{r} {r} 0 0 1 0 {h - r}" if bottom else "") + f"V{tl}" + (f"A{r} {r} 0 0 1 {r} 0" if top else "") + "Z")
    line = ((f"M0 {r}A{r} {r} 0 0 1 {r} 0H{W - r}A{r} {r} 0 0 1 {W} {r}" if top else f"M{W} 0")
            + f"V{h - bl}" + (f"A{r} {r} 0 0 1 {W - r} {h}H{r}A{r} {r} 0 0 1 0 {h - r}" if bottom else f"M0 {h}")
            + f"V{tl}")
    return fill, line


def marks(h, top, bottom):
    pts = ([(14, 14, 1, 1), (W - 14, 14, -1, 1)] if top else []) + ([(14, h - 14, 1, -1), (W - 14, h - 14, -1, -1)] if bottom else [])
    return "".join(f'<path d="M{x + 14 * dx} {y}H{x}V{y + 14 * dy}" fill="none" stroke="{COBALT}" stroke-width="2"/>'
                   for x, y, dx, dy in pts)


def build_theme(theme):
    apply_theme(theme)
    yoff = 0
    for n, (name, desc, makers) in enumerate(SLICES):
        top, bottom = n == 0, n == len(SLICES) - 1
        secs = [m() for m in makers]
        h = sum(s[0] for s in secs)
        y, body = 0, []
        for i, (sh, frag) in enumerate(secs):
            if i:
                body.append(f'<path d="M0 {y}H{W}" stroke="{EDGE}" stroke-width="1.5"/>')
            body.append(f'<g transform="translate(0 {y})">{frag}</g>')
            y += sh
        fill, line = border(h, top, bottom)
        if not top:  # a hairline at the seam keeps the slices reading as sections of one sheet
            body.append(f'<path d="M0 0.75H{W}" stroke="{EDGE}" stroke-width="1.5"/>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
               f'aria-labelledby="t d"><title id="t">{esc(name.title())}</title><desc id="d">{esc(desc)}</desc>{style()}'
               f'<defs><pattern id="g" width="24" height="24" y="{-yoff % 24}" patternUnits="userSpaceOnUse">'
               f'<path d="M24 0H0V24" fill="none" stroke="{GRID}" stroke-width="1"/></pattern></defs>'
               f'<path d="{fill}" fill="{PAPER}"/><rect width="{W}" height="{h}" fill="url(#g)"/>'
               f'{"".join(body)}<path d="{line}" fill="none" stroke="{EDGE}" stroke-width="4" clip-path="inset(0)"/>'
               f'{marks(h, top, bottom)}</svg>')
        ET.fromstring(svg)  # self-check: must be valid XML, otherwise the build fails
        (OUT / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
        yoff += h


def write_site_data():
    c = calendar()
    data = dict(total=c["total"], current_streak=c["cur"], longest_streak=c["best"], active_days=c["active"],
                weeks=[[[d.isoformat(), n] for d, n in w] for w in c["weeks"]], cuts=c["cuts"])
    site = ROOT / "site"
    if site.is_dir():
        (site / "data.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        build_theme(theme)
    write_site_data()
    print("ok:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
