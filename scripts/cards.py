"""Render the project cards and the tech-stack strip to PNG (desktop + mobile) with headless Chrome.

Put a 1440x900 screenshot of each project in scripts/shots/<key>.png, then run:
    python scripts/cards.py
Set CHROME to your Chrome/Edge path if it isn't found.
"""
import base64
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOTS = Path(os.getenv('SHOTS', HERE / 'shots'))
ICONS = Path(os.getenv('ICONS', HERE / 'icons'))
OUT = HERE.parent / 'assets' / 'projects'
CHROME = os.getenv('CHROME') or next((p for p in (
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    '/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if Path(p).exists()), 'chrome')

PROJECTS = [
    dict(key='genetix', title='Genetix',
         desc='Describe a website in plain English. Genetix writes the code, runs it in a cloud sandbox and shows a live preview you refine by chatting.',
         chips=['Next.js', 'tRPC', 'E2B']),
    dict(key='evidence', title='EvidenceAI',
         desc='Upload incident reports and crime-scene photos, then ask questions. Every answer is grounded in the case evidence.',
         chips=['Python', 'ChromaDB', 'Groq']),
    dict(key='casino', title='Card Casino',
         desc='Traditional Indian 52-card games like Dukki Bazaar, played live with friends. Private tables, voice chat, rankings and an Android app.',
         chips=['Next.js', 'Socket.IO', 'WebRTC']),
    dict(key='civicpulse', title='CivicPulse',
         desc='Citizens photograph a street problem and the city gets a prioritised work queue. I built the typed API client and the live API tests.',
         chips=['FastAPI', 'PostGIS', 'Next.js']),
]

STACK = [('Python', 'python'), ('TypeScript', 'typescript'), ('JavaScript', 'javascript'), ('C++', 'cplusplus'),
         ('React', 'react'), ('Next.js', 'nextdotjs'), ('Node.js', 'nodedotjs'), ('FastAPI', 'fastapi'),
         ('Tailwind CSS', 'tailwindcss'), ('PostgreSQL', 'postgresql'), ('MongoDB', 'mongodb'), ('LangChain', 'langchain')]

ACCENT = '#f0b58c'  # warm skin tone from the profile picture; everything else is black, white and grey
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=block" rel="stylesheet">'
BASE = f"""*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}
body{{font-family:Inter,'Segoe UI',sans-serif;-webkit-font-smoothing:antialiased}}
.card{{position:relative;overflow:hidden;border-radius:16px;color:#f6f8fa;
 background:radial-gradient(90% 120% at 100% 0%,rgba(255,255,255,.07),transparent 60%),linear-gradient(135deg,#0a0c10 0%,#11151b 60%,#1b2027 100%);
 box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}}
.card::after{{content:"";position:absolute;inset:0;pointer-events:none;
 background:linear-gradient(180deg,rgba(255,255,255,.06),transparent 40%),
 linear-gradient(115deg,transparent 30%,rgba(255,255,255,.07) 44%,rgba(255,255,255,.13) 47%,rgba(255,255,255,.07) 50%,transparent 64%)}}
.title{{font-weight:700;letter-spacing:-.035em;line-height:1}}
.title span{{color:{ACCENT};font-weight:400;margin-left:.2em;font-size:.7em;vertical-align:.12em}}
.desc{{color:#9198a1;line-height:1.55}}
.chips{{display:flex;gap:8px}}
.chip{{font-family:'JetBrains Mono',monospace;font-weight:500;color:#d1d7e0;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:999px}}
.browser{{position:absolute;border-radius:12px 12px 0 0;overflow:hidden;background:#0d1117;
 box-shadow:0 0 0 1px rgba(255,255,255,.14),0 30px 60px rgba(0,0,0,.55)}}
.bar{{height:22px;display:flex;align-items:center;gap:6px;padding-left:12px;background:#161b22}}
.bar i{{width:8px;height:8px;border-radius:50%;display:block;background:#3d444d}}
.browser img{{display:block;width:100%}}
"""


def page(body, css, w, h):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{BASE}{css}body{{width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>'


def b64(path):
    return 'data:image/png;base64,' + base64.b64encode(Path(path).read_bytes()).decode()


def card(p, mobile):
    chips = ''.join(f'<div class="chip">{c}</div>' for c in p['chips'])
    shot = b64(SHOTS / f"{p['key']}.png")
    browser = f'<div class="browser"><div class="bar"><i></i><i></i><i></i></div><img src="{shot}"></div>'
    text = (f'<div class="text"><div class="title">{p["title"]}<span>↗</span></div>'
            f'<div class="desc">{p["desc"]}</div><div class="chips">{chips}</div></div>')
    if not mobile:
        w, h = 810, 268
        css = """.card{width:810px;height:268px}.text{position:absolute;left:36px;top:0;bottom:0;width:340px;display:flex;flex-direction:column;justify-content:center}
.title{font-size:40px;margin-bottom:14px}.desc{font-size:15px;margin-bottom:20px}
.chip{font-size:12px;padding:5px 12px}.browser{left:404px;top:36px;width:376px}"""
    else:
        w, h = 400, 470
        css = """.card{width:400px;height:470px}.text{position:absolute;left:28px;top:32px;right:28px}
.title{font-size:34px;margin-bottom:12px}.desc{font-size:15px;margin-bottom:18px}
.chip{font-size:12px;padding:5px 11px}.browser{left:28px;right:28px;top:262px}"""
    return page(f'<div class="card">{text}{browser}</div>', css, w, h)


def stack(mobile):
    cols = 4 if mobile else 6
    w = 400 if mobile else 810
    rows = -(-len(STACK) // cols)
    h = rows * (88 if mobile else 84) + 32
    items = []
    for name, slug in STACK:
        svg = (ICONS / f'{slug}.svg').read_text(encoding='utf-8').replace('<svg ', '<svg fill="#e6edf3" ')
        items.append(f'<div class="it"><div class="ic">{svg}</div><div>{name}</div></div>')
    css = f""".card{{width:{w}px;height:{h}px;display:grid;grid-template-columns:repeat({cols},1fr);padding:16px 8px;align-content:center}}
.it{{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;height:{84 if mobile else 80}px;font-weight:500;font-size:{12 if mobile else 13}px;color:#9198a1}}
.ic svg{{width:{28 if mobile else 30}px;height:{28 if mobile else 30}px;display:block}}"""
    return page(f'<div class="card">{"".join(items)}</div>', css, w, h), w, h


def shoot(html, name, w, h):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html)
    target = OUT / f'{name}.png'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    '--default-background-color=00000000', f'--window-size={w},{h}', '--virtual-time-budget=6000',
                    f'--screenshot={target}', Path(f.name).as_uri()], check=True, capture_output=True, timeout=90)
    os.unlink(f.name)
    print(target.name)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for p in PROJECTS:
        shoot(card(p, False), p['key'], 810, 268)
        shoot(card(p, True), p['key'] + '-mobile', 400, 470)
    for mobile in (False, True):
        html, w, h = stack(mobile)
        shoot(html, 'tools-mobile' if mobile else 'tools', w, h)
