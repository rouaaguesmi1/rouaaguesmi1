"""Draws every visual of the profile README (except the live activity panel).

    pip install -r studio/requirements.txt
    python studio/build.py

Edit the text in content.py, run this file, commit the changed SVGs.
"""
from __future__ import annotations

import math
import random

import content as C
from kit import *  # noqa: F403  (small private toolkit)


def save(name: str, data: str) -> None:
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    print(f"{name:34} {len(data)/1024:6.1f} KB")


def save_pair(name: str, data: str) -> None:
    """The moving version, plus a still one for people who ask for less motion.

    Browsers do not reliably pass that setting on to an SVG shown as an image,
    so README.md picks the right file instead.
    """
    save(name, data)
    save(name.replace(".svg", "-still.svg"), data.replace("</style>", "*{animation:none!important}</style>"))


# Hero and closing: the eye -------------------------------------------------
BLINK = 11.0  # seconds between blinks


def lids(xl, xr, cy, up, down, still, rest=1.0):
    """Animated lid outline: opens once, then blinks."""
    full = lid(xl, xr, cy, up * rest, down * rest)
    if still:
        return lambda extra="": f'<path d="{full}" {extra}/>'
    shut, nearly = lid(xl, xr, cy, -6, 8), lid(xl, xr, cy, up * .16, down * .22)
    ease = ".2 .7 .2 1"
    anim = (f'<animate attributeName="d" dur="1.9s" values="{shut};{nearly};{full}" keyTimes="0;.35;1" calcMode="spline" keySplines="{ease};{ease}" fill="freeze"/>'
            f'<animate attributeName="d" begin="1.9s" dur="{BLINK}s" repeatCount="indefinite" values="{full};{full};{shut};{full};{full}" '
            f'keyTimes="0;.66;.675;.7;1" calcMode="spline" keySplines="0 0 1 1;.4 0 1 1;{ease};0 0 1 1"/>')
    return lambda extra="": f'<path d="{full}" {extra}>{anim}</path>'


def eye(cx, cy, r, xl, xr, up, down, still, rest=1.0, fade=""):
    idefs, ibody, icss = iris(cx, cy, r)
    shape = lids(xl, xr, cy, up, down, still, rest)
    ripples = "".join(
        f'<path d="{lid(xl - i*26, xr + i*26, cy, up + i*i*3.2 + i*22, down + i*i*3.2 + i*22)}" stroke-opacity="{.34*(.80**i):.2f}"/>' for i in range(1, 11))
    defs = (idefs + f'<clipPath id="lid">{shape()}</clipPath>'
            f'<linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="{xl}" x2="{xr}" y1="0" y2="0"><stop offset="0" stop-color="{ELECTRIC}" stop-opacity="{0 if fade else .3}"/>'
            f'<stop offset=".35" stop-color="{ELECTRIC}" stop-opacity=".45"/><stop offset=".66" stop-color="{LILAC}"/><stop offset="1" stop-color="{ELECTRIC}" stop-opacity=".2"/></linearGradient>')
    body = (f'<g fill="none" stroke="url(#rim)" stroke-width="1.3">{ripples}</g>'
            f'<g clip-path="url(#lid)"><rect x="{xl}" y="{cy-up}" width="{xr-xl}" height="{up+down}" fill="#07020F"/>{ibody}'
            f'</g>{shape(chr(102)+"ill=" + chr(34) + "none" + chr(34) + f" stroke={chr(34)}url(#rim){chr(34)} stroke-width={chr(34)}2.6{chr(34)}")}')
    return defs, body, icss


