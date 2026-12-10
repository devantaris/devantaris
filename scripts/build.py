"""Generates every animated SVG in assets/ for the GitHub profile README.

Run:  python scripts/build.py
Everything renders in the dark theme regardless of the viewer's GitHub theme.
No JavaScript, no external fonts: GitHub serves these through its image proxy,
so animation is CSS keyframes + SMIL only.
"""
from __future__ import annotations

import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

THEMES = {
    "dark": dict(
        bg="#0B0C0F", bg2="#111318", panel="#14171D", line="#232833", grid="#161A21",
        ink="#F2F0EB", ink2="#C9C6BF", mute="#8C93A1", dim="#4B5261",
        acc="#FF4438", cy="#5CE1E6", ok="#3DDC97", warn="#FFC24B", bad="#FF4D6D",
    ),
    "light": dict(
        bg="#F7F7F5", bg2="#EFEFEC", panel="#FFFFFF", line="#DEDCD6", grid="#ECEBE7",
        ink="#121212", ink2="#3A3A38", mute="#6B6B68", dim="#B3B1AB",
        acc="#D81E1E", cy="#0B8A94", ok="#12875A", warn="#B87A00", bad="#C81E45",
    ),
}

MONO = "ui-monospace,'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Hanken Grotesk','Inter','Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"


def e(s: str) -> str:
    return escape(s, quote=True)


def svg(w: int, h: int, body: str, css: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">'
        f"<title>{e(title)}</title><style>{css}</style>{body}</svg>"
    )


def base_css(t: dict) -> str:
    return f"""
.m{{font-family:{MONO}}} .s{{font-family:{SANS}}}
.ink{{fill:{t['ink']}}} .ink2{{fill:{t['ink2']}}} .mute{{fill:{t['mute']}}} .dim{{fill:{t['dim']}}}
.acc{{fill:{t['acc']}}} .cy{{fill:{t['cy']}}} .ok{{fill:{t['ok']}}} .warn{{fill:{t['warn']}}} .bad{{fill:{t['bad']}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes pulse{{0%{{r:5;opacity:1}}70%{{r:14;opacity:0}}100%{{r:14;opacity:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.blink{{animation:blink 1.06s steps(1) infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def grid(t, w, h, step=32, op=1.0):
    return (
        f'<defs><pattern id="g" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="{t["grid"]}" stroke-width="1"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" fill="url(#g)" opacity="{op}"/>'
    )


def frame(t, w, h, rx=18):
    return (
        f'<clipPath id="fr"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="{t["bg"]}"/>'
    ), f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="{t["line"]}"/>'


# --------------------------------------------------------------------------- hero
FEED = [
    ("txn_8f3a", "₹4,210", 0.03, 0.08, "APPROVE"),
    ("txn_1c07", "₹89,990", 0.41, 0.71, "ABSTAIN"),
    ("txn_a9d2", "₹1,150", 0.02, 0.05, "APPROVE"),
    ("txn_77e4", "₹12,400", 0.07, 0.12, "APPROVE"),
    ("txn_d15b", "₹2,48,000", 0.96, 0.09, "BLOCK"),
    ("txn_3b6f", "₹640", 0.01, 0.04, "APPROVE"),
    ("txn_c0aa", "₹23,999", 0.18, 0.22, "APPROVE"),
    ("txn_5e19", "₹7,300", 0.52, 0.64, "ABSTAIN"),
    ("txn_f2c8", "₹310", 0.04, 0.06, "APPROVE"),
    ("txn_09bd", "₹55,000", 0.11, 0.19, "APPROVE"),
    ("txn_6a41", "₹1,999", 0.06, 0.10, "APPROVE"),
    ("txn_e83c", "₹31,250", 0.89, 0.14, "BLOCK"),
    ("txn_4d7e", "₹8,800", 0.09, 0.15, "APPROVE"),
    ("txn_b2f0", "₹16,700", 0.47, 0.58, "ABSTAIN"),
]

PHRASES = [
    "routing payments across PSPs, never double-charging",
    "abstaining when the fraud evidence is thin",
    "grounding every legal answer in a citation",
    "sealing medical data in six cryptographic stages",
]


def typing(t, x, y, size=17, cycle=20.0):
    cw = size * 0.6
    n = len(PHRASES)
    slot = 1.0 / n
    out = []
    for i, p in enumerate(PHRASES):
        L = len(p)
        W = L * cw
        s = i * slot
        type_t = slot * 0.36
        hold_end = s + slot * 0.80
        del_t = slot * 0.12
        kt, vals = [], []
        if s > 0:
            kt.append(0.0)
            vals.append(0)
        for k in range(L + 1):
            kt.append(s + type_t * k / L)
            vals.append(k * cw)
        kt.append(hold_end)
        vals.append(W)
        steps = 12
        for k in range(1, steps + 1):
            kt.append(hold_end + del_t * k / steps)
            vals.append(W * (1 - k / steps))
        if kt[-1] < 1:
            kt.append(1.0)
            vals.append(0)
        kts = ";".join(f"{v:.4f}" for v in kt)
        vs = ";".join(f"{v:.1f}" for v in vals)
        xs = ";".join(f"{x + v:.1f}" for v in vals)
        # visibility: show only during own slot
        vis_kt = sorted({0.0, s, min(s + slot, 1.0), 1.0})
        vis = []
        for k in vis_kt:
            vis.append("1" if s <= k < s + slot - 1e-9 else "0")
        out.append(
            f'<clipPath id="tc{i}"><rect x="{x}" y="{y - size}" height="{size * 1.6}" width="0">'
            f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kts}" values="{vs}"/></rect></clipPath>'
            f'<text clip-path="url(#tc{i})" x="{x}" y="{y}" class="m ink2" font-size="{size}" textLength="{W:.1f}" lengthAdjust="spacingAndGlyphs">{e(p)}</text>'
            f'<g><animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{";".join(f"{k:.4f}" for k in vis_kt)}" values="{";".join(vis)}"/>'
            f'<rect class="blink" y="{y - size + 3}" width="{cw:.1f}" height="{size + 2}" fill="{t["acc"]}" x="{x}">'
            f'<animate attributeName="x" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kts}" values="{xs}"/></rect></g>'
        )
    return "".join(out)


def hero(t, name):
    W, H = 1200, 470
    bg, border = frame(t, W, H)
    verdict_col = {"APPROVE": t["ok"], "ABSTAIN": t["warn"], "BLOCK": t["bad"]}
    rowH = 30
    px, py, pw, ph = 690, 70, 470, 340
    feed_top = py + 92
    feed_h = ph - 92 - 44
    rows = []
    for rep in range(2):
        for j, (tid, amt, r, u, v) in enumerate(FEED):
            yy = feed_top + 20 + (rep * len(FEED) + j) * rowH
            c = verdict_col[v]
            rows.append(
                f'<g transform="translate(0 {yy})">'
                f'<text x="{px + 20}" class="m ink2" font-size="13">{tid}</text>'
                f'<text x="{px + 190}" class="m ink" font-size="13" text-anchor="end">{e(amt)}</text>'
                f'<text x="{px + 216}" class="m mute" font-size="13">{r:.2f}</text>'
                f'<rect x="{px + 266}" y="-9" width="64" height="6" rx="3" fill="{t["line"]}"/>'
                f'<rect x="{px + 266}" y="-9" width="{max(4, 64 * u):.0f}" height="6" rx="3" fill="{t["warn"] if u > .5 else t["cy"]}"/>'
                f'<rect x="{px + 352}" y="-15" width="98" height="20" rx="10" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".5"/>'
                f'<text x="{px + 401}" y="0" class="m" font-size="11" font-weight="700" fill="{c}" text-anchor="middle" letter-spacing="1">{v}</text>'
                f"</g>"
            )
    scroll = len(FEED) * rowH
    css = base_css(t) + f"""
