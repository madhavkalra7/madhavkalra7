"""Render the animated profile banner: a comic-book hero city at dusk.

Searchlights sweep the sky, windows flicker on, and a caption box sets the scene.
Run: python scripts/banner.py  ->  assets/banner.svg
Append #still to the image URL for a frozen frame (used for prefers-reduced-motion).
"""
import random
from pathlib import Path

W, H = 1200, 342
WATER = 292
rnd = random.Random(7)
out = []
add = out.append

add(f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Madhav Kalra — Full-stack developer building AI products</title>
<desc id="desc">A comic-book panel of a city at dusk. Searchlights sweep a crimson sky, windows flicker on in the towers, and a caption reads: Meanwhile, at the keyboard.</desc>
<style>
@keyframes sweepL {{from{{transform:rotate(-16deg)}} to{{transform:rotate(10deg)}}}}
@keyframes sweepR {{from{{transform:rotate(14deg)}} to{{transform:rotate(-12deg)}}}}
@keyframes twinkle {{0%,100%{{opacity:.2}} 50%{{opacity:1}}}}
@keyframes lamp {{0%,40%{{opacity:.25}} 45%,100%{{opacity:1}}}}
@keyframes blink {{50%{{opacity:0}}}}
@keyframes pop {{0%,100%{{transform:scale(1) rotate(-8deg)}} 50%{{transform:scale(1.08) rotate(-4deg)}}}}
@keyframes ripple {{from{{transform:translateX(-6px);opacity:.35}} to{{transform:translateX(6px);opacity:.9}}}}
@media (prefers-reduced-motion:no-preference){{
.beamL {{animation:sweepL 7s ease-in-out alternate infinite}}
.beamR {{animation:sweepR 9s ease-in-out alternate infinite}}
.star {{animation:twinkle 3.4s ease-in-out infinite}}
.win {{animation:lamp 6s ease-in-out alternate infinite}}
.cursor {{animation:blink 1.1s steps(1) infinite}}
.burst {{animation:pop 2.4s ease-in-out infinite}}
.water {{animation:ripple 2.8s ease-in-out alternate infinite}}
}}
#still:target * {{animation:none !important}}
text {{font-family:'Segoe UI',Inter,-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif}}
.mono {{font-family:ui-monospace,'SFMono-Regular','Cascadia Code',Consolas,'Liberation Mono',monospace}}
.hero {{font-family:Impact,'Haettenschweiler','Arial Narrow Bold','Arial Black',sans-serif}}
.comic {{font-family:'Comic Sans MS','Comic Neue','Chalkboard SE','Segoe Print',sans-serif;font-weight:700}}
</style>
<defs>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<linearGradient id="sky" x2="0" y2="1">
<stop offset="0" stop-color="#0b0507"/><stop offset=".4" stop-color="#2a070d"/>
<stop offset=".75" stop-color="#6b1018"/><stop offset="1" stop-color="#b4321f"/>
</linearGradient>
<linearGradient id="beam" x2="0" y2="1">
<stop offset="0" stop-color="#fde68a" stop-opacity="0"/><stop offset="1" stop-color="#fde68a" stop-opacity=".42"/>
</linearGradient>
<pattern id="halftone" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="1.6" fill="#ffb4a8" fill-opacity=".16"/></pattern>
<linearGradient id="fade" x2="1" y2="0"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="fadeMask"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
<radialGradient id="moonGlow"><stop offset="0" stop-color="#fef3c7" stop-opacity=".6"/><stop offset="1" stop-color="#fef3c7" stop-opacity="0"/></radialGradient>
<linearGradient id="veil" x2="1" y2="0">
<stop offset="0" stop-color="#0b0507" stop-opacity=".94"/><stop offset=".4" stop-color="#14060a" stop-opacity=".8"/>
<stop offset=".6" stop-color="#2a070d" stop-opacity=".1"/><stop offset="1" stop-color="#2a070d" stop-opacity="0"/>
</linearGradient>
<linearGradient id="lake" x2="0" y2="1"><stop offset="0" stop-color="#3b0a10"/><stop offset="1" stop-color="#0b0507"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
''')

for _ in range(80):
    x, y = rnd.uniform(0, W), rnd.uniform(0, 170)
    r = rnd.choice((0.6, 0.8, 1, 1.3))
    add(f'<circle class="star" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff1e6" style="animation-delay:-{rnd.uniform(0, 3.4):.1f}s"/>')

# Searchlights from behind the towers
for cx, cls, spread in ((770, 'beamL', 70), (1010, 'beamR', 60)):
    add(f'<g class="{cls}" style="transform-origin:{cx}px 240px"><path d="M{cx} 240 L{cx - spread} -60 L{cx + spread} -60Z" fill="url(#beam)" opacity=".9"/></g>')

# Moon
add('<circle cx="1110" cy="64" r="56" fill="url(#moonGlow)"/><circle cx="1110" cy="64" r="22" fill="#fff7ed"/>')

# Halftone dots, fading in toward the right
add(f'<rect width="{W}" height="{H}" fill="url(#halftone)" mask="url(#fadeMask)"/>')

def skyline(x0, x1, hmin, hmax, color, windows, seed):
    r = random.Random(seed)
    x = x0
    while x < x1:
        w = r.choice((26, 32, 38, 44, 52))
        h = r.uniform(hmin, hmax)
        top = WATER - h
        add(f'<rect x="{x}" y="{top:.0f}" width="{w}" height="{h:.0f}" fill="{color}" stroke="#000" stroke-width="2"/>')
        if r.random() < .25:
            add(f'<rect x="{x + w // 2 - 1}" y="{top - 16:.0f}" width="2" height="16" fill="{color}"/>'
                f'<circle class="star" cx="{x + w // 2}" cy="{top - 17:.0f}" r="2.2" fill="#ef4444"/>')
        if windows:
            for wy in range(int(top) + 10, WATER - 8, 12):
                for wx in range(x + 6, x + w - 6, 9):
                    if r.random() < .3:
                        c = r.choice(('#fde68a', '#fcd34d', '#fbbf24', '#fca5a5'))
                        add(f'<rect class="win" x="{wx}" y="{wy}" width="4" height="5" fill="{c}" style="animation-delay:-{r.uniform(0, 6):.1f}s"/>')
        x += w + r.choice((0, 2, 4))

skyline(560, W, 60, 150, '#3a0d14', False, 3)
skyline(600, W, 40, 120, '#16060a', True, 11)

add(f'<rect y="{WATER}" width="{W}" height="{H - WATER}" fill="url(#lake)"/>')
for _ in range(24):
    x = rnd.uniform(600, 1180); y = rnd.uniform(WATER + 6, H - 6); w = rnd.uniform(14, 60)
    c = rnd.choice(('#fcd34d', '#fbbf24', '#f87171'))
    add(f'<rect class="water" x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="2" rx="1" fill="{c}" opacity=".6" style="animation-delay:-{rnd.uniform(0, 2.8):.1f}s"/>')

# Comic burst over the skyline
pts = []
import math
for i in range(24):
    a = i * math.pi / 12
    rad = 44 if i % 2 == 0 else 30
    pts.append(f'{rad * math.cos(a):.1f},{rad * math.sin(a) * .8:.1f}')
add(f'''<g transform="translate(905 118)"><g class="burst">
<polygon points="{' '.join(pts)}" fill="#facc15" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
<text y="7" text-anchor="middle" class="hero" font-size="24" fill="#dc2626" stroke="#000" stroke-width="1">SHIP!</text>
</g></g>''')

add(f'<rect width="{W}" height="{H}" fill="url(#veil)"/>')

# Caption box, red title block, tagline, prompt
add('''<g transform="translate(60 0)">
<g transform="translate(0 36) rotate(-1.5)"><rect x="3" y="3" width="318" height="36" fill="#000"/><rect width="318" height="36" fill="#fde047" stroke="#000" stroke-width="2.5"/>
<text x="14" y="25" class="comic" font-size="17" fill="#111">MEANWHILE, AT THE KEYBOARD…</text></g>
<rect x="5" y="99" width="452" height="86" fill="#000"/>
<rect x="0" y="94" width="452" height="86" fill="#e62429"/>
<text x="226" y="164" text-anchor="middle" class="hero" font-size="70" fill="#ffffff" letter-spacing="1">MADHAV KALRA</text>
<text x="0" y="224" font-size="24" fill="#fde2e2">Full-stack developer building AI products</text>
<text x="0" y="270" class="mono" font-size="18" fill="#fca5a5"><tspan fill="#facc15">&gt;</tspan> Next.js · Python · LLMs · real-time apps<tspan class="cursor" fill="#facc15"> ▍</tspan></text>
</g>''')
add('</g>')
add(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="19" fill="none" stroke="#000" stroke-width="3"/>')
add(f'<rect x="4.5" y="4.5" width="{W - 9}" height="{H - 9}" rx="16" fill="none" stroke="#ffffff" stroke-opacity=".14"/>')
add('</svg>')

path = Path(__file__).resolve().parent.parent / 'assets' / 'banner.svg'
path.write_text('\n'.join(out), encoding='utf-8')
print(path.name, path.stat().st_size)
