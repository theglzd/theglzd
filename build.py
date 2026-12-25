#!/usr/bin/env python3
"""Generates the profile panels in assets/. Edit the text below, run `python3 build.py`."""
import math
from html import escape
from pathlib import Path

HANDLE = "THEGLZD"
ROLES = ["Software Development Team Lead", "Cybersecurity Professional, CTIA®"]
MOTTO = "Engineering. Security. Leadership."
# label, angle (degrees clockwise from north), distance from centre (0..1)
BLIPS = [("threat intel", 52, .70), ("app security", 124, .68),
         ("team delivery", 234, .72), ("architecture", 304, .72)]
CYCLES = [("intel", ["direction", "collection", "processing", "analysis", "dissemination"]),
          ("build", ["scope", "design", "implement", "review", "ship"])]
STACK = [("backend", ["Java", "Spring Boot", "Node.js", "NestJS", "Fastify"]),
         ("frontend", ["TypeScript", "React", "Next.js", "Vite", "Tailwind CSS"]),
         ("data", ["PostgreSQL", "Redis", "S3 storage"]),
         ("platform", ["Docker", "Keycloak", "LDAP", "OpenAPI"])]

W = 860
BG, BAR, LINE = "#07110e", "#0d1c17", "#1d3a30"
GREEN, AMBER, TEXT, DIM = "#5dff9b", "#ffb454", "#d3ebdf", "#7fa593"

STYLE = f"""
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;font-size:15px;fill:{TEXT};white-space:pre}}
.g{{fill:{GREEN}}}.a{{fill:{AMBER}}}.d{{fill:{DIM}}}.b{{font-weight:700}}
.in{{animation:in .01s linear both}}
.cur{{animation:blink 1.1s steps(1) infinite}}
.sweep{{animation:spin 6s linear infinite}}
.blip{{animation:ping 6s ease-out infinite}}
.scan{{animation:scan 7s linear infinite}}
@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes ping{{0%{{opacity:1}}70%,100%{{opacity:.35}}}}
@keyframes scan{{from{{transform:translateY(-90px)}}to{{transform:translateY(600px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.scan,.pulse{{display:none}}}}
"""

FONT = {"T": "11111 00100 00100 00100 00100 00100 00100",
        "H": "10001 10001 10001 11111 10001 10001 10001",
        "E": "11111 10000 10000 11110 10000 10000 11111",
        "G": "01111 10000 10000 10011 10001 10001 01111",
        "L": "10000 10000 10000 10000 10000 10000 11111",
        "Z": "11111 00001 00010 00100 01000 10000 11111",
        "D": "11110 10001 10001 10001 10001 10001 11110"}