def typed(roles, x, y, size, still):
    """Typing and deleting headline: each role is revealed by a clip that steps one letter at a time."""
    key = "display"
    if still:
        return "", text(roles[0], x, y, size, LAVENDER, key)
    clock, spans = 1.2, []
    for role in roles:
        adv = [0.0] + advances(role, size, key)
        steps = []
        for a in adv[1:]:
            steps.append((clock, a))
            clock += .065
        clock += 1.9
        for a in reversed(adv[:-1]):
            steps.append((clock, a))
            clock += .028
        clock += .35
        spans.append(steps)
    total = clock
    caret, defs, body = [(0, 0.0)], "", ""

    def track(steps, offset=0.0):
        steps = [(0, 0.0)] + steps
        return (";".join(f"{v+offset:.1f}" for _, v in steps), ";".join(f"{t/total:.5f}" for t, _ in steps))

    for i, (role, steps) in enumerate(zip(roles, spans)):
        v, k = track(steps)
        defs += (f'<clipPath id="t{i}"><rect x="{x}" y="{y-size*1.2:.0f}" height="{size*1.7:.0f}" width="0">'
                 f'<animate attributeName="width" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{v}" keyTimes="{k}"/></rect></clipPath>')
        body += f'<g clip-path="url(#t{i})">{text(role, x, y, size, LAVENDER, key)}</g>'
        caret += steps
    v, k = track(caret[1:], x + 7)
    body += (f'<rect class="caret" y="{y-size*.86:.0f}" x="{x+7}" width="3" height="{size*1.08:.0f}" rx="1.5" fill="{LILAC}">'
             f'<animate attributeName="x" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{v}" keyTimes="{k}"/></rect>')
    return defs, body


def dust(w, h, n, seed, still):
    rnd, out = random.Random(seed), ""
    for i in range(n):
        cls = "" if still else f'class="d{i%3}" style="animation-delay:{-rnd.uniform(0,14):.1f}s"'
        out += f'<circle {cls} cx="{rnd.uniform(0,w):.0f}" cy="{rnd.uniform(0,h):.0f}" r="{rnd.choice([.9,1.2,1.7,2.3])}" opacity="{rnd.uniform(.25,.8):.2f}"/>'
    css = ("".join(f".d{i}{{animation:f{i} {12+i*4}s ease-in-out infinite alternate}}@keyframes f{i}{{to{{transform:translate({dx}px,{dy}px);opacity:.1}}}}"
                   for i, (dx, dy) in enumerate([(18, -34), (-26, -22), (12, 28)])))
    return f'<g fill="{LILAC}">{out}</g>', css


def hero(mobile: bool, still: bool) -> str:
    if mobile:
        w, h = 640, 884
        e = eye(320, 250, 138, -40, 680, 178, 168, still)
        nx, name_y, ns, ty, ts = 40, 560, 76, 712, 29
    else:
        w, h = 1200, 620
        e = eye(872, 292, 182, 330, 1290, 236, 226, still, fade="left")
        nx, name_y, ns, ty, ts = 64, 236, 96, 442, 31
    edefs, ebody, css = e
    tdefs, tbody = typed(C.ROLES, nx, ty, ts, still)
    specks, dcss = dust(w, h, 34 if mobile else 60, 3, still)
    first, last = C.NAME.split(" ", 1)
    name = text(first, nx - 5, name_y, ns, PALE, "display-thin") + text(last, nx - 5, name_y + ns * 1.06, ns, PALE, "display-thin")
    motto, size = "", 25 if mobile else 24
    mx, my = nx, ty + (62 if mobile else 92)
    for i, line in enumerate(C.MOTTO):
        cls = "" if still else f'class="say" style="animation-delay:{2.2+i*.9:.1f}s"'
        motto += f"<g {cls}>{text(line, mx, my, size, '#D6C3EA')}</g>"
        if mobile:
            my += 36
        else:
            mx += width(line, size) + 14
    css += dcss + (".caret{animation:bl 1.06s steps(1) infinite}@keyframes bl{50%{opacity:.15}}"
                   ".say{animation:say 1.4s cubic-bezier(.2,.7,.2,1) both}@keyframes say{from{opacity:0}}")
    if still:
        css = ""
    # A soft shadow keeps the name readable where it meets the eye.
    shade = (f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{NIGHT}" stop-opacity=".94"/><stop offset=".5" stop-color="{NIGHT}" stop-opacity=".66"/>'
             f'<stop offset="1" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient>')
    veil = "" if mobile else f'<rect width="690" height="{h}" fill="url(#sh)"/>'
    defs = panel_defs(w, h, 320 if mobile else 872, 260 if mobile else 292, 520 if mobile else 760) + edefs + tdefs + shade
    title = f"{C.NAME}. {', '.join(C.ROLES)}. {' '.join(C.MOTTO)}"
    return svg(w, h, title, panel(w, h, specks + ebody + veil + name + tbody + motto), css, defs)


