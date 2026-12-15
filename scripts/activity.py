"""Render the last year of GitHub contributions as two SVGs (desktop + mobile).

Needs the `gh` CLI with a token (GH_TOKEN in Actions). Run: python scripts/activity.py
"""
import json
import os
import subprocess
from datetime import date, timedelta
from pathlib import Path

LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'madhavkalra7')
QUERY = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
LEVELS = ('#2a1418', '#7f1d1d', '#dc2626', '#f97316', '#facc15')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
ASSETS = Path(__file__).resolve().parent.parent / 'assets'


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
    # Today not having a contribution yet doesn't break the streak.
    run = best = 0
    for n in (counts if counts[-1] else counts[:-1]):
        run = run + 1 if n else 0
        best = max(best, run)
    return run, best


# Small original pixel icons, 40x40.
ICONS = {
    'commit': '<circle cx="20" cy="20" r="9" fill="none" stroke="#facc15" stroke-width="5"/><rect y="17" width="9" height="6" fill="#facc15"/><rect x="31" y="17" width="9" height="6" fill="#facc15"/>',
    'days': '<rect x="2" y="6" width="36" height="32" rx="4" fill="#f87171"/><rect x="2" y="6" width="36" height="9" rx="4" fill="#dc2626"/><rect x="9" y="1" width="5" height="10" rx="2" fill="#fecaca"/><rect x="26" y="1" width="5" height="10" rx="2" fill="#fecaca"/><path fill="#450a0a" d="M9 20h6v5H9zm8 0h6v5h-6zm8 0h6v5h-6zM9 28h6v5H9zm8 0h6v5h-6z"/>',
    'fire': '<g class="flame"><path fill="#f97316" d="M20 2c3 7 12 12 12 22a12 12 0 0 1-24 0c0-6 3-9 5-12 1 4 3 6 5 6-1-6 0-11 2-16Z"/><path fill="#fde047" d="M20 20c2 3 6 5 6 9a6 6 0 0 1-12 0c0-3 3-5 6-9Z"/></g>',
    'trophy': '<path fill="#fcd34d" d="M10 3h20v4h7v6c0 6-4 9-9 9-1 3-3 5-5 6v4h6v5H11v-5h6v-4c-2-1-4-3-5-6-5 0-9-3-9-9V7h7Zm-3 9c0 3 2 5 4 5V9H7Zm26 0v-3h-4v8c2 0 4-2 4-5Z" fill-rule="evenodd"/>',
}


def stat(x, y, icon, number, label):
    return (f'<g transform="translate({x} {y})">{ICONS[icon]}</g>'
            f'<text x="{x + 56}" y="{y + 22}" class="num">{number}</text>'
            f'<text x="{x + 57}" y="{y + 46}" class="lbl">{label}</text>')


def grid(days, x0, y0, cell, gap, peak, streak_len):
    parts, prev_month = [], None
    # Pad so the first column starts on Sunday.
    pad = (days[0][0].weekday() + 1) % 7
    seq = [None] * pad + days
    streak_from = len(days) - streak_len - (0 if days[-1][1] else 1)
    for i, item in enumerate(seq):
        col, row = divmod(i, 7)
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        if item is None:
            continue
        d, n = item
        if (row == 0 or i == pad) and d.month != prev_month:
            # Label a month at the first column it fills; skip a partial first column.
            if prev_month is not None or d.day <= 7:
                parts.append(f'<text x="{x}" y="{y0 - 10}" class="mon">{MONTHS[d.month - 1]}</text>')
            prev_month = d.month
        idx = i - pad
        hot = streak_len and idx >= streak_from and n
        stroke = ' class="run" stroke="#ffffff" stroke-width="1.6"' if hot else ''
        parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[level(n, peak)]}"{stroke}><title>{d}: {n}</title></rect>')
    return parts


