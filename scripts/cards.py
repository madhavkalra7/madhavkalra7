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
    dict(key='genetix', kicker='AI website builder', title='Genetix', accent='#f87171', glow='#dc2626', issue=1,
         desc='Describe a website in plain English. Genetix writes the code, runs it in a cloud sandbox and shows a live preview you refine by chatting.',
         chips=['Next.js', 'tRPC', 'E2B']),
    dict(key='evidence', kicker='Forensic RAG', title='EvidenceAI', accent='#facc15', glow='#b91c1c', issue=2,
         desc='Upload incident reports and crime-scene photos, then ask questions. Every answer is grounded in the case evidence.',
         chips=['Python', 'ChromaDB', 'Groq']),
    dict(key='casino', kicker='Real-time multiplayer', title='Card Casino', accent='#fb923c', glow='#ea580c', issue=3,
         desc='Traditional Indian 52-card games like Dukki Bazaar, played live with friends. Private tables, voice chat, rankings and an Android app.',
         chips=['Next.js', 'Socket.IO', 'WebRTC']),
    dict(key='civicpulse', kicker='Civic tech', title='CivicPulse', accent='#60a5fa', glow='#1d4ed8', issue=4,
         desc='Citizens photograph a street problem and the city gets a prioritised work queue. I built the typed API client and the live API tests.',
         chips=['FastAPI', 'PostGIS', 'Next.js']),
]

STACK = [('Python', 'python', '#3776AB'), ('TypeScript', 'typescript', '#3178C6'), ('JavaScript', 'javascript', '#F7DF1E'),
         ('C++', 'cplusplus', '#00599C'), ('React', 'react', '#61DAFB'), ('Next.js', 'nextdotjs', '#FFFFFF'),
         ('Node.js', 'nodedotjs', '#5FA04E'), ('FastAPI', 'fastapi', '#009688'), ('Tailwind CSS', 'tailwindcss', '#06B6D4'),
         ('PostgreSQL', 'postgresql', '#4169E1'), ('MongoDB', 'mongodb', '#47A248'), ('LangChain', 'langchain', '#1C9C8C')]

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800&family=JetBrains+Mono:wght@500;700&family=Anton&family=Bangers&display=block" rel="stylesheet">'
BASE = '''*{margin:0;box-sizing:border-box}html,body{background:transparent}
body{font-family:Inter,'Segoe UI',sans-serif;-webkit-font-smoothing:antialiased}
.card{position:relative;overflow:hidden;border-radius:16px;color:#f8fafc;
 background:radial-gradient(120% 140% at 100% 100%,var(--glow) 0%,transparent 55%),linear-gradient(115deg,#0b0507 0%,#1a070b 55%,#2a0a10 100%);
 box-shadow:inset 0 0 0 3px #000,inset 0 0 0 4px rgba(255,255,255,.14)}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,170,160,.16) 1.6px,transparent 1.8px);background-size:10px 10px;
 -webkit-mask-image:linear-gradient(100deg,transparent 35%,#000 75%)}
.kicker{display:inline-block;font-family:Bangers,'Comic Sans MS',cursive;letter-spacing:.06em;color:#111;background:#fde047;border:2px solid #000;box-shadow:3px 3px 0 #000;transform:rotate(-1.5deg)}
.kicker b{color:#dc2626;font-weight:400}
.title{font-family:Anton,Impact,sans-serif;font-weight:400;text-transform:uppercase;letter-spacing:.01em;line-height:1;text-shadow:3px 3px 0 #000}
.title span{color:var(--accent);font-weight:500;margin-left:.15em}
.desc{color:#cbd5e1;line-height:1.5}
.chips{display:flex;gap:10px}
.chip{font-family:'JetBrains Mono',monospace;font-weight:500;color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);
 background:color-mix(in srgb,var(--accent) 10%,transparent);border-radius:7px}
.browser{position:absolute;border-radius:10px 10px 0 0;overflow:hidden;background:#0b0507;border:3px solid #000;
 box-shadow:6px 6px 0 rgba(0,0,0,.6),0 30px 60px rgba(0,0,0,.5)}
.bar{height:22px;display:flex;align-items:center;gap:6px;padding-left:12px;background:#1f0b10}
.bar i{width:8px;height:8px;border-radius:50%;display:block}
.browser img{display:block;width:100%}
.spark{position:absolute;color:var(--accent);font-size:18px}
.burst{position:absolute;z-index:3;display:grid;place-items:center;font-family:Bangers,Impact,sans-serif;color:#dc2626;background:#facc15;-webkit-text-stroke:.6px #000;
 clip-path:polygon(50% 0,61% 22%,85% 8%,78% 34%,100% 40%,80% 56%,95% 80%,68% 74%,62% 100%,48% 80%,30% 98%,28% 74%,3% 82%,18% 58%,0 40%,22% 32%,14% 8%,38% 22%);transform:rotate(-10deg)}
'''