def closing(mobile: bool, still: bool) -> str:
    w, h = (640, 470) if mobile else (1200, 400)
    cx = w / 2
    r = 92 if mobile else 104
    e = eye(cx, 150, r, cx - (270 if mobile else 420), cx + (270 if mobile else 420), 122, 112, still, rest=.62)
    edefs, ebody, css = e
    specks, dcss = dust(w, h, 30, 11, still)
    words = ""
    if mobile:
        for i, line in enumerate(C.CLOSING):
            words += text(line, cx, 318 + i * 48, 30, PALE, "display", "middle")
    else:
        words = text(" ".join(C.CLOSING), cx, 336, 31, PALE, "display", "middle")
    return svg(w, h, " ".join(C.CLOSING), panel(w, h, specks + ebody + words), "" if still else css + dcss,
               panel_defs(w, h, cx, 150, 520) + edefs)


# Section headings ----------------------------------------------------------
def heading(title: str, where: float, mobile: bool) -> str:
    """Section title on a horizon line. The small eye moves right as the page goes down."""
    w, h, y, size = (640, 96, 56, 37) if mobile else (1200, 120, 70, 46)
    x0 = width(title, size, "display") + (26 if mobile else 44)
    room = 50 if mobile else 70
    ex = x0 + room + (w - x0 - 2 * room) * where
    half, up = (46, 27) if mobile else (62, 34)
    line = f"M{x0:.0f} {y}H{ex-half:.0f}C{ex-half*.4:.0f} {y-up} {ex+half*.4:.0f} {y-up} {ex+half:.0f} {y}H{w}M{ex-half:.0f} {y}C{ex-half*.4:.0f} {y+up} {ex+half*.4:.0f} {y+up} {ex+half:.0f} {y}"
    css = (".run{stroke-dasharray:6 300;animation:run 9s ease-in-out infinite}@keyframes run{0%{stroke-dashoffset:7}60%,100%{stroke-dashoffset:-101}}"
           ".look{animation:look 9s ease-in-out infinite}@keyframes look{0%,45%,100%{transform:translateX(-9px)}60%,85%{transform:translateX(9px)}}")
    body = (text(title, 1, y + size * .35, size, ELECTRIC, "display") +
            f'<path d="{line}" fill="none" stroke="{ROYAL}" stroke-width="2.4"/>'
            f'<path class="run" pathLength="100" d="M{x0:.0f} {y}H{ex-half:.0f}C{ex-half*.4:.0f} {y-up} {ex+half*.4:.0f} {y-up} {ex+half:.0f} {y}H{w}" fill="none" stroke="{LAVENDER}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<g class="look"><circle cx="{ex:.0f}" cy="{y}" r="17" fill="{ELECTRIC}"/><circle cx="{ex:.0f}" cy="{y}" r="7" fill="{NIGHT}"/><circle cx="{ex-3:.0f}" cy="{y-3}" r="2.2" fill="#fff"/></g>')
    return svg(w, h, title, body, css)


