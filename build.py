#!/usr/bin/env python3
"""Builds the profile dashboard in assets/ from live GitHub data.

Edit the text below, then run:  GITHUB_TOKEN=$(gh auth token) python3 build.py
"""
import json
import os
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

LOGIN = "theglzd"
ROLE = "Full-Stack Software Developer"
BUILDS = ["backend APIs", "web interfaces", "data models", "teams that ship"]
STACK = [("Backend", ["Java", "Spring Boot", "Node.js", "NestJS", "Fastify"]),
         ("Frontend", ["TypeScript", "React", "Next.js", "Vite", "Tailwind CSS"]),
         ("Data", ["PostgreSQL", "Redis", "S3 storage"]),
         ("Platform", ["Docker", "Keycloak", "LDAP", "OpenAPI"])]
DAYS = 14
W = 860
THEMES = {
    "dark": dict(card="#12181f", line="#28323d", text="#eef2f6", dim="#9aa7b4", soft="#1c252f", a="#e06c1f", b="#1a9e8c"),
    "light": dict(card="#ffffff", line="#d5dce3", text="#17202a", dim="#566370", soft="#f0f3f6", a="#d9600f", b="#0f8f7e"),
}
QUERY = """query($login:String!){user(login:$login){
  followers{totalCount}
  repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){totalCount nodes{stargazerCount}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-dashboard"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    u = body["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return dict(days=days[-DAYS:], active=sum(n > 0 for _, n in days), total=cal["totalContributions"],
                repos=u["repositories"]["totalCount"], followers=u["followers"]["totalCount"],
                stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]))


def style(c):
    n, dur = len(BUILDS), 3 * len(BUILDS)
    show = 100 / n
    return f"""<style>
