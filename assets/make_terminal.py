"""Generates a terminal animation."""
import re
from xml.sax.saxutils import escape
from github_stats import stats_lines

TITLE = ""          
PROMPT = ""
FILE = "Patarrrr.txt"
LINES = ["Hello, world!"]
FADE = 1.2              

W, CW, LH, X, TOP = 800, 9.6, 20, 14, 58

rows = [(PROMPT + " " + FILE, len(PROMPT), 0.11, 0)]
rows += [(s, 0, 0.07, 0.6 if i == 0 else 0.25) for i, s in enumerate(LINES + [""] + stats_lines())]
rows += [("", None, 0, 0), (PROMPT, len(PROMPT), 0, 0.5)]

t, plan = 0.0, []
for text, start, speed, pause in rows:
    t += pause
    n = len(text)
    if start is None:
        plan.append([(t, n)])
        continue
    steps = [(t, start)]
    if start:
        t += FADE + 0.6  
    for k in range(start + 1, n + 1):
        steps.append((t, k))
        t += speed
    plan.append(steps)
DUR = t + 0.1 

def color(s):
    s = re.sub(r"([\d,?]+\+\+)", r'<tspan fill="#3fdc5a">\1</tspan>', s)
    return re.sub(r"([\d,?]+--)", r'<tspan fill="#ff5c5c">\1</tspan>', s)

def anim(attr, pairs):
    d = {0.0: pairs[0][1]}
    for time, v in pairs[1:]:
        d[round(time / DUR, 5)] = v
    return (f'<animate attributeName="{attr}" dur="{DUR:.2f}s" fill="freeze" '
            f'calcMode="discrete" keyTimes="{";".join(f"{k:g}" for k in d)}" '
            f'values="{";".join(f"{v:g}" for v in d.values())}"/>')

H = TOP + LH * len(rows) + 16
defs, body, cx, cy = [], [], [(0, X)], [(0, TOP)]
for i, ((text, *_), steps) in enumerate(zip(rows, plan)):
    y = TOP + i * LH
    full = round(len(text) * CW, 1)
    if text:
        widths = [(0, 0)] + [(time, round(k * CW, 1)) for time, k in steps]
        defs.append(f'<clipPath id="l{i}"><rect x="{X}" y="{y-15}" height="{LH}" width="{full}">'
                    f'{anim("width", widths)}</rect></clipPath>')
        body.append(f'<text x="{X}" y="{y}" textLength="{full}" lengthAdjust="spacingAndGlyphs" '
                    f'clip-path="url(#l{i})" xml:space="preserve">{color(escape(text))}</text>')
    for time, k in steps:
        cx.append((time, round(X + k * CW, 1)))
        cy.append((time, y))

def button(x, glyph, close=False):
    return (f'<rect x="{x}" y="6" width="22" height="22" rx="3" fill="{"#e9e6da" if not close else "#eeeade"}" stroke="#fff"/>'
            f'<path d="{glyph}" stroke="#111" stroke-width="3" fill="none"/>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>{escape(FILE)}: {escape(", ".join(LINES))}</title>
<defs><linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#0a55e0"/><stop offset="0.6" stop-color="#1f6ff0"/><stop offset="1" stop-color="#4597ff"/></linearGradient>
{"".join(defs)}</defs>
<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="{FADE}s" fill="freeze"/>
<rect width="{W}" height="{H}" fill="#ece9d8"/>
<rect x="3" y="3" width="{W-6}" height="29" fill="url(#bar)"/>
<rect x="11" y="10" width="22" height="15" fill="#000" stroke="#c8c8c8" stroke-width="1.5"/>
<text x="13" y="20" font-family="monospace" font-size="9" font-weight="bold" fill="#fff">C:\\</text>
<text x="41" y="23" font-family="'Trebuchet MS', Tahoma, sans-serif" font-size="16" font-weight="bold" fill="#fff">{escape(TITLE)}</text>
{button(W-80, f"M{W-75} 22h9")}
{button(W-55, f"M{W-50} 12h12v11h-12z")}
{button(W-30, f"M{W-24} 12l10 10M{W-14} 12l-10 10", True)}
<rect x="5" y="34" width="{W-10}" height="{H-39}" fill="#000"/>
<g font-family="'Lucida Console', Consolas, 'DejaVu Sans Mono', monospace" font-size="16" fill="#c0c0c0">
{chr(10).join(body)}
</g>
<g><animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
<rect x="{X}" y="{TOP}" width="{CW}" height="3" fill="#c0c0c0">{anim("x", cx)}{anim("y", cy)}</rect></g>
</g>
</svg>'''

with open("terminal.svg", "w", encoding="utf-8") as f:
    f.write(svg)