# What I work on ------------------------------------------------------------
def focus(mobile: bool) -> str:
    items = C.FOCUS
    cols, w = (1, 640) if mobile else (2, 1200)
    size, ds, colw, row = (27, 24, 560, 0) if mobile else (24, 23, 500, 138)
    body, y = "", 64
    if mobile:
        for name, line in items:
            for t in wrap(name, size, colw, "display"):
                body += text(t, 40, y, size, PALE, "display")
                y += 38
            t, y = para(line, 40, y, ds, colw, "#CDB8E2")
            body += t
            y += 62
        h = int(y - 62 + 44)
    else:
        for i, (name, line) in enumerate(items):
            x, yy = 60 + (i % cols) * 560, 72 + (i // cols) * row
            body += text(name, x, yy, size, PALE, "display") + para(line, x, yy + 38, ds, colw, "#CDB8E2")[0]
        h = 72 + 2 * row + 38 + 32 + 44
    waves = "".join(f'<path d="{lid(-w*.2 - i*30, w*1.2 + i*30, h*.5, 40 + i*46, 40 + i*46)}" stroke-opacity="{.30 - i*.026:.2f}"/>' for i in range(10))
    title = "What I work on. " + " ".join(f"{a}: {b}." for a, b in items)
    return svg(w, h, title, panel(w, h, f'<g fill="none" stroke="{ROYAL}" stroke-width="1.3">{waves}</g>' + body), "", panel_defs(w, h, w * .5, h * .5, w * .62))


# Technical universe --------------------------------------------------------
def chroma(x, y, s, fill=LILAC):  # no public icon exists, so this is a neutral "vectors" sign
    k = s / 24
    return (f'<g transform="translate({x-s/2:.1f} {y-s/2:.1f}) scale({k:.2f})" fill="none" stroke="{fill}" stroke-width="2" stroke-linecap="round">'
            '<path d="M4 20V4M4 20H20M4 20L15 9"/><circle cx="17" cy="7" r="2.2" fill="' + fill + '"/><circle cx="11" cy="6" r="1.3" fill="' + fill + '"/><circle cx="18" cy="14" r="1.3" fill="' + fill + '"/></g>')


def universe(mobile: bool) -> str:
    rows = C.UNIVERSE
    if mobile:
        w, row, top = 640, 236, 64
    else:
        w, row, top = 1200, 142, 92
    h = top + row * len(rows) - (16 if mobile else 10)
    R = 1500 if mobile else 3400            # every orbit shares one far-away centre
    body, css = "", ""
    for i, (name, items) in enumerate(rows):
        x_mid = w * .5 if mobile else w * .66
        apex = top + i * row + (92 if mobile else 0)
        cyo = apex + R

        def on(x):
            return cyo - math.sqrt(R * R - (x - x_mid) ** 2)

        xs = -20 if mobile else 372
        arc = f"M{xs} {on(xs):.1f}A{R} {R} 0 0 1 {w+20} {on(w+20):.1f}"
        body += f'<path d="{arc}" fill="none" stroke="url(#orbit)" stroke-width="1.5"/>'
        body += (f'<path class="orb" style="animation-duration:{13+i*2.6:.1f}s;animation-delay:{-i*3.1:.1f}s" pathLength="100" '
                 f'd="{arc}" fill="none" stroke="{LILAC}" stroke-width="2.6" stroke-linecap="round"/>')
        if mobile:
            body += text(name.replace("|", ""), 36, top + i * row + 8, 25, PALE, "display")
            x0, x1 = (78, w - 78) if len(items) == 5 else (90, w - 90)
        else:
            for j, line in enumerate(name.split("|")):
                body += text(line.strip(), 56, apex + 12 + j * 34, 24, PALE, "display")
            x0, x1 = 486, 1104
        for j, (slug, label) in enumerate(items):
            x = x0 + (x1 - x0) * j / (len(items) - 1)
            y = on(x)
            rr = 31 if mobile else 30
            body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="#15072A" stroke="{ELECTRIC}" stroke-width="1.5"/>'
            body += chroma(x, y, 30) if slug == "chroma" else icon(slug, x, y, 35 if slug in ("scikitlearn", "apacheairflow", "githubactions") else 30)
            body += text(label, x, y + rr + 27, 20.5 if mobile else 21, "#D6C3EA", "text-mid", "middle")
    css = ".orb{stroke-dasharray:2.4 300;animation:orb 16s linear infinite}@keyframes orb{0%{stroke-dashoffset:3}100%{stroke-dashoffset:-101}}"
    rnd = random.Random(5)
    stars = "".join(f'<circle cx="{rnd.uniform(0,w):.0f}" cy="{rnd.uniform(0,h):.0f}" r="{rnd.choice([.8,1.1,1.5])}" opacity="{rnd.uniform(.2,.6):.2f}"/>' for _ in range(70))
    title = "Technologies. " + " ".join(f"{n.replace('|','')}: {', '.join(l for _, l in it)}." for n, it in rows)
    return svg(w, h, title, panel(w, h, f'<g fill="{LILAC}">{stars}</g>' + body), css,
               panel_defs(w, h, w * .8, -60, w * 1.1) + f'<linearGradient id="orbit" gradientUnits="userSpaceOnUse" x1="{-20 if mobile else 372}" x2="{w}" y1="0" y2="0"><stop offset="0" stop-color="{ELECTRIC}" stop-opacity="{.5 if mobile else 0}"/><stop offset=".2" stop-color="{ELECTRIC}" stop-opacity=".6"/><stop offset="1" stop-color="{ELECTRIC}" stop-opacity=".45"/></linearGradient>')


# Project scenes: each one draws how the project works ----------------------
FLOW = (".fl{stroke-dasharray:6 300;animation:fl 6s linear infinite}@keyframes fl{0%{stroke-dashoffset:7}70%,100%{stroke-dashoffset:-101}}"
        ".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{50%{opacity:.45}}")


def flow(d, delay=0.0, dur=6.0, sw=3.2):
    return (f'<path d="{d}" fill="none" stroke="{ELECTRIC}" stroke-width="1.8" stroke-opacity=".75"/>'
            f'<path class="fl" style="animation-duration:{dur}s;animation-delay:{delay}s" pathLength="100" d="{d}" fill="none" stroke="{PALE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def tag(s, x, y, anchor="middle", size=20, fill="#D6C3EA"):
    return text(s, x, y, size, fill, "text-mid", anchor)


def scene_custos(w, h):
    """The real workflow: detect, then a shortcut to risk or the full investigation, then a human gate."""
    cx, cy, r = w / 2, h / 2, 118
    names = ["Detection", "Investigation", "Threat intel", "Forensics", "Risk", "Response"]
    ang = [180, 238, 302, 0, 58, 122]
    pts = [(cx + r * 1.28 * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in ang]
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    short = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}Q{cx-30:.0f} {cy+64:.0f} {pts[4][0]:.0f} {pts[4][1]:.0f}"
    out = f'<circle cx="{cx}" cy="{cy}" r="150" fill="url(#halo)" opacity=".5"/>'
    out += f'<path d="{short}" fill="none" stroke="{ELECTRIC}" stroke-width="1.6" stroke-dasharray="4 7"/>' + flow(path, dur=7)
    e = lid(cx - 58, cx + 58, cy - 6, 46, 42)
    out += (f'<path d="{e}" fill="{NIGHT}" stroke="{LILAC}" stroke-width="2"/><circle cx="{cx}" cy="{cy-6}" r="22" fill="{ELECTRIC}"/>'
            f'<circle cx="{cx}" cy="{cy-6}" r="9" fill="{NIGHT}"/><circle cx="{cx-4}" cy="{cy-10}" r="2.8" fill="#fff"/>')
    lab = [(-18, 6, "end"), (-12, -20, "middle"), (12, -20, "middle"), (18, 6, "start"), (16, 34, "middle"), (-16, 34, "middle")]
    for (x, y), n, (dx, dy, a) in zip(pts, names, lab):
        last = n == "Response"
        out += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{NIGHT}" stroke="{PALE}" stroke-width="2.6"/>' if last else star(x, y, 6, 4))
        out += tag(n, x + dx, y + dy, a)
    out += tag("waits for you", pts[5][0] - 16, pts[5][1] + 57, size=19, fill=LAVENDER)
    return out


def scene_horus(w, h):
    """The library's eye, drawn as its own night-sky graph.

    Solid lines are documented links, dashes are hypotheses, the same signs the app uses.
    """
    rnd = random.Random(4)
    cx, cy = w / 2 - 4, h / 2 + 4

    def arc(x0, x1, y, lift, n):  # points along a lid curve, corners included
        out = []
        for i in range(n):
            t = i / (n - 1)
            px = (1-t)**3*x0 + 3*(1-t)**2*t*(x0+(x1-x0)*.3) + 3*(1-t)*t*t*(x0+(x1-x0)*.7) + t**3*x1
            out.append((px, y - 3*t*(1-t)*lift))
        return out

    nudge = lambda pts: [(x + rnd.uniform(-5, 5), y + rnd.uniform(-4, 4)) for x, y in pts]
    up, low = arc(cx - 186, cx + 186, cy - 6, 128, 8), arc(cx - 186, cx + 186, cy - 6, -104, 7)
    up, low = [up[0]] + nudge(up[1:-1]) + [up[-1]], nudge(low[1:-1])
    brow = nudge(arc(cx - 196, cx + 214, cy - 66, 112, 7))
    ring = [(cx + 48 * math.cos(math.radians(a)), cy - 8 + 48 * math.sin(math.radians(a))) for a in range(10, 360, 60)]
    drop = [(cx - 62, cy + 128)]
    curl = [(cx + 52, cy + 112), (cx + 112, cy + 134), (cx + 158, cy + 112), (cx + 136, cy + 84)]
    seg = lambda a, b: f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}"
    chain = lambda pts: "".join(seg(a, b) for a, b in zip(pts, pts[1:]))
    solid = chain(up) + chain([up[0]] + low + [up[-1]]) + chain(ring + ring[:1]) + chain(brow) + seg(low[1], drop[0]) + chain([low[3]] + curl)
    maybe = seg(ring[1], low[3]) + seg(ring[3], up[2]) + seg(ring[5], up[5]) + seg(ring[2], low[1]) + seg(up[3], brow[3]) + seg(up[6], brow[5])
    trace = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in [up[0], up[1], up[2], up[3], up[4], up[5], up[6], up[7], low[4], low[3]] + curl)
    out = f'<circle cx="{cx}" cy="{cy}" r="175" fill="url(#halo)" opacity=".42"/>'
    out += f'<path d="{solid}" stroke="{LAVENDER}" stroke-width="1.8" fill="none" stroke-opacity=".85"/>'
    out += f'<path d="{maybe}" stroke="{LILAC}" stroke-width="1.6" fill="none" stroke-dasharray="3 7"/>'
    out += f'<path class="fl" style="animation-duration:9s" pathLength="100" d="{trace}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    for i, (x, y) in enumerate(up + low + brow + ring + drop + curl):
        out += star(x, y, rnd.choice([2.6, 3.4, 4.6]), 5, cls="tw" if i % 3 == 0 else "")
    return out + f'<circle cx="{cx}" cy="{cy-8}" r="34" fill="url(#halo)"/><circle cx="{cx}" cy="{cy-8}" r="17" fill="{PALE}"/>'


