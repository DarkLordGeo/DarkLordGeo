"""Generates the animated SVGs: neural net and matrix banner.
Pure SVG + SMIL/CSS so GitHub renders them via <img>. Usage: python gen_3d.py assets/"""
import math, random, sys, os, html
out = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(out, exist_ok=True)
FONT = "'JetBrains Mono','Fira Code',Consolas,Menlo,monospace"

# ============ 2. Neural network with signal propagation ============
W2, H2 = 760, 340
layers = [4, 6, 6, 5, 2]
in_labels = ["☕ coffee", "📚 docs", "🐛 bugs", "💡 ideas"]
out_labels = ["🚀 shipped", "✅ tests pass"]
xs_ = [150 + i * (W2 - 300) / (len(layers) - 1) for i in range(len(layers))]
nodes = []
for li, n in enumerate(layers):
    gap = (H2 - 80) / max(n, 1)
    nodes.append([(xs_[li], 40 + gap * (j + .5)) for j in range(n)])
random.seed(11)
edges = []
for li in range(len(layers) - 1):
    for a in nodes[li]:
        for b in nodes[li + 1]:
            edges.append((a, b))
svg_e = "".join(f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="#30363d" stroke-width="1"/>' for a, b in edges)
CYC = 6.0
pulses = []
for li in range(len(layers) - 1):
    for (a, b) in [(a, b) for (a, b) in edges if a[0] == xs_[li]]:
        if random.random() < 0.45:
            begin = li * 1.0 + random.uniform(0, .5)
            col = random.choice(["#58a6ff", "#d2a8ff", "#3fb950"])
            pulses.append(f'<circle r="3" fill="{col}"><animateMotion dur="{CYC}s" repeatCount="indefinite" begin="{begin:.2f}s" keyPoints="0;0;1;1" keyTimes="0;0.001;0.16;1" calcMode="linear" path="M{a[0]:.0f},{a[1]:.0f}L{b[0]:.0f},{b[1]:.0f}"/><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.01;0.15;0.17;1" dur="{CYC}s" begin="{begin:.2f}s" repeatCount="indefinite"/></circle>')
svg_n = []
for li, col in enumerate(nodes):
    for (x, y) in col:
        svg_n.append(f'''<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="#0d1117" stroke="#58a6ff" stroke-width="2"/>
<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="#58a6ff"><animate attributeName="fill-opacity" values="0;0;.9;0;0" keyTimes="0;{max(0,(li*1.0+.8)/CYC-0.01):.3f};{(li*1.0+1.0)/CYC:.3f};{min(.99,(li*1.0+1.6)/CYC):.3f};1" dur="{CYC}s" repeatCount="indefinite"/></circle>''')
labels = "".join(f'<text x="{nodes[0][i][0]-20:.0f}" y="{nodes[0][i][1]+5:.0f}" text-anchor="end" fill="#e6edf3" style="font:13px {FONT}">{html.escape(t)}</text>' for i, t in enumerate(in_labels))
labels += "".join(f'<text x="{nodes[-1][i][0]+20:.0f}" y="{nodes[-1][i][1]+5:.0f}" fill="#3fb950" style="font:700 13px {FONT}">{html.escape(t)}</text>' for i, t in enumerate(out_labels))
nn = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">
<rect width="{W2}" height="{H2}" rx="16" fill="#0d1117"/>
<text x="{W2/2}" y="{H2-12}" text-anchor="middle" fill="#8b949e" style="font:12px {FONT}">model: lasha-v25 · forward pass in progress…</text>
{svg_e}{"".join(pulses)}{"".join(svg_n)}{labels}
</svg>'''
open(f"{out}/neural.svg", "w").write(nn)

# ============ 3. Matrix rain banner with decoding name ============
W3, H3 = 900, 220
random.seed(5)
glyphs = "アイウエオカキクケコサシスセソタチツテトナニヌネノ01ハヒフヘホマミムメモ<>{}=/*+"
cols = []
for c in range(0, W3, 18):
    n = random.randint(8, 16)
    dur = random.uniform(3.5, 8)
    delay = -random.uniform(0, dur)
    chars = "".join(f'<tspan x="{c}" dy="18" fill-opacity="{0.15 + 0.85 * (k/n):.2f}"{" fill=\"#d2ffd9\"" if k==n-1 else ""}>{html.escape(random.choice(glyphs))}</tspan>' for k in range(n))
    cols.append(f'<text fill="#3fb950" style="font:15px {FONT}"><animateTransform attributeName="transform" type="translate" from="0 {-n*18}" to="0 {H3+20}" dur="{dur:.2f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>{chars}</text>')

# decoding name: each letter cycles random glyphs then locks
name = "DARKLORDGEO"
letters = []
TOT = 10
fs = 64
start_x = W3/2 - len(name) * fs*0.62/2
for i, ch in enumerate(name):
    x = start_x + i * fs*0.62 + fs*0.31
    lock = 1.0 + i * 0.18
    rands = [random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&") for _ in range(8)]
    seq = []
    for k, r in enumerate(rands):
        t0 = (0.2 + k * (lock - 0.2) / len(rands)) / TOT
        t1 = (0.2 + (k + 1) * (lock - 0.2) / len(rands)) / TOT
        seq.append(f'<text x="{x:.0f}" y="125" text-anchor="middle" fill="#58a6ff" opacity="0" style="font:800 {fs}px {FONT}">{html.escape(r)}<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{t0:.4f};{t0+0.0001:.4f};{t1:.4f};1" calcMode="discrete" dur="{TOT}s" repeatCount="indefinite"/></text>')
    tl_ = lock / TOT
    seq.append(f'<text x="{x:.0f}" y="125" text-anchor="middle" fill="#e6edf3" opacity="0" filter="url(#glow)" style="font:800 {fs}px {FONT}">{ch}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{tl_:.4f};{tl_+0.0001:.4f};0.92;1" calcMode="discrete" dur="{TOT}s" repeatCount="indefinite"/></text>')
    letters.append("".join(seq))
sub_t = (1.0 + len(name)*0.18 + 0.4) / TOT
banner = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W3}" height="{H3}" viewBox="0 0 {W3} {H3}">
<defs>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117" stop-opacity=".2"/><stop offset=".5" stop-color="#0d1117" stop-opacity=".75"/><stop offset="1" stop-color="#0d1117" stop-opacity=".2"/></linearGradient>
  <clipPath id="clip"><rect width="{W3}" height="{H3}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)">
<rect width="{W3}" height="{H3}" fill="#0d1117"/>
{"".join(cols)}
<rect width="{W3}" height="{H3}" fill="url(#fade)"/>
{"".join(letters)}
<text x="{W3/2}" y="168" text-anchor="middle" fill="#3fb950" opacity="0" style="font:16px {FONT}">&gt; access granted · senior software engineer · tbilisi
<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{sub_t:.4f};{sub_t+0.0001:.4f};0.92;1" calcMode="discrete" dur="{TOT}s" repeatCount="indefinite"/></text>
</g>
</svg>'''
open(f"{out}/matrix.svg", "w").write(banner)
print("ok", *(f"{f}:{os.path.getsize(f'{out}/{f}')//1024}KB" for f in ("neural.svg","matrix.svg")))
