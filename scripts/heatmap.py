"""Renders assets/heatmap.svg: an animated, dark contribution heatmap.

Reads the public contribution calendar (github.com/users/<user>/contributions),
the same data GitHub draws on the profile page, so no token is needed.
Run locally or from .github/workflows/heatmap.yml (daily).

    python scripts/heatmap.py [username]
"""
from __future__ import annotations

import datetime as dt
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GH_USER", "devantaris")

BG, PANEL, LINE, GRID = "#0B0C0F", "#14171D", "#232833", "#161A21"
INK, INK2, MUTE, DIM = "#F2F0EB", "#C9C6BF", "#8C93A1", "#4B5261"
ACC, CY, OK = "#FF4438", "#5CE1E6", "#3DDC97"
LEVELS = ["#171B22", "#4A1512", "#8A1F18", "#C92C22", "#FF4438"]
MONO = "ui-monospace,'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Hanken Grotesk','Inter','Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"


def fetch(user: str) -> list[tuple[dt.date, int, int]]:
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "Mozilla/5.0 (profile-heatmap)", "Accept": "text/html"},
    )
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        n = re.match(r"\s*([\d,]+)\s+contribution", m.group(2))
        counts[m.group(1)] = int(n.group(1).replace(",", "")) if n else 0
    days = []
    for m in re.finditer(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        tag = m.group(0)
        d = re.search(r'data-date="([\d-]+)"', tag)
        lv = re.search(r'data-level="(\d)"', tag)
        i = re.search(r'id="([^"]+)"', tag)
        if d and lv and i:
            days.append((dt.date.fromisoformat(d.group(1)), int(lv.group(1)), counts.get(i.group(1), 0)))
    if len(days) < 300:
        raise SystemExit(f"calendar parse failed: only {len(days)} days found")
    return sorted(days)


def streaks(days):
    longest = run = 0
    for _, _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur = 0
    seq = list(days)
    if seq and seq[-1][2] == 0:  # today may not have started yet
        seq = seq[:-1]
    for _, _, c in reversed(seq):
        if c == 0:
            break
        cur += 1
    return cur, longest


def render(days) -> str:
    W, H = 1200, 360
    total = sum(c for *_, c in days)
    active = sum(1 for *_, c in days if c > 0)
    best = max(days, key=lambda x: x[2])
    cur, longest = streaks(days)

    first = days[0][0]
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)  # Sunday-aligned columns
    cell, gap = 16, 4
    step = cell + gap
    gx, gy = 72, 132
    weeks = (days[-1][0] - start).days // 7 + 1
    gx = (W - weeks * step) // 2 + 16

    cols: dict[int, list[str]] = {}
    for d, lv, c in days:
        wk = (d - start).days // 7
        dow = (d.weekday() + 1) % 7
        x, y = gx + wk * step, gy + dow * step
        tip = f"{c} contribution{'s' if c != 1 else ''} on {d:%b %d, %Y}"
        cols.setdefault(wk, []).append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{LEVELS[lv]}"'
            f'{" stroke=%s stroke-opacity=.25" % chr(34) + ACC + chr(34) if lv == 4 else ""}><title>{tip}</title></rect>'
        )
    col_svg = "".join(
        f'<g class="c" style="animation-delay:{wk * 0.022:.3f}s">{"".join(v)}</g>' for wk, v in sorted(cols.items())
    )

    months, seen = [], None
    for wk in range(weeks):
        d = start + dt.timedelta(weeks=wk)
        if d.month != seen and (d.day <= 7 or wk == 0):
            seen = d.month
            if wk < weeks - 2:
                months.append(f'<text x="{gx + wk * step}" y="{gy - 12}">{d:%b}</text>')
    dows = "".join(f'<text x="{gx - 12}" y="{gy + i * step + 12}" text-anchor="end">{n}</text>' for i, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")])

    td, tlv, _ = days[-1]
    tx, ty = gx + ((td - start).days // 7) * step, gy + ((td.weekday() + 1) % 7) * step
    gw = weeks * step - gap
    gh = 7 * step - gap

    tiles = [
        (f"{total:,}", "CONTRIBUTIONS", "last 12 months"),
        (f"{cur}", "DAY STREAK", "current"),
        (f"{longest}", "LONGEST STREAK", "days in a row"),
        (f"{best[2]}", "BEST DAY", f"{best[0]:%b %d, %Y}"),
    ]
    stat_svg = []
    sx = gx
    for i, (num, lab, sub) in enumerate(tiles):
        stat_svg.append(
            f'<g class="s{i}"><text x="{sx}" y="70" font-family="{SANS}" font-size="40" font-weight="700" letter-spacing="-1.5" fill="{INK if i else ACC}">{num}</text>'
            f'<text x="{sx}" y="94" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.5" fill="{INK2}">{lab}'
            f'<tspan fill="{MUTE}" font-weight="400" letter-spacing=".5">  · {sub}</tspan></text></g>'
        )
        sx += 270

    legend_x = gx + gw - 5 * 20 - 74
    legend = (
        f'<text x="{legend_x}" y="{gy + gh + 34}" font-family="{MONO}" font-size="11" fill="{MUTE}" text-anchor="end">less</text>'
        + "".join(f'<rect x="{legend_x + 8 + i * 20}" y="{gy + gh + 22}" width="14" height="14" rx="3" fill="{c}"/>' for i, c in enumerate(LEVELS))
        + f'<text x="{legend_x + 8 + 5 * 20 + 4}" y="{gy + gh + 34}" font-family="{MONO}" font-size="11" fill="{MUTE}">more</text>'
        + f'<text x="{gx}" y="{gy + gh + 34}" font-family="{MONO}" font-size="11" fill="{DIM}">{active} active days · updated {dt.date.today():%d %b %Y} · github.com/{USER}</text>'
    )

    css = f"""
@keyframes pop{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
.c{{animation:pop .5s cubic-bezier(.2,.7,.2,1) both}}
.s0{{animation:pop .7s both}}.s1{{animation:pop .7s .1s both}}.s2{{animation:pop .7s .2s both}}.s3{{animation:pop .7s .3s both}}
@keyframes sweep{{0%{{transform:translateX(-80px);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateX({gw + 80}px);opacity:0}}}}
.sw{{animation:sweep 6s 1.6s cubic-bezier(.45,0,.55,1) infinite both}}
@keyframes pulse{{0%{{opacity:.9;transform:scale(1)}}70%,100%{{opacity:0;transform:scale(2.2)}}}}
.today{{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    body = (
        f'<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}"/></pattern>'
        f'<linearGradient id="swg" x1="0" x2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}" stop-opacity=".22"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="gw" cx=".12" cy=".1" r=".7"><stop offset="0" stop-color="{ACC}" stop-opacity=".10"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="gc"><rect x="{gx - 4}" y="{gy - 4}" width="{gw + 8}" height="{gh + 8}"/></clipPath></defs>'
        f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/><g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#g)" opacity=".8"/><rect width="{W}" height="{H}" fill="url(#gw)"/>'
        f'{"".join(stat_svg)}'
        f'<g font-family="{MONO}" font-size="11" fill="{MUTE}">{"".join(months)}{dows}</g>'
        f"{col_svg}"
        f'<rect x="{tx - 2}" y="{ty - 2}" width="{cell + 4}" height="{cell + 4}" rx="5" fill="none" stroke="{CY}" stroke-width="2"/>'
        f'<rect class="today" x="{tx}" y="{ty}" width="{cell}" height="{cell}" rx="4" fill="none" stroke="{CY}" stroke-width="2"/>'
        f'<g clip-path="url(#gc)"><rect class="sw" x="{gx - 80}" y="{gy - 4}" width="80" height="{gh + 8}" fill="url(#swg)"/></g>'
        f"{legend}</g>"
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{LINE}"/>'
    )
    title = f"{total:,} contributions in the last year. Current streak {cur} days, longest {longest} days."
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{css}</style>{body}</svg>"
    )


def main():
    days = fetch(USER)
    out = os.path.join(ROOT, "assets", "heatmap.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(days))
    print(f"wrote {out}: {len(days)} days, {sum(c for *_, c in days):,} contributions")


if __name__ == "__main__":
    main()
