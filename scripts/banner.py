"""Render the profile banner: a clean monochrome scene with a laminated shine.

Black, white and grey to match the profile picture. Run: python scripts/banner.py -> assets/banner.svg
Append #still to the image URL for a frozen frame (used for prefers-reduced-motion).
"""
import random
from pathlib import Path

W, H = 1200, 300
rnd = random.Random(4)
out = []
add = out.append

add(f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Madhav Kalra — Full-stack developer building AI products</title>
<desc id="desc">A monochrome night scene: a white moon over layered hills, with a glossy shine passing across the card.</desc>
<style>
@keyframes twinkle {{0%,100%{{opacity:.15}} 50%{{opacity:.9}}}}
@keyframes shine {{0%{{transform:translateX(-420px) skewX(-20deg)}} 35%,100%{{transform:translateX(1500px) skewX(-20deg)}}}}
@keyframes drift {{from{{transform:translateX(0)}} to{{transform:translateX(-26px)}}}}
@media (prefers-reduced-motion:no-preference){{
.star {{animation:twinkle 4s ease-in-out infinite}}
.shine {{animation:shine 7s ease-in-out infinite}}
.far {{animation:drift 14s ease-in-out alternate infinite}}
}}
#still:target .shine {{display:none}}
#still:target * {{animation:none !important}}
text {{font-family:'Segoe UI',Inter,-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif}}
</style>
<defs>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0a0c10"/><stop offset=".6" stop-color="#11151b"/><stop offset="1" stop-color="#1b2027"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#ffffff" stop-opacity=".22"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".05"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<radialGradient id="moon" cx=".4" cy=".35"><stop stop-color="#ffffff"/><stop offset=".8" stop-color="#eceff3"/><stop offset="1" stop-color="#d0d7de"/></radialGradient>
<linearGradient id="gloss" x2="1" y2="0">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".10"/>
<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset=".55" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<linearGradient id="topgloss" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".06"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1" fill="#fff" fill-opacity=".06"/></pattern>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
''')

for _ in range(60):
    x, y = rnd.uniform(560, W), rnd.uniform(10, 190)
    add(f'<circle class="star" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice((.7, 1, 1.3))}" fill="#fff" style="animation-delay:-{rnd.uniform(0, 4):.1f}s"/>')

add('<circle cx="930" cy="128" r="190" fill="url(#halo)"/>')
add('<circle cx="930" cy="128" r="74" fill="url(#moon)"/>')
add('<circle cx="905" cy="112" r="9" fill="#d8dee4" opacity=".5"/><circle cx="955" cy="150" r="13" fill="#d8dee4" opacity=".4"/><circle cx="948" cy="100" r="5" fill="#d8dee4" opacity=".5"/>')

# Layered hills, far to near, all in greys
add('<g class="far"><path d="M520 300 L520 210 C600 190 660 170 740 186 S880 150 960 176 S1110 150 1230 172 L1230 300Z" fill="#2a3038"/></g>')
add('<path d="M520 300 L520 236 C620 214 700 226 790 212 S950 198 1040 220 S1160 206 1200 214 L1200 300Z" fill="#1c2128"/>')
add('<path d="M480 300 L480 262 C600 248 720 262 840 250 S1040 240 1200 254 L1200 300Z" fill="#0d1014"/>')

add('''<text x="64" y="140" font-size="68" font-weight="700" fill="#f6f8fa" letter-spacing="-1.8">Madhav Kalra</text>
<text x="66" y="188" font-size="25" fill="#9198a1">Full-stack developer building AI products</text>''')

# Laminated finish: a soft top gloss plus a moving shine band
add(f'<rect width="{W}" height="{H}" fill="url(#topgloss)"/>')
add(f'<rect class="shine" x="0" y="-40" width="260" height="{H + 80}" fill="url(#gloss)" transform="translate(-420 0) skewX(-20)"/>')
add('</g>')
add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#fff" stroke-opacity=".12"/>')
add('</svg>')

path = Path(__file__).resolve().parent.parent / 'assets' / 'banner.svg'
path.write_text('\n'.join(out), encoding='utf-8')
print(path.name, path.stat().st_size)