def scene_pneuma(w, h):
    """A stack of CT slices with one nodule, and a scan plane that passes through."""
    cx, cy = w / 2, h / 2
    out, n = "", 8
    for i in range(n):
        y = cy + 78 - i * 22
        s = .72 + .28 * math.sin(math.pi * (i + 1) / (n + 1))
        lung = lambda sx: (f'<ellipse cx="{cx+sx*50*s:.0f}" cy="{y:.0f}" rx="{40*s:.0f}" ry="{15*s:.0f}" fill="{ROYAL}" fill-opacity=".26" stroke="{LAVENDER}" stroke-opacity=".75" stroke-width="1.3"/>')
        out += f'<ellipse cx="{cx}" cy="{y:.0f}" rx="{112*s:.0f}" ry="{30*s:.0f}" fill="{NIGHT}" fill-opacity=".5" stroke="{ELECTRIC}" stroke-width="1.4"/>' + lung(-1) + lung(1)
        if i == 4:
            out += star(cx + 58, y, 6, 5, "#fff", "tw")
    plane = f'<ellipse class="scan" cx="{cx}" cy="{cy+78}" rx="128" ry="35" fill="{LAVENDER}" fill-opacity=".14" stroke="{PALE}" stroke-width="2"/>'
    return out + plane


def scene_finllm(w, h):
    """One question, two routes: documents or live market data, then one local answer."""
    x0, x1, cy = 44, w - 44, h / 2
    m = w / 2
    up, dn = cy - 50, cy + 50
    a = f"M{x0} {cy}C{m-90} {cy} {m-100} {up} {m-34} {up}H{m+34}C{m+100} {up} {m+90} {cy} {x1} {cy}"
    b = f"M{x0} {cy}C{m-90} {cy} {m-100} {dn} {m-34} {dn}H{m+34}C{m+100} {dn} {m+90} {cy} {x1} {cy}"
    out = flow(a) + flow(b, -3)
    docs = "".join(f'<rect x="{m-21+k*7:.0f}" y="{up-30+k*5:.0f}" width="30" height="40" rx="3" fill="#15072A" stroke="{LILAC}" stroke-width="1.7"/>' for k in (0, 1, 2))
    chart = f'<rect x="{m-34}" y="{dn-24}" width="68" height="48" rx="5" fill="#15072A" stroke="{LILAC}" stroke-width="1.7"/><path d="M{m-25} {dn+11}L{m-12} {dn-2}L{m-2} {dn+5}L{m+11} {dn-11}L{m+25} {dn-5}" fill="none" stroke="{PALE}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    out += docs + chart + star(x0, cy, 7, 4) + star(x1, cy, 9, 4)
    return out + tag("Documents", m, up - 40, size=19.5) + tag("Live market", m, dn + 46, size=19.5)


