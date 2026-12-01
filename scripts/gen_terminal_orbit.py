import html, sys, os
out = sys.argv[1]
os.makedirs(out, exist_ok=True)

# ---------- Terminal (looping typewriter) ----------
lines = [
    ("cmd", "whoami"),
    ("out", "lasha · senior software engineer · tbilisi, georgia"),
    ("cmd", "cat focus.txt"),
    ("out", "backend systems  ·  AI infrastructure  ·  platform engineering"),
    ("cmd", "ls ~/stack"),
    ("out", "python  typescript  go  rust  pytorch  docker  kubernetes"),
    ("cmd", "echo $STATUS"),
    ("out", "building things that scale ⚡"),
]
W, H = 760, 300
CH = 9.6           # approx char width at 16px monospace
TOTAL = 16.0       # loop length (s)
t = 0.6
els = []
y = 78
for kind, text in lines:
    prefix = "➜ ~ " if kind == "cmd" else ""
    full = prefix + text
    x0 = 28
    if kind == "cmd":
        typed_w = len(text) * CH
        dur = max(0.5, len(text) * 0.06)
        start, end = t, t + dur
        t = end + 0.35
    else:
        typed_w = len(full) * CH + 20
        start, end = t, t + 0.05
        t = end + 0.5
    s, e = start / TOTAL, end / TOTAL
    clip = f"c{len(els)}"
    pre_w = len(prefix) * CH
    # clip width: prompt visible from start, command types out
    if kind == "cmd":
        vals = f"0;0;{pre_w};{pre_w+typed_w};{pre_w+typed_w};0"
        kt = f"0;{s:.4f};{s+0.0005:.4f};{e:.4f};0.97;1"
    else:
        vals = f"0;0;{typed_w};{typed_w};0"
        kt = f"0;{s:.4f};{e:.4f};0.97;1"
    color = "#8b949e" if kind == "out" else "#e6edf3"
    if kind == "cmd":
        body = (f'<tspan fill="#3fb950">➜</tspan> <tspan fill="#58a6ff">~</tspan> '
                f'<tspan fill="#e6edf3">{html.escape(text)}</tspan>')
    else:
        body = f'<tspan fill="#d2a8ff">{html.escape(text)}</tspan>'
    els.append(f'''
  <clipPath id="{clip}"><rect x="{x0}" y="{y-18}" height="26" width="0">
    <animate attributeName="width" values="{vals}" keyTimes="{kt}" dur="{TOTAL}s" repeatCount="indefinite"/>
  </rect></clipPath>
  <text x="{x0}" y="{y}" clip-path="url(#{clip})" xml:space="preserve">{body}</text>''')
    y += 28 if kind == "cmd" else 34

cursor_y = y - 18
term = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#161b22"/>
    </linearGradient>
    <linearGradient id="glow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#58a6ff"/><stop offset="0.5" stop-color="#d2a8ff"/><stop offset="1" stop-color="#3fb950"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: 'JetBrains Mono','Fira Code',Consolas,Menlo,monospace; font-size: 16px; }}
    .cur {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    .border {{ stroke-dasharray: 60 20; animation: dash 6s linear infinite; }}
    @keyframes dash {{ to {{ stroke-dashoffset: -800; }} }}
  </style>
  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="url(#bg)"/>
  <rect class="border" x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="none" stroke="url(#glow)" stroke-width="2"/>
  <circle cx="26" cy="24" r="6" fill="#ff5f57"/><circle cx="46" cy="24" r="6" fill="#febc2e"/><circle cx="66" cy="24" r="6" fill="#28c840"/>
  <text x="{W/2}" y="29" text-anchor="middle" fill="#8b949e" style="font-size:13px">lasha@tbilisi: ~</text>
  {''.join(els)}
  <rect class="cur" x="28" y="{cursor_y}" width="10" height="20" fill="#58a6ff"/>
</svg>'''
open(f"{out}/terminal.svg", "w").write(term)

# ---------- Pseudo-3D orbit system ----------
import math
OW, OH, cx, cy = 760, 380, 380, 190
orbits = [  # rx, ry, tilt, dur, labels, color
    (150, 48, -18, 9,  ["Py", "TS"], "#58a6ff"),
    (240, 78, 12, 14, ["Go", "Rs", "C++"], "#d2a8ff"),
    (330, 108, -6, 20, ["K8s", "TF", "GCP", "🐳"], "#3fb950"),
]
parts = []
for i, (rx, ry, tilt, dur, labels, col) in enumerate(orbits):
    path = f"M {cx-rx} {cy} a {rx} {ry} 0 1 0 {2*rx} 0 a {rx} {ry} 0 1 0 {-2*rx} 0"
    g = [f'<g transform="rotate({tilt} {cx} {cy})">',
         f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="4 6"/>']
    for j, lab in enumerate(labels):
        begin = -dur * j / len(labels)
        # scale pulses to fake depth (big at front/bottom, small at back/top)
        g.append(f'''<g>
  <animateMotion dur="{dur}s" repeatCount="indefinite" begin="{begin:.2f}s" path="{path}"/>
  <g transform="rotate({-tilt})">
    <g>
      <animateTransform attributeName="transform" type="scale" values="0.65;1.15;0.65" keyTimes="0;0.5;1" dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
      <circle r="20" fill="#0d1117" stroke="{col}" stroke-width="2.5"/>
      <circle r="20" fill="{col}" fill-opacity="0.15"/>
      <text y="5" text-anchor="middle" fill="#e6edf3" style="font-size:13px;font-weight:700">{lab}</text>
    </g>
  </g>
</g>''')
    g.append('</g>')
    parts.append("\n".join(g))

stars = []
import random
random.seed(7)
for k in range(60):
    x, y2, r = random.uniform(0, OW), random.uniform(0, OH), random.uniform(0.5, 1.6)
    d = random.uniform(1.5, 4.5)
    stars.append(f'<circle cx="{x:.1f}" cy="{y2:.1f}" r="{r:.2f}" fill="#e6edf3"><animate attributeName="opacity" values="0.1;0.9;0.1" dur="{d:.2f}s" begin="{-random.uniform(0,d):.2f}s" repeatCount="indefinite"/></circle>')

orbit = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{OW}" height="{OH}" viewBox="0 0 {OW} {OH}">
  <defs>
    <radialGradient id="core" cx="0.4" cy="0.35" r="0.7">
      <stop offset="0" stop-color="#ffffff"/><stop offset="0.35" stop-color="#d2a8ff"/><stop offset="1" stop-color="#1f6feb"/>
    </radialGradient>
    <radialGradient id="halo"><stop offset="0" stop-color="#58a6ff" stop-opacity="0.55"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></radialGradient>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#10172a"/></linearGradient>
  </defs>
  <style>text {{ font-family: 'JetBrains Mono','Fira Code',Consolas,monospace; }}</style>
  <rect width="{OW}" height="{OH}" rx="16" fill="url(#sky)"/>
  {''.join(stars)}
  <circle cx="{cx}" cy="{cy}" r="90" fill="url(#halo)">
    <animate attributeName="r" values="80;105;80" dur="4s" repeatCount="indefinite"/>
  </circle>
  {parts[2]}
  {parts[1]}
  <circle cx="{cx}" cy="{cy}" r="46" fill="url(#core)">
    <animate attributeName="r" values="44;49;44" dur="4s" repeatCount="indefinite"/>
  </circle>
  <text x="{cx}" y="{cy+7}" text-anchor="middle" fill="#0d1117" style="font-size:22px;font-weight:800">AI</text>
  {parts[0]}
</svg>'''
open(f"{out}/orbit.svg", "w").write(orbit)
print("ok")
