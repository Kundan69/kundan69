#!/usr/bin/env python3
"""Generates the red pixel-art SVGs for a GitHub profile README.

Usage:
    GITHUB_TOKEN=xxx python generate.py        # real stats
    python generate.py --demo                  # fake stats, for previewing
"""
import json, math, os, sys, datetime as dt
import urllib.request
from pathlib import Path

# ------------------------------------------------------------------ CONFIG
CONFIG = {
    "username": "Kundan69",
    "display_name": "KUNDAN",          # shown as big pixel letters (A-Z, 0-9)
    "tagline": "Aspiring System Engineer | AI, Cybersecurity & Full Stack",
    "location": "Ranchi, India",
    "avatar": "assets/avatar.png",       # square photo; pixelated into red squares
    "stack": ["Python", "Java", "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "FastAPI"],
}
MIN_STAT = 5
# ------------------------------------------------------------------ THEME
BG = "#0d1117"
REDS = ["#1f0a0d", "#5a1119", "#97131f", "#d4182a", "#ff4455"]   # dark -> bright
TEXT = "#e6edf3"
MUTED = "#8b949e"
FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
OUT = Path("assets")

# ------------------------------------------------------------------ 5x7 PIXEL FONT
F = {
"A":".###.|#...#|#...#|#####|#...#|#...#|#...#","B":"####.|#...#|#...#|####.|#...#|#...#|####.",
"C":".####|#....|#....|#....|#....|#....|.####","D":"####.|#...#|#...#|#...#|#...#|#...#|####.",
"E":"#####|#....|#....|####.|#....|#....|#####","F":"#####|#....|#....|####.|#....|#....|#....",
"G":".####|#....|#....|#.###|#...#|#...#|.###.","H":"#...#|#...#|#...#|#####|#...#|#...#|#...#",
"I":"#####|..#..|..#..|..#..|..#..|..#..|#####","J":"..###|...#.|...#.|...#.|...#.|#..#.|.##..",
"K":"#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#","L":"#....|#....|#....|#....|#....|#....|#####",
"M":"#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#","N":"#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
"O":".###.|#...#|#...#|#...#|#...#|#...#|.###.","P":"####.|#...#|#...#|####.|#....|#....|#....",
"Q":".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#","R":"####.|#...#|#...#|####.|#.#..|#..#.|#...#",
"S":".####|#....|#....|.###.|....#|....#|####.","T":"#####|..#..|..#..|..#..|..#..|..#..|..#..",
"U":"#...#|#...#|#...#|#...#|#...#|#...#|.###.","V":"#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
"W":"#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#","X":"#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
"Y":"#...#|#...#|.#.#.|..#..|..#..|..#..|..#..","Z":"#####|....#|...#.|..#..|.#...|#....|#####",
"0":".###.|#...#|#..##|#.#.#|##..#|#...#|.###.","1":"..#..|.##..|..#..|..#..|..#..|..#..|.###.",
"2":".###.|#...#|....#|...#.|..#..|.#...|#####","3":"####.|....#|....#|.###.|....#|....#|####.",
"4":"#...#|#...#|#...#|#####|....#|....#|....#","5":"#####|#....|####.|....#|....#|#...#|.###.",
"6":".###.|#....|#....|####.|#...#|#...#|.###.","7":"#####|....#|...#.|..#..|.#...|.#...|.#...",
"8":".###.|#...#|#...#|.###.|#...#|#...#|.###.","9":".###.|#...#|#...#|.####|....#|....#|.###.",
"-":".....|.....|.....|#####|.....|.....|.....","_":".....|.....|.....|.....|.....|.....|#####",
".":".....|.....|.....|.....|.....|.##..|.##..'"," ":".....|.....|.....|.....|.....|.....|.....",
}
F["."] = ".....|.....|.....|.....|.....|.##..|.##.."

def esc(s): return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">\n<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>\n{body}\n</svg>\n')

def text(x, y, s, size=13, fill=TEXT, weight="normal", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{esc(s)}</text>')

def cell(x, y, s, color, r=1.5):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s-1:.1f}" height="{s-1:.1f}" rx="{r}" fill="{color}"/>'

# ------------------------------------------------------------------ DATA
GQL = """query($login:String!){user(login:$login){
 followers{totalCount} following{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:STARGAZERS,direction:DESC}){
   totalCount nodes{stargazerCount languages(first:6,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 pullRequests{totalCount} issues{totalCount}
 contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
   weeks{contributionDays{contributionCount date}}}}}}"""

def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": GQL, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "prs": u["pullRequests"]["totalCount"], "issues": u["issues"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"], "followers": u["followers"]["totalCount"],
        "langs": langs, "days": [d for w in cal["weeks"] for d in w["contributionDays"]],
        "total": cal["totalContributions"],
    }