def scene_autogpt(w, h):
    """Four agents in a row. Finished reports go to memory, and research reads memory first."""
    xs = [34 + (w - 68) * k / 3 for k in range(4)]
    y, my, m = h / 2 - 36, h / 2 + 66, w / 2
    out = flow("M" + "L".join(f"{x:.0f} {y:.0f}" for x in xs))
    back = f"M{xs[3]:.0f} {y+8:.0f}C{xs[3]:.0f} {my-10:.0f} {xs[3]-14:.0f} {my+14:.0f} {m+72:.0f} {my+14:.0f}M{xs[1]:.0f} {my-6:.0f}V{y+10:.0f}"
    out += flow(back, -2.5, 7)
    out += f'<rect x="{m-72}" y="{my-6:.0f}" width="144" height="40" rx="20" fill="#15072A" stroke="{LILAC}" stroke-width="1.7"/>' + tag("Memory", m, my + 21, size=19.5)
    for x, n in zip(xs, ["Plan", "Research", "Code", "Write"]):
        out += star(x, y, 8, 4) + tag(n, x, y - 28, size=19.5)
    return out


SCENES = {"custos": scene_custos, "horus": scene_horus, "pneumatect": scene_pneuma, "finllm": scene_finllm, "autogpt": scene_autogpt}


