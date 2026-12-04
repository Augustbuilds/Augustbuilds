import math, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# ---------------- 1. animated calendar header ----------------
W, H = 900, 300
CYCLE = 14.0  # plays once on load: flips Dec 1 to 7, then stays on the last page
days = list(range(1, 8))  # tear-off pages 1..7
step = CYCLE / len(days)
css = [f"""
text{{font-family:{SANS}}}
.mono{{font-family:{FONT}}}
.page{{transform-box:fill-box;transform-origin:50% 0%}}
.cell{{fill:#1b2233}}
.glow{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
@keyframes drift{{from{{transform:translateX(0)}}to{{transform:translateX(-450px)}}}}
.drift{{animation:drift 40s linear infinite}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
.blink{{animation:blink 1.1s step-end infinite}}
"""]
# page flip keyframes: page i stays until t_i, flips up over 0.7s, gone, then fades back at cycle end
for i in range(len(days)):
    t0 = (i + 1) * step / CYCLE * 100
    if i == len(days) - 1:
        css.append(f".p{i}{{}}")
        continue
    t1 = min(t0 + 0.7 / CYCLE * 100, 99)
    css.append(f"@keyframes f{i}{{0%,{t0:.2f}%{{transform:rotateX(0) scaleY(1);opacity:1}}"
               f"{t1:.2f}%{{transform:scaleY(-.15) translateY(-30px);opacity:0}}"
               f"100%{{transform:scaleY(-.15) translateY(-30px);opacity:0}}}}"
               f".p{i}{{animation:f{i} {CYCLE}s cubic-bezier(.6,0,.4,1) 1 forwards}}")
# grid cells light in sync with the page being shown: cell for day d lights at its slot and stays lit
for i in range(len(days)):
    t0 = i * step / CYCLE * 100
    css.append(f"@keyframes c{i}{{0%,{max(t0-0.01,0):.2f}%{{fill:#1b2233}}{t0+1:.2f}%{{fill:#ff7a45}}"
               f"{min(t0+step/CYCLE*100,99):.2f}%{{fill:#ffb347}}100%{{fill:{'#ff7a45' if i == len(days)-1 else '#3a8f6a'}}}}}"
               f".c{i}{{animation:c{i} {CYCLE}s ease-out 1 forwards}}")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="An animated tear-off calendar: one page flips each day while a month grid fills in.">',
       f'<style>{"".join(css)}</style>',
       '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#141b2d"/></linearGradient>',
       '<linearGradient id="hdr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7a45"/><stop offset="1" stop-color="#e2553a"/></linearGradient>',
       '<clipPath id="r"><rect width="900" height="300" rx="18"/></clipPath></defs>',
       '<g clip-path="url(#r)"><rect width="900" height="300" fill="url(#bg)"/>']
# drifting faint date ribbon in background
rib = " ".join(f"{d:02d}" for d in range(1, 32)) * 2
svg.append(f'<g class="drift" opacity=".05"><text x="0" y="292" class="mono" font-size="30" fill="#fff" letter-spacing="6">{rib}</text></g>')
# tear-off calendar block
cx, cy, cw, ch = 60, 50, 190, 190
svg.append(f'<rect x="{cx+6}" y="{cy+10}" width="{cw}" height="{ch}" rx="14" fill="#000" opacity=".35"/>')
for k in range(3, 0, -1):  # paper stack edges
    svg.append(f'<rect x="{cx}" y="{cy+k*3}" width="{cw}" height="{ch}" rx="14" fill="#d9dde5" opacity="{0.25+0.2*(3-k)}"/>')
wd = ["TUE", "WED", "THU", "FRI", "SAT", "SUN", "MON"]  # Dec 2026 starts on a Tuesday
for i in reversed(range(len(days))):
    d = days[i]
    svg.append(f'<g class="page p{i}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="#f6f7fb"/>'
               f'<path d="M{cx} {cy+14}a14 14 0 0 1 14-14h{cw-28}a14 14 0 0 1 14 14v34h-{cw}z" fill="url(#hdr)"/>'
               f'<text x="{cx+cw/2}" y="{cy+32}" text-anchor="middle" font-size="16" font-weight="700" fill="#fff" letter-spacing="4">DEC</text>'
               f'<text x="{cx+cw/2}" y="{cy+138}" text-anchor="middle" font-size="84" font-weight="800" fill="#141b2d">{d:02d}</text>'
               f'<text x="{cx+cw/2}" y="{cy+170}" text-anchor="middle" class="mono" font-size="13" fill="#7b8499" letter-spacing="3">{wd[i]}</text></g>')