text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif;font-size:15px;fill:{c['text']}}}
.d{{fill:{c['dim']}}}.b{{font-weight:600}}
.w{{opacity:0;animation:word {dur}s infinite}}
.bar{{transform-box:fill-box;transform-origin:bottom;animation:grow .8s cubic-bezier(.2,.8,.2,1) both}}
.up{{animation:up .6s ease-out both}}
@keyframes word{{0%{{opacity:0;transform:translateY(12px)}}3%,{show-3:.1f}%{{opacity:1;transform:none}}{show:.1f}%,100%{{opacity:0;transform:translateY(-12px)}}}}
@keyframes grow{{from{{transform:scaleY(0)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.w0{{opacity:1}}.dot{{display:none}}}}
</style>"""


def svg(h, title, desc, c, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>{style(c)}{"".join(body)}</svg>\n')


def card(c, x, y, w, h):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="14" fill="{c["card"]}" stroke="{c["line"]}"/>'


def t(x, y, s, cls="", size=None, anchor=None, css=""):
    st = (f"font-size:{size}px;" if size else "") + css
    return (f'<text x="{x}" y="{y}" class="{cls}"' + (f' text-anchor="{anchor}"' if anchor else "")
            + (f' style="{st}"' if st else "") + f'>{escape(str(s))}</text>')


def system_map(c, x, y):
    """Browser -> API -> database / cache, with requests moving along the links."""
    o = [t(x + 24, y + 36, "How my apps fit together", "b", 16)]
    nodes = [(24, 101, 134, "Interface", "React, Next.js", "a"), (209, 101, 134, "API", "Spring, NestJS", "a"),
             (394, 62, 134, "Database", "PostgreSQL", "b"), (394, 140, 134, "Cache", "Redis", "b")]
    links = [("M158 130H209", 1.6, 0), ("M343 130C370 130 367 91 394 91", 1.6, .5), ("M343 130C370 130 367 169 394 169", 1.6, 1.1)]
    o.append(f'<g transform="translate({x} {y})">')
    for path, dur, begin in links:
        o.append(f'<path d="{path}" fill="none" stroke="{c["dim"]}" stroke-width="2" opacity=".6"/>')
        o.append(f'<circle class="dot" r="5" fill="{c["a"]}"><animateMotion path="{path}" dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/></circle>')
    for nx, ny, nw, name, tech, col in nodes:
        o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="58" rx="10" fill="{c["soft"]}" stroke="{c[col]}" stroke-width="1.5"/>')
        o.append(t(nx + 14, ny + 25, name, "b") + t(nx + 14, ny + 45, tech, "d", 14))
    return o + ["</g>"]


def stats(c, d, x, y):
    # Zero values are left out, so stars and followers appear once they exist.
    rows = [("stars", d["stars"]), ("followers", d["followers"]), ("active days", d["active"]), ("public repos", d["repos"])]
    rows = [r for r in rows if r[1]][:3]
    o = [t(x + 24, y + 36, "GitHub, last year", "b", 16),
         t(x + 24, y + 98, f'{d["total"]:,}', "b up", 50), t(x + 24, y + 122, "contributions", "d")]
    for i, (name, n) in enumerate(rows):
        yy = y + 156 + i * 25
        o.append(t(x + 24, yy, name, "d") + t(x + 269, yy, f"{n:,}", "b", None, "end"))
    return o


def activity(c, d, y):
    days, x0, base, plot = d["days"], 24, y + 158, 84
    top = max(4, max(n for _, n in days))
    step = (W - 48) / len(days)
    peak = max(range(len(days)), key=lambda i: (days[i][1], i))
    o = [t(24, y + 36, f"Daily contributions, last {len(days)} days", "b", 16),
         t(W - 24, y + 36, f"Updated {days[-1][0]:%b} {days[-1][0].day}, {days[-1][0].year}", "d", 14, "end"),
         f'<path d="M{x0} {base+.5}H{W-24}" stroke="{c["line"]}"/>']
    for i, (day, n) in enumerate(days):
        bw = min(24, step - 6)
        x = x0 + (i + .5) * step - bw / 2
        if n:
            h = max(6, plot * n / top)
            o.append(f'<path class="bar" style="animation-delay:{i*.03:.2f}s" d="M{x:.1f} {base}v{-(h-4):.1f}q0 -4 4 -4h{bw-8:.1f}q4 0 4 4v{h-4:.1f}z" fill="{c["a"]}"/>')
            if i == peak:
                o.append(t(round(x + bw / 2, 1), round(base - h - 8, 1), n, "b", 14, "middle"))
        if (len(days) - 1 - i) % 3 == 0:
            o.append(t(round(x + bw / 2, 1), base + 22, f"{day:%b} {day.day}", "d", 13, "middle"))
    return o


def dashboard(c, d):
    o = [card(c, 0, 0, W, 148), f'<rect x="24" y="30" width="5" height="88" rx="2.5" fill="{c["a"]}"/>',
         t(48, 66, ROLE, "b", 34, css="letter-spacing:-.5px"), t(48, 106, "and team lead. I build", "d", 21)]
    for i, s in enumerate(BUILDS):
        o.append(t(256, 106, s, f"b w w{i}", 21, css=f"animation-delay:{i*3}s"))
    o += [card(c, 0, 162, 553, 232), *system_map(c, 0, 162),
          card(c, 567, 162, 293, 232), *stats(c, d, 567, 162),
          card(c, 0, 408, W, 196), *activity(c, d, 408)]
    return svg(604, f"{LOGIN} developer dashboard",
               f'{ROLE} and team lead. {d["total"]} contributions in the last year.', c, o)


def stack(c, _):
    o, rowh = [card(c, 0, 0, W, 24 + len(STACK) * 52)], 52
    for r, (name, items) in enumerate(STACK):
        y = 16 + r * rowh
        o.append(t(24, y + 31, name, "b"))
        for i, s in enumerate(items):
            x = 130 + i * 142
            o.append(f'<g class="up" style="animation-delay:{(r+i)*.08:.2f}s"><rect x="{x}" y="{y+6}" width="132" height="38" rx="9" fill="{c["soft"]}"/>'
                     + t(x + 66, y + 30, s, "", None, "middle") + "</g>")
    return svg(24 + len(STACK) * rowh, "Tech stack", "; ".join(f"{n}: {', '.join(s)}" for n, s in STACK), c, o)


if __name__ == "__main__":
    data = fetch()
    out = Path(__file__).parent / "assets"
    out.mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        for name, fn in (("dashboard", dashboard), ("tech", stack)):
            (out / f"{name}-{theme}.svg").write_text(fn(colors, data), encoding="utf-8")
