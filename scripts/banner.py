"""Render the Alpine night train and profile links. Requires only Python 3."""
from pathlib import Path
from random import Random

assets = Path(__file__).resolve().parents[1] / 'assets'
rng = Random(71)
rand = rng.randint
scene = []
add = scene.append
add("""<defs>
<linearGradient id="sky" x2="0" y2="1">
<stop stop-color="#080c1d"/><stop offset=".55" stop-color="#394a80"/>
<stop offset=".8" stop-color="#a49ace"/><stop offset="1" stop-color="#ffceb2"/></linearGradient>
<linearGradient id="lake" x2="0" y2="1"><stop stop-color="#6978a2"/><stop offset="1" stop-color="#101831"/></linearGradient>
<linearGradient id="veil"><stop stop-color="#060912"/><stop offset=".39" stop-color="#060912" stop-opacity=".96"/><stop offset=".61" stop-color="#060912" stop-opacity="0"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#fffcdf" stop-opacity=".8"/><stop offset="1" stop-color="#cbdfff" stop-opacity="0"/></radialGradient>
<path id="pine" d="M0 0l-4 20 3-2 -8 15 5-2 -9 17 7-3 -12 20 9-4 -13 21 9-4 -14 22 25-7v16h4V93l25 7 -13-21 8 3 -13-21 10 4 -13-20 8 4 -10-18 5 2 -8-15 4 2Z"/>
</defs>
<rect width="1200" height="269" fill="url(#sky)"/>
<circle cx="937" cy="112" r="174" fill="url(#halo)"/>
<circle cx="937" cy="112" r="67" fill="#fffbe8"/>""")
for i in range(210):
    x, y = rand(355,1200), rand(2,182)
    if (x-937)**2 + (y-112)**2 < 74**2:
        continue
    add(f'<circle class="star" style="animation-delay:-{i%32/10}s" cx="{x}" cy="{y}" r="{rand(3,13)/10}" fill="white"/>')
    if i % 21 == 0:
        add(f'<path d="M{x-5} {y}h10m-5-5v10" stroke="#fff" stroke-width=".7"/>')
add('<path class="meteor" opacity="0" d="M772 30l85-28 -84 30Z" fill="#fff"/>')
for x,y in [(588,114),(828,122),(988,87),(1088,66),(934,147),(703,76)]:
    add(f'<path class="cloud" d="M{x} {y}l54 -4 22 -5 26 2 17 3 76 1 -102 4Z" fill="#e6ddff" opacity=".26"/>')
# Cut snow into each ridge using the local slope.
for base, colour, snow in [(195,'#525e8b','#cdd4f4'),(231,'#273457','#7786ae')]:
    x = 364
    while x < 1200:
        peak = x + rand(94,155)
        y = base - rand(39,98)
        add(f'<path fill="{colour}" d="M{x} {base}L{peak-36} {y+31}l10 -1 17 -22 4 1 5 -9 29 27 6 -2 114 {base-y-25}v80H{x}Z"/>')
        add(f'<path fill="{snow}" d="M{peak} {y}l-5 9 -4 -1 -17 22 -10 1 -27 19 29 -13 11 -2 12 -13 -3 10 11 -13 -4 23 13 -21 16 14 -10 -16 24 11 -8 -5 -6 2Z"/>')
        x = peak + rand(4,53)
add('<rect y="268" width="1200" height="112" fill="url(#lake)"/>')
for i in range(176):
    y = rand(269,378)
    x = rand(450,1200) if i%2 else 937+rand(-1,1)*rand(0, y-248)
    add(f'<path class="wave" style="animation-delay:-{i%7}s" d="M{x} {y}h{rand(3,32)}" stroke="#fff3dc" stroke-opacity="{rand(2,7)/10 if abs(x-937)<65 else .16}"/>')
# Railway viaduct
add('<path d="M380 235H1200v10H380Z" fill="#090f20"/>')
for x in range(380,1200,105):
    add(f'<path fill="#090f20" d="M{x} 244h105v28h-9q-5-24-43-24t-44 24H{x}Z"/>')
    add(f'<path stroke="#151a32" fill="none" d="M{x} 235v-42l14 7h91"/>')
add('<clipPath id="rail"><rect x="380" y="200" width="820" height="38"/></clipPath><g clip-path="url(#rail)"><g fill="#0a1125" class="train">')
for x in [696,791,886,981]:
    add(f'<path d="M{x} 234v-15q0-5 5-5h80l9 11v9Z"/>' if x==981 else f'<rect x="{x}" y="214" rx="4" width="94" height="20"/>')
    for j in range(9):
        add(f'<rect x="{x+6+j*9}" y="218" width="6" height="8" rx="1" fill="{rng.choice(["#ffe4aa","#fff4cf","#f3b680","#444762"])}"/>')
    add(f'<path d="M{x} 230h92" stroke="#ce785e"/>')
