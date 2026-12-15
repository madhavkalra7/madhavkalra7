"""Render the last year of GitHub contributions as two SVGs (desktop + mobile).

Needs the `gh` CLI with a token (GH_TOKEN in Actions). Run: python scripts/activity.py
"""
import json
import os
import subprocess
from datetime import date
from pathlib import Path

LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'madhavkalra7')
QUERY = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
LEVELS = ('#282828', '#666666', '#999999', '#c6c6c6', '#ffffff')
# OFL font outlines from ParampreetSingh23/ParampreetSingh23/scripts (see FONT-LICENSE.txt).
FONTS = json.loads(Path(__file__).with_name('lettering.json').read_text(encoding='utf8'))
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
STEP = 0.075     # seconds the snake spends per cell
TRAVEL = 0.9     # share of the loop spent moving; the rest is a pause before the board resets


def fetch():
    raw = subprocess.check_output(['gh', 'api', 'graphql', '-f', f'query={QUERY}', '-f', f'login={LOGIN}'], timeout=60)
    data = json.loads(raw)
    if data.get('errors'):
        raise RuntimeError(data['errors'])
    cal = data['data']['user']['contributionsCollection']['contributionCalendar']
    days = [(date.fromisoformat(d['date']), d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays']]
    if len(days) < 360 or sum(n for _, n in days) != cal['totalContributions']:
        raise ValueError('Incomplete calendar from GitHub; keeping the previous image.')
    return days


def streaks(counts):
    run = best = 0
    for n in (counts if counts[-1] else counts[:-1]):  # no contribution yet today keeps the streak
        run = run + 1 if n else 0
        best = max(best, run)
    return run, best


# Pixel art on an eight by eight grid.
ICONS = [
    '...##.../..#..#../..#..#../###..###/..#..#../..#..#../...##...',
    '.#....#./########/#......#/#.##.#.#/#......#/#.##...#/########',
    '...#..../...##.../..###.#./#.#####./####.##./###..##./.##.#.#./..###...',
    '..####../########/#.####.#/##.##.##/.######./...##.../...##.../..####..',
    '....##../...#..../..####../.######./.#.####./.######./..####..',
]


def icon(x, y, i, size=6):
    pixels = ''.join(f'M{c} {r}h1v1h-1Z' for r, row in enumerate(ICONS[i].split('/'))
                     for c, pixel in enumerate(row) if pixel == '#')
    colour = ['white', '#e5e5e5', '#aaa', '#e5e5e5', '#eee'][i]
    if i == 1:
        return f'<path transform="translate({x} {y})" fill="#e5e5e5" fill-rule="evenodd" d="M0 6h9V0h6v6h18V0h6v6h9v36H0ZM5 16v21h38V16ZM10 21h6v5h-6ZM21 21h6v5h-6ZM32 21h6v5h-6ZM10 29h6v5h-6ZM21 29h6v5h-6Z"/>'
    if i == 2:
        return f'<g transform="translate({x+5} {y})"><path fill="#aaa" d="M0 18h5v5h5V12h5V0h6v5h5v8h6v9h3v-5h4v20h-6v5h-6V28h-6v-6h-5v6h-5v13H5v-7H0Z"/><path fill="white" d="M11 45v-9h5v-6h6v6h5v9Z"/></g>'
    if i == 3:
        return f'<path transform="translate({x} {y})" fill="#e5e5e5" fill-rule="evenodd" d="M10 1h28v5h10v16h-6v5H32v5h-5v7h10v5H11v-5h10v-7h-5v-5H6v-5H0V6h10ZM5 11v7h5v4h4v-6h-4v-5ZM43 11h-5v5h-4v6h4v-4h5ZM16 6v13h5V6Z"/>'
    return f'<path transform="translate({x} {y}) scale({size})" fill="{colour}" d="{pixels}"/>'


def render(days, mobile=False):
    counts = [n for _, n in days]
    current, best = streaks(counts)
    active = sum(n > 0 for n in counts)
    start, end = days[0][0], days[-1][0]
    w, h = (646, 734) if mobile else (1200, 392)
    grid_x, grid_y = (78, 258) if mobile else (106, 168)
    offset = (start.weekday()+1) % 7
    weeks = (offset + len(days) + 6)//7
    columns = (weeks+1)//2 if mobile else weeks
    pitch = 20 if mobile else 1048/weeks
    steps = weeks*7-1
    duration = steps*STEP/TRAVEL
    shapes, css, defs = [], [], {}
    add = shapes.append

    def text(x, y, value, size=19, colour='#ccc', bold=False):
        font = FONTS['outfit' if bold else 'dm-sans']
        pen = 0
        glyphs = []
        for char in str(value):
            advance, path = font[char]
            key = f'g{int(bold)}_{ord(char)}'
            if path:
                defs[key] = f'<path id="{key}" d="{path}"/>'
                glyphs.append(f'<use xlink:href="#{key}" x="{pen}"/>')
            pen += advance
        add(f'<g transform="translate({x} {y}) scale({size/1000})" fill="{colour}">{"".join(glyphs)}</g>')
        return pen*size/1000

    add(f"""<rect width="{w}" height="{h}" fill="url(#bg)" rx="5"/>
<path fill="url(#dots)" d="M{w-174} 0h174v110Z M0 {h-62}v62h142Z"/>
<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="4" stroke="#777" stroke-width="2" fill="none"/>""")
    for y in (grid_y-47, h-(128 if mobile else 70)):
        add(f'<path stroke="#494949" d="M43 {y}H{w-43}"/>')
    for x in ([323] if mobile else [293,573,864]):
        add(f'<path stroke="#494949" d="M{x} 32v61{"m0 28v61" if mobile else ""}"/>')

    labels = ['Contributions','Active days','Current streak','Longest streak']
    for i, n in enumerate([sum(counts),active,current,best]):
        x = 45+308*(i%2) if mobile else [59,340,617,910][i]
        y = 64 + (i//2*89 if mobile else 0)
        add(icon(x,y-24,i))
        length = text(x+69,y,f'{n:,}',44,'white',True)
        if i >= 2:
            text(x+78+length,y-1,'day' if n==1 else 'days',20,'#dedede')
        text(x+70,y+28,labels[i],20,'#dedede')

    route, bites = [], []
    for col in range(weeks):
        panel, local = divmod(col,columns)
        x = grid_x + round(local*pitch)
        top = grid_y + panel*198
        if local == 0:
            for row, label in zip([1,3,5],['Mon','Wed','Fri']):
                text(x-57,top+20*row+13,label)
        for row in (range(7) if col%2==0 else reversed(range(7))):
            y = top + 20*row
            cmd = 'M' if not local and len(route)%7==0 else 'L'
            step = len(route)
            route.append(f'{cmd}{x+8} {y+8}')
            idx = col*7+row-offset
            if not 0 <= idx < len(days):
                continue
            day, n = days[idx]
            if day.day==1 and local < columns-1:
                text(x,top-15,MONTHS[day.month-1])
            box = f'<rect x="{x}" y="{y}" width="16" height="16" rx="3"'
            add(f'{box} fill="{LEVELS[0]}"/>')
            if not n:
                continue
            # SVG motion is based on distance. Exclude the jump between mobile panels.
            t = 100*TRAVEL*(step-panel)/(steps-int(mobile))
            bites.append(t)
            css.append(f'@keyframes eat{idx}{{0%,{t:.3f}%{{opacity:1}}{t+.2:.3f}%,97%{{opacity:0}}}}')
            colour = LEVELS[sum(n>=limit for limit in (1,2,4,8))]
            outline = ' stroke="white" stroke-width="2" stroke-dasharray="4 2"' if idx>=len(days)-current-int(not counts[-1]) else ''
            add(f'{box} fill="{colour}"{outline} class="play" style="animation-name:eat{idx}"><title>{day} · {n}</title></rect>')

    def stamp(d):
        return f'{d.day} {MONTHS[d.month-1]} {d.year}'

    text(45,653 if mobile else 362,f'{stamp(start)} – {stamp(end)}')
    for j,label in enumerate(['0','1','2–3','4–7','8+']):
        x = 60+118*j if mobile else 741+87*j
        add(f'<rect x="{x}" y="{h-44}" width="16" height="16" rx="3" fill="{LEVELS[j]}"/>')
        text(x+25,h-30,label)

    add('<g class="motion">')
    sx, sy = (541,653) if mobile else (576,362)
    add(icon(sx-82,sy-26,4,4.5))
    text(sx,sy,f'/ {active}',20)
    times = [0,*bites,100]
    for score,(a,b) in enumerate(zip(times,times[1:])):
        if b<=a:
            continue
        css.append(f'@keyframes point{score}{{0%,100%{{opacity:0}}{a:.3f}%{{opacity:1}}{b:.3f}%{{opacity:0}}}}')
        add(f'<g class="play" style="animation-name:point{score};animation-timing-function:steps(1)">')
        text(sx-10-15*len(str(score)),sy,str(score),23,'white',True)
        add('</g>')
    defs['route'] = f'<path id="route" d="{" ".join(route)}"/>'
    for j in reversed(range(9)):
        colour = 255-j*17
        radius = 11 if not j else 9-j*.45
        add(f'<g><rect x="{-radius}" y="{-radius}" width="{radius*2}" height="{radius*2}" rx="6" stroke="#080808" stroke-width="1.5" fill="rgb({colour},{colour},{colour})"/>')
        if not j:
            add('<circle cx="4" cy="-4" r="2"/><circle cx="4" cy="4" r="2"/>')
        add(f'<animateMotion rotate="auto" dur="{duration:.4f}s" begin="{j*STEP*.82-duration:.4f}s" repeatCount="indefinite" calcMode="linear" keyTimes="0;{TRAVEL};1" keyPoints="0;1;1"><mpath xlink:href="#route"/></animateMotion></g>')
    add('</g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" id="still" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity over the last year</title>
<desc id="desc">{start} to {end}. {sum(counts):,} contributions on {active} days. Current streak: {current} days. Longest streak: {best} days. One point per active day.</desc>
<defs>
<linearGradient id="bg" x2="1" y2=".35"><stop stop-color="#080808"/><stop offset="1" stop-color="#161616"/></linearGradient>
<pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(25)"><circle cx="2" cy="2" r="1" fill="#555"/></pattern>
{''.join(defs.values())}
</defs>
<style>
{''.join(css)}
.play{{animation:{duration:.4f}s linear infinite}}
@media (prefers-reduced-motion:reduce){{.play{{animation:none!important}}.motion{{display:none}}}}
#still:target .play{{animation:none!important}}
#still:target .motion{{display:none}}
</style>
{chr(10).join(shapes)}
</svg>
"""


if __name__ == '__main__':
    days = fetch()
    for mobile, name in enumerate(('activity.svg','activity-mobile.svg')):
        (ASSETS/name).write_text(render(days, bool(mobile)), encoding='utf8')
    print(sum(n for _,n in days), 'contributions')