def page(body, css, w, h):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{BASE}{css}body{{width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>'


def b64(path):
    return 'data:image/png;base64,' + base64.b64encode(Path(path).read_bytes()).decode()


def card(p, mobile):
    chips = ''.join(f'<div class="chip">{c}</div>' for c in p['chips'])
    shot = b64(SHOTS / f"{p['key']}.png")
    browser = f'<div class="browser"><div class="bar"><i style="background:#f87171"></i><i style="background:#fbbf24"></i><i style="background:#4ade80"></i></div><img src="{shot}"></div>'
    text = (f'<div class="text"><div class="kicker"><b>ISSUE #{p["issue"]:02d}</b> · {p["kicker"].upper()}</div><div class="title">{p["title"]}<span>↗</span></div>'
            f'<div class="desc">{p["desc"]}</div><div class="chips">{chips}</div></div>')
    style = f'style="--accent:{p["accent"]};--glow:{p["glow"]}88"'
    sparks = '<div class="burst" style="left:346px;top:6px;width:66px;height:58px;font-size:19px">POW!</div>'
    if not mobile:
        w, h = 810, 268
        css = '''.card{width:810px;height:268px}.text{position:absolute;left:34px;top:36px;width:350px}
.kicker{font-size:15px;padding:3px 9px;margin-bottom:14px}.title{font-size:48px;margin-bottom:12px}.desc{font-size:15px;margin-bottom:18px}
.chip{font-size:13px;padding:6px 10px}.browser{left:402px;top:34px;width:378px}'''
    else:
        w, h = 400, 480
        css = '''.card{width:400px;height:480px}.text{position:absolute;left:26px;top:28px;right:26px}
.kicker{font-size:14px;padding:3px 8px;margin-bottom:12px}.title{font-size:40px;margin-bottom:10px}.desc{font-size:15px;margin-bottom:16px}
.chip{font-size:12px;padding:5px 9px}.browser{left:26px;right:26px;top:290px}'''
        sparks = '<div class="burst" style="right:14px;top:268px;width:64px;height:56px;font-size:17px">POW!</div>'
    return page(f'<div class="card" {style}><div class="dots"></div>{sparks}{text}{browser}</div>', css, w, h)


def stack(mobile):
    cols = 4 if mobile else 6
    w = 400 if mobile else 810
    rows = -(-len(STACK) // cols)
    h = rows * (92 if mobile else 86) + 24
    items = []
    for name, slug, color in STACK:
        svg = (ICONS / f'{slug}.svg').read_text(encoding='utf-8').replace('<svg ', f'<svg fill="{color}" ')
        items.append(f'<div class="it"><div class="ic">{svg}</div><div>{name}</div></div>')
    css = f'''.card{{width:{w}px;height:{h}px;--glow:#b91c1c66;display:grid;grid-template-columns:repeat({cols},1fr);padding:12px 8px;align-content:center}}
.it{{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;height:{86 if mobile else 80}px;font-weight:600;font-size:{12 if mobile else 14}px;color:#e2e8f0}}
.ic svg{{width:{30 if mobile else 34}px;height:{30 if mobile else 34}px;display:block}}'''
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
        shoot(card(p, True), p['key'] + '-mobile', 400, 480)
    for mobile in (False, True):
        html, w, h = stack(mobile)
        shoot(html, 'tools-mobile' if mobile else 'tools', w, h)
