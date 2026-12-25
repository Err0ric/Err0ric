#!/usr/bin/env python3
"""
Builds every image on the profile page. One terminal session, top to bottom:

    top      waves + binary banner
    terminal the prompt types `cat about.txt`, then `ls projects/`
    p_*      one clickable row per project
    end      `exit`, and one snake that eats the binary

Each piece is written twice: images/<name>.svg (desktop, 900 wide) and
images/<name>-phone.svg (400 wide, larger text). README.md stacks them with no
gaps, so they read as one window.

Edit the CONTENT block, then:   python3 scripts/build_profile.py
No dependencies beyond Python 3. Text is drawn as outlines from glyphs.json
(Departure Mono, OFL), so it looks the same on every device.
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMG = HERE.parent / "images"
FONT = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
G, UPM, ADV = FONT["glyphs"], FONT["upm"], FONT["advance"]

# ---------------------------------------------------------------- CONTENT ----
TAGLINE = ["InfoSec", "OSINT", "AI Security", "Always Building"]

ABOUT = [
    ("handle", ["Err0ric"]),
    ("location", ["Pacific Northwest, USA"]),
    ("role", ["Cybersecurity & IT Manager"]),
    ("education", ["B.S. Cybersecurity (in progress)"]),
    ("focus", ["AI security (MITRE ATLAS + ATT&CK)", "OSINT and digital forensics",
               "network security and hardening", "security policy and compliance"]),
    ("hobbies", ["building tools nobody asked for", "CTF", "tinkering"]),
]

# shorter wording where the phone version would run past the edge
ABOUT_PHONE = {"AI security (MITRE ATLAS + ATT&CK)": "AI security (ATLAS + ATT&CK)"}

# slug, name, where the row leads, description (desktop), description (phone, 2 lines)
PROJECTS = [
    ("lure", "Lure", "open source",
     "Attacks AI agents with prompt injection and tool abuse, then grades them",
     ["Attacks AI agents with prompt", "injection, then grades them"]),
    ("remnant", "Remnant", "early preview",
     "See the AI your company actually uses",
     ["See the AI your company", "actually uses"]),
    ("crawlr", "CrawlR", "crawlr.lol",
     "OSINT from a username, email, domain or IP, with no account",
     ["OSINT from a username, email,", "domain or IP, with no account"]),
    ("darkwire", "Darkwire", "darkwire.tech",
     "Security news and CVEs on one live board, no ads or tracking",
     ["Security news and CVEs on one", "live board, no ads or tracking"]),
    ("netrunner", "Netrunner", "open source",
     "A cyber theme for Claude Code, in the desktop app and the terminal",
     ["A cyber theme for Claude Code,", "desktop app and terminal"]),
]

# 12 x 12 pixel marks. '#' is violet, 'o' is the accent.
MARKS = {
    "lure": ["......##....", ".....#..#...", "......##....", "......#.....", "......#.....", "......#.....",
             "......#...o.", ".#....#..ooo", "###...#...o.", ".#....#.....", ".##..##.....", "..####......"],
    "remnant": ["............", "######.###..", "............", "###.######..", "............", "oo.oooo.oooo",
                "............", "#####.##....", "............", "##.#######..", "............", "######......"],
    "crawlr": ["#..#....#..#", "#..#....#..#", ".#..#..#..#.", "..#.####.#..", "...##oo##...", "####oooo####",
               "...#oooo#...", "####.oo.####", "..#.####.#..", ".#..#..#..#.", "#..#....#..#", "#..........#"],
    "darkwire": ["............", ".....o......", ".....o......", "....oo......", "....o.o.....", "....o.o.....",
                 "####..o..###", "......o.#...", "......o.#...", "......oo....", ".......o....", "............"],
    "netrunner": ["###......###", "#.#......#.#", "###......###", "..#......#..", "..#......#..", "...#.oo.#...",
                  "....oooo....", ".....oo.....", ".....#......", "....###.....", "....#.#.....", "....###....."],
}

# ----------------------------------------------------------------- PALETTE ---
INK, LINE = "#130a24", "#2c1a50"
RULE = "#4b3585"       # full-width rule on every join, so the joins look drawn on purpose
TEXT, SOFT, KEY = "#ede6ff", "#b3a4d9", "#a47bff"
ACCENT = "#ff4fd8"      # the pink from the avatar
WAVES = [("#2a1457", "#371a75"), ("#4a1fa0", "#5a27bd"), ("#6d33dd", "#9560ff")]


# width each version is shown at on github.com (desktop README column, 390 px phone)
CSS_W = {900: 846, 400: 324}


# ----------------------------------------------------------------- HELPERS ---
class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.body, self.css, self.used = w, h, [], [], set()

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, size, color, anchor="start", extra=""):
        """Draw s with its baseline at y. Returns the x where it ends."""
        k, adv = size / UPM, ADV * size / UPM
        if anchor == "end":
            x -= adv * len(s)
        if anchor == "middle":
            x -= adv * len(s) / 2
        uses = []
        for i, ch in enumerate(s):
            if ch == " ":
                continue
            self.used.add(ch)
            uses.append(f'<use href="#g{ord(ch)}" x="{i * ADV}"/>')
        self.add(f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" fill="{color}"{extra}>{"".join(uses)}</g>')
        return x + adv * len(s)

    def out(self, name, title, sides=True, fill=None):
        defs = "".join(f'<path id="g{ord(c)}" d="{G[c]}"/>' for c in sorted(self.used))
        edge = (f'<path d="M.75 0V{self.h}M{self.w - .75} 0V{self.h}" stroke="{LINE}" stroke-width="1.5"/>') if sides else ""
        css = "".join(self.css)
        if css:
            css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}.cover{display:none}}"
        css_w = CSS_W[self.w]
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{css_w}" height="{round(self.h * css_w / self.w)}" viewBox="0 0 {self.w} {self.h}" '
               # painted behind everything so no hairline shows where two pieces meet
               f'preserveAspectRatio="none" style="background:{fill or INK}">'
               f'<title>{title}</title><defs>{defs}</defs>' + (f"<style>{css}</style>" if css else "")
               + "".join(self.body) + edge + "</svg>\n")
        (IMG / name).write_text(svg, encoding="utf-8")
        print(f"{name:26} {len(svg) / 1024:6.1f} KB")


def snap(h, w):
    """Nudge a height so the piece is a multiple of 4 px tall at GitHub's desktop
    README width (846 px). Then the pieces meet on whole pixels at 100, 125 and 150%
    zoom and no hairline shows between them on the light theme."""
    k = CSS_W[w] / w
    return round(round(h * k / 4) * 4 / k, 4)


def adv(size):
    return ADV * size / UPM


# ------------------------------------------------------------------ BANNER ---
def wave_path(w, ys):
    """Six control points across the width, hanging from the top edge."""
    x = [w * f for f in (1.1, .94, .78, .61, .44, .28, .11, 0, -.11)]
    y = ys
    return (f"M{x[8]:.0f} -2H{x[0]:.0f}V{y[0]}Q{x[1]:.0f} {y[1]} {x[2]:.0f} {y[2]}Q{x[3]:.0f} {y[3]} {x[4]:.0f} {y[4]}"
            f"Q{x[5]:.0f} {y[5]} {x[6]:.0f} {y[6]}Q{x[7]:.0f} {y[7]} {x[8]:.0f} {y[8]}Z")


def banner(phone):
    w, h = (400, 112) if phone else (900, 132)
    h = snap(h, w)
    s = Svg(w, h)
    r = 12
    s.add(f'<clipPath id="c"><path d="M0 {h}V{r}Q0 0 {r} 0H{w - r}Q{w} 0 {w} {r}V{h}Z"/></clipPath>')
    s.add(f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{INK}"/>')
    frames = [
        [[55, 85, 60, 35, 70, 100, 65, 45, 60], [55, 40, 75, 100, 55, 30, 75, 90, 55], [55, 70, 45, 20, 60, 88, 50, 35, 65]],
        [[45, 75, 48, 22, 58, 85, 52, 35, 48], [45, 30, 62, 88, 45, 18, 60, 78, 42], [45, 60, 35, 12, 50, 75, 38, 22, 55]],
        [[35, 62, 38, 14, 45, 72, 40, 25, 38], [35, 18, 50, 74, 34, 8, 48, 65, 30], [35, 50, 25, 2, 40, 65, 28, 12, 45]],
    ]
    k = .62 if phone else .82
    for i, (fr, (a, b), dur) in enumerate(zip(frames, WAVES, (13, 10, 8))):
        d = [wave_path(w, [round(v * k, 1) for v in f]) for f in fr]
        s.add(f'<linearGradient id="w{i}"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
              f'<path fill="url(#w{i})" d="{d[0]}"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" '
              f'calcMode="spline" keyTimes="0;.33;.66;1" keySplines=".42 0 .58 1;.42 0 .58 1;.42 0 .58 1" '
              f'values="{";".join(d + d[:1])}"/></path>')
    # binary, in the calm band between the waves and the tagline
    s.css.append("@keyframes b{0%,100%{opacity:.08}50%{opacity:.75}}.b{animation:b 4s ease-in-out infinite}")
    rnd = random.Random(7)
    size = 13.75
    base = h - 20
    y0 = 76 if phone else 88
    cols = int(w / 24)
    tag = "  ·  ".join(TAGLINE) if not phone else " · ".join(TAGLINE[:3])
    ts = 16.5 if not phone else 13.75
    half = adv(ts) * len(tag) / 2 + 26
    for c in range(cols):
        for row in range(2):
            x, y = 16 + c * 24 + rnd.uniform(-4, 4), y0 + row * 22
            if rnd.random() < .42 or (abs(x - w / 2) < half and row == 1) or (phone and row == 1):
                continue
            s.text(x, y, rnd.choice("01"), size, KEY, extra=f' class="b" style="animation-duration:{rnd.uniform(3, 6.5):.1f}s;animation-delay:-{rnd.uniform(0, 6):.1f}s"')
    s.text(w / 2, base + (2 if phone else 4), tag, ts, TEXT, "middle")
    s.add("</g>")
    edge = f'<path d="M.75 {h}V{r}Q.75 .75 {r} .75H{w - r}Q{w - .75} .75 {w - .75} {r}V{h}" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
    s.add(edge)
    s.out("top-phone.svg" if phone else "top.svg", "Err0ric", False, f"linear-gradient(transparent 50%,{INK} 50%) no-repeat")


# ------------------------------------------------------------------- ABOUT ---
def about(phone):
    w = 400 if phone else 900
    size, lh, pad = (13.2, 21, 20) if phone else (16.5, 27, 32)
    a = adv(size)
    lines = []          # (indent, [(text, color)], typed?)
    prompt = [("err0ric", KEY), ("@toaster", SOFT), (":~$ ", SOFT)]
    lines.append((prompt, "cat about.txt"))
    lines.append(None)
    room = int((w - 2 * pad) / a) - 11
    for key, vals in ABOUT:
        if phone:
            vals = [ABOUT_PHONE.get(v, v) for v in vals]
        row, rows = "", []
        for v in vals:
            t = f"{row}, {v}" if row else v
            if row and len(t) > room:
                rows.append(row + ",")
                t = v
            row = t
        rows.append(row)
        for i, r in enumerate(rows):
            lines.append(([(f"{key if i == 0 else '':11}", KEY), (r, TEXT)], None))
    lines.append(None)
    lines.append((prompt, "ls projects/"))
    h = 0
    y = 26 if phone else 34
    pos = []
    for ln in lines:
        if ln is None:
            y += lh * .6
            continue
        pos.append((y, ln))
        y += lh
    h = snap(y - lh + (18 if phone else 24), w)
    s = Svg(w, h)
    s.add(f'<rect width="{w}" height="{h}" fill="{INK}"/><path d="M0 .75H{w}" stroke="{RULE}" stroke-width="1.5"/>')
    s.css.append("@keyframes t{to{transform:scaleX(0)}}@keyframes k{0%,55%{opacity:1}56%,100%{opacity:0}}"
                 "@keyframes on{from{opacity:0}}@keyframes off{to{opacity:0}}@keyframes m{from{transform:none}}")
    t = .5
    for ln_i, (y, (segs, cmd)) in enumerate(pos):
        x, n = pad, 0
        if cmd:         # the prompt itself waits its turn
            s.add(f'<g style="animation:on .01s {max(t - .25, 0):.2f}s both">')
        for txt, col in segs:
            x = s.text(x, y, txt, size, col)
            n += len(txt)
        if cmd:
            x0 = x
            s.add("</g>")
            s.text(x, y, cmd, size, TEXT)
            full = a * len(cmd)
            dur = len(cmd) * .07
            s.add(f'<rect class="cover" x="{x0 - 1:.1f}" y="{y - size:.1f}" width="{full + 3:.1f}" height="{size * 1.4:.1f}" fill="{INK}" '
                  f'style="transform-origin:{x0 + full + 2:.1f}px 0;animation:t {dur:.2f}s steps({len(cmd)}) {t:.2f}s both,off .01s {t + dur + .01:.2f}s forwards"/>')
            last = ln_i == len(pos) - 1
            # block cursor: rides along while the command is typed; the last one stays and blinks
            gone = "" if last else f",off .01s {t + dur + .2:.2f}s forwards"
            s.add(f'<g{"" if last else ' class="cover"'} style="animation:on .01s {max(t - .25, 0):.2f}s both{gone}">'
                  f'<g transform="translate({full:.1f} 0)" style="animation:m {dur:.2f}s steps({len(cmd)}) {t:.2f}s both">'
                  f'<rect x="{x0 + a * .15:.1f}" y="{y - size * .78:.1f}" width="{a * .85:.1f}" height="{size:.1f}" fill="{ACCENT}"'
                  + (f' style="animation:k 1.1s {t + dur:.2f}s infinite"' if last else "") + '/></g></g>')
            t += dur + .35
        else:
            n = len("".join(q for q, _ in segs))
            full = a * n
            dur = n * .013
            s.add(f'<rect class="cover" x="{pad - 1}" y="{y - size:.1f}" width="{full + 3:.1f}" height="{size * 1.4:.1f}" fill="{INK}" '
                  f'style="transform-origin:{pad + full + 2:.1f}px 0;animation:t {dur:.2f}s steps({n}) {t:.2f}s both,off .01s {t + dur + .01:.2f}s forwards"/>')
            t += dur + .05
    s.out("terminal-phone.svg" if phone else "terminal.svg", "about.txt")


# ---------------------------------------------------------------- PROJECTS ---
def project(p, phone):
    slug, name, where, desc, desc_phone = p
    w, h = (400, 92) if phone else (900, 82)
    h = snap(h, w)
    s = Svg(w, h)
    s.add(f'<rect width="{w}" height="{h}" fill="{INK}"/><path d="M0 .75H{w}" stroke="{RULE}" stroke-width="1.5"/>')
    c = 3 if phone else 4
    mx, my = (20, 26) if phone else (32, 18)
    for ch, col in (("#", KEY), ("o", ACCENT)):
        d = "".join(f"M{mx + x * c} {my + y * c}h{c}v{c}h-{c}z" for y, r in enumerate(MARKS[slug]) for x, v in enumerate(r) if v == ch)
        s.add(f'<path fill="{col}" d="{d}" shape-rendering="crispEdges"/>')
    tx = 74 if phone else 108
    if phone:
        s.text(tx, 31, name, 19.25, TEXT)
        s.text(w - 20, 31, where, 11, SOFT, "end")
        for i, l in enumerate(desc_phone):
            s.text(tx, 53 + i * 19, l, 13.2, SOFT)
    else:
        s.text(tx, 35, name, 22, TEXT)
        s.text(w - 32, 35, where, 13.75, KEY, "end")
        s.text(tx, 60, desc, 15.4, SOFT)
    s.out(f"p_{slug}{'-phone' if phone else ''}.svg", name)


# --------------------------------------------------------------------- END ---
def end(phone):
    w, h = (400, 128) if phone else (900, 128)
    h = snap(h, w)
    s = Svg(w, h)
    r, cell = 12, 16
    s.add(f'<path d="M0 0H{w}V{h - r}Q{w} {h} {w - r} {h}H{r}Q0 {h} 0 {h - r}Z" fill="{INK}"/>')
    pad = 20 if phone else 32
    s.add(f'<path d="M0 .75H{w}" stroke="{RULE}" stroke-width="1.5"/>')
    size = 13.2 if phone else 16.5
    x = pad
    for txt, col in (("err0ric", KEY), ("@toaster:~$ ", SOFT), ("exit", TEXT)):
        x = s.text(x, 34, txt, size, col)
    # field of digits, 4 rows, and a closed loop through it
    n = int((w - 2 * pad) / cell)
    ox, oy, rows = pad, 50, 4
    loop, c = [], 0
    # out along the lower three rows in tall steps, home along the top row
    n -= (n % 2)
    for c in range(n):
        ys = (3, 2, 1) if c % 2 else (1, 2, 3)
        if c == 0:
            ys = (0, 1, 2, 3)
        if c == n - 1:
            ys = (3, 2, 1, 0)
        loop += [(c, yy) for yy in ys]
    loop += [(c, 0) for c in range(n - 2, 0, -1)]
    L = len(loop)
    T = L * (.11 if not phone else .13)
    rnd = random.Random(11)
    s.css.append("@keyframes e{0%{opacity:0}10%{opacity:0}18%,100%{opacity:.62}}.e{animation:e " + f"{T:.1f}s linear infinite" + "}")
    for i, (cx, cy) in enumerate(loop):
        if rnd.random() < .5:
            s.text(ox + cx * cell + 8, oy + cy * cell + 12.5, rnd.choice("01"), 11, KEY, "middle",
                   f' class="e" opacity=".62" style="animation-delay:-{T * 1.3 - i * T / L:.2f}s"')
    # snake: keyframes only where the loop turns
    kf = []
    for i in range(L + 1):
        p0, p1, p2 = loop[(i - 1) % L], loop[i % L], loop[(i + 1) % L]
        if i in (0, L) or (p1[0] - p0[0], p1[1] - p0[1]) != (p2[0] - p1[0], p2[1] - p1[1]):
            kf.append(f"{i / L * 100:.3f}%{{transform:translate({ox + p1[0] * cell}px,{oy + p1[1] * cell}px)}}")
    s.css.append("@keyframes s{" + "".join(kf) + "}.s{animation:s " + f"{T:.1f}s linear infinite" + "}")
    seg = 9
    start = L - 8
    for i in reversed(range(seg)):
        px, py = loop[(start - i) % L]
        g = 1 + i * .35
        fill = ACCENT if i == 0 else "#c44df0" if i < 4 else "#9a55ff"
        eye = f'<rect x="9" y="4" width="3" height="3" fill="{INK}"/>' if i == 0 else ""
        s.add(f'<g class="s" transform="translate({ox + px * cell} {oy + py * cell})" style="animation-delay:-{T - i * T / L + T * .30:.2f}s">'
              f'<rect x="{g:.2f}" y="{g:.2f}" width="{cell - 2 * g:.2f}" height="{cell - 2 * g:.2f}" rx="2" fill="{fill}"/>{eye}</g>')
    s.body.append(f'<path d="M.75 0V{h - r}Q.75 {h - .75} {r} {h - .75}H{w - r}Q{w - .75} {h - .75} {w - .75} {h - r}V0" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    s.out("end-phone.svg" if phone else "end.svg", "exit", False, f"linear-gradient({INK} 50%,transparent 50%) no-repeat")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    for phone in (False, True):
        banner(phone)
        about(phone)
        for p in PROJECTS:
            project(p, phone)
        end(phone)