def legend(x, y):
    parts = [f'<text x="{x}" y="{y + 11}" class="mon">Less</text>']
    for i, c in enumerate(LEVELS):
        parts.append(f'<rect x="{x + 42 + i * 18}" y="{y}" width="13" height="13" rx="3" fill="{c}"/>')
    parts.append(f'<text x="{x + 42 + 5 * 18 + 6}" y="{y + 11}" class="mon">More</text>')
    return parts


def render(days, mobile):
    counts = [n for _, n in days]
    total, active = sum(counts), sum(1 for n in counts if n)
    current, best = streaks(counts)
    peak = sorted(counts)[int(len(counts) * .97)] or 1
    w, h = (646, 640) if mobile else (1200, 372)
    desc = (f'{days[0][0]} to {days[-1][0]}. {total:,} contributions on {active} days. '
            f'Current streak: {current} days. Longest in this period: {best} days.')
    parts = [f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity over the last year</title>
<desc id="desc">{desc}</desc>
<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#0b0507"/><stop offset=".6" stop-color="#1c070c"/><stop offset="1" stop-color="#3b0a12"/></linearGradient></defs>
<style>
text{{font-family:'Segoe UI',Inter,-apple-system,Helvetica,Arial,sans-serif;fill:#cbd5e1}}
.num{{font-size:34px;font-weight:700;fill:#f8fafc;letter-spacing:-.5px}}
.lbl{{font-size:16px;fill:#d6b4b4}}
.mon{{font-family:ui-monospace,Consolas,'Liberation Mono',monospace;font-size:13px;fill:#b08b8b}}
.cap{{font-family:ui-monospace,Consolas,'Liberation Mono',monospace;font-size:14px;fill:#facc15;letter-spacing:2px}}
@keyframes pulse{{50%{{stroke-opacity:.25}}}}
@keyframes flick{{0%,100%{{transform:scale(1)}} 50%{{transform:scale(.94,1.08)}}}}
@media (prefers-reduced-motion:no-preference){{.run{{animation:pulse 2.2s ease-in-out infinite}} .flame{{transform-origin:20px 38px;animation:flick 1.3s ease-in-out infinite}}}}
#still:target *{{animation:none !important}}
</style>
<rect width="{w}" height="{h}" rx="20" fill="url(#bg)"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="#fff" stroke-opacity=".08"/>''']
    stats = [('commit', f'{total:,}', 'Contributions'), ('days', active, 'Active days'),
             ('fire', current, 'Current streak'), ('trophy', best, 'Longest streak')]
    if not mobile:
        for i, s in enumerate(stats):
            parts.append(stat(52 + i * 282, 38, *s))
        parts.append('<path d="M40 112h1120" stroke="#ffffff" stroke-opacity=".08"/>')
        parts += grid(days, 64, 160, 16, 4, peak, current)
        parts += legend(1000, 324)
        parts.append(f'<text x="64" y="336" class="cap">HERO STATS · LAST 12 MONTHS · @{LOGIN.upper()}</text>')
    else:
        for i, s in enumerate(stats):
            parts.append(stat(40 + (i % 2) * 300, 36 + (i // 2) * 84, *s))
        parts.append('<path d="M32 200h582" stroke="#ffffff" stroke-opacity=".08"/>')
        half = len(days) // 2
        half -= (half + (days[0][0].weekday() + 1) % 7) % 7  # split on a week boundary
        parts += grid(days[:half], 44, 250, 17, 4, peak, 0)
        parts += grid(days[half:], 44, 438, 17, 4, peak, current)
        parts += legend(44, 600)
        parts.append(f'<text x="{w - 44}" y="611" class="cap" text-anchor="end">LAST 12 MONTHS</text>')
    parts.append('</svg>')
    return '\n'.join(parts)


if __name__ == '__main__':
    days = fetch()
    (ASSETS / 'activity.svg').write_text(render(days, False), encoding='utf-8')
    (ASSETS / 'activity-mobile.svg').write_text(render(days, True), encoding='utf-8')
    print('ok', sum(n for _, n in days), 'contributions')