def demo():
    import random; random.seed(7)
    today = dt.date.today(); days = []
    for i in range(371, -1, -1):
        d = today - dt.timedelta(days=i)
        n = 0 if random.random() < .28 else int(random.expovariate(.35))
        days.append({"date": d.isoformat(), "contributionCount": n})
    return {"commits": 1876, "prs": 64, "issues": 23, "stars": 312, "repos": 24, "followers": 312,
            "langs": {"JavaScript": 48, "CSS": 21, "TypeScript": 18, "Python": 9, "Shell": 4},
            "days": days, "total": sum(d["contributionCount"] for d in days)}

def streaks(days):
    cur = best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        best = max(best, run)
    for d in reversed(days):            # current streak (today may still be 0)
        if d["contributionCount"] > 0: cur += 1
        elif d is days[-1]: continue
        else: break
    return cur, best

# ------------------------------------------------------------------ RENDERERS
def pixel_face(path, grid=26, cs=7):
    """Avatar -> grid of red squares. Returns (svg_fragment, size_px)."""
    try:
        from PIL import Image, ImageOps
        im = ImageOps.fit(Image.open(path).convert("L"), (grid, grid))
        im = ImageOps.autocontrast(im, cutoff=2)
    except Exception:
        return "", 0
    out = []
    for y in range(grid):
        for x in range(grid):
            lv = im.getpixel((x, y)) / 255
            idx = min(4, int(lv * 5))
            if idx == 0: continue
            out.append(cell(x * cs, y * cs, cs, REDS[idx]))
    return "\n".join(out), grid * cs

def banner(cfg):
    W, H = 900, 240
    face, fs = pixel_face(cfg["avatar"])
    body, x0 = [], 24
    if face:
        body.append(f'<g transform="translate({x0},{(H-fs)//2})">{face}</g>'); x0 += fs + 40
    name = cfg["display_name"].upper()
    cs = min(14, (W - x0 - 24) / (len(name) * 6 - 1))
    for i, ch in enumerate(name):
        for r, row in enumerate(F.get(ch, F[" "]).split("|")):
            for c, v in enumerate(row):
                if v == "#":
                    body.append(cell(x0 + (i * 6 + c) * cs, 40 + r * cs, cs, REDS[3 + ((r + c + i) % 2)]))
    ty = 40 + 7 * cs + 34
    body.append(text(x0, ty, cfg["tagline"], 15, TEXT, "bold"))
    body.append(text(x0, ty + 24, cfg["location"], 13, MUTED))
    return svg(W, H, "\n".join(body))