add("""<circle cx="1074" cy="228" r="18" fill="url(#halo)"/><circle cx="1074" cy="228" r="2" fill="white"/></g></g>""")
for side in (0,1):
    for layer, fill in enumerate(['#121a31','#060a15']):
        for i in range(42):
            d = rand(0,260 if side==0 else 200)
            x = 422+d if side==0 else 1210-d
            h = int((275-d)*rng.uniform(.46,1.1))
            add(f'<use href="#pine" xlink:href="#pine" transform="translate({x} {380-h+layer*36}) scale({h/93:.2f})" fill="{fill}"/>')

style = """<style>
@keyframes flicker{50%{opacity:.2}}
@keyframes shimmer{to{transform:translateX(10px);opacity:.32}}
@keyframes drift{to{transform:translateX(-60px)}}
@keyframes pass{from{transform:translateX(-750px)}to{transform:translateX(550px)}}
@keyframes fall{0%,63%{opacity:0}65%{opacity:1}74%,100%{opacity:0;transform:translate(-265px,88px)}}
@media (prefers-reduced-motion:no-preference){
.star{animation:flicker 3.2s infinite}
.wave{animation:shimmer 2.4s ease-in-out alternate infinite}
.cloud{animation:drift 24s ease-in-out alternate infinite}
.train{animation:pass 18s linear -10s infinite}
.meteor{animation:fall 9s linear infinite}
.cursor{animation:flicker 1.3s steps(2) infinite}}
#still:target *{animation:none!important}
</style>"""

def render(mobile):
    width,height = (720,610) if mobile else (1200,380)
    offset = 'translate(-480 230)' if mobile else 'translate(0 0)'
    overlay = '<rect width="720" height="231" fill="#080c1d"/><linearGradient id="blend" x2="0" y2="1"><stop stop-color="#080c1d"/><stop offset="1" stop-color="#080c1d" stop-opacity="0"/></linearGradient><rect y="230" width="720" height="36" fill="url(#blend)"/>' if mobile else '<rect width="1200" height="380" fill="url(#veil)"/>'
    title = 'Madhav Kalra — Full-stack developer building AI products'
    header = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" id="still" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>{title}</title>
<desc>A night train crosses a mountain lake under a full moon.</desc>
{style}
<clipPath id="frame"><rect width="{width}" height="{height}" rx="18"/></clipPath>
<g clip-path="url(#frame)"><g transform="{offset}">"""
    label = f"""</g>{overlay}
<g transform="translate({44 if mobile else 64} {59 if mobile else 122})" font-family="Arial, sans-serif">
<text font-family="Consolas, monospace" font-size="23" fill="#ffc897">$ whoami</text>
<rect class="cursor" x="122" y="-18" width="11" height="22" fill="#ffc897"/>
<text y="87" fill="#fff" font-weight="700" font-size="82" letter-spacing="-3">Madhav Kalra</text>
<text y="138" font-size="29" fill="#c9d4f1">Full-stack developer building AI products</text>
</g></g></svg>"""
    name = 'banner-mobile.svg' if mobile else 'banner.svg'
    (assets/name).write_text('\n'.join([header,*scene,label]), encoding='utf-8')

render(False)
render(True)
for key, label, width, icon in [
    ('portfolio','Portfolio',126,'M1 10a9 9 0 1 0 18 0 9 9 0 1 0-18 0M1 10h18M10 1Q2 10 10 19Q18 10 10 1'),
    ('linkedin','LinkedIn',126,'M2 7v12M2 2v1M8 19V7m0 5C8 5 18 5 18 12v7'),
    ('x','X',68,'M2 2h5l11 16h-5ZM18 2l-7 7m-2 3-7 6')]:
    (assets/f'{key}.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="38">
<rect x=".5" y=".5" width="{width-1}" height="37" rx="10" fill="#0c1121" stroke="#414c6e"/>
<path transform="translate(14 9)" stroke="#ffc897" stroke-width="{3 if key=='linkedin' else 1.6}" fill="none" stroke-linecap="round" d="{icon}"/>
<text x="44" y="25" font-family="Arial,sans-serif" font-weight="bold" font-size="16" fill="#eef2ff">{label}</text></svg>""", encoding='utf-8')