def t(x, y, s, cls="", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" {extra}>{escape(s)}</text>'


def later(sec, *parts):
    return f'<g class="in" style="animation-delay:{sec:.2f}s">{"".join(parts)}</g>'


def frame(h, title, desc, body, bar):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>
<style>{STYLE}</style>
<defs><clipPath id="c"><rect width="{W}" height="{h}" rx="10"/></clipPath>
<linearGradient id="s" x2="0" y2="1"><stop stop-color="{GREEN}" stop-opacity="0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".07"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{BG}"/>
<rect width="{W}" height="34" fill="{BAR}"/>{t(20, 22, bar, "d")}
{body}</g>
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="10" fill="none" stroke="{LINE}"/></svg>
"""


def rule(x1, y1, x2, y2):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{LINE}"/>'


def prompt(x, y, cmd):
    return t(x, y, "$", "a b") + t(x + 18, y, cmd)


def hero():
    h, split = 520, 548
    o = [rule(split, 34, split, 346), rule(0, 346, W, 346)]
    # identity
    o.append(prompt(28, 72, "whoami"))
    cell, x0, y0 = 11, 28, 96
    for i, ch in enumerate(HANDLE):
        px = "".join(f'<rect x="{x0 + (i*6+c)*cell}" y="{y0 + r*cell}" width="{cell-1.5}" height="{cell-1.5}"/>'
                     for r, row in enumerate(FONT[ch].split()) for c, bit in enumerate(row) if bit == "1")
        o.append(f'<g class="in g" style="animation-delay:{.4 + i*.12:.2f}s">{px}</g>')
    o.append(later(1.5, prompt(28, 214, "cat role.txt")))
    for i, r in enumerate(ROLES):
        o.append(later(1.9 + i * .25, t(28, 244 + i * 26, r, "b", 'style="font-size:18px"')))
    o.append(later(2.6, prompt(28, 312, "xxd motto.txt"),
                   f'<rect class="cur" x="172" y="299" width="9" height="17" fill="{GREEN}"/>'))
    # radar
    cx, cy, R = 704, 190, 118
    o += [f'<circle cx="{cx}" cy="{cy}" r="{R*k:.0f}" fill="none" stroke="{LINE}"/>' for k in (1 / 3, 2 / 3, 1)]
    o += [rule(cx - R, cy, cx + R, cy), rule(cx, cy - R, cx, cy + R)]
    wedge = []
    for k in range(12):  # fading tail behind the leading edge
        a, b = math.radians(-5 * k), math.radians(-5 * (k + 1) - .3)
        wedge.append(f'<path d="M0 0L{R*math.sin(a):.1f} {-R*math.cos(a):.1f}A{R} {R} 0 0 0 {R*math.sin(b):.1f} {-R*math.cos(b):.1f}Z" fill="{GREEN}" opacity="{.30*(1-k/12):.3f}"/>')
    o.append(f'<g transform="translate({cx} {cy})"><g class="sweep">{"".join(wedge)}<path d="M0 0V{-R}" stroke="{GREEN}" stroke-width="1.5"/></g></g>')
    for label, ang, dist in BLIPS:
        a = math.radians(ang)
        x, y = cx + R * dist * math.sin(a), cy - R * dist * math.cos(a)
        o.append(f'<circle class="blip" style="animation-delay:{ang/60 - 6:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{AMBER}"/>')
        o.append(t(round(x, 1), round(y + (-12 if y < cy else 22), 1), label, "", 'text-anchor="middle" style="font-size:13px"'))
    # hexdump: the real bytes of MOTTO
    data = (MOTTO + "\n").encode()
    for i in range(0, len(data), 16):
        chunk, y = data[i:i + 16], 382 + i // 16 * 28
        pairs = " ".join(chunk[j:j + 2].hex() for j in range(0, len(chunk), 2))
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        o.append(later(3 + i / 40, t(28, y, f"{i:08x}:", "d"), t(132, y, pairs), t(split + 28, y, asc, "g b")))
    # status line
    o.append(f'<rect y="{h-46}" width="{W}" height="46" fill="{BAR}"/>')
    o.append(t(28, h - 18, "[ops]", "g b") + t(88, h - 18, "0:identity*  1:cycle  2:stack", "d")
             + t(W - 28, h - 18, "secure by design", "a", 'text-anchor="end"'))
    o.append(f'<rect class="scan" width="{W}" height="90" fill="url(#s)"/>')
    return frame(h, "theglzd terminal dashboard", ". ".join(ROLES) + ". " + MOTTO, "".join(o), "theglzd@github: ~/identity")


def cycle():
    h, o, xs = 250, [], [150 + i * 153 for i in range(5)]
    for r, (name, steps) in enumerate(CYCLES):
        y, col = 92 + r * 88, (GREEN, AMBER)[r]
        o.append(t(28, y + 5, name, ("g" if r == 0 else "a") + " b"))
        o.append(f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{LINE}" stroke-width="2"/>')
        for x, s in zip(xs, steps):
            o.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{BG}" stroke="{col}" stroke-width="2"/>')
            o.append(t(x, y + 34, s, "", 'text-anchor="middle"'))
        o.append(f'<circle class="pulse" cy="{y}" r="4.5" fill="{col}"><animate attributeName="cx" values="{";".join(map(str, xs))}" dur="7s" begin="{-r*3.5}s" repeatCount="indefinite" calcMode="spline" keySplines="{";".join([".7 0 .3 1"]*4)}"/></circle>')
    return frame(h, "Two cycles, one loop", "; ".join(f"{n}: {', '.join(s)}" for n, s in CYCLES), "".join(o), "theglzd@github: ~/cycle")


def stack():
    rows, o = len(STACK), []
    h = 34 + rows * 50 + 18
    for r, (name, items) in enumerate(STACK):
        y = 74 + r * 50
        o.append(t(28, y, name + "/", "g b"))
        o += [t(150 + i * 138, y, s) for i, s in enumerate(items)]
        if r < rows - 1:
            o.append(rule(28, y + 20, W - 28, y + 20))
    return frame(h, "Tech stack", "; ".join(f"{n}: {', '.join(s)}" for n, s in STACK), "".join(o), "theglzd@github: ~/stack")


if __name__ == "__main__":
    out = Path(__file__).parent / "assets"
    out.mkdir(exist_ok=True)
    for fn in (hero, cycle, stack):
        (out / f"{fn.__name__}.svg").write_text(fn(), encoding="utf-8")
