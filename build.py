"""Draws the SVGs in assets/. Edit the text below, then run: python build.py"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
USER = "gvolka"

TITLE = "Software Developer | Forward Deployed AI Engineer"
TOOLS = [
    ("code", ["Python", "TypeScript", "JavaScript", "C#"]),
    ("web", ["React", "Vite", "Three.js", "Tailwind", "FastAPI", "Django"]),
    ("data", ["Qdrant", "Supabase", "MySQL"]),
    ("3d", ["Rhino", "Grasshopper", "Unity"]),
]

# repo, title, description lines, tags, language bytes
PROJECTS = [
    ("subdi", "SubDi", ["SubD modeller in the browser, with", "Rhino style views and Maya style editing."],
     ["React", "Three.js", "SubD"], {"JavaScript": 160098, "CSS": 17287, "HTML": 367}),
    ("llm-gateway", "llmgate", ["Command line LLM gateway. If one", "provider fails, the next one is tried."],
     ["CLI", "Fallbacks", "Routing"], {"Python": 31921, "Batchfile": 225}),
    ("rag-pipeline-law", "lawrag", ["Ask questions about legal documents", "and get answers with sources."],
     ["RAG", "Qdrant", "FastAPI"], {"Python": 49128, "HTML": 10860}),
    ("carbon-data-analysis", "Eco Building Insights", ["Dashboard for comparing the energy and", "carbon performance of buildings."],
     ["React", "Recharts", "Supabase"], {"TypeScript": 404790, "CSS": 3843, "JavaScript": 869, "HTML": 675}),
    ("terra", "Terra", ["Fills a site with modular tiles using", "wave function collapse."],
     ["Unity", "WFC", "Tessera"], {"C#": 3079}),
    ("Bulge", "Bulge", ["Grasshopper plugin with extra sliders,", "canvas styles, maths and list tools."],
     ["Grasshopper", "Rhino", "Plugin"], {"C#": 292478}),
]

THEMES = {
    "dark": dict(bg="#0b0f14", panel="#111820", bar="#151e28", line="#263443", text="#edf3f8", dim="#93a4b5",
                 accent="#2dd4bf", accent2="#fb923c", accent3="#60a5fa", tag="#12302f",
                 good="#22c55e", bad="#ef4444"),
    "light": dict(bg="#f6f8fa", panel="#ffffff", bar="#eaeff4", line="#ccd6e0", text="#17212b", dim="#566574",
                  accent="#0f766e", accent2="#c2410c", accent3="#2563eb", tag="#dcf3ef",
                  good="#15803d", bad="#dc2626"),
}
FONT = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"


def text(x, y, s, fill, size=15, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(s)}</text>'


# ---------- viewport: GV -> box -> subd -> torus, one path animated in 3D ----------

LOOP = 22  # seconds
STAGES = [(0, "> type GV"), (4, "> box --divide 4"), (9, "> subdivide --smooth"), (13.5, "> torus --rings 14"), (19, "> collapse --initials")]


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def letters(step=7.6, half=16):
    """Pixels covering the letters G and V, centred on 0,0."""
    r, cx = 62, -80
    arc = [(cx + r * math.cos(math.radians(a)), r * 1.25 * math.sin(math.radians(a))) for a in range(-45, -361, -9)]
    lines = list(zip(arc, arc[1:])) + [((cx + r, 0), (cx + 12, 0))]
    lines += [((20, -78), (81, 78)), ((81, 78), (142, -78))]
    grid = [(i * step, j * step) for i in range(-24, 25) for j in range(-16, 17)]
    return [(x, y) for x, y in grid if min(seg_dist(x, y, *a, *b) for a, b in lines) < half]


def spread(curves, n):
    """n points shared evenly over curves, each a function of 0..1."""
    out = []
    for i in range(n):
        u = i * len(curves) / n
        out.append(curves[int(u)](u - int(u)))
    return out


def box_points(n, div=4):
    curves = []
    for axis in range(3):
        for k in range(div + 1):
            c = -1 + 2 * k / div

            def loop(t, axis=axis, c=c):
                side, f = int(t * 4), t * 4 % 1 * 2 - 1
                a, b = [(f, -1), (1, f), (-f, 1), (-1, -f)][side]
                p = [a, b]
                p.insert(axis, c)
                return p
            curves.append(loop)
    return [[v * 78 for v in p] for p in spread(curves, n)]


def ball_points(box):
    return [[v / math.dist(p, (0, 0, 0)) * 118 for v in p] for p in box]


def torus_points(n, big=92, small=40):
    def ring(k):
        a = k / 14 * math.tau
        return lambda t: [(big + small * math.cos(t * math.tau)) * math.cos(a),
                          (big + small * math.cos(t * math.tau)) * math.sin(a), small * math.sin(t * math.tau)]
    return spread([ring(k) for k in range(14)], n)


def view(p, seconds):
    """Turntable camera with a little perspective."""
    a = math.radians(36 * seconds)
    x, y, z = p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]
    tilt = math.radians(28)
    depth = y * math.cos(tilt) - z * math.sin(tilt)
    up = y * math.sin(tilt) + z * math.cos(tilt)
    s = 620 / (620 + depth)
    return x * s, -up * s


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def shape_frames():
    rnd = random.Random(7)
    flat = sorted(letters(), key=lambda p: p[0])
    n = len(flat)
    box = sorted(box_points(n), key=lambda p: view(p, 5)[0])
    ball = ball_points(box)
    around = lambda p: math.atan2(p[1], p[0])
    torus = [None] * n
    for i, p in zip(sorted(range(n), key=lambda i: around(ball[i])), sorted(torus_points(n), key=around)):
        torus[i] = p
    late = [rnd.random() * 0.45 for _ in range(n)]

    def at(s):
        pts = []
        for i in range(n):
            go = lambda start, end: ease(((s - start) / (end - start) - late[i]) / 0.55)
            a, b, c, d = go(4, 6), go(9, 10.5), go(13.5, 15.2), go(19, 21)
            p = [q + (r - q) * b for q, r in zip(box[i], ball[i])]
            p = [q + (r - q) * c for q, r in zip(p, torus[i])]
            x, y = view(p, s)
            k = a * (1 - d)
            pts.append((flat[i][0] + (x - flat[i][0]) * k, flat[i][1] + (y - flat[i][1]) * k))
        return "".join(f"M{x*2:.0f} {y*2:.0f}h1" for x, y in pts)

    times = [0] + [round(4 + i * 0.25, 2) for i in range(69)] + [LOOP]
    return times, [at(s) for s in times]


def viewport(t, x, y, w, h):
    times, frames = SHAPE
    cx, cy, floor, bottom = x + w / 2, y + 226, y + 352, y + h - 74
    o = [f'<clipPath id="vp"><rect x="{x}" y="{y}" width="{w}" height="{bottom-y}" rx="12"/></clipPath><g clip-path="url(#vp)">',
         f'<ellipse cx="{cx}" cy="{cy}" rx="215" ry="190" fill="url(#glow)"/>']
    # floor grid that scrolls towards you
    rays = "".join(f"M{cx + i*16:.0f} {floor}L{cx + i*70:.0f} {bottom}" for i in range(-13, 14))
    rows = lambda shift: "".join(f"M{x} {floor + (bottom-floor)*((i+shift)/9)**2.2:.1f}H{x+w}" for i in range(10))
    o += [f'<g stroke="{t["accent3"]}" fill="none" opacity=".38" mask="url(#fade)"><path d="{rays}"/><path d="{rows(0)}">'
          f'<animate attributeName="d" dur="1.6s" repeatCount="indefinite" values="{rows(0)};{rows(1)}"/></path></g>',
          f'<ellipse cx="{cx}" cy="{floor+42}" rx="104" ry="15" fill="{t["accent"]}" opacity=".16"/></g>']
    keys = ";".join(f"{s/LOOP:.4f}" for s in times)
    o += [f'<g transform="translate({cx} {cy}) scale(.5)" fill="none" stroke="url(#ink)" stroke-linecap="square">',
          f'<g class="mo"><path id="s" stroke-width="10.5" d="{frames[0]}"><animate attributeName="d" dur="{LOOP}s" '
          f'repeatCount="indefinite" keyTimes="{keys}" values="{";".join(frames)}"/></path></g>',
          f'<path class="st" stroke-width="10.5" d="{frames[0]}"/></g>']
    # corner brackets
    l, r, top, low = x + 18, x + w - 18, y + 48, bottom - 6
    o.append(f'<path d="M{l} {top+16}V{top}H{l+16}M{r-16} {top}H{r}V{top+16}M{l} {low-16}V{low}H{l+16}M{r-16} {low}H{r}V{low-16}" '
             f'fill="none" stroke="{t["accent"]}" stroke-width="1.5" opacity=".7"/>')
    ends = [s for s, _ in STAGES[1:]] + [LOOP]
    for i, ((start, label), end) in enumerate(zip(STAGES, ends)):
        a, b = start / LOOP * 100, end / LOOP * 100
        gone = "" if i == 0 else f"0%,{a-.01:.2f}%{{opacity:0}}"
        after = "" if end == LOOP else f"{b+.01:.2f}%,100%{{opacity:0}}"
        o.append(f"<style>@keyframes l{i}{{{gone}{a:.2f}%,{b:.2f}%{{opacity:1}}{after}}}</style>")
        o.append(text(x + 20, y + h - 40, label, t["accent"], 16, f'class="mo" style="animation:l{i} {LOOP}s linear infinite"'))
    o.append(text(x + 20, y + h - 40, STAGES[0][1], t["accent"], 16, 'class="st"'))
    # timeline under the command
    o += [f'<rect x="{x+20}" y="{y+h-24}" width="{w-40}" height="4" rx="2" fill="{t["line"]}"/>',
          f'<rect class="run" x="{x+20}" y="{y+h-24}" width="{w-40}" height="4" rx="2" fill="url(#g)"/>']
    for s, _ in STAGES:
        o.append(f'<circle cx="{x+20+(w-40)*s/LOOP:.0f}" cy="{y+h-22}" r="4.5" fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.5"/>')
    return "".join(o)


# ---------- three small panels, one idea each ----------

def router(t, x, y):
    """A request fails on the first model, falls back to the second and returns."""
    top, gate, ends = (86, 24), (86, 88), [(32, 166), (86, 166), (140, 166)]
    wires = f"M{top[0]} {top[1]}V{gate[1]}" + "".join(f"M{gate[0]} {gate[1]}L{ex} {ey}" for ex, ey in ends)
    route = "M86 24V88L32 166L86 88V166V24"
    o = [f'<g transform="translate({x} {y})"><path d="{wires}" stroke="{t["line"]}" stroke-width="2" fill="none"/>',
         f'<path class="flow" d="{wires}" stroke="{t["accent3"]}" stroke-width="2" fill="none" opacity=".55"/>',
         f'<rect x="62" y="8" width="48" height="30" rx="8" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="1.5"/>',
         text(86, 29, ">_", t["accent"], 16, 'text-anchor="middle" font-weight="700"'),
         f'<path d="M86 70l18 18l-18 18l-18-18z" fill="{t["bg"]}" stroke="{t["accent3"]}" stroke-width="1.5"/>']
    for i, (ex, ey) in enumerate(ends):
        o += [f'<circle cx="{ex}" cy="{ey}" r="18" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
              text(ex, ey + 5, "ABC"[i], t["dim"], 15, 'text-anchor="middle"')]
    o += [f'<g class="bad"><circle cx="32" cy="166" r="18" fill="{t["bad"]}"/><path d="M26 160l12 12m0-12l-12 12" stroke="#fff" stroke-width="2.5"/></g>',
          f'<g class="good"><circle cx="86" cy="166" r="18" fill="{t["good"]}"/><path d="M78 166l6 6l11-12" stroke="#fff" stroke-width="2.5" fill="none"/></g>',
          f'<circle class="mo" r="5.5" fill="{t["accent2"]}"><animateMotion dur="6s" repeatCount="indefinite" calcMode="linear" '
          f'path="{route}" keyPoints="0;.144;.358;.358;.572;.681;.681;1;1" keyTimes="0;.12;.25;.38;.5;.6;.72;.92;1"/></circle></g>']
    return "".join(o)


def retrieval(t, x, y):
    """Points in vector space; each query lights up its nearest five."""
    rnd = random.Random(12)
    dots = []
    while len(dots) < 46:
        p = (rnd.uniform(12, 160), rnd.uniform(8, 188))
        if all(math.dist(p, q) > 13 for q in dots):
            dots.append(p)
    o = [f'<g transform="translate({x} {y})">']
    o += [f'<circle cx="{a:.0f}" cy="{b:.0f}" r="2.6" fill="{t["dim"]}" opacity=".55"/>' for a, b in dots]
    for i, q in enumerate([(56, 62), (118, 104), (58, 146)]):
        near = sorted(dots, key=lambda p: math.dist(p, q))[:5]
        lines = "".join(f"M{q[0]} {q[1]}L{a:.0f} {b:.0f}" for a, b in near)
        o += [f'<g class="q" style="animation-delay:{i*3}s"><circle class="ring" cx="{q[0]}" cy="{q[1]}" r="46" fill="{t["accent"]}" '
              f'fill-opacity=".1" stroke="{t["accent"]}" style="transform-origin:{q[0]}px {q[1]}px"/>',
              f'<path d="{lines}" stroke="{t["accent"]}" stroke-width="1.5"/>']
        o += [f'<circle cx="{a:.0f}" cy="{b:.0f}" r="4.6" fill="{t["accent"]}"/>' for a, b in near]
        o.append(f'<path d="M{q[0]} {q[1]-8}l8 8l-8 8l-8-8z" fill="{t["accent2"]}"/></g>')
    return "".join(o) + "</g>"


def collapse(t, x, y, cols=5, rows=7, s=28):
    """Tiles settle outwards from a seed; neighbouring edges always match."""
    rnd = random.Random(5)
    down = {(c, r): rnd.random() < .55 for c in range(cols) for r in range(rows - 1)}
    right = {(c, r): rnd.random() < .55 for c in range(cols - 1) for r in range(rows)}
    order = sorted(((c, r) for c in range(cols) for r in range(rows)),
                   key=lambda k: math.dist(k, (1, 4)) + rnd.random())
    o = [f'<g transform="translate({x+16} {y})">']
    for i, (c, r) in enumerate(order):
        a, b, h = c * s, r * s, s / 2
        d = "".join(f"M{a+h:g} {b+h:g}{move}" for on, move in (
            (down.get((c, r)), f"v{h:g}"), (down.get((c, r - 1)), f"v{-h:g}"),
            (right.get((c, r)), f"h{h:g}"), (right.get((c - 1, r)), f"h{-h:g}")) if on)
        colour = t[("accent", "accent3", "accent2")[rnd.choices((0, 1, 2), (5, 4, 1.6))[0]]]
        o += [f'<circle cx="{a+h:g}" cy="{b+h:g}" r="1.6" fill="{t["dim"]}" opacity=".7"/>',
              f'<g class="tile" style="animation-delay:{i*.13:.2f}s;transform-origin:{a+h:g}px {b+h:g}px">'
              f'<rect x="{a+1}" y="{b+1}" width="{s-2}" height="{s-2}" rx="4" fill="{colour}" fill-opacity=".2"/>'
              f'<path d="{d}" stroke="{colour}" stroke-width="5" stroke-linecap="round"/>'
              f'<circle cx="{a+h:g}" cy="{b+h:g}" r="4" fill="{colour}"/></g>']
    return "".join(o) + "</g>"


HERO_CSS = f"""
.st{{display:none}}
.cur{{animation:k 1.1s steps(1) infinite}}@keyframes k{{50%{{opacity:0}}}}
.live{{animation:v 2s ease-in-out infinite}}@keyframes v{{50%{{opacity:.25}}}}
.run{{transform-box:fill-box;transform-origin:left;animation:r {LOOP}s linear infinite}}@keyframes r{{0%{{transform:scaleX(0)}}}}
.flow{{stroke-dasharray:3 9;animation:f 1s linear infinite}}@keyframes f{{to{{stroke-dashoffset:-12}}}}
.bad{{opacity:0;animation:b 6s linear infinite}}@keyframes b{{0%,25%{{opacity:0}}27%,46%{{opacity:1}}52%,100%{{opacity:0}}}}
.good{{opacity:0;animation:o 6s linear infinite}}@keyframes o{{0%,60%{{opacity:0}}62%,94%{{opacity:1}}100%{{opacity:0}}}}
.q{{opacity:0;animation:q 9s linear infinite}}@keyframes q{{0%{{opacity:0}}3%,29%{{opacity:1}}33%,100%{{opacity:0}}}}
.ring{{animation:g 3s ease-out infinite}}@keyframes g{{0%{{transform:scale(.1)}}35%,100%{{transform:scale(1)}}}}
.tile{{animation:w 11s ease-out infinite backwards}}@keyframes w{{0%{{opacity:0;transform:scale(.2)}}4%,54%{{opacity:1;transform:none}}58%,100%{{opacity:0;transform:scale(.2)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.mo{{display:none}}.st{{display:inline}}.good,.q:nth-last-child(1){{opacity:1}}}}"""


def hero(t):
    w, h = 1000, 640
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img">',
         f"<title>GV, {escape(TITLE)}</title><style>{HERO_CSS}</style>",
         f'<defs><linearGradient id="g"><stop stop-color="{t["accent2"]}"/><stop offset=".5" stop-color="{t["accent"]}"/>'
         f'<stop offset="1" stop-color="{t["accent3"]}"/></linearGradient>',
         f'<linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="320" x2="1000" y2="320"><stop stop-color="{t["accent2"]}"/>'
         f'<stop offset=".5" stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent3"]}"/><animateTransform '
         f'attributeName="gradientTransform" type="rotate" from="0 500 320" to="360 500 320" dur="12s" repeatCount="indefinite"/></linearGradient>',
         f'<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="-280" y1="-200" x2="280" y2="200"><stop stop-color="{t["accent2"]}"/>'
         f'<stop offset=".42" stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent3"]}"/></linearGradient>',
         f'<radialGradient id="glow"><stop stop-color="{t["accent"]}" stop-opacity=".2"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="fg" x2="0" y2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".6" stop-color="#fff"/></linearGradient>'
         '<mask id="fade"><rect x="0" y="410" width="440" height="150" fill="url(#fg)"/></mask></defs>',
         f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="16" fill="{t["bg"]}" stroke="url(#edge)" stroke-width="3"/>',
         f'<path d="M3 46V17.5A14.5 14.5 0 0 1 17.5 3h{w-35}A14.5 14.5 0 0 1 {w-3} 17.5V46z" fill="{t["bar"]}"/>']
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o.append(f'<circle cx="{26+i*20}" cy="25" r="6" fill="{c}"/>')
    o += [text(94, 30, f"{USER}@github:~$ ./profile.sh --live", t["text"], 15),
          f'<rect class="cur" x="402" y="17" width="8" height="16" fill="{t["accent"]}"/>',
          f'<circle class="live" cx="924" cy="25" r="5" fill="{t["good"]}"/>', text(937, 30, "LIVE", t["dim"], 14)]
    head = 'font-weight="700" letter-spacing="1.5"'
    panels = [(22, 66, 400, 552), (438, 66, 540, 254)] + [(438 + i * 184, 336, 172, 282) for i in range(3)]
    o += [f'<rect x="{a}" y="{b}" width="{c}" height="{d}" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>' for a, b, c, d in panels]
    o += [viewport(t, *panels[0]), text(42, 98, "VIEWPORT", t["accent"], 14, head),
          text(402, 98, "perspective", t["dim"], 14, 'text-anchor="end"')]
    x = 458
    o += [text(x, 98, "SYSTEM.INFO", t["accent"], 14, head), text(x, 134, "GV", t["text"], 32, 'font-weight="700"'),
          text(x, 161, TITLE, t["accent2"], 17)]
    for i, (label, items) in enumerate(TOOLS):
        y, cx = 180 + i * 33, x + 56
        o.append(text(x, y + 17, label, t["dim"], 14))
        for item in items:
            cw = round(len(item) * 7.9 + 16)
            o += [f'<rect x="{cx}" y="{y}" width="{cw}" height="25" rx="7" fill="{t["tag"]}"/>',
                  text(cx + cw / 2, y + 17, item, t["accent"], 13.5, 'text-anchor="middle"')]
            cx += cw + 6
    for (a, b, c, d), title, note, draw in zip(panels[2:], ("ROUTE", "RETRIEVE", "GENERATE"),
                                               ("LLM fallbacks", "vector search", "tile collapse"), (router, retrieval, collapse)):
        o += [text(a + 16, b + 28, title, t["accent"], 14, head), draw(t, a, b + 44), text(a + 16, b + d - 14, note, t["dim"], 14)]
    return "\n".join(o) + "</svg>"


def card(project_, t):
    repo, title, desc, tags, langs = project_
    total = sum(langs.values())
    shares = [(k, v / total * 100) for k, v in langs.items() if v / total >= 0.01][:3]
    colours = [t["accent"], t["accent3"], t["accent2"]]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 212" font-family="{FONT}" role="img">',
         f"<title>{escape(title)}: {escape(' '.join(desc))}</title>",
         f'<rect x="1" y="1" width="478" height="210" rx="12" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
         f'<path d="M1.7 34V13A11.3 11.3 0 0 1 13 1.7H467A11.3 11.3 0 0 1 478.3 13V34z" fill="{t["bar"]}"/>',
         f'<circle cx="20" cy="18" r="4" fill="{t["accent"]}"/>', text(33, 23, f"{USER}/{repo}", t["dim"], 13),
         text(20, 67, title, t["text"], 21, 'font-weight="700"')]
    for i, line in enumerate(desc):
        o.append(text(20, 92 + i * 20, line, t["dim"], 14))
    x = 20
    for tag in tags:
        tw = len(tag) * 7.3 + 20
        o += [f'<rect x="{x}" y="129" width="{tw:.0f}" height="24" rx="12" fill="{t["tag"]}"/>',
              text(x + 10, 145.5, tag, t["accent"], 13)]
        x += round(tw) + 8
    # language bar
    x, width = 20, 440
    shown = sum(s for _, s in shares)
    o.append(f'<clipPath id="c"><rect x="20" y="169" width="{width}" height="7" rx="3.5"/></clipPath><g clip-path="url(#c)">')
    for (_, share), c in zip(shares, colours):
        o.append(f'<rect x="{x:.1f}" y="169" width="{share/shown*width:.1f}" height="7" fill="{c}"/>')
        x += share / shown * width
    o.append("</g>")
    x = 20
    for (name, share), c in zip(shares, colours):
        label = f"{name} {share:.0f}%"
        o += [f'<circle cx="{x+4}" cy="193" r="4" fill="{c}"/>', text(x + 14, 197.5, label, t["dim"], 13)]
        x += len(label) * 7.3 + 32
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    SHAPE = shape_frames()
    for name, theme in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(hero(theme), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"{p[0].lower()}-{name}.svg").write_text(card(p, theme), encoding="utf-8")
    print("wrote", len(list(OUT.glob("*.svg"))), "files")