# rings
for rx in (cx+50, cx+cw-50):
    svg.append(f'<rect x="{rx-5}" y="{cy-12}" width="10" height="26" rx="5" fill="#9aa3b5"/>')
# title
svg.append(f'<text x="300" y="66" font-size="30" font-weight="800" fill="#f0f3f8">Hi, I\'m August<tspan fill="#ff7a45">.</tspan></text>')
svg.append(f'<text x="300" y="92" font-size="15" fill="#9aa7bd">Founder of innoCrafted · building from India, one page a day</text>')
# month grid
gx, gy, s, gap = 300, 132, 22, 6
for c, lbl in enumerate("MTWTFSS"):
    svg.append(f'<text x="{gx+c*(s+gap)+s/2}" y="{gy-6}" text-anchor="middle" class="mono" font-size="10" fill="#5d6880">{lbl}</text>')
# Dec 2026 starts on Tuesday (col 1)
start = 1
for d in range(1, 32):
    idx = start + d - 1
    r, c = divmod(idx, 7)
    x, y = gx + c*(s+gap), gy + r*(s+gap)
    cls = f"c{d-1}" if d <= len(days) else "cell"
    svg.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="#1b2233"/>')
# right side: rotating wireframe globe (fake 3D: meridian ellipses animate their width), India marked
gcx, gcy, gr, GT, N = 790, 142, 80, 16, 25
svg.insert(4, '<defs><radialGradient id="gs" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#22304d"/><stop offset="1" stop-color="#0b111d"/></radialGradient></defs>')
g = [f'<g transform="rotate(-18 {gcx} {gcy})">', f'<circle cx="{gcx}" cy="{gcy}" r="{gr}" fill="url(#gs)" stroke="#3b4a6b" stroke-width="1.2"/>']
for lat in (-60, -30, 0, 30, 60):
    y = gcy - gr*math.sin(math.radians(lat)); rx = gr*math.cos(math.radians(lat))
    g.append(f'<ellipse cx="{gcx}" cy="{y:.1f}" rx="{rx:.1f}" ry="{rx*0.16:.1f}" fill="none" stroke="#2f3d5c" stroke-width="1"/>')
ts = [k/(N-1) for k in range(N)]
for m in range(6):
    vals = ";".join(f"{gr*abs(math.cos(math.radians(m*30) + 2*math.pi*t)):.1f}" for t in ts)
    g.append(f'<ellipse cx="{gcx}" cy="{gcy}" ry="{gr}" rx="{gr}" fill="none" stroke="#4a5d86" stroke-width="1" opacity=".8">'
             f'<animate attributeName="rx" values="{vals}" dur="{GT}s" repeatCount="indefinite"/></ellipse>')
# India (lat ~21N): x follows sin(lon), visible only on the front side
lat = math.radians(21); iy = gcy - gr*math.sin(lat)
xs = ";".join(f"{gcx + gr*math.cos(lat)*math.sin(2*math.pi*t):.1f}" for t in ts)
op = ";".join("1" if math.cos(2*math.pi*t) > 0.05 else "0" for t in ts)
for r_, o_ in ((11, .25), (5, 1)):
    g.append(f'<circle cy="{iy:.1f}" r="{r_}" fill="#ff7a45" opacity="{o_}"><animate attributeName="cx" values="{xs}" dur="{GT}s" repeatCount="indefinite"/>'
             f'<animate attributeName="fill-opacity" values="{op}" dur="{GT}s" repeatCount="indefinite"/></circle>')
g.append('</g>')
# tilted orbit with a satellite
g.append(f'<path id="orb" d="M{gcx-gr-26} {gcy} a{gr+26} {(gr+26)*0.28} -12 1 0 {2*(gr+26)} 0 a{gr+26} {(gr+26)*0.28} -12 1 0 -{2*(gr+26)} 0" fill="none" stroke="#ff7a45" stroke-opacity=".35" stroke-dasharray="3 5"/>')
g.append('<circle r="4" fill="#ffb347"><animateMotion dur="9s" repeatCount="indefinite"><mpath href="#orb"/></animateMotion></circle>')
g.append(f'<text x="{gcx}" y="{gcy+gr+34}" text-anchor="middle" class="mono" font-size="11" fill="#5d6880" letter-spacing="3">INDIA · IST</text>')
svg += g
svg.append('</g></svg>')
open(f"{OUT}/calendar.svg", "w").write("".join(svg))