def stats(d):
    W, H = 900, 260
    b = [text(24, 34, "# stats", 15, REDS[4], "bold")]
    items = [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]),
             ("stars", d["stars"]), ("repos", d["repos"])]
    # hide weak numbers: PRs, issues and stars show only from MIN_STAT upwards
    items = [(k, v) for k, v in items if k in ("commits", "repos") or v >= MIN_STAT]
    mx = max(v for _, v in items) or 1
    for i, (k, v) in enumerate(items):
        x = 40 + i * 90
        bh = max(6, 125 * math.sqrt(v / mx)); n = max(1, round(bh / 8))
        for j in range(n):
            b.append(cell(x, 205 - (j + 1) * 8, 8 + 0, REDS[min(4, 1 + j * 4 // max(n, 1))]).replace('width="7.0"', 'width="45"'))
        b.append(text(x + 22, 205 - n * 8 - 8, f"{v:,}", 14, TEXT, "bold", "middle"))
        b.append(text(x + 22, 228, k, 11, MUTED, anchor="middle"))
    # language grid 10x10
    langs = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:5]
    tot = sum(v for _, v in langs) or 1
    shades = [REDS[4], REDS[3], REDS[2], REDS[1], "#6e7681"]
    cells, legend = [], []
    for (n, v), col in zip(langs, shades):
        cells += [col] * round(100 * v / tot)
        legend.append((n, 100 * v / tot, col))
    cells = (cells + ["#30363d"] * 100)[:100]
    gx = 560
    b.append(text(gx, 34, "# languages", 15, REDS[4], "bold"))
    for i, col in enumerate(cells):
        b.append(cell(gx + (i % 10) * 17, 52 + (i // 10) * 17, 17, col, 2))
    for i, (n, p, col) in enumerate(legend):
        y = 64 + i * 22
        b.append(cell(gx + 190, y - 11, 13, col, 2))
        b.append(text(gx + 212, y, f"{n}  {p:.1f}%", 12, TEXT))
    return svg(W, H, "\n".join(b))

def streak(d):
    days = d["days"][-371:]; cur, best = streaks(d["days"])
    W, H = 900, 200
    b = [text(24, 34, "# streak", 15, REDS[4], "bold")]
    counts = sorted(x["contributionCount"] for x in days if x["contributionCount"] > 0) or [1]
    q = [counts[int(len(counts) * p)] for p in (.25, .5, .75)]
    start = dt.date.fromisoformat(days[0]["date"]).weekday()
    start = (start + 1) % 7                      # GitHub weeks start on Sunday
    for i, x in enumerate(days):
        col, row = (i + start) // 7, (i + start) % 7
        n = x["contributionCount"]
        lv = 0 if n == 0 else 1 if n <= q[0] else 2 if n <= q[1] else 3 if n <= q[2] else 4
        b.append(cell(24 + col * 13, 52 + row * 13, 13, "#161b22" if lv == 0 else REDS[lv], 2))
    gx = 24 + 54 * 13 + 24
    b.append(text(gx, 80, f"{cur}", 34, REDS[4], "bold")); b.append(text(gx, 100, "current streak (days)", 11, MUTED))
    b.append(text(gx, 140, f"{best}", 34, TEXT, "bold"));  b.append(text(gx, 160, "longest streak (days)", 11, MUTED))
    b.append(text(24, 180, f"{d['total']:,} contributions in the last year", 12, MUTED))
    return svg(W, H, "\n".join(b))

def stack(cfg):
    items = cfg["stack"]; W = max(900, 24 + len(items) * 108); H = 110
    b = [text(24, 30, "# stack", 15, REDS[4], "bold")]
    for i, name in enumerate(items):
        x = 24 + i * 108
        b.append(f'<rect x="{x}" y="46" width="96" height="46" rx="8" fill="#161b22" stroke="{REDS[2]}"/>')
        b.append(text(x + 48, 74, name, 12, TEXT, "bold", "middle"))
    return svg(W, H, "\n".join(b))

# ------------------------------------------------------------------ MAIN
def main():
    OUT.mkdir(exist_ok=True)
    token = os.environ.get("GITHUB_TOKEN")
    if "--demo" in sys.argv or not token:
        print("demo data (no GITHUB_TOKEN or --demo)"); data = demo()
    else:
        data = fetch(CONFIG["username"], token)
    (OUT / "banner.svg").write_text(banner(CONFIG))
    (OUT / "stats.svg").write_text(stats(data))
    (OUT / "streak.svg").write_text(streak(data))
    (OUT / "stack.svg").write_text(stack(CONFIG))
    print("wrote", *sorted(p.name for p in OUT.glob("*.svg")))

if __name__ == "__main__":
    main()