@keyframes scroll{{from{{transform:translateY(0)}}to{{transform:translateY(-{scroll}px)}}}}
.feed{{animation:scroll {len(FEED) * 2.4:.1f}s linear infinite}}
.r1{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
.r2{{animation:rise .9s .15s cubic-bezier(.2,.7,.2,1) both}}
.r3{{animation:rise .9s .3s cubic-bezier(.2,.7,.2,1) both}}
.r4{{animation:rise .9s .45s cubic-bezier(.2,.7,.2,1) both}}
.r5{{animation:fade 1.2s .6s both}}
@keyframes gl{{0%,86%,100%{{opacity:0;transform:none}}87%{{opacity:.9;transform:translate(-6px,1px)}}88%{{opacity:.9;transform:translate(5px,-2px)}}89%{{opacity:0}}93%{{opacity:.8;transform:translate(7px,0)}}94%{{opacity:0}}}}
@keyframes gl2{{0%,86%,100%{{opacity:0;transform:none}}87%{{opacity:.9;transform:translate(6px,-1px)}}88%{{opacity:.9;transform:translate(-4px,2px)}}89%{{opacity:0}}93%{{opacity:.8;transform:translate(-7px,1px)}}94%{{opacity:0}}}}
.ga{{animation:gl 7s 2s infinite}} .gb{{animation:gl2 7s 2s infinite}}
@keyframes pk{{from{{transform:translateX(-60px)}}to{{transform:translateX(1260px)}}}}
.pk{{animation:pk 9s linear infinite}}
.dot{{animation:pulse 1.8s ease-out infinite}}
@keyframes sweep{{0%{{transform:translateY(0);opacity:0}}10%{{opacity:.5}}90%{{opacity:.5}}100%{{transform:translateY({feed_h}px);opacity:0}}}}
.sw{{animation:sweep 4.5s ease-in-out infinite}}
"""
    glow = (
        f'<defs><radialGradient id="gw" cx="0.18" cy="0.35" r="0.6"><stop offset="0" stop-color="{t["acc"]}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{t["acc"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="gw2" cx="0.85" cy="0.9" r="0.5"><stop offset="0" stop-color="{t["cy"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{t["cy"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fadeT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["panel"]}"/><stop offset="1" stop-color="{t["panel"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fadeB" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["panel"]}"/><stop offset="1" stop-color="{t["panel"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="swg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["cy"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["cy"]}" stop-opacity=".22"/></linearGradient>'
        f'</defs><rect width="{W}" height="{H}" fill="url(#gw)"/><rect width="{W}" height="{H}" fill="url(#gw2)"/>'
    )
    nm1, nm2 = "Devansh", "Kumar"

    def name_block(cls, fill):
        return (
            f'<g class="{cls}"><text x="52" y="196" class="s" font-size="104" font-weight="700" letter-spacing="-4" fill="{fill}">{nm1}</text>'
            f'<text x="52" y="292" class="s" font-size="104" font-weight="700" letter-spacing="-4" fill="{fill}">{nm2}<tspan fill="{t["acc"] if fill == t["ink"] else fill}">.</tspan></text></g>'
        )

    left = (
        f'<g class="r1"><text x="56" y="96" class="m acc" font-size="14" letter-spacing="2">BACKEND ENGINEER · APPLIED ML · IEEE AUTHOR</text></g>'
        f'<g class="r2">{name_block("ga", t["acc"])}{name_block("gb", t["cy"])}{name_block("", t["ink"])}'
        '</g>'
        f'<g class="r3"><text x="56" y="348" class="m acc" font-size="17" font-weight="700">$</text>'
        f'{typing(t, 80, 348)}</g>'
        f'<g class="r4"><rect x="52" y="378" width="372" height="34" rx="17" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        f'<circle cx="74" cy="395" r="5" fill="{t["ok"]}"/><circle class="dot" cx="74" cy="395" r="5" fill="none" stroke="{t["ok"]}" stroke-width="2"/>'
        f'<text x="90" y="400" class="m ink2" font-size="13">open to SWE roles &amp; internships · 2027</text></g>'
    )
    counts = {k: sum(1 for r in FEED if r[4] == k) for k in ("APPROVE", "ABSTAIN", "BLOCK")}
    panel = (
        f'<g class="r5"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        f'<circle cx="{px + 22}" cy="{py + 24}" r="5" fill="{t["bad"]}"/><circle cx="{px + 40}" cy="{py + 24}" r="5" fill="{t["warn"]}"/><circle cx="{px + 58}" cy="{py + 24}" r="5" fill="{t["ok"]}"/>'
        f'<text x="{px + 80}" y="{py + 29}" class="m ink" font-size="13" font-weight="700">mari.decide()</text>'
        f'<text x="{px + pw - 20}" y="{py + 29}" class="m mute" font-size="12" text-anchor="end">LIVE STREAM</text>'
        f'<circle class="blink" cx="{px + pw - 104}" cy="{py + 25}" r="4" fill="{t["acc"]}"/>'
        f'<line x1="{px}" x2="{px + pw}" y1="{py + 48}" y2="{py + 48}" stroke="{t["line"]}"/>'
        f'<g class="m mute" font-size="10.5" letter-spacing="1.5"><text x="{px + 20}" y="{py + 74}">TXN</text>'
        f'<text x="{px + 190}" y="{py + 74}" text-anchor="end">AMOUNT</text><text x="{px + 216}" y="{py + 74}">RISK</text>'
        f'<text x="{px + 266}" y="{py + 74}">UNCERTAINTY</text><text x="{px + 401}" y="{py + 74}" text-anchor="middle">ROUTE</text></g>'
        f'<clipPath id="fc"><rect x="{px}" y="{feed_top}" width="{pw}" height="{feed_h}"/></clipPath>'
        f'<g clip-path="url(#fc)"><g class="feed">{"".join(rows)}</g>'
        f'<rect class="sw" x="{px}" y="{feed_top - 30}" width="{pw}" height="30" fill="url(#swg)"/></g>'
        f'<rect x="{px + 1}" y="{feed_top}" width="{pw - 2}" height="26" fill="url(#fadeT)"/>'
        f'<rect x="{px + 1}" y="{feed_top + feed_h - 26}" width="{pw - 2}" height="26" fill="url(#fadeB)"/>'
        f'<line x1="{px}" x2="{px + pw}" y1="{py + ph - 44}" y2="{py + ph - 44}" stroke="{t["line"]}"/>'
        f'<text x="{px + 20}" y="{py + ph - 17}" class="m mute" font-size="12">risk × uncertainty → route · 0.9851 ROC-AUC</text>'
        f'<text x="{px + pw - 20}" y="{py + ph - 17}" class="m" font-size="12" text-anchor="end">'
        f'<tspan fill="{t["ok"]}">{counts["APPROVE"]}</tspan><tspan class="dim"> / </tspan><tspan fill="{t["warn"]}">{counts["ABSTAIN"]}</tspan>'
        f'<tspan class="dim"> / </tspan><tspan fill="{t["bad"]}">{counts["BLOCK"]}</tspan></text></g>'
    )
    top = (
        f'<text x="56" y="40" class="m dim" font-size="12" letter-spacing="1">~/devantaris  ·  README.md</text>'
        f'<text x="{W - 40}" y="40" class="m dim" font-size="12" text-anchor="end" letter-spacing="1">GREATER NOIDA, IN  ·  B.TECH CSE \'28</text>'
    )
    pk = "".join(
        f'<g class="pk" style="animation-delay:-{d}s"><rect x="0" y="{H - 30}" width="{w}" height="3" rx="1.5" fill="{c}"/></g>'
        for d, w, c in [(0, 34, t["acc"]), (2.2, 18, t["cy"]), (4.1, 46, t["acc"]), (6.3, 22, t["ok"]), (7.6, 12, t["cy"])]
    )
    strip = (
        f'<line x1="0" x2="{W}" y1="{H - 28.5}" y2="{H - 28.5}" stroke="{t["line"]}"/>{pk}'
    )
    body = f'{bg}<g clip-path="url(#fr)">{grid(t, W, H, 40, .9)}{glow}{top}{left}{panel}{strip}</g>{border}'
    return svg(W, H, body, css, f"{name}: backend engineer and applied-ML builder")


# --------------------------------------------------------------------------- stats
def stats(t):
    W, H = 1200, 230
    bg, border = frame(t, W, H)
    tiles = [
        ("0.9851", "ROC-AUC", "MARI · 284,807 card transactions", "roc"),
        ("0", "DOUBLE CHARGES", "LedgerSwitch · multi-PSP ledger", "ledger"),
        ("2", "IEEE PAPERS", "InterSys 2026 · IEEE Access (review)", "papers"),
        ("3,000+", "ATTENDEES", "Global AI Summit 2.0 · as IEEE chair", "crowd"),
    ]
    tw, gap, x0 = 270, 20, 30
    parts = []
    css = base_css(t) + """
.t0{animation:rise .8s both}.t1{animation:rise .8s .12s both}.t2{animation:rise .8s .24s both}.t3{animation:rise .8s .36s both}
.dr{stroke-dasharray:400;stroke-dashoffset:400;animation:draw 2.2s .5s cubic-bezier(.3,.6,.2,1) forwards}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
.bar{transform-box:fill-box;transform-origin:bottom;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both}
.dot{animation:pulse 1.8s ease-out infinite}
@keyframes ping{0%,100%{opacity:.25}50%{opacity:1}}
.pg{animation:ping 2.4s ease-in-out infinite}
"""
    for i, (num, lab, sub, kind) in enumerate(tiles):
        x = x0 + i * (tw + gap)
        y = 30
        g = [f'<g class="t{i}"><rect x="{x}" y="{y}" width="{tw}" height="170" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>']
        g.append(f'<text x="{x + 20}" y="{y + 28}" class="m dim" font-size="11" letter-spacing="1.5">0{i + 1}</text>')
        g.append(f'<text x="{x + 20}" y="{y + 86}" class="s ink" font-size="50" font-weight="700" letter-spacing="-2">{e(num)}</text>')
        g.append(f'<text x="{x + 20}" y="{y + 118}" class="m acc" font-size="12" font-weight="700" letter-spacing="1.5">{e(lab)}</text>')
        g.append(f'<text x="{x + 20}" y="{y + 146}" class="m mute" font-size="11.5">{e(sub)}</text>')
        vx, vy = x + tw - 86, y + 20  # 66x66 viz box
        if kind == "roc":
            g.append(f'<rect x="{vx}" y="{vy}" width="66" height="66" fill="none" stroke="{t["line"]}"/>'
                     f'<line x1="{vx}" y1="{vy + 66}" x2="{vx + 66}" y2="{vy}" stroke="{t["dim"]}" stroke-dasharray="3 3"/>'
                     f'<path class="dr" d="M{vx} {vy + 66} C{vx + 2} {vy + 10},{vx + 10} {vy + 2},{vx + 66} {vy}" fill="none" stroke="{t["acc"]}" stroke-width="2.5"/>')
        elif kind == "ledger":
            pts = [(vx + k * 11, vy + 33 + (8 if k % 2 else -8) * (1 if k < 3 else .5) * (1 if k < 5 else 0)) for k in range(7)]
            d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
            g.append(f'<line x1="{vx}" x2="{vx + 66}" y1="{vy + 33}" y2="{vy + 33}" stroke="{t["line"]}"/>'
                     f'<path class="dr" d="{d}" fill="none" stroke="{t["cy"]}" stroke-width="2"/>'
                     f'<text x="{vx + 33}" y="{vy + 62}" class="m mute" font-size="9.5" text-anchor="middle">Σdr−Σcr=0</text>'
                     f'<circle cx="{vx + 66}" cy="{vy + 33}" r="4" fill="{t["ok"]}"/><circle class="dot" cx="{vx + 66}" cy="{vy + 33}" r="5" fill="none" stroke="{t["ok"]}" stroke-width="2"/>')
        elif kind == "papers":
            g.append(f'<rect x="{vx + 6}" y="{vy + 4}" width="40" height="52" rx="3" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
                     f'<rect x="{vx + 20}" y="{vy + 12}" width="40" height="52" rx="3" fill="{t["panel"]}" stroke="{t["acc"]}"/>'
                     + "".join(f'<rect class="pg" style="animation-delay:{k * .3}s" x="{vx + 26}" y="{vy + 22 + k * 8}" width="{28 - (k % 2) * 8}" height="3" rx="1.5" fill="{t["dim"]}"/>' for k in range(4)))
        else:
            hs = [12, 18, 15, 26, 34, 44, 58]
            g.append("".join(f'<rect class="bar" style="animation-delay:{.4 + k * .1:.1f}s" x="{vx + k * 9.5:.1f}" y="{vy + 66 - h}" width="6" height="{h}" rx="1.5" fill="{t["acc"] if k == 6 else t["dim"]}"/>' for k, h in enumerate(hs)))
        g.append("</g>")
        parts.append("".join(g))
    body = f'{bg}<g clip-path="url(#fr)">{grid(t, W, H, 40, .7)}{"".join(parts)}</g>{border}'
    return svg(W, H, body, css, "Selected numbers: 0.9851 ROC-AUC, zero double charges, 2 IEEE papers, 3,000+ summit attendees")


# --------------------------------------------------------------------------- section header
def header(t, idx, title, sub):
    W, H = 1200, 92
    css = base_css(t) + """
.ln{stroke-dasharray:1200;stroke-dashoffset:1200;animation:draw 1.6s .2s cubic-bezier(.3,.6,.2,1) forwards}
@keyframes run{from{transform:translateX(0)}to{transform:translateX(1100px)}}
.rn{animation:run 6s 1.8s linear infinite}
"""
    tw = len(title) * 19
    body = (
        f'<text x="6" y="50" class="m acc" font-size="15" font-weight="700" letter-spacing="2">{idx}</text>'
        f'<text x="46" y="54" class="s ink" font-size="34" font-weight="700" letter-spacing="-1">{e(title)}</text>'
        f'<text x="{60 + tw}" y="53" class="m mute" font-size="14">{e(sub)}</text>'
        f'<line class="ln" x1="6" x2="{W - 6}" y1="78" y2="78" stroke="{t["line"]}" stroke-width="1.5"/>'
        f'<g class="rn"><rect x="6" y="76.5" width="60" height="3" rx="1.5" fill="{t["acc"]}"/></g>'
        f'<circle cx="{W - 10}" cy="78" r="4" fill="{t["acc"]}"/>'
    )
    return svg(W, H, body, css, f"{title}: {sub}")


# --------------------------------------------------------------------------- project cards
def viz_mari(t):
    lanes = [("APPROVE", 36, t["ok"]), ("ABSTAIN", 92, t["warn"]), ("BLOCK", 148, t["bad"])]
    o = [f'<circle cx="230" cy="92" r="22" fill="{t["panel"]}" stroke="{t["acc"]}" stroke-width="2"/>'
         f'<text x="230" y="97" class="m acc" font-size="13" font-weight="700" text-anchor="middle">r×σ</text>'
         f'<path d="M30 92H208" stroke="{t["line"]}" stroke-width="2"/>']
    for k, (lab, y, c) in enumerate(lanes):
        o.append(f'<path id="ml{k}" d="M30 92 L208 92 C290 92,300 {y},380 {y} L500 {y}" fill="none" stroke="{c}" stroke-opacity=".35" stroke-width="2"/>'
                 f'<rect x="506" y="{y - 12}" width="76" height="24" rx="12" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".6"/>'
                 f'<text x="544" y="{y + 4}" class="m" fill="{c}" font-size="11" font-weight="700" text-anchor="middle" letter-spacing="1">{lab}</text>')
    plan = [(0, 0), (0, .5), (1, 1.1), (0, 1.6), (0, 2.1), (2, 2.7), (0, 3.2), (1, 3.8), (0, 4.4)]
    for lane, beg in plan:
        c = lanes[lane][2]
        o.append(f'<circle r="5" fill="{c}" opacity="0"><set attributeName="opacity" to="1" begin="{beg}s"/><animateMotion dur="5s" begin="{beg}s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1" keyTimes="0;1" keySplines=".4 0 .6 1"><mpath xlink:href="#ml{lane}" href="#ml{lane}"/></animateMotion></circle>')
    return "".join(o)


def viz_ledger(t):
    psps = [("PSP·A", 40), ("PSP·B", 92), ("PSP·C", 144)]
    o = []
    cyc = 9
    for k, (lab, y) in enumerate(psps):
        down = k == 1
        node_style = f'style="animation:down {cyc}s infinite"' if down else ""
        o.append(f'<path id="lp{k}" d="M96 {y} C180 {y},200 92,268 92" fill="none" stroke="{t["line"]}" stroke-width="2" {node_style}/>')
        o.append(f'<g {node_style}><rect x="24" y="{y - 14}" width="72" height="28" rx="6" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<text x="60" y="{y + 4}" class="m ink2" font-size="11.5" text-anchor="middle">{lab}</text></g>')
    o.append(f'<g style="animation:downx {cyc}s infinite"><text x="60" y="122" class="m bad" font-size="10" text-anchor="middle" font-weight="700">TIMEOUT</text></g>')
    o.append(f'<rect x="268" y="70" width="84" height="44" rx="8" fill="{t["panel"]}" stroke="{t["acc"]}" stroke-width="2"/>'
             f'<text x="310" y="97" class="m acc" font-size="12" font-weight="700" text-anchor="middle">SWITCH</text>'
             f'<path id="lo" d="M352 92 H420" stroke="{t["line"]}" stroke-width="2"/>')
    # ledger book
    o.append(f'<rect x="420" y="28" width="160" height="128" rx="8" fill="{t["panel"]}" stroke="{t["line"]}"/>'
             f'<text x="460" y="50" class="m mute" font-size="10.5" text-anchor="middle" letter-spacing="1">DEBIT</text>'
             f'<text x="540" y="50" class="m mute" font-size="10.5" text-anchor="middle" letter-spacing="1">CREDIT</text>'
             f'<line x1="500" x2="500" y1="38" y2="128" stroke="{t["line"]}"/>')
    for r in range(4):
        d = .9 + r * 2.0
        o.append(f'<g style="animation:entry {cyc}s {d:.1f}s infinite;opacity:0"><rect x="436" y="{62 + r * 15}" width="{44 - r * 5}" height="6" rx="3" fill="{t["cy"]}"/>'
                 f'<rect x="516" y="{62 + r * 15}" width="{44 - r * 5}" height="6" rx="3" fill="{t["cy"]}"/></g>')
    o.append(f'<line x1="430" x2="570" y1="132" y2="132" stroke="{t["line"]}"/>'
             f'<text x="500" y="148" class="m ok" font-size="11" text-anchor="middle" font-weight="700">Σdr = Σcr ✓</text>')
    f = 1.6 / cyc
    for k, beg in [(0, 0), (2, .8), (1, 1.2), (0, 2.0), (2, 2.8), (0, 3.4), (2, 3.9), (1, 4.0), (0, 4.6), (2, 5.4), (1, 6.6), (0, 7.2), (2, 8.0)]:
        wrap = f'<g style="animation:downp {cyc}s infinite">' if k == 1 else "<g>"
        o.append(f'{wrap}<circle r="4.5" fill="{t["cy"]}" opacity="0">'
                 f'<animateMotion dur="{cyc}s" begin="{beg}s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;{f:.4f};1" calcMode="linear"><mpath xlink:href="#lp{k}" href="#lp{k}"/></animateMotion>'
                 f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{f * .95:.4f};{f:.4f};1" dur="{cyc}s" begin="{beg}s" repeatCount="indefinite"/></circle></g>')
    return "".join(o)


LEDGER_CSS = """
@keyframes down{0%,30%,62%,100%{opacity:1}34%,58%{opacity:.25}}
@keyframes downx{0%,32%,60%,100%{opacity:0}35%,57%{opacity:1}}
@keyframes downp{0%,30%,62%,100%{opacity:1}34%,58%{opacity:0}}
@keyframes entry{0%{opacity:0}6%,80%{opacity:1}92%,100%{opacity:0}}
"""


def viz_legal(t):
    o = [f'<rect x="24" y="74" width="150" height="36" rx="18" fill="{t["panel"]}" stroke="{t["acc"]}" stroke-width="1.5"/>'
         f'<text x="99" y="96" class="m ink2" font-size="11.5" text-anchor="middle">"limitation period?"</text>']
    docs = [28, 58, 88, 118, 148]
    hit = {1: t["acc"], 3: t["cy"]}
    for k, y in enumerate(docs):
        cls = f'style="animation:hl{k} 6s infinite"' if k in hit else ""
        o.append(f'<path d="M174 92 C210 92,214 {y + 6},248 {y + 6}" fill="none" stroke="{hit.get(k, t["line"])}" stroke-opacity="{.8 if k in hit else .7}" stroke-width="{2 if k in hit else 1.2}" {cls}/>'
                 f'<rect x="248" y="{y - 4}" width="110" height="20" rx="4" fill="{t["panel"]}" stroke="{hit.get(k, t["line"])}" {cls}/>'
                 f'<rect x="256" y="{y + 3}" width="{70 - (k * 13) % 30}" height="5" rx="2.5" fill="{t["dim"]}"/>'
                 f'<text x="350" y="{y + 10}" class="m mute" font-size="9" text-anchor="end">§{k + 1}</text>')
    o.append(f'<path d="M358 {docs[1] + 6} C390 {docs[1] + 6},392 92,420 92 M358 {docs[3] + 6} C390 {docs[3] + 6},392 92,420 92" fill="none" stroke="{t["ink2"]}" stroke-opacity=".5" stroke-width="1.5"/>')
    o.append(f'<rect x="420" y="40" width="160" height="104" rx="8" fill="{t["panel"]}" stroke="{t["line"]}"/>'
             f'<text x="434" y="60" class="m mute" font-size="10" letter-spacing="1">ANSWER</text>')
    for r, w in enumerate([128, 110, 120, 70]):
        o.append(f'<line x1="434" x2="{434 + w}" y1="{76 + r * 14}" y2="{76 + r * 14}" stroke="{t["dim"]}" stroke-width="5" stroke-linecap="round" style="stroke-dasharray:140;stroke-dashoffset:140;animation:ans 6s {1.6 + r * .25:.2f}s infinite"/>')
    o.append(f'<g style="animation:cit 6s infinite"><rect x="510" y="112" width="28" height="18" rx="4" fill="{t["acc"]}"/><text x="524" y="125" class="m" fill="{t["bg"]}" font-size="10" font-weight="700" text-anchor="middle">§2</text>'
             f'<rect x="542" y="112" width="28" height="18" rx="4" fill="{t["cy"]}"/><text x="556" y="125" class="m" fill="{t["bg"]}" font-size="10" font-weight="700" text-anchor="middle">§4</text></g>')
    return "".join(o)


LEGAL_CSS = """
@keyframes hl1{0%,10%{opacity:.25}18%,100%{opacity:1}}
@keyframes hl3{0%,18%{opacity:.25}26%,100%{opacity:1}}
@keyframes ans{0%{stroke-dashoffset:140}20%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}
@keyframes cit{0%,55%{opacity:0;transform:translateY(4px)}62%,92%{opacity:1;transform:none}100%{opacity:0}}
"""


def viz_vivek(t):
    toks = ["yeh", "comment", "toh", "bilkul", "galat", "hai", "yaar"]
    o = []
    x = 24
    ws = []
    for tk in toks:
        w = len(tk) * 8.4 + 18
        ws.append((x, w))
        x += w + 6
    heat = [.15, .55, .1, .35, .8, .1, .25]
    for k, ((x, w), tk) in enumerate(zip(ws, toks)):
        o.append(f'<rect x="{x:.0f}" y="40" width="{w:.0f}" height="30" rx="6" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<rect x="{x:.0f}" y="40" width="{w:.0f}" height="30" rx="6" fill="{t["acc"]}" style="opacity:0;animation:heat{k} 5s infinite"/>'
                 f'<text x="{x + w / 2:.0f}" y="60" class="m ink" font-size="14" text-anchor="middle">{tk}</text>')
    o.append(f'<text x="24" y="104" class="m mute" font-size="10.5" letter-spacing="1">TOKEN ATTRIBUTION · ROMANIZED HINGLISH</text>')
    o.append(f'<rect x="24" y="120" width="{x - 30:.0f}" height="8" rx="4" fill="{t["line"]}"/>'
             f'<rect x="24" y="120" width="{x - 30:.0f}" height="8" rx="4" fill="{t["ok"]}" style="transform-origin:24px 0;animation:conf 5s infinite"/>'
             f'<text x="24" y="152" class="m ok" font-size="12" font-weight="700" letter-spacing="1">NOT HATE · 0.97</text>'
             f'<text x="{x - 6:.0f}" y="152" class="m mute" font-size="11" text-anchor="end">GRPO-aligned rationale</text>')
    shift = (600 - (ws[-1][0] + ws[-1][1] - 24)) / 2 - 24
    return f'<g transform="translate({shift:.0f} 0)">' + "".join(o) + "</g>", "".join(
        f"@keyframes heat{k}{{0%,{8 + k * 6}%{{opacity:0}}{14 + k * 6}%,80%{{opacity:{h * .55:.2f}}}95%,100%{{opacity:0}}}}" for k, h in enumerate(heat)
    ) + "@keyframes conf{0%,50%{transform:scaleX(0)}70%,92%{transform:scaleX(.97)}100%{transform:scaleX(0)}}"


def viz_crypto(t):
    stages = ["INGEST", "HASH", "AES-GCM", "HMAC", "RSA-OAEP", "SEAL"]
    o = [f'<path id="cp" d="M40 78 H560" stroke="{t["line"]}" stroke-width="2"/>']
    bw = 80
    for k, s in enumerate(stages):
        x = 24 + k * 92
        o.append(f'<rect x="{x}" y="58" width="{bw}" height="40" rx="7" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<rect x="{x}" y="58" width="{bw}" height="40" rx="7" fill="none" stroke="{t["acc"]}" stroke-width="2" style="opacity:0;animation:st 6s {k * .55:.2f}s infinite"/>'
                 f'<text x="{x + bw / 2}" y="83" class="m ink2" font-size="10.5" font-weight="700" text-anchor="middle">{s}</text>'
                 f'<text x="{x + bw / 2}" y="48" class="m dim" font-size="9.5" text-anchor="middle">0{k + 1}</text>')
    o.append(f'<g style="animation:pkt 6s linear infinite"><rect x="18" y="72" width="12" height="12" rx="2" fill="{t["acc"]}"/></g>')
    hexs = "a3f9 0c1e 77b2 e4d0 91aa 5f3c 2b08 c6e1 d93f 4a70 18be f05d 6c29 b3e7 0e94 aa51 " * 2
    o.append(f'<clipPath id="hx"><rect x="24" y="118" width="552" height="40"/></clipPath><g clip-path="url(#hx)">'
             f'<g style="animation:hex 14s linear infinite"><text x="24" y="134" class="m dim" font-size="12" letter-spacing="2">{hexs}</text>'
             f'<text x="24" y="152" class="m dim" font-size="12" letter-spacing="2" opacity=".6">{hexs[40:] + hexs[:40]}</text></g></g>')
    return "".join(o)


CRYPTO_CSS = """
@keyframes st{0%{opacity:0}4%{opacity:1}20%{opacity:.0}100%{opacity:0}}
@keyframes pkt{0%{transform:translateX(0);opacity:1}55%{transform:translateX(552px);opacity:1}60%,100%{transform:translateX(552px);opacity:0}}
@keyframes hex{from{transform:translateX(0)}to{transform:translateX(-560px)}}
"""


def viz_satya(t):
    fields = [("NET QTY", "500 g", True), ("MRP (incl. taxes)", "₹ 120.00", True), ("MFG / PACKED", "09 / 2026", True),
              ("MANUFACTURER", "Acme Foods, IN", True), ("CONSUMER CARE", "missing", False)]
    o = [f'<rect x="40" y="22" width="300" height="146" rx="8" fill="{t["panel"]}" stroke="{t["line"]}"/>']
    for k, (f, v, ok) in enumerate(fields):
        y = 46 + k * 26
        o.append(f'<text x="56" y="{y}" class="m mute" font-size="10.5" letter-spacing=".5">{e(f)}</text>'
                 f'<text x="236" y="{y}" class="m {"ink2" if ok else "bad"}" font-size="11" text-anchor="end">{e(v)}</text>'
                 f'<g style="opacity:0;animation:chk{k} 6s infinite"><circle cx="314" cy="{y - 4}" r="9" fill="{t["ok"] if ok else t["bad"]}"/>'
                 f'<text x="314" y="{y}" class="m" fill="{t["bg"]}" font-size="11" font-weight="700" text-anchor="middle">{"✓" if ok else "✗"}</text></g>')
    o.append(f'<g style="animation:scan 6s infinite"><rect x="40" y="22" width="300" height="3" fill="{t["cy"]}"/>'
             f'<rect x="40" y="25" width="300" height="20" fill="{t["cy"]}" opacity=".12"/></g>')
    o.append(f'<text x="380" y="56" class="m mute" font-size="10.5" letter-spacing="1">OCR ENGINE A + B</text>'
             f'<text x="380" y="92" class="s ink" font-size="34" font-weight="700" letter-spacing="-1">4/5</text>'
             f'<text x="380" y="114" class="m mute" font-size="11">rules passed</text>'
             f'<text x="380" y="146" class="m bad" font-size="11" font-weight="700" style="opacity:0;animation:chk4 6s infinite">flag → consumer-care field</text>')
    return "".join(o), "@keyframes scan{0%{transform:translateY(0);opacity:1}70%{transform:translateY(124px);opacity:1}78%,100%{transform:translateY(124px);opacity:0}}" + "".join(
        f"@keyframes chk{k}{{0%,{10 + k * 13}%{{opacity:0}}{14 + k * 13}%,92%{{opacity:1}}100%{{opacity:0}}}}" for k in range(5))


PROJECTS = [
    ("01", "MARI", "Staged fraud engine", ["Risk × uncertainty routing for card fraud:", "0.9851 ROC-AUC, zero false auto-blocks."],
     ["Python", "FastAPI", "XGBoost", "SHAP"], "mari"),
    ("02", "LedgerSwitch", "Payment switch + ledger", ["Multi-PSP payment switch on a double-entry", "ledger. Fails over, never double-charges."],
     ["Java 21", "Spring Boot", "Kafka", "Postgres"], "ledger"),
    ("03", "LegalIQ", "Legal document intelligence", ["Multi-tenant legal RAG: hybrid retrieval and", "answers grounded in a cited source."],
     ["pgvector", "BM25", "vLLM", "FastAPI"], "legal"),
    ("04", "Vivek", "Explainable hate-speech detection", ["Reward-aligned classifier that explains itself,", "built for Romanized Hinglish."],
     ["PyTorch", "LoRA", "GRPO/DPO", "MuRIL"], "vivek"),
    ("05", "CryptoFlow", "Medical data pipeline", ["Six-stage cryptographic pipeline for medical", "bundles with cross-modal HMAC binding."],
     ["AES-256-GCM", "HMAC", "RSA-OAEP", "DICOM"], "crypto"),
    ("06", "SatyaLabel", "Compliance scanner · SIH 2026", ["Legal Metrology label scanner: dual-engine", "OCR and an explainable rule engine."],
     ["Flutter", "OpenCV", "Celery", "PostGIS"], "satya"),
]


def card(t, p):
    idx, name, kicker, lines, chips, kind = p
    W, H = 600, 380
    bg, border = frame(t, W, H, 16)
    extra = ""
    if kind == "mari":
        v = viz_mari(t)
    elif kind == "ledger":
        v, extra = viz_ledger(t), LEDGER_CSS
    elif kind == "legal":
        v, extra = viz_legal(t), LEGAL_CSS
    elif kind == "vivek":
        v, extra = viz_vivek(t)
    elif kind == "crypto":
        v, extra = viz_crypto(t), CRYPTO_CSS
    else:
        v, extra = viz_satya(t)
    css = base_css(t) + extra
    chip_svg = []
    cx = 28
    for c in chips:
        w = len(c) * 8.4 + 22
        chip_svg.append(f'<rect x="{cx:.0f}" y="326" width="{w:.0f}" height="28" rx="14" fill="none" stroke="{t["line"]}"/>'
                        f'<text x="{cx + w / 2:.0f}" y="345" class="m ink2" font-size="13" text-anchor="middle">{e(c)}</text>')
        cx += w + 8
    body = (
        f'{bg}<g clip-path="url(#fr)">'
        f'<rect width="{W}" height="184" fill="{t["bg2"]}"/>{grid(t, W, 184, 24, .9)}'
        f'<g>{v}</g><line x1="0" x2="{W}" y1="184.5" y2="184.5" stroke="{t["line"]}"/>'
        f'<text x="28" y="222" class="m acc" font-size="13" font-weight="700" letter-spacing="2">{idx}  ·  {e(kicker.upper())}</text>'
        f'<text x="{W - 28}" y="222" class="m dim" font-size="13" text-anchor="end">↗</text>'
        f'<text x="26" y="262" class="s ink" font-size="34" font-weight="700" letter-spacing="-1">{e(name)}</text>'
        f'<text x="28" y="291" class="s ink2" font-size="17">{e(lines[0])}</text>'
        f'<text x="28" y="314" class="s ink2" font-size="17">{e(lines[1])}</text>'
        f'{"".join(chip_svg)}</g>{border}'
    )
    return svg(W, H, body, css, f"{name}: {lines[0]} {lines[1]}")


# --------------------------------------------------------------------------- footer
def footer(t):
    W, H = 1200, 120
    css = base_css(t) + """
@keyframes run{from{transform:translateX(-80px)}to{transform:translateX(1280px)}}
.rn{animation:run 7s linear infinite}
"""
    body = (
        f'<line x1="0" x2="{W}" y1="30" y2="30" stroke="{t["line"]}"/>'
        f'<g class="rn"><rect y="28.5" width="80" height="3" rx="1.5" fill="{t["acc"]}"/></g>'
        f'<g class="rn" style="animation-delay:-3.5s"><rect y="28.5" width="30" height="3" rx="1.5" fill="{t["cy"]}"/></g>'
        f'<text x="{W / 2}" y="76" class="m mute" font-size="15" text-anchor="middle">'
        f'<tspan class="ok">●</tspan>  ledger balanced  ·  0 double-charges since boot  ·  thanks for stopping by'
        f'<tspan class="acc blink"> ▍</tspan></text>'
    )
    return svg(W, H, body, css, "Ledger balanced. Thanks for stopping by.")


# --------------------------------------------------------------------------- about + research
def about(t):
    W, H = 1200, 210
    bg, border = frame(t, W, H)
    lines = [
        ("I build software that knows its limits. My fraud engine ", "abstains", " when the evidence is thin,"),
        ("my payment switch ", "fails over", " without charging anyone twice, and my legal RAG engine"),
        ("", "cites a source", " for every answer. B.Tech CSE at Bennett University (CGPA 8.75, class of 2028),"),
        ("former Chairperson of the IEEE Student Branch, open to ", "SWE roles & internships for 2027", "."),
    ]
    css = base_css(t) + "".join(f".l{i}{{animation:rise .7s {.15 + i * .12:.2f}s both}}" for i in range(4))
    rows = "".join(
        f'<text class="s ink2 l{i}" x="56" y="{82 + i * 30}" font-size="19">{e(a)}<tspan class="ink" font-weight="700">{e(b)}</tspan>{e(c)}</text>'
        for i, (a, b, c) in enumerate(lines)
    )
    body = (
        f'{bg}<g clip-path="url(#fr)">{grid(t, W, H, 40, .6)}'
        f'<text x="56" y="44" class="m" font-size="14"><tspan class="acc" font-weight="700">$</tspan><tspan class="mute"> whoami</tspan>'
        f'<tspan class="acc blink"> ▍</tspan></text>{rows}</g>{border}'
    )
    return svg(W, H, body, css, " ".join(a + b + c for a, b, c in lines))


RESEARCH = [
    ("Knowing When Not to Decide", "A staged, uncertainty-aware framework for fraud decisioning", "FIRST AUTHOR", "IEEE Access · under review", "warn"),
    ("From Signals to Skeletons", "Pose-estimation-based gait analysis for neurodegenerative diseases", "CO-AUTHOR", "IEEE InterSys 2026 · published", "ok"),
    ("Simply Universe", "Published book", "AUTHOR", "Pothi Publications", "ok"),
    ("IEEE Student Branch, Bennett University", "100+ members · ₹1.48L+ sponsorship · Global AI Summit 2.0 (3,000+)", "CHAIRPERSON", "Sep 2025 – Aug 2026", "cy"),
]


def research(t):
    W, rowH = 1200, 78
    H = 24 + len(RESEARCH) * rowH + 10
    bg, border = frame(t, W, H)
    css = base_css(t) + "".join(f".q{i}{{animation:rise .7s {.1 + i * .12:.2f}s both}}" for i in range(len(RESEARCH)))
    rows = []
    for i, (title, sub, role, venue, col) in enumerate(RESEARCH):
        y = 24 + i * rowH
        c = t[col]
        rows.append(
            f'<g class="q{i}">'
            + (f'<line x1="40" x2="{W - 40}" y1="{y}" y2="{y}" stroke="{t["line"]}"/>' if i else "")
            + f'<text x="40" y="{y + 34}" class="m dim" font-size="13">0{i + 1}</text>'
            f'<text x="84" y="{y + 34}" class="s ink" font-size="21" font-weight="700" letter-spacing="-.4">{e(title)}</text>'
            f'<text x="84" y="{y + 58}" class="s mute" font-size="15">{e(sub)}</text>'
            f'<text x="{W - 40}" y="{y + 34}" class="m" fill="{c}" font-size="12" font-weight="700" letter-spacing="1.5" text-anchor="end">{e(role)}</text>'
            f'<text x="{W - 40}" y="{y + 58}" class="m ink2" font-size="13" text-anchor="end">{e(venue)}</text></g>'
        )
    body = f'{bg}<g clip-path="url(#fr)">{grid(t, W, H, 40, .5)}{"".join(rows)}</g>{border}'
    return svg(W, H, body, css, "Research: " + "; ".join(r[0] + " (" + r[3] + ")" for r in RESEARCH))


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {}
    t = THEMES["dark"]  # the profile is dark-only by choice
    files["hero.svg"] = hero(t, "Devansh Kumar")
    files["stats.svg"] = stats(t)
    files["about.svg"] = about(t)
    files["research.svg"] = research(t)
    files["h-work.svg"] = header(t, "01", "Systems I've shipped", "click a card for the repo")
    files["h-research.svg"] = header(t, "02", "Research", "papers, a book, a branch")
    files["h-stack.svg"] = header(t, "03", "Toolbox", "what I reach for")
    files["h-activity.svg"] = header(t, "04", "Activity", "a year of commits, then a snake eats them")
    files["footer.svg"] = footer(t)
    for p in PROJECTS:
        files[f"card-{p[5]}.svg"] = card(t, p)
    for fn, content in files.items():
        with open(os.path.join(OUT, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