def project(p: dict, mobile: bool) -> str:
    big = p["lead"]
    sw, sh = (480, 340) if big else (330, 240)
    if mobile:
        w, k = 640, 1.12 if big else 1.2
        tx, tw = 40, 560
        ty = sh * k + 62
    else:
        w, k = 1200, 1.0
        tx, tw = (60 if not p["flip"] else 590), 540
        if not big:
            tx, tw = 60, 720
    # Text is measured first so the panel is exactly as tall as it needs to be.
    ns, ds = (46, 26) if big else (34, 24.5)
    if mobile:
        ns, ds = (43, 27) if big else (37, 26)
    lines = len(wrap(p["text"], ds, tw))
    block = ns * .74 + 22 + ds * 1.42 * lines + 24 + 22
    if mobile:
        h = int(ty + block + 22)
        y = ty + ns * .4
    else:
        h = 390 if big else max(250, round(block + 84))
        y = (h - block) / 2 + ns * .74
    body = text(p["name"], tx - 2, y, ns, PALE, "display")
    t, yb = para(p["text"], tx, y + 26 + ds, ds, tw, "#CDB8E2")
    body += t + text(", ".join(p["tech"]), tx, yb + ds + 22, 21.5 if not mobile else 22, LAVENDER, "text-mid")
    scene = SCENES[p["id"]](sw, sh)
    if mobile:
        gx, gy = (w - sw * k) / 2, 34
    else:
        gx = (w - sw - 60) if not p["flip"] else 54
        gy = (h - sh) / 2
    body = f'<g transform="translate({gx:.0f} {gy:.0f}) scale({k})">{scene}</g>' + body
    css = FLOW + ".scan{animation:scan 8s ease-in-out infinite alternate}@keyframes scan{to{transform:translateY(-154px)}}"
    return svg(w, h, f"{p['name']}. {p['text']} Built with {', '.join(p['tech'])}.", panel(w, h, body), css,
               panel_defs(w, h, gx + sw * k / 2, gy + sh * k / 2, 560 if big else 480) + glow("halo"))


