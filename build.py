"""Draws the SVGs in assets/. Edit the text below, then run: python build.py"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
USER = "gvolka"

TITLE = "Software Developer | Forward Deployed AI Engineer"
INFO = [
    ("CORE.TOOLCHAIN", [
        ("Languages", "Python / TypeScript / JavaScript / C#"),
        ("Frontend", "React / Vite / Three.js / Tailwind CSS"),
        ("Backend", "FastAPI / Django REST Framework"),
        ("Data", "Qdrant / Supabase / MySQL"),
        ("3D", "Rhino / Grasshopper / Unity"),
    ]),
    ("CURRENT.FOCUS", [
        ("AI", "RAG pipelines / LLM gateways / Evals"),
        ("Geometry", "SubD modelling / Wave function collapse"),
    ]),
    ("CONTACT.ENDPOINTS", [
        ("GitHub", f"github.com/{USER}"),
    ]),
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
                 accent="#2dd4bf", accent2="#fb923c", accent3="#60a5fa", tag="#12302f"),
    "light": dict(bg="#f6f8fa", panel="#ffffff", bar="#eaeff4", line="#ccd6e0", text="#17212b", dim="#566574",
                  accent="#0f766e", accent2="#c2410c", accent3="#2563eb", tag="#dcf3ef"),
}
FONT = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"


def text(x, y, s, fill, size=15, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(s)}</text>'


# ---------- pixel morph: GV -> cube cage -> smooth form ----------

def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def letters(step=6.4, half=15):
    """Pixels covering the letters G and V, centred on 0,0."""
    r, cx = 56, -72
    arc = [(cx + r * math.cos(math.radians(a)), r * 1.25 * math.sin(math.radians(a))) for a in range(-45, -361, -9)]
    lines = list(zip(arc, arc[1:])) + [((cx + r, 0), (cx + 12, 0))]
    lines += [((18, -70), (73, 70)), ((73, 70), (128, -70))]
    pts = []
    for i in range(-24, 25):
        for j in range(-16, 17):
            x, y = i * step, j * step
            if min(seg_dist(x, y, *a, *b) for a, b in lines) < half:
                pts.append((x, y))
    return pts


def cage(n, div=4):
    """n points on the grid lines of a cube's three visible faces: (cube, smooth) screen positions."""
    lines = []
    for face in range(3):
        for k in range(div + 1):
            c = -1 + 2 * k / div
            lines += [(face, 0, c), (face, 1, c)]
    pairs = []
    for i in range(n):
        u = i * len(lines) / n
        face, direction, c = lines[int(u)]
        t = -1 + 2 * (u - int(u))
        a, b = (c, t) if direction else (t, c)
        p = [(1, a, b), (a, 1, b), (a, b, 1)][face]
        length = math.sqrt(sum(v * v for v in p))
        ball = [v / length * 1.3 for v in p]
        pairs.append((project(p), project(ball)))
    return pairs


def project(p, s=88):
    x, y, z = p
    return (x - y) * s * 0.7071, ((x + y) * 0.4082 - z * 0.8165) * s


def morph(cx, cy, t):
    rnd = random.Random(7)
    start = letters()
    pairs = cage(len(start))
    start.sort(key=lambda p: p[0] + rnd.uniform(-40, 40))
    pairs.sort(key=lambda p: p[0][0] + rnd.uniform(-40, 40))
    out = [f'<g transform="translate({cx} {cy})">']
    for (x, y), (cube, ball) in zip(start, pairs):
        v = [round(n) for n in (cube[0] - x, cube[1] - y, ball[0] - x, ball[1] - y)]
        colour = rnd.choices("abc", [6, 3, 1.4])[0]
        out.append(f'<rect class="p {colour}" x="{x:.1f}" y="{y:.1f}" width="5.4" height="5.4" '
                   f'style="--a:{v[0]}px,{v[1]}px;--b:{v[2]}px,{v[3]}px;animation-delay:{rnd.uniform(0, .7):.2f}s"/>')
    out.append("</g>")
    css = f"""
.a{{fill:{t['accent']}}}.b{{fill:{t['accent3']}}}.c{{fill:{t['accent2']}}}
.p{{animation:m 14s ease-in-out infinite}}
@keyframes m{{0%,28%{{transform:none}}38%,58%{{transform:translate(var(--a))}}68%,86%{{transform:translate(var(--b))}}96%,100%{{transform:none}}}}
.cur{{animation:k 1.1s steps(1) infinite}}@keyframes k{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.p,.cur{{animation:none}}}}"""
    return "".join(out), css


def hero(t):
    w, h = 1000, 600
    pixels, css = morph(206, 292, t)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img">',
         f"<title>GV, {escape(TITLE)}</title><style>{css}</style>",
         f'<defs><linearGradient id="g"><stop stop-color="{t["accent2"]}"/><stop offset=".5" stop-color="{t["accent"]}"/>'
         f'<stop offset="1" stop-color="{t["accent3"]}"/></linearGradient></defs>',
         f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="16" fill="{t["bg"]}" stroke="url(#g)" stroke-width="2"/>',
         f'<path d="M2.5 46V17.5a15 15 0 0 1 15-15h{w-35}a15 15 0 0 1 15 15V46z" fill="{t["bar"]}"/>']
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o.append(f'<circle cx="{26+i*20}" cy="25" r="6" fill="{c}"/>')
    o.append(text(94, 30, f"{USER}@github:~$ ./profile.sh --live", t["text"], 15))
    for x, pw in ((22, 368), (408, 570)):
        o.append(f'<rect x="{x}" y="66" width="{pw}" height="512" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>')
    head = 'font-weight="700" letter-spacing="2"'
    o += [text(42, 97, "VIEWPORT.PERSPECTIVE", t["accent"], 13, head), pixels,
          text(42, 530, "> subdivide --smooth", t["accent"], 14),
          text(42, 554, "initials -> cage -> subd -> initials", t["dim"], 13)]
    x = 430
    o += [text(x, 97, "SYSTEM.INFO", t["accent"], 13, head),
          text(x, 134, "GV", t["text"], 28, 'font-weight="700"'), text(x, 161, TITLE, t["accent2"], 17)]
    y = 199
    for title, rows in INFO:
        o.append(text(x, y, title, t["accent"], 13, head))
        for key, value in rows:
            y += 27
            o += [text(x, y, key, t["dim"], 15), text(x + 112, y, value, t["text"], 15)]
        y += 20
        o.append(f'<path d="M{x} {y}H956" stroke="{t["line"]}"/>')
        y += 27
    o += [text(x, y + 2, "$ explore --projects", t["accent"], 14),
          f'<rect class="cur" x="{x+176}" y="{y-10}" width="8" height="15" fill="{t["accent"]}"/></svg>']
    return "\n".join(o)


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
    for name, theme in THEMES.items():
        (OUT / f"hero-{name}.svg").write_text(hero(theme), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"{p[0].lower()}-{name}.svg").write_text(card(p, theme), encoding="utf-8")
    print("wrote", len(list(OUT.glob("*.svg"))), "files")
