"""Shared drawing kit: palette, outlined type, and the eye.

Text is converted to outlines because GitHub shows SVG files as images, and an
image cannot load web fonts. Outlines look the same on every device.
"""
from __future__ import annotations

import io
import json
import math
import random
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
ASSETS = HERE.parent / "assets"
ICONS = json.loads((HERE / "icons.json").read_text())

# Palette -------------------------------------------------------------------
NIGHT = "#0A0414"    # midnight, the base of every panel
DEEP = "#1A0B2E"     # deep violet, the lit side of a panel
ROYAL = "#7B2CBF"
ELECTRIC = "#9D4EDD"
LAVENDER = "#C77DFF"
LILAC = "#E0AAFF"
PALE = "#F3E6FF"     # headline text
MUTED = "#B9A3D0"    # body text on panels (about 8:1 on NIGHT)

FONTS = {
    "display": "unbounded-latin-300-normal.woff2",
    "display-thin": "unbounded-latin-200-normal.woff2",
    "display-mid": "unbounded-latin-400-normal.woff2",
    "text": "instrument-sans-latin-400-normal.woff2",
    "text-mid": "instrument-sans-latin-500-normal.woff2",
}


@lru_cache
def _font(key: str):
    tt = TTFont(HERE / "fonts" / FONTS[key])
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    return tt.getGlyphSet(), tt["head"].unitsPerEm, hb.Font(hb.Face(buf.getvalue())), tt.getGlyphOrder()


def _shape(text: str, key: str):
    _, _, font, _ = _font(key)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": False, "kern": not key.startswith("display")})  # Unbounded kerns "aT" until it touches
    return list(zip(buf.glyph_infos, buf.glyph_positions))


def advances(text: str, size: float, key: str = "text", track: float = 0) -> list[float]:
    """Pen position after each character."""
    upem, x, out = _font(key)[1], 0.0, []
    for _, pos in _shape(text, key):
        x += pos.x_advance * size / upem + track
        out.append(x)
    return out


def width(text: str, size: float, key: str = "text", track: float = 0) -> float:
    return advances(text, size, key, track)[-1] if text else 0


def text(s: str, x: float, y: float, size: float, fill: str = PALE, key: str = "text",
         anchor: str = "start", track: float = 0, extra: str = "") -> str:
    glyphs, upem, _, order = _font(key)
    k = size / upem
    if anchor != "start":
        x -= width(s, size, key, track) * (0.5 if anchor == "middle" else 1)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for info, pos in _shape(s, key):
        glyphs[order[info.codepoint]].draw(
            TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y - pos.y_offset * k)))
        x += pos.x_advance * k + track
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def wrap(s: str, size: float, max_w: float, key: str = "text") -> list[str]:
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if width(trial, size, key) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def para(s: str, x: float, y: float, size: float, max_w: float, fill: str = MUTED,
         lead: float = 1.42, key: str = "text") -> tuple[str, float]:
    """Wrapped paragraph. Returns the markup and the baseline of the last line."""
    lines = wrap(s, size, max_w, key)
    out = "".join(text(t, x, y + i * size * lead, size, fill, key) for i, t in enumerate(lines))
    return out, y + (len(lines) - 1) * size * lead


def icon(slug: str, x: float, y: float, size: float, fill: str = LILAC) -> str:
    k = size / 24
    return f'<path transform="translate({x - size/2:.1f} {y - size/2:.1f}) scale({k:.3f})" fill="{fill}" d="{ICONS[slug]}"/>'