# Contact buttons -----------------------------------------------------------
def button(kind: str, label: str) -> str:
    w, h = 270, 76
    line = f'fill="none" stroke="{LILAC}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    marks = {
        "github": icon("github", 46, 38, 28),
        "email": f'<g {line}><rect x="32" y="27" width="28" height="22" rx="4"/><path d="M33 30L46 40L59 30"/></g>',
        "portfolio": f'<g {line}><circle cx="46" cy="38" r="14"/><path d="M32 38H60M46 24C36 33 36 43 46 52C56 43 56 33 46 24"/></g>',
        "linkedin": f'<g {line}><circle cx="46" cy="32" r="6.5"/><path d="M33 52C34 43 40 41 46 41S58 43 59 52"/></g>',
    }
    body = (f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{h/2-1.5}" fill="{NIGHT}" stroke="{ELECTRIC}" stroke-width="2.4"/>'
            + marks[kind] + text(label, 78, 47, 25, PALE, "text-mid"))
    return svg(w, h, label, body)


if __name__ == "__main__":
    for mobile, size in ((False, ""), (True, "-mobile")):
        for still, kind in ((False, ""), (True, "-still")):
            save(f"hero{size}{kind}.svg", hero(mobile, still))
            save(f"closing{size}{kind}.svg", closing(mobile, still))
        save(f"focus{size}.svg", focus(mobile))
        save_pair(f"universe{size}.svg", universe(mobile))
        for p in C.PROJECTS:
            save_pair(f"projects/{p['id']}{size}.svg", project(p, mobile))
        for i, (slug, title) in enumerate(C.SECTIONS):
            save_pair(f"headings/{slug}{size}.svg", heading(title, i / (len(C.SECTIONS) - 1), mobile))
    for kind, label in C.LINKS:
        save(f"link-{kind}.svg", button(kind, label))