# ---------------- 2. terminal card (dark + light) ----------------
lines = [
    ("cmd", "whoami"),
    ("out", [("August", "hi"), (" · founder, innoCrafted · India", "dim")]),
    ("cmd", "ls ~/building"),
    ("out", [("iBeWonder/          ", "a"), ("learning app · iOS + Android   ", "dim"), ("● final testing", "ok")]),
    ("out", [("KnowledgeRepository/", "a"), (" structured-knowledge API      ", "dim"), ("● in development", "warn")]),
    ("out", [("WideLensStocks/     ", "a"), ("Asian stock media + datasets   ", "dim"), ("● private preview", "warn")]),
    ("cmd", "ls ~/labs"),
    ("out", [("Draftmorrow  innSwitcher  Reposect  InnoDesign", "b")]),
    ("cmd", "cat stack.txt"),
    ("out", [("Flutter · Dart · Supabase · Cloudflare Workers · JS · Python", "dim")]),
    ("cmd", "open innocrafted.com"),
]
themes = {
    "dark":  dict(bg="#0d1117", bar="#161b22", border="#30363d", text="#e6edf3", dim="#8b949e", prompt="#3ddc97", hi="#ffb347", a="#79c0ff", b="#d2a8ff", ok="#3ddc97", warn="#e3b341", title="#8b949e"),
    "light": dict(bg="#ffffff", bar="#f3f4f6", border="#d0d7de", text="#1f2328", dim="#57606a", prompt="#1a7f37", hi="#c2410c", a="#0550ae", b="#8250df", ok="#1a7f37", warn="#9a6700", title="#57606a"),
}
TW, LH, TOP = 840, 24, 72
TH = TOP + LH*len(lines) + 8
for name, t in themes.items():
    css = [f"text{{font-family:{FONT};font-size:14px}}",
           "@keyframes show{to{opacity:1}}",
           "@keyframes type{from{width:0}to{width:600px}}",
           "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
           ".l{opacity:0;animation:show .01s forwards}",
           ".cur{animation:blink 1s step-end infinite}"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}" role="img" aria-label="Terminal: August, founder of innoCrafted. Building iBeWonder, KnowledgeRepository and WideLensStocks.">']
    body = []
    t_acc = 0.3
    for i, (kind, val) in enumerate(lines):
        y = TOP + i*LH
        if kind == "cmd":
            dur = 0.05*len(val) + 0.15
            body.append(f'<g class="l" style="animation-delay:{t_acc:.2f}s"><text x="28" y="{y}" fill="{t["prompt"]}">❯</text>'
                        f'<clipPath id="k{name}{i}"><rect x="48" y="{y-16}" height="22" width="0" style="animation:type {dur*6:.2f}s steps({len(val)*6}) {t_acc:.2f}s forwards"/></clipPath>'
                        f'<text x="48" y="{y}" fill="{t["text"]}" clip-path="url(#k{name}{i})">{val}</text></g>')
            t_acc += dur + 0.25
        else:
            BOLD = ' font-weight="700"'
            NB = "&#160;"
            spans = "".join(f'<tspan fill="{t[c]}"{BOLD if c=="hi" else ""}>{txt.replace(" ", NB)}</tspan>' for txt, c in val)
            body.append(f'<text class="l" style="animation-delay:{t_acc:.2f}s" x="48" y="{y}" fill="{t["text"]}">{spans}</text>')
            t_acc += 0.18
    cy = TOP + (len(lines)-1)*LH
    lastlen = len(lines[-1][1])
    curx = 48 + lastlen*8.43 + 6
    body.append(f'<g class="l" style="animation-delay:{t_acc:.2f}s"><rect class="cur" x="{curx:.1f}" y="{cy-14}" width="9" height="18" fill="{t["prompt"]}"/></g>')
    out.append(f'<style>{"".join(css)}</style>')
    out.append(f'<rect x="1" y="1" width="{TW-2}" height="{TH-2}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>')
    out.append(f'<path d="M1 13a12 12 0 0 1 12-12h{TW-26}a12 12 0 0 1 12 12v27H1z" fill="{t["bar"]}"/><line x1="1" y1="40" x2="{TW-1}" y2="40" stroke="{t["border"]}"/>')
    for k, col in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        out.append(f'<circle cx="{24+k*20}" cy="21" r="6" fill="{col}"/>')
    out.append(f'<text x="{TW/2}" y="26" text-anchor="middle" fill="{t["title"]}" style="font-size:12px">august@innocrafted: ~</text>')
    out += body
    out.append("</svg>")
    open(f"{OUT}/terminal-{name}.svg", "w").write("".join(out))