# Documents -----------------------------------------------------------------
REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w: int, h: int, title: str, body: str, css: str = "", defs: str = "") -> str:
    safe = title.replace("&", "&amp;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{safe}"><title>{safe}</title><style>{css}{REDUCE}</style><defs>{defs}</defs>{body}</svg>\n')


def panel_defs(w: int, h: int, gx: float, gy: float, gr: float, radius: int = 18) -> str:
    """Midnight panel, lit from (gx, gy)."""
    return (f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{gx}" cy="{gy}" r="{gr}">'
            f'<stop offset="0" stop-color="#3C1361"/><stop offset=".45" stop-color="{DEEP}"/>'
            f'<stop offset="1" stop-color="{NIGHT}"/></radialGradient>'
            f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>')


def panel(w: int, h: int, inner: str) -> str:
    return f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#lit)"/>{inner}</g>'


def glow(id_: str, color: str = LAVENDER, mid: float = .35) -> str:
    return (f'<radialGradient id="{id_}"><stop offset="0" stop-color="{color}" stop-opacity=".85"/>'
            f'<stop offset="{mid}" stop-color="{ELECTRIC}" stop-opacity=".28"/>'
            f'<stop offset="1" stop-color="{ROYAL}" stop-opacity="0"/></radialGradient>')


def star(x: float, y: float, r: float, halo: float = 5, fill: str = PALE, cls: str = "") -> str:
    return (f'<g class="{cls}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*halo:.1f}" fill="url(#halo)"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"/></g>')


# The eye -------------------------------------------------------------------
def lid(xl: float, xr: float, cy: float, up: float, down: float) -> str:
    """Almond outline. `up` and `down` are control heights; the visible peak is 3/4 of them."""
    w = xr - xl
    a, b = xl + w * .30, xl + w * .70
    return (f"M{xl:.0f} {cy:.0f}C{a:.0f} {cy-up:.1f} {b:.0f} {cy-up:.1f} {xr:.0f} {cy:.0f}"
            f"C{b:.0f} {cy+down:.1f} {a:.0f} {cy+down:.1f} {xl:.0f} {cy:.0f}Z")


def iris(cx: float, cy: float, r: float, seed: int = 7) -> tuple[str, str, str]:
    """An iris made of nerve fibres and a small neural graph. Returns (defs, markup, css)."""
    rnd = random.Random(seed)
    pupil = r * .34

    def pt(rad: float, ang: float) -> tuple[float, float]:
        return cx + rad * math.cos(ang), cy + rad * math.sin(ang)

    # Fibres: short swirling strokes, split in three weights to keep the file small.
    fibres = ["", "", ""]
    n = 210
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-.012, .012)
        r0, r1 = pupil * rnd.uniform(1.04, 1.22), r * rnd.choice([.62, .78, .9, .95, .97])
        bend = rnd.uniform(.03, .10)
        x0, y0 = pt(r0, a)
        xm, ym = pt((r0 + r1) / 2, a + bend)
        x1, y1 = pt(r1, a + bend * .4)
        fibres[i % 3] += f"M{x0:.1f} {y0:.1f}Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}"

    # Neural graph: nodes on three rings, each joined to its nearest neighbours.
    nodes = []
    for ring, count in ((.50, 11), (.70, 17), (.88, 23)):
        off = rnd.random()
        for i in range(count):
            nodes.append(pt(r * (ring + rnd.uniform(-.04, .04)), 2 * math.pi * (i + off + rnd.uniform(-.2, .2)) / count))
    edges = set()
    for i, p in enumerate(nodes):
        for j in sorted(range(len(nodes)), key=lambda j: math.dist(p, nodes[j]))[1:4]:
            edges.add((min(i, j), max(i, j)))
    edges = sorted(edges)
    net = "".join(f"M{nodes[a][0]:.1f} {nodes[a][1]:.1f}L{nodes[b][0]:.1f} {nodes[b][1]:.1f}" for a, b in edges)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.6, 3.4)*r/190:.1f}"/>' for x, y in nodes)

    # Signals: bright dashes that travel from the rim to the pupil along the graph.
    adj: dict[int, list[int]] = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    signals = ""
    for k in range(9):
        cur, path = 28 + (k * 23 // 9 + 3) % 23, []
        while cur is not None and len(path) < 7:
            path.append(cur)
            d = math.dist(nodes[cur], (cx, cy))
            nxt = [j for j in adj[cur] if math.dist(nodes[j], (cx, cy)) < d and j not in path]
            cur = min(nxt, key=lambda j: math.dist(nodes[j], (cx, cy))) if nxt else None
        pts = [nodes[i] for i in path] + [pt(pupil * 1.05, math.atan2(nodes[path[-1]][1] - cy, nodes[path[-1]][0] - cx))]
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        signals += f'<path class="sig" style="animation-delay:{-k*.83:.2f}s" pathLength="100" d="{d}"/>'

    ticks = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*pt(r * 1.045, t), *pt(r * (1.10 if i % 5 == 0 else 1.07), t))
                    for i in range(120) for t in [2 * math.pi * i / 120])
    defs = (
        f'<radialGradient id="ir" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
        f'<stop offset=".34" stop-color="{LILAC}"/><stop offset=".52" stop-color="{LAVENDER}"/>'
        f'<stop offset=".78" stop-color="{ELECTRIC}"/><stop offset="1" stop-color="#5A189A"/></radialGradient>'
        f'<radialGradient id="irbg" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
        f'<stop offset=".3" stop-color="#6A1FB0"/><stop offset=".62" stop-color="#3C0F70"/>'
        f'<stop offset=".93" stop-color="#1B0638"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>'
        f'<radialGradient id="aura" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r*2.1:.0f}">'
        f'<stop offset=".3" stop-color="{ELECTRIC}" stop-opacity=".55"/><stop offset=".6" stop-color="{ROYAL}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{ROYAL}" stop-opacity="0"/></radialGradient>')
    w = r / 190
    body = (
        f'<circle class="breathe" cx="{cx}" cy="{cy}" r="{r*2.1:.0f}" fill="url(#aura)"/>'
        f'<g class="gaze"><path class="ticks" style="transform-origin:{cx}px {cy}px" d="{ticks}" stroke="{LAVENDER}" stroke-opacity=".5" stroke-width="{1.4*w:.1f}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#irbg)"/>'
        f'<g fill="none" stroke="url(#ir)" stroke-linecap="round">'
        f'<path d="{fibres[0]}" stroke-width="{2.6*w:.1f}" opacity=".55"/><path d="{fibres[1]}" stroke-width="{1.5*w:.1f}" opacity=".8"/>'
        f'<path d="{fibres[2]}" stroke-width="{.9*w:.1f}"/></g>'
        f'<path d="{net}" fill="none" stroke="{LILAC}" stroke-opacity=".38" stroke-width="{1.1*w:.1f}"/><g fill="{LILAC}">{dots}</g>'
        f'<g fill="none" stroke="#fff" stroke-width="{2.6*w:.1f}" stroke-linecap="round" stroke-linejoin="round">{signals}</g>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{NIGHT}" stroke-opacity=".75" stroke-width="{9*w:.1f}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r*1.02:.1f}" fill="none" stroke="{LAVENDER}" stroke-opacity=".8" stroke-width="{1.6*w:.1f}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{pupil:.1f}" fill="#05010B"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{pupil:.1f}" fill="none" stroke="{LILAC}" stroke-width="{2*w:.1f}"/>'
        f'<circle cx="{cx-pupil*.34:.1f}" cy="{cy-pupil*.38:.1f}" r="{pupil*.17:.1f}" fill="#fff" opacity=".92"/></g>')
    css = (
        ".sig{stroke-dasharray:7 200;stroke-dashoffset:8;animation:sig 7.5s linear infinite}"
        "@keyframes sig{0%{stroke-dashoffset:8}45%,100%{stroke-dashoffset:-101}}"
        ".ticks{animation:turn 160s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}"
        ".breathe{animation:br 7s ease-in-out infinite}@keyframes br{50%{opacity:.62}}"
        f".gaze{{animation:gz 13s ease-in-out infinite}}@keyframes gz{{0%,22%,100%{{transform:none}}28%,46%{{transform:translate({-r*.10:.0f}px,{r*.03:.0f}px)}}"
        f"54%,74%{{transform:translate({r*.07:.0f}px,{-r*.03:.0f}px)}}82%{{transform:none}}}}")
    return defs, body, css
