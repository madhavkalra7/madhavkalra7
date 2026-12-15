"""Render the last year of GitHub contributions as two SVGs (desktop + mobile).

A snake slithers through the calendar eating your contributions, and a glossy
shine passes over the card like a laminated finish.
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
LEVELS = ('#1b1f26', '#3d444d', '#6e7681', '#b7bfc8', '#f6f8fa')
ACCENT = '#f0b58c'  # warm skin tone, the one colour from the profile picture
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


def level(n, peak):
    if n == 0:
        return 0
    for i, cut in enumerate((.15, .35, .6), start=1):
        if n <= max(1, peak * cut):
            return i
    return 4


def streaks(counts):
    run = best = 0
    for n in (counts if counts[-1] else counts[:-1]):  # no contribution yet today keeps the streak
        run = run + 1 if n else 0
        best = max(best, run)
    return run, best


def blocks(days, layout):
    """Split days into calendar blocks: [(x0, y0, [slot or None ...])], each block in whole weeks."""
    pad = (days[0][0].weekday() + 1) % 7
    slots = [None] * pad + list(enumerate(days))
    slots += [None] * (-len(slots) % 7)
    if len(layout) == 1:
        return [(layout[0][0], layout[0][1], slots)]
    cut = (len(slots) // 7 // 2) * 7
    return [(layout[0][0], layout[0][1], slots[:cut]), (layout[1][0], layout[1][1], slots[cut:])]


def render(days, mobile):
    counts = [n for _, n in days]
    total, active = sum(counts), sum(1 for n in counts if n)
    current, best = streaks(counts)
    peak = sorted(counts)[int(len(counts) * .97)] or 1
    streak_from = len(days) - current - (0 if counts[-1] else 1)
    cell, gap = (17, 4) if mobile else (16, 4)
    pitch = cell + gap
    w, h = (646, 640) if mobile else (1200, 400)
    layout = [(44, 262), (44, 450)] if mobile else [(64, 178)]

    parts, keyframes, path = [], [], []
    order = 0
    cells = []
    for bx, by, slots in blocks(days, layout):
        first = True
        cols = len(slots) // 7
        prev_month = None
        for c in range(cols):
            col_days = [s for s in slots[c * 7:(c + 1) * 7] if s]
            if col_days:
                m = col_days[0][1][0].month
                if m != prev_month and (prev_month is not None or col_days[0][1][0].day <= 7):
                    parts.append(f'<text x="{bx + c * pitch}" y="{by - 12}" class="mon">{MONTHS[m - 1]}</text>')
                prev_month = m
            rows = range(7) if c % 2 == 0 else range(6, -1, -1)
            for r in rows:
                x, y = bx + c * pitch, by + r * pitch
                path.append(('M' if first else 'L', x + cell / 2, y + cell / 2))
                first = False
                cells.append((order, slots[c * 7 + r], x, y))
                order += 1
    path_d = ' '.join(f'{cmd}{x:.1f} {y:.1f}' for cmd, x, y in path)
    n_steps = order - 1
    travel_time = n_steps * STEP
    loop = travel_time / TRAVEL

    for k, slot, x, y in cells:
        if slot is None:
            continue
        i, (d, n) = slot
        lv = level(n, peak)
        attrs = ''
        if lv:
            p = TRAVEL * k / n_steps * 100
            keyframes.append(f'@keyframes e{k}{{0%,{p:.2f}%{{opacity:1}}{p + .4:.2f}%,97%{{opacity:.1}}100%{{opacity:1}}}}')
            attrs = f' class="food" style="animation-name:e{k}"'
        if current and i >= streak_from and n:
            attrs += f' stroke="{ACCENT}" stroke-width="1.6"'
        parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{LEVELS[lv]}"{attrs}/>')

    # Snake: a head and a tapering body, each segment a phase-shifted copy of the same motion.
    snake = []
    seg_dt = STEP * .4
    for j in range(16, -1, -1):
        r = 7.4 if j == 0 else 6.8 - j * .25
        opacity = 1 if j == 0 else 1 - j * .035
        begin = 0 if j == 0 else -(loop - j * seg_dt)
        rot = ' rotate="auto"' if j == 0 else ''
        motion = (f'<animateMotion{rot} dur="{loop:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" calcMode="linear" '
                  f'keyPoints="0;1;1" keyTimes="0;{TRAVEL};1" path="{path_d}"/>')
        if j == 0:
            snake.append(f'<g><circle r="{r}" fill="{ACCENT}"/><circle cx="2.5" cy="-2.5" r="1.6" fill="#0d1117"/>'
                         f'<circle cx="2.5" cy="2.5" r="1.6" fill="#0d1117"/>{motion}</g>')
        else:
            snake.append(f'<circle r="{r:.1f}" fill="{ACCENT}" opacity="{opacity:.2f}">{motion}</circle>')

    desc = (f'{days[0][0]} to {days[-1][0]}. {total:,} contributions on {active} days. '
            f'Current streak: {current} days. Longest in this period: {best} days.')
    head = f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity over the last year</title>
<desc id="desc">{desc} A snake moves through the calendar eating contributions.</desc>
<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0a0c10"/><stop offset=".6" stop-color="#11151b"/><stop offset="1" stop-color="#1b2027"/></linearGradient>
<linearGradient id="gloss" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".09"/><stop offset=".5" stop-color="#fff" stop-opacity=".2"/><stop offset=".55" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="topgloss" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".07"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<style>
text{{font-family:'Segoe UI',Inter,-apple-system,Helvetica,Arial,sans-serif;fill:#c9d1d9}}
.num{{font-size:36px;font-weight:700;fill:#f6f8fa;letter-spacing:-.5px}}
.lbl{{font-size:15px;fill:#8b949e}}
.mon{{font-family:ui-monospace,Consolas,'Liberation Mono',monospace;font-size:13px;fill:#6e7681}}
@keyframes shine{{0%{{transform:translateX(-400px) skewX(-20deg)}} 40%,100%{{transform:translateX({w + 300}px) skewX(-20deg)}}}}
{''.join(keyframes)}
@media (prefers-reduced-motion:no-preference){{
.food{{animation-duration:{loop:.2f}s;animation-timing-function:linear;animation-iteration-count:infinite}}
.shine{{animation:shine 6s ease-in-out infinite}}
}}
@media (prefers-reduced-motion:reduce){{.snake,.shine{{display:none}}}}
#still:target .snake,#still:target .shine{{display:none}}
#still:target *{{animation:none !important}}
</style>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>'''

    stats = [(f'{total:,}', 'Contributions'), (str(active), 'Active days'),
             (str(current), 'Current streak'), (str(best), 'Longest streak')]
    top = []
    if not mobile:
        for i, (num, lbl) in enumerate(stats):
            x = 64 + i * 280
            top.append(f'<text x="{x}" y="78" class="num">{num}</text><text x="{x + 1}" y="104" class="lbl">{lbl}</text>')
            if i:
                top.append(f'<path d="M{x - 34} 52v56" stroke="#fff" stroke-opacity=".08"/>')
        top.append('<path d="M40 138h1120" stroke="#fff" stroke-opacity=".07"/>')
        legend_y = 352
    else:
        for i, (num, lbl) in enumerate(stats):
            x, y = 44 + (i % 2) * 300, 72 + (i // 2) * 84
            top.append(f'<text x="{x}" y="{y}" class="num">{num}</text><text x="{x + 1}" y="{y + 26}" class="lbl">{lbl}</text>')
        top.append('<path d="M32 214h582" stroke="#fff" stroke-opacity=".07"/>')
        legend_y = 600
    lx = w - 44 - (42 + 5 * 18 + 40)
    legend = [f'<text x="{lx}" y="{legend_y + 11}" class="mon">Less</text>']
    legend += [f'<rect x="{lx + 42 + i * 18}" y="{legend_y}" width="13" height="13" rx="3" fill="{c}"/>' for i, c in enumerate(LEVELS)]
    legend.append(f'<text x="{lx + 42 + 5 * 18 + 6}" y="{legend_y + 11}" class="mon">More</text>')

    tail = [f'<g class="snake">{"".join(snake)}</g>',
            f'<rect width="{w}" height="{h}" fill="url(#topgloss)"/>',
            f'<rect class="shine" x="0" y="-40" width="240" height="{h + 80}" fill="url(#gloss)" transform="translate(-400 0) skewX(-20)"/>',
            '</g>',
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#fff" stroke-opacity=".12"/>',
            '</svg>']
    return '\n'.join([head, *top, *parts, *legend, *tail])


if __name__ == '__main__':
    days = fetch()
    (ASSETS / 'activity.svg').write_text(render(days, False), encoding='utf-8')
    (ASSETS / 'activity-mobile.svg').write_text(render(days, True), encoding='utf-8')
    print('ok', sum(n for _, n in days), 'contributions')