# ---------------- 3. original graphic: "knowledge loom" ----------------
# Raw facts drift in from the left as loose dots (capture), get sorted onto three threads (organise),
# and are woven into products on the right (connect).
LW, LHt = 900, 300
css = [f"text{{font-family:{SANS}}}.mono{{font-family:{FONT}}}",
       "@keyframes pulse{0%,100%{opacity:.5}50%{opacity:1}}",
       ".pulse{animation:pulse 3s ease-in-out infinite}"]
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LW} {LHt}" width="{LW}" height="{LHt}" role="img" aria-label="Knowledge loom: scattered facts are captured, sorted onto threads, and woven into innoCrafted products.">',
       '<defs><linearGradient id="lb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#121a2b"/></linearGradient>'
       '<clipPath id="lr"><rect width="900" height="300" rx="18"/></clipPath>'
       '<filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>']
out.append(f'<style>{"".join(css)}</style><g clip-path="url(#lr)"><rect width="{LW}" height="{LHt}" fill="url(#lb)"/>')
# stage labels
for x, lbl in [(110, "CAPTURE"), (430, "ORGANISE"), (740, "CONNECT")]:
    out.append(f'<text x="{x}" y="40" text-anchor="middle" class="mono" font-size="12" letter-spacing="4" fill="#5d6880">{lbl}</text>')
threads = [(100, "#ff7a45", "objects"), (160, "#79c0ff", "concepts"), (220, "#3ddc97", "markets")]
# loom threads: from a gathering comb at x=300 curving into product nodes at x=740
prod = [(740, 100, "iBeWonder"), (740, 160, "KnowledgeRepository"), (740, 220, "WideLensStocks")]
# comb
out.append('<line x1="300" y1="80" x2="300" y2="240" stroke="#2a3348" stroke-width="2"/>')
paths = []
for n, (ty, col, lbl) in enumerate(threads):
    out.append(f'<text x="312" y="{ty-8}" class="mono" font-size="11" fill="{col}" opacity=".8">{lbl}</text>')
    # each thread connects to every product (woven), primary one bold
    for m, (px, py, _) in enumerate(prod):
        d = f"M300 {ty} C 500 {ty}, 560 {py}, {px-70} {py}"
        pid = f"t{n}{m}"
        w, op = (2.2, .9) if n == m else (1, .25)
        out.append(f'<path id="{pid}" d="{d}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>')
        paths.append((pid, col, n, m))
# moving sparks along threads
for k, (pid, col, n, m) in enumerate(paths):
    dur = 3.2 + (k % 4)*0.5
    out.append(f'<circle r="3" fill="{col}" filter="url(#gl)"><animateMotion dur="{dur}s" begin="{k*0.37:.2f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .6 1"><mpath href="#{pid}"/></animateMotion></circle>')
# capture: loose dots drifting from left into the comb, snapping to a thread
import random
random.seed(24)
for k in range(18):
    ty, col, _ = threads[k % 3]
    sy = random.randint(70, 250)
    sx = random.randint(-40, 40)
    dur = random.uniform(4, 7)
    beg = random.uniform(0, 6)
    out.append(f'<circle r="{random.choice([2,2.5,3])}" fill="{col}" opacity="0">'
               f'<animate attributeName="cx" values="{sx};{180+random.randint(-20,20)};300" keyTimes="0;.7;1" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
               f'<animate attributeName="cy" values="{sy};{sy};{ty}" keyTimes="0;.7;1" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="0;.9;.9;0" keyTimes="0;.15;.95;1" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/></circle>')
# product nodes
for n, (px, py, name) in enumerate(prod):
    col = threads[n][1]
    out.append(f'<g><rect x="{px-70}" y="{py-17}" width="200" height="34" rx="17" fill="#161e30" stroke="{col}" stroke-opacity=".6"/>'
               f'<circle class="pulse" style="animation-delay:{n*0.8}s" cx="{px-52}" cy="{py}" r="6" fill="{col}" filter="url(#gl)"/>'
               f'<text x="{px-38}" y="{py+5}" font-size="14" font-weight="600" fill="#e6ebf3">{name}</text></g>')
out.append('<text x="450" y="280" text-anchor="middle" font-size="13" fill="#7b8499">The internet is missing knowledge. We capture it, organise it, and connect it into things people learn from and build with.</text>')
out.append('</g></svg>')
open(f"{OUT}/knowledge-loom.svg", "w").write("".join(out))
print("ok")
