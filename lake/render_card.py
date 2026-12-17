"""Gold -> assets/lake-year.svg: the year as a depth sounding.

Every day hangs one bar below the water surface. Depth is the square root of
the day's contributions, so quiet days stay visible next to the busiest one.
The colour runs bronze -> silver -> gold with depth, like the portfolio's lake.
"""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

from lake.config import Config
from lake.gold import validate_gold

W, H = 1000, 460
X0, X1 = 40, 960
SURF, DEPTH = 236, 150
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def _day_label(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1]} {d.day}"


def render_card_svg(gold: dict) -> str:
    validate_gold(gold)
    cal = gold["calendar"]
    n = len(cal)
    step = (X1 - X0) / max(n, 1)
    bw = max(1.6, step * 0.72)
    peak = max((d["count"] for d in cal), default=0)
    x_of = {d["date"]: X0 + i * step for i, d in enumerate(cal)}
    year = gold["range"]["from"][:4]
    t, streaks, active = gold["totals"], gold["streaks"], gold["activeDays"]

    def depth(c: int) -> float:
        return math.sqrt(c / peak) * DEPTH if peak else 0.0

    p: list[str] = []
    a = p.append
    a(f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>')
    a(f'<rect x="40" y="41" width="9" height="9" fill="#E8C77A" transform="rotate(45 44.5 45.5)"/>'
      f'<text x="60" y="50" font-size="12" font-weight="600" letter-spacing="2.4" fill="#E8C77A">{year} ON GITHUB  ·  SOUNDED DAILY</text>')

    stats = [(t["contributions"], "CONTRIBUTIONS", "#FFC93C"),
             (active["active"], f"ACTIVE DAYS OF {active['total']}", "#FBF6EA"),
             (streaks["longest"]["days"], "DAY LONGEST STREAK" if streaks["longest"]["days"] == 1 else "DAYS LONGEST STREAK", "#FBF6EA"),
             (streaks["current"]["days"], "DAY CURRENT STREAK" if streaks["current"]["days"] == 1 else "DAYS CURRENT STREAK", "#FBF6EA")]
    for i, (v, lab, col) in enumerate(stats):
        x = 40 + i * 235
        a(f'<text x="{x}" y="122" font-size="48" font-weight="800" letter-spacing="-1.5" fill="{col}">{v}</text>'
          f'<text x="{x}" y="146" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="#C3D5E6">{lab}</text>')

    # water below the surface, faint bronze / silver / gold bands
    a(f'<rect x="{X0}" y="{SURF}" width="{X1-X0}" height="{DEPTH+12}" fill="url(#water)"/>')
    for k, col in enumerate(["#CD7F32", "#C9D3E0", "#FFC93C"]):
        a(f'<rect x="{X0-10}" y="{SURF + k*DEPTH/3:.1f}" width="4" height="{DEPTH/3:.1f}" fill="{col}"/>')
    for k in (1, 2):
        y = SURF + k * DEPTH / 3
        a(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}" stroke="#fff" stroke-opacity=".12" stroke-dasharray="3 8"/>')

    # one bar per day
    for d in cal:
        if d["count"] > 0:
            a(f'<rect x="{x_of[d["date"]]:.1f}" y="{SURF}" width="{bw:.1f}" height="{max(depth(d["count"]), 3):.1f}" rx="{min(bw/2, 1.2):.1f}" fill="url(#depth)"><title>{_plural(d["count"], "contribution")} on {d["date"]}</title></rect>')

    # the surface, drawn over the bar tops
    wave = f"M{X0},{SURF} " + " ".join(f"q{step*3:.1f},-2.2 {step*6:.1f},0" for _ in range(int(n / 6) + 1))
    a(f'<clipPath id="lake"><rect x="{X0}" y="{SURF-10}" width="{X1-X0}" height="20"/></clipPath>'
      f'<path class="wave" d="{wave}" fill="none" stroke="#EAF2FA" stroke-opacity=".85" stroke-width="1.6" clip-path="url(#lake)"/>')

    # longest streak: a gold bracket above the surface
    ls = streaks["longest"]
    if ls["days"] > 1 and ls.get("start") in x_of and ls.get("end") in x_of:
        sx, ex = x_of[ls["start"]], x_of[ls["end"]] + bw
        a(f'<path d="M{sx:.1f},{SURF-16} v-7 H{ex:.1f} v7" fill="none" stroke="#E8C77A" stroke-width="1.6"/>')
        tx = min(max((sx + ex) / 2, X0 + 60), X1 - 60)
        a(f'<text x="{tx:.1f}" y="{SURF-30}" font-size="12" font-weight="600" fill="#E8C77A" text-anchor="middle">{ls["days"]}-day streak</text>')

    # the deepest day gets the gold diamond
    if peak:
        best = max(cal, key=lambda d: d["count"])
        bx, by = x_of[best["date"]] + bw / 2, SURF + depth(best["count"])
        a(f'<rect class="mk" x="{bx-6:.1f}" y="{by-6:.1f}" width="12" height="12" fill="#FFC93C" stroke="#0F2A4A" stroke-width="2" transform="rotate(45 {bx:.1f} {by:.1f})"/>')
        right = bx > X1 - 170
        a(f'<text x="{bx + (-14 if right else 14):.1f}" y="{by+4:.1f}" font-size="12.5" font-weight="600" fill="#FBF6EA" text-anchor="{"end" if right else "start"}">'
          f'{_plural(best["count"], "contribution")} on {_day_label(best["date"])}</text>')

    # month ticks along the bottom
    for d in cal:
        dd = date.fromisoformat(d["date"])
        if dd.day == 1:
            a(f'<text x="{x_of[d["date"]]:.1f}" y="{SURF+DEPTH+34}" font-size="11" font-weight="600" letter-spacing="1.2" fill="#8FAAC6">{MONTHS[dd.month-1].upper()}</text>')

    a(f'<text x="40" y="{H-22}" font-size="12" fill="#8FAAC6">One bar per day, hanging below the surface. Depth is the square root of the day&#8217;s contributions, so quiet days stay visible.</text>')

    alt = (f"{year} on GitHub: {t['contributions']} contributions, {active['active']} active days of {active['total']}, "
           f"longest streak {ls['days']} days, current streak {streaks['current']['days']} days.")
    css = (f"text{{font-family:{FONT}}}"
           ".wave{animation:wave 6s linear infinite}@keyframes wave{to{transform:translateX(-%.1fpx)}}"
           ".mk{animation:mk 2.2s ease-in-out infinite alternate}"
           "@keyframes mk{to{opacity:.55}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}") % (step * 6)
    defs = (f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
            '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16406F"/><stop offset=".6" stop-color="#0F2A4A"/><stop offset="1" stop-color="#0B2140"/></linearGradient>'
            f'<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4F9BD4" stop-opacity=".22"/><stop offset="1" stop-color="#4F9BD4" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="depth" gradientUnits="userSpaceOnUse" x1="0" y1="{SURF}" x2="0" y2="{SURF+DEPTH}"><stop offset="0" stop-color="#CD7F32"/><stop offset=".5" stop-color="#D3DCE8"/><stop offset="1" stop-color="#FFC93C"/></linearGradient>'
            '<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#7FB4EA" stroke-opacity=".07"/></pattern>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">'
            f'<title>{escape(alt)}</title><style>{css}</style><defs>{defs}</defs><g clip-path="url(#card)">{"".join(p)}</g></svg>\n')


def render_card(gold: dict, cfg: Config, out: Path | None = None) -> Path:
    out = out or cfg.root / "assets" / "lake-year.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_card_svg(gold))
    return out
