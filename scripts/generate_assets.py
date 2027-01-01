"""Regenerate every local asset. Usage: python scripts/generate_assets.py"""
import json
import math
import random
import re
from pathlib import Path

import generate_gifs
from common import (ASSETS, BG, BLUE, CYAN, MONO, MUTED, PINK, PURPLE, ROOT, TEXT, glass, pulse, save, svg, text)

PAL = [PURPLE, BLUE, CYAN, PINK]
VENDOR = Path(__file__).resolve().parent / "vendor"


# ---------------------------------------------------------------- primitives
def network(seed, w, h, n=60, dist=170, animate=True, opacity=.5):
    r = random.Random(seed)
    pts = [(round(r.uniform(0, w)), round(r.uniform(0, h))) for _ in range(n)]
    o = [f'<g opacity="{opacity}">']
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if math.dist(a, b) < dist:
                o.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{PAL[i % 3]}" stroke-width=".8" opacity=".55"/>')
    for i, (x, y) in enumerate(pts):
        an = pulse(2 + i % 4, i % 5 * .4) if animate and i % 3 == 0 else ""
        o.append(f'<circle cx="{x}" cy="{y}" r="{1.5 + i % 3}" fill="{PAL[i % 4]}">{an}</circle>')
    return "".join(o) + "</g>"


def dust(seed, w, h, n=220, amp=60, base=.72):
    """A flowing particle wave like the one in the reference design."""
    r = random.Random(seed)
    o = []
    for i in range(n):
        x = r.uniform(0, w)
        y = h * base + amp * math.sin(x / w * 7 + seed) + r.gauss(0, amp * .35) - x / w * h * .25
        an = pulse(2 + i % 5, i % 7 * .3, .15, .9) if i % 9 == 0 else ""
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(.6, 2.3):.1f}" fill="{PAL[i % 4]}" opacity=".7">{an}</circle>')
    return "".join(o)


def backdrop(w, h, seed=1, r=18, net=30):
    return (f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#bg)"/>'
            f'<circle cx="{w * .15}" cy="{h * .2}" r="{h * .7}" fill="url(#halo)" opacity=".5"/>'
            f'<circle cx="{w * .88}" cy="{h * .8}" r="{h * .7}" fill="url(#halo2)" opacity=".6"/>'
            + network(seed, w, h, net, min(w, h) * .38, True, .28))


def chart(kind, x, y, w, h, seed=0):
    """Small technical illustration inside a box."""
    r = random.Random(seed)
    o = []
    if kind == "hist":
        for i in range(12):
            v = math.exp(-((i - 5.5) / 3) ** 2) * h * .9
            o.append(f'<rect x="{x + i * w / 12:.1f}" y="{y + h - v:.1f}" width="{w / 12 - 3:.1f}" height="{v:.1f}" rx="2" fill="{PAL[i % 3]}" opacity=".8"/>')
    elif kind == "bell":
        pts = " ".join(f"{x + i * w / 60:.1f},{y + h - math.exp(-((i - 30) / 11) ** 2) * h * .92:.1f}" for i in range(61))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2.5"/>')
        for f in (.2, .8):
            o.append(f'<line x1="{x + w * f}" y1="{y}" x2="{x + w * f}" y2="{y + h}" stroke="{PINK}" stroke-dasharray="4 4"/>')
    elif kind == "scatter":
        for i in range(36):
            u = r.random()
            o.append(f'<circle cx="{x + u * w:.1f}" cy="{y + h - max(.03, min(.97, u * .8 + r.gauss(.08, .08))) * h:.1f}" r="3" fill="{PAL[i % 3]}"/>')
        o.append(f'<line x1="{x}" y1="{y + h * .92}" x2="{x + w}" y2="{y + h * .1}" stroke="{PINK}" stroke-width="2"/>')
    elif kind == "cluster":
        for k, (cx, cy) in enumerate(((.2, .35), (.55, .72), (.82, .3))):
            o.append(f'<circle cx="{x + cx * w}" cy="{y + cy * h}" r="{h * .27}" fill="{PAL[k]}" opacity=".13"/>')
            for _ in range(13):
                o.append(f'<circle cx="{x + cx * w + r.gauss(0, w * .045):.1f}" cy="{y + cy * h + r.gauss(0, h * .09):.1f}" r="3" fill="{PAL[k]}"/>')
    elif kind in ("net", "deep"):
        layers = [3, 5, 2] if kind == "net" else [3, 5, 5, 5, 2]
        pos = [[(x + 8 + i * (w - 16) / (len(layers) - 1), y + h / 2 + (j - (n - 1) / 2) * h / 5.2) for j in range(n)] for i, n in enumerate(layers)]
        for i in range(len(layers) - 1):
            for a in pos[i]:
                for b in pos[i + 1]:
                    o.append(f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="{BLUE}" opacity=".3"/>')
        for i, layer in enumerate(pos):
            for a in layer:
                o.append(f'<circle cx="{a[0]:.0f}" cy="{a[1]:.0f}" r="5" fill="{PAL[i % 4]}">{pulse(2, i * .35, .4)}</circle>')
    elif kind == "grid":
        for i in range(5):
            for j in range(9):
                o.append(f'<rect x="{x + j * w / 9:.1f}" y="{y + i * h / 5:.1f}" width="{w / 9 - 3:.1f}" height="{h / 5 - 3:.1f}" rx="3" fill="{PAL[(i + j) % 3]}" opacity="{.2 + r.random() * .7:.2f}"/>')
    elif kind == "line":
        v, pts = .3, []
        for i in range(30):
            v = max(.05, min(.95, v + r.gauss(.018, .08)))
            pts.append(f"{x + i * w / 29:.1f},{y + h - v * h:.1f}")
        o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-dasharray="900" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" values="0;0;900;0" keyTimes="0;0.6;0.601;1" dur="6s" repeatCount="indefinite"/></polyline>')
    elif kind == "roc":
        o.append(f'<path d="M{x} {y + h}C{x + w * .05} {y + h * .15} {x + w * .35} {y + h * .05} {x + w} {y}" fill="none" stroke="{CYAN}" stroke-width="3"/>')
        o.append(f'<line x1="{x}" y1="{y + h}" x2="{x + w}" y2="{y}" stroke="{MUTED}" stroke-dasharray="5 5"/>')
    elif kind == "bars":
        for i, v in enumerate((.9, .7, .52, .38, .24)):
            o.append(f'<rect x="{x}" y="{y + i * h / 5:.1f}" width="{w * v:.1f}" height="{h / 5 - 5:.1f}" rx="4" fill="{PAL[i % 3]}" opacity=".85"/>')
    elif kind == "image":
        o.append(f'<rect x="{x + w * .28}" y="{y}" width="{w * .44}" height="{h}" rx="8" fill="none" stroke="{MUTED}" opacity=".5"/>')
        o.append(f'<path d="M{x + w * .5} {y + h * .1}C{x + w * .72} {y + h * .3} {x + w * .66} {y + h * .75} {x + w * .5} {y + h * .9}C{x + w * .34} {y + h * .75} {x + w * .28} {y + h * .3} {x + w * .5} {y + h * .1}Z" fill="{PURPLE}" opacity=".35" stroke="{CYAN}" stroke-width="2"/>')
        o.append(f'<rect x="{x + w * .34}" y="{y + h * .05}" width="{w * .32}" height="{h * .9}" fill="none" stroke="{PINK}" stroke-width="2" stroke-dasharray="14 8">{pulse(2.4)}</rect>')
    elif kind == "face":
        cx, cy = x + w / 2, y + h / 2
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{h * .38}" ry="{h * .48}" fill="none" stroke="{CYAN}" stroke-width="2"/>')
        pts = [(-.16, -.12), (.16, -.12), (0, .05), (-.14, .22), (0, .27), (.14, .22), (-.3, 0), (.3, 0)]
        for a, b in ((0, 1), (0, 2), (1, 2), (2, 4), (3, 4), (4, 5), (6, 0), (1, 7), (6, 3), (7, 5)):
            o.append(f'<line x1="{cx + pts[a][0] * h}" y1="{cy + pts[a][1] * h}" x2="{cx + pts[b][0] * h}" y2="{cy + pts[b][1] * h}" stroke="{PURPLE}" opacity=".8"/>')
        for i, (a, b) in enumerate(pts):
            o.append(f'<circle cx="{cx + a * h}" cy="{cy + b * h}" r="4" fill="{PINK}">{pulse(2, i * .2)}</circle>')
    elif kind == "reco":
        for i in range(5):
            cx = x + i * w / 5
            o.append(f'<rect x="{cx + 4}" y="{y + (8 if i != 2 else 0)}" width="{w / 5 - 8}" height="{h - (16 if i != 2 else 0)}" rx="8" fill="{PAL[i % 4]}" opacity="{.75 if i == 2 else .3}" stroke="{PAL[i % 4]}"/>')
        o.append(f'<path d="M{x + w * .47} {y + h * .34}l{w * .09} {h * .16}l{-w * .09} {h * .16}Z" fill="{TEXT}"/>')
    elif kind == "text":
        for i in range(5):
            cx = x
            while cx < x + w - 30:
                ww = r.randint(18, 52)
                hot = r.random() < .2
                o.append(f'<rect x="{cx}" y="{y + i * h / 5:.1f}" width="{min(ww, x + w - cx)}" height="{h / 5 - 8:.1f}" rx="4" fill="{PINK if hot else BLUE}" opacity="{.9 if hot else .35}"/>')
                cx += ww + 7
    return "".join(o)


# ---------------------------------------------------------------- backgrounds
def backgrounds():
    W, H = 1200, 500

    def mk(name, body, title):
        save(f"backgrounds/{name}.svg", svg(W, H, f'<rect width="{W}" height="{H}" fill="url(#bg)"/>' + body, title))

    mk("neural-network", network(2, W, H, 90, 160, True, .75), "Neural network background")
    mk("purple-particles", dust(3, W, H, 700, 90, .65), "Purple particle wave")
    s = "".join(f'<path d="M0 {40 + i * 38}C300 {i * 38 - 40} 600 {i * 38 + 140} 1200 {40 + i * 38}" fill="none" stroke="{PAL[i % 3]}" stroke-width="1.6" stroke-dasharray="{8 + i % 3 * 6} 22" opacity=".6"><animate attributeName="stroke-dashoffset" from="0" to="{-(30 + i % 3 * 6) * 10}" dur="{8 + i % 4}s" repeatCount="indefinite"/></path>' for i in range(12))
    mk("data-streams", s, "Animated data streams")
    r, s = random.Random(5), ""
    for i in range(55):
        x, y = r.randrange(0, 1200, 40), r.randrange(0, 500, 40)
        a, b = r.choice((-160, -80, 80, 160)), r.choice((-80, -40, 40, 80))
        s += f'<path d="M{x} {y}h{a}l40 {b}h40" fill="none" stroke="{PAL[i % 3]}" opacity=".45"/><circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{PAL[i % 3]}">{pulse(3, i % 6 * .4) if i % 4 == 0 else ""}</circle>'
    mk("circuit-board", s, "Digital circuit pattern")
    s = "".join(f'<path d="M{100 + i * 70} {90 + i % 3 * 90}l110 -60l90 100l-130 80Z" fill="{PAL[i % 4]}" fill-opacity=".06" stroke="{PAL[i % 4]}" stroke-opacity=".45"><animateTransform attributeName="transform" type="translate" values="0 0;0 {12 if i % 2 else -12};0 0" dur="{6 + i % 4}s" repeatCount="indefinite"/></path>' for i in range(14))
    mk("abstract-tech", s, "Abstract technology shapes")
    mk("aurora-gradient", "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="url(#{g})"><animate attributeName="cx" values="{x};{x + d};{x}" dur="14s" repeatCount="indefinite"/></circle>' for x, y, r_, g, d in ((200, 120, 380, "halo", 160), (900, 380, 420, "halo2", -180), (620, 60, 300, "halo", 90), (1100, 80, 260, "halo", -80))), "Blue purple aurora")
    mk("ml-scatter", chart("scatter", 90, 60, 460, 380, 11) + chart("cluster", 660, 60, 460, 380, 12), "Machine learning scatter and clusters")
    s = "".join(f'<line x1="600" y1="170" x2="{x}" y2="500" stroke="url(#neon)" opacity=".5"/>' for x in range(-600, 1801, 100))
    s += "".join(f'<line x1="0" y1="{170 + (i / 12) ** 2 * 330:.0f}" x2="1200" y2="{170 + (i / 12) ** 2 * 330:.0f}" stroke="{CYAN}" opacity=".35"/>' for i in range(13))
    mk("holographic-grid", s + '<circle cx="600" cy="170" r="240" fill="url(#halo)"/>', "Holographic perspective grid")
    s = "".join(f'<circle cx="{i * 30 + 15}" cy="{250 + j * 26 + 55 * math.sin(i / 4 + j / 3):.0f}" r="{1 + (j % 4) * .5}" fill="{PAL[(i // 10) % 3]}" opacity=".65"/>' for i in range(40) for j in range(-5, 6))
    mk("wave-dots", s, "Dotted wave surface")
    mk("constellation", dust(8, W, H, 250, 200, .65) + network(9, W, H, 35, 210, True, .6), "Data constellation")


# ---------------------------------------------------------------- banners
def hero():
    W, H = 1200, 640
    b = [backdrop(W, H, 21, 22, 45), dust(4, W, H, 420, 55, .93)]
    b.append(network(30, 220, 240, 20, 90, True, .8).replace("<g ", '<g transform="translate(975 20)" ', 1))
    # nav bar
    b.append(text(44, 57, "ROHIT / DATA", 26, TEXT, 800))
    b.append(glass(520, 24, 640, 52, 12))
    for i, (s, x) in enumerate((("Portfolio", 560), ("Projects", 690), ("Skills", 815), ("Analytics", 915), ("Connect", 1050))):
        b.append(text(x, 57, s, 17, TEXT if i == 0 else MUTED, 600))
    b.append(f'<rect x="560" y="68" width="72" height="3" rx="2" fill="{PINK}">{pulse(2.5)}</rect>')
    # sidebar
    b.append(glass(34, 116, 230, 120))
    b.append(text(54, 150, "CURRENT MODE", 17, TEXT, 700) + text(54, 184, "Learning + building", 17, CYAN, 600) + text(54, 212, "Data Science · ML", 15, MUTED))
    b.append(glass(34, 254, 230, 224))
    b.append(text(54, 288, "CORE SKILLS", 17, TEXT, 700))
    for i, s in enumerate(("Python", "SQL", "Pandas", "NumPy", "sklearn", "TensorFlow", "OpenCV", "Plotly")):
        x, y = 54 + (i % 2) * 100, 304 + (i // 2) * 40
        b.append(f'<rect x="{x}" y="{y}" width="92" height="30" rx="8" fill="{PAL[i % 3]}" fill-opacity=".18" stroke="{PAL[i % 3]}" stroke-opacity=".7"/>' + text(x + 46, y + 20, s, 13, TEXT, 600, "middle"))
    b.append(glass(34, 496, 230, 110))
    b.append(text(54, 530, "CONNECT", 17, TEXT, 700) + text(54, 562, "github.com/", 15, MUTED, 400, font=MONO) + text(54, 586, "rohit-profile", 17, CYAN, 700, font=MONO))
    # identity
    b.append(f'<circle cx="356" cy="178" r="80" fill="url(#halo)"/><circle cx="356" cy="178" r="56" fill="#111743" stroke="url(#edge)" stroke-width="4"/>')
    b.append(f'<circle cx="356" cy="178" r="66" fill="none" stroke="{CYAN}" stroke-width="2" stroke-dasharray="60 40 20 40"><animateTransform attributeName="transform" type="rotate" from="0 356 178" to="360 356 178" dur="12s" repeatCount="indefinite"/></circle>')
    b.append(text(356, 193, "RK", 42, TEXT, 800, "middle"))
    b.append(text(446, 160, "ROHIT KUMAR", 46, TEXT, 800) + text(824, 160, "//", 46, PINK, 300))
    b.append(text(446, 200, "ASPIRING DATA SCIENTIST & ML ENTHUSIAST", 23, CYAN, 700))
    b.append(text(446, 234, "Turning raw data into insight, models and clear stories.", 19, MUTED))
    # project cards
    cards = [("LAPTOP PRICE", "PREDICTION", "reg", "scatter", "Regression on laptop", "specifications.", "Python · Gradient Boosting"),
             ("PLANT DISEASE", "DETECTION", "cv", "image", "Leaf image classifier", "using a CNN.", "TensorFlow · CNN"),
             ("SALES ANALYTICS", "DASHBOARD", "bi", "hist", "KPIs, trends and", "interactive charts.", "EDA · Plotly")]
    for i, (t1, t2, _, kind, d1, d2, stack) in enumerate(cards):
        x = 292 + i * 298
        b.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="{5 + i}s" repeatCount="indefinite"/>')
        b.append(glass(x, 276, 280, 330))
        b.append(f'<rect x="{x + 14}" y="290" width="252" height="138" rx="10" fill="#080c22" stroke="{PAL[i]}" stroke-opacity=".6"/>' + chart(kind, x + 34, 304, 212, 110, i + 2))
        b.append(text(x + 20, 462, t1, 20, TEXT, 800) + text(x + 20, 488, t2, 20, TEXT, 800))
        b.append(text(x + 20, 520, d1, 16, MUTED) + text(x + 20, 542, d2, 16, MUTED))
        b.append(text(x + 20, 572, "Tech stack:", 14, TEXT, 700) + text(x + 20, 592, stack, 15, CYAN) + "</g>")
    save("banners/hero-banner.svg", svg(W, H, "".join(b), "Rohit Kumar, aspiring data scientist and machine learning enthusiast. Portfolio dashboard."))


def banners():
    hero()
    b = backdrop(1200, 180, 40) + dust(6, 1200, 180, 200, 25, .85)
    b += text(600, 82, "WELCOME TO MY DATA LAB", 44, "url(#neon)", 800, "middle") + text(600, 124, "collect  ·  clean  ·  explore  ·  model  ·  explain", 22, MUTED, 400, "middle", MONO)
    save("banners/welcome-banner.svg", svg(1200, 180, b, "Welcome to my data lab"))
    b = backdrop(1200, 240, 41) + dust(7, 1200, 240, 420, 20, 1.0)
    b += text(600, 100, "Curious about data. Honest about results.", 34, TEXT, 800, "middle") + text(600, 142, "Thanks for visiting. Let's learn, build and turn data into impact.", 20, CYAN, 400, "middle")
    b += f'<path d="M80 200C330 150 450 236 600 200S900 160 1120 196" fill="none" stroke="url(#neon)" stroke-width="3" stroke-dasharray="120 30"><animate attributeName="stroke-dashoffset" from="0" to="-300" dur="5s" repeatCount="indefinite"/></path>'
    save("banners/footer.svg", svg(1200, 240, b, "Curious about data, honest about results. Thanks for visiting."))


def typing():
    lines = ["Data Science  |  Machine Learning", "Python  |  SQL  |  Deep Learning", "Turning data into insights"]
    W, b, n = 900, [], len(lines)
    T = 12
    for i, s in enumerate(lines):
        cw = len(s) * 15.6
        x = (W - cw) / 2
        s0, s1, s2, s3 = i / n, (i + .45) / n, (i + .85) / n, (i + .98) / n
        if i == 0:
            times, vals = f"0;{s1:.3f};{s2:.3f};{s3:.3f};1", f"0;{cw};{cw};0;0"
        else:
            times, vals = f"0;{s0:.3f};{s1:.3f};{s2:.3f};{s3:.3f};1", f"0;0;{cw};{cw};0;0"
        b.append(f'<clipPath id="c{i}"><rect x="{x}" y="0" height="60" width="{cw if i == 0 else 0}"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" keyTimes="{times}" values="{vals}"/></rect></clipPath>')
        b.append(f'<g clip-path="url(#c{i})">{text(x, 39, s, 26, CYAN, 700, font=MONO, extra=f"textLength={chr(34)}{cw}{chr(34)} xml:space={chr(34)}preserve{chr(34)}")}</g>')
    body = f'<rect x="2" y="2" width="896" height="56" rx="28" fill="{BG}" stroke="url(#edge)" stroke-width="1.5"/>' + "".join(b)
    save("animations/typing-intro.svg", svg(W, 60, body, "Data Science, Machine Learning, Python, SQL, Deep Learning. Turning data into insights."))


# ---------------------------------------------------------------- headers, dividers, decorations
SECTIONS = [("about", "ABOUT ME"), ("tech-stack", "DATA SCIENCE TECH STACK"), ("specializations", "SPECIALIZATIONS"),
            ("projects", "FEATURED PROJECTS"), ("workflow", "DATA SCIENCE WORKFLOW"), ("concepts", "HOW I THINK ABOUT MODELS"),
            ("motion", "THE LAB IN MOTION"), ("analytics", "GITHUB ANALYTICS"), ("learning", "CURRENT LEARNING"), ("connect", "CONNECT WITH ME")]


def headers():
    for i, (slug, title) in enumerate(SECTIONS):
        b = f'<rect width="1200" height="84" rx="14" fill="url(#bg)"/>' + network(50 + i, 1200, 84, 40, 80, False, .25)
        b += glass(8, 8, 1184, 68, 12) + f'<rect x="28" y="22" width="6" height="40" rx="3" fill="url(#edge)">{pulse(2)}</rect>'
        b += text(54, 54, title, 32, TEXT, 800, extra='letter-spacing="2"') + text(1166, 52, f"{i + 1:02d} / {len(SECTIONS)}", 20, CYAN, 600, "end", MONO)
        save(f"decorations/header-{slug}.svg", svg(1200, 84, b, title))


def dividers():
    def mk(name, body, title):
        save(f"dividers/{name}.svg", svg(1200, 36, body, title))

    mk("neon-divider", f'<rect x="0" y="17" width="1200" height="2" fill="url(#neon)" opacity=".7"/><rect y="15" width="160" height="6" rx="3" fill="url(#neon)"><animate attributeName="x" values="-160;1200" dur="4s" repeatCount="indefinite"/></rect>', "Neon divider")
    mk("pulse-divider", '<path d="M0 18H460l20-12l24 24l24-30l24 26l18-8H1200" fill="none" stroke="url(#neon)" stroke-width="2.5" stroke-dasharray="1400"><animate attributeName="stroke-dashoffset" values="1400;0;0" dur="4s" repeatCount="indefinite"/></path>', "Signal pulse divider")
    mk("dot-divider", "".join(f'<circle cx="{20 + i * 29}" cy="18" r="3.5" fill="{PAL[i % 4]}">{pulse(2, round(i * .06, 2), .15)}</circle>' for i in range(41)), "Dotted divider")
    mk("node-divider", '<line x1="0" y1="18" x2="1200" y2="18" stroke="url(#neon)" opacity=".5"/>' + "".join(f'<circle cx="{150 * i}" cy="18" r="7" fill="{BG}" stroke="{PAL[i % 3]}" stroke-width="2.5">{pulse(3, i * .3, .4)}</circle>' for i in range(1, 8)), "Network node divider")
    mk("gradient-separator", '<path d="M0 18Q600 -2 1200 18Q600 38 0 18Z" fill="url(#neon)" opacity=".75"/>', "Gradient separator")


def decorations():
    def mk(name, w, h, body, title):
        save(f"decorations/{name}.svg", svg(w, h, f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>' + body, title))

    mk("network-pattern", 600, 200, network(70, 600, 200, 45, 100, True, .9), "Network pattern")
    mk("profile-orbit", 260, 260, '<circle cx="130" cy="130" r="80" fill="url(#halo)"/>' + "".join(f'<ellipse cx="130" cy="130" rx="105" ry="40" fill="none" stroke="{PAL[i]}" stroke-width="2"><animateTransform attributeName="transform" type="rotate" from="{i * 60} 130 130" to="{i * 60 + 360} 130 130" dur="{14 + i * 4}s" repeatCount="indefinite"/></ellipse>' for i in range(3)) + text(130, 145, "RK", 40, TEXT, 800, "middle"), "Animated profile orbit")
    mk("dashboard-illustration", 600, 300, glass(16, 16, 180, 126) + chart("hist", 32, 36, 148, 90) + glass(210, 16, 180, 126) + chart("line", 226, 36, 148, 90, 4) + glass(404, 16, 180, 126) + chart("cluster", 420, 36, 148, 90, 5) + glass(16, 158, 374, 126) + chart("grid", 32, 174, 342, 98, 6) + glass(404, 158, 180, 126) + chart("roc", 424, 176, 140, 90), "Data dashboard illustration")
    mk("terminal", 600, 190, glass(10, 10, 580, 170) + "".join(f'<circle cx="{32 + i * 18}" cy="32" r="5" fill="{c}"/>' for i, c in enumerate((PINK, PURPLE, CYAN))) + text(30, 76, "$ whoami", 19, CYAN, font=MONO) + text(30, 104, "rohit_kumar — aspiring data scientist", 18, TEXT, font=MONO) + text(30, 140, "$ cat focus.txt", 19, CYAN, font=MONO) + text(30, 166, "EDA · ML · deep learning · deployment", 18, TEXT, font=MONO), "Terminal card: Rohit Kumar, aspiring data scientist")
    mk("insight-quote", 1200, 120, network(71, 1200, 120, 50, 100, False, .25) + text(600, 55, "A model is only as trustworthy as the way it was validated.", 28, TEXT, 700, "middle") + text(600, 92, "working principle", 17, CYAN, 400, "middle", MONO), "A model is only as trustworthy as the way it was validated.")


def nav():
    for i, s in enumerate(("Projects", "Skills", "Workflow", "Analytics", "Connect", "GitHub")):
        b = f'<rect x="2" y="2" width="166" height="44" rx="22" fill="{BG}" stroke="url(#edge)" stroke-width="2"/><circle cx="28" cy="24" r="5" fill="{PAL[i % 4]}">{pulse(2, i * .3)}</circle>'
        save(f"decorations/nav-{s.lower()}.svg", svg(170, 48, b + text(94, 30, s, 18, TEXT, 700, "middle"), s))


# ---------------------------------------------------------------- icons
def icons():
    paths = json.loads((VENDOR / "simple_icons.json").read_text())
    have = [("python", "Python", 0), ("sql", "SQL", 0), ("pandas", "Pandas", 0), ("numpy", "NumPy", 0), ("matplotlib", "Matplotlib", 0),
            ("seaborn", "Seaborn", 0), ("plotly", "Plotly", 0), ("scikitlearn", "Scikit-learn", 0), ("tensorflow", "TensorFlow", 0),
            ("keras", "Keras", 0), ("opencv", "OpenCV", 0), ("jupyter", "Jupyter", 0), ("git", "Git", 0), ("github", "GitHub", 0), ("docker", "Docker", 1),
            ("pytorch", "PyTorch", 1), ("mysql", "MySQL", 1), ("postgresql", "PostgreSQL", 1), ("mongodb", "MongoDB", 1)]
    for i, (slug, label, learning) in enumerate(have):
        col = [CYAN, PURPLE, BLUE, PINK][i % 4]
        if slug in ("matplotlib", "seaborn"):
            raw = (VENDOR / f"{slug}.svg").read_text()
            vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
            inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", raw, flags=re.S)
            mark = f'<circle cx="60" cy="52" r="36" fill="#e9edff"/><svg x="30" y="22" width="60" height="60" viewBox="{vb}">{inner}</svg>'
        elif slug == "sql":
            mark = f'<g fill="none" stroke="{col}" stroke-width="5"><ellipse cx="60" cy="30" rx="28" ry="10"/><path d="M32 30v44c0 14 56 14 56 0V30M32 45c0 14 56 14 56 0M32 60c0 14 56 14 56 0"/></g>'
        else:
            mark = f'<path transform="translate(30 22) scale(2.5)" fill="{col}" d="{paths[slug]}"/>'
        b = glass(3, 3, 114, 134, 18) + f'<circle cx="60" cy="52" r="46" fill="url(#halo)" opacity=".6"/>' + mark
        b += text(60, 109, label, 15, TEXT, 700, "middle") + text(60, 127, "learning" if learning else "toolkit", 11, PINK if learning else MUTED, 400, "middle")
        save(f"icons/{slug}.svg", svg(120, 140, b, f"{label} ({'learning interest' if learning else 'in toolkit'})"))


# ---------------------------------------------------------------- specialization + concept illustrations
SPECS = [("eda", "Exploratory Analysis", "hist", "Distributions & patterns"), ("statistics", "Statistical Analysis", "bell", "Tests & uncertainty"),
         ("feature-engineering", "Feature Engineering", "grid", "Encode, scale, create"), ("supervised", "Supervised Learning", "scatter", "Regression & classes"),
         ("unsupervised", "Unsupervised Learning", "cluster", "Clusters & structure"), ("deep-learning", "Deep Learning", "deep", "CNNs & neural nets"),
         ("nlp", "Language Processing", "text", "Exploring text data"), ("computer-vision", "Computer Vision", "image", "Learning from images"),
         ("predictive", "Predictive Modeling", "line", "Forecast & estimate"), ("evaluation", "Model Evaluation", "roc", "Honest metrics"),
         ("storytelling", "Data Storytelling", "bars", "Findings to decisions"), ("deployment", "Model Deployment", "net", "Apps & APIs (learning)")]


def specializations():
    for i, (slug, title, kind, sub) in enumerate(SPECS):
        b = f'<rect width="400" height="260" rx="20" fill="url(#bg)"/>' + glass(6, 6, 388, 248, 18) + chart(kind, 40, 30, 320, 130, 20 + i)
        b += text(26, 204, title, 28, TEXT, 800) + text(26, 235, sub, 20, CYAN)
        save(f"illustrations/spec-{slug}.svg", svg(400, 260, b, f"{title}: {sub}"))


def node(x, y, w, h, title, sub="", col=BLUE, size=20):
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="1.8"/>'
    if sub:
        return o + text(x + w / 2, y + h / 2 - 4, title, size, TEXT, 700, "middle") + text(x + w / 2, y + h / 2 + 20, sub, 15, MUTED, 400, "middle")
    return o + text(x + w / 2, y + h / 2 + size * .35, title, size, TEXT, 700, "middle")


def arrow(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1)
    head = " ".join(f"{x2 - 10 * math.cos(a + d):.1f},{y2 - 10 * math.sin(a + d):.1f}" for d in (-.5, .5))
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{CYAN}" stroke-width="2" stroke-dasharray="6 5"><animate attributeName="stroke-dashoffset" from="22" to="0" dur="1s" repeatCount="indefinite"/></line>'
            f'<polygon points="{x2},{y2} {head}" fill="{CYAN}"/>')


def diagram(name, h, title, body):
    b = f'<rect width="1200" height="{h}" rx="20" fill="url(#bg)"/>' + network(len(name), 1200, h, 35, 120, False, .15) + text(34, 48, title, 28, TEXT, 800)
    save(f"illustrations/diagram-{name}.svg", svg(1200, h, b + body, title))


def concepts():
    flow = [("Data Collection", "sources, schemas"), ("Data Cleaning", "types, duplicates"), ("Exploratory Analysis", "shape, relationships"), ("Feature Engineering", "encode, create"),
            ("Model Development", "baseline first"), ("Model Evaluation", "held-out data"), ("Deployment", "app or API"), ("Monitoring", "drift, errors")]
    b = ""
    for i, (t, s) in enumerate(flow):
        row, col = i // 4, i % 4 if i < 4 else 3 - i % 4
        x, y = 40 + col * 290, 90 + row * 160
        b += node(x, y, 250, 90, t, s, PAL[i % 4], 21)
        if i < 3:
            b += arrow(x + 250, y + 45, x + 290, y + 45)
        elif i == 3:
            b += arrow(x + 125, y + 90, x + 125, y + 160)
        elif i < 7:
            b += arrow(x, y + 45, x - 40, y + 45)
    diagram("workflow", 370, "End-to-end workflow", b)

    b = node(40, 100, 210, 90, "Raw data", "train + test", PURPLE) + arrow(250, 145, 300, 145) + node(300, 100, 210, 90, "Split first", "avoid leakage", PINK) + arrow(510, 145, 560, 145)
    b += node(560, 100, 250, 90, "Fit on train only", "imputer · scaler · encoder", BLUE, 19) + arrow(810, 145, 860, 145) + node(860, 100, 300, 90, "Transform both", "same fitted pipeline", CYAN)
    diagram("preprocessing", 230, "Preprocessing without data leakage", b)

    b = node(40, 80, 350, 100, "Missing values", "why are they missing?", PURPLE) + node(40, 200, 350, 100, "Options", "drop · median/mode · KNN · flag", BLUE)
    b += arrow(215, 180, 215, 200)
    b += node(430, 80, 350, 100, "Outliers", "error or real extreme?", PINK) + node(430, 200, 350, 100, "Options", "fix · cap · transform · keep", BLUE) + arrow(605, 180, 605, 200)
    q1, q3 = 920, 1040
    b += f'<line x1="850" y1="180" x2="1100" y2="180" stroke="{MUTED}" stroke-width="2"/><rect x="{q1}" y="140" width="{q3 - q1}" height="80" fill="{PURPLE}" fill-opacity=".35" stroke="{CYAN}" stroke-width="2"/><line x1="975" y1="140" x2="975" y2="220" stroke="{TEXT}" stroke-width="3"/>'
    b += f'<circle cx="1140" cy="180" r="7" fill="{PINK}">{pulse(1.6)}</circle>' + text(980, 260, "IQR rule: beyond 1.5 × IQR", 18, MUTED, 400, "middle")
    diagram("missing-outliers", 330, "Missing values and outliers", b)

    b = ""
    for i, (t, s) in enumerate((("State H0 and H1", "before looking"), ("Choose α and test", "t-test, chi-square, ANOVA"), ("Check assumptions", "independence, shape"), ("p-value + effect size", "with an interval"), ("Decide", "reject or fail to reject"))):
        b += node(30 + i * 234, 90, 204, 100, t, s, PAL[i % 4], 17) + (arrow(234 + i * 234, 140, 264 + i * 234, 140) if i < 4 else "")
    diagram("hypothesis-testing", 230, "Statistical hypothesis testing", b)

    b = node(40, 90, 340, 100, "Filter", "correlation, mutual information", PURPLE) + node(430, 90, 340, 100, "Wrapper", "recursive elimination", BLUE) + node(820, 90, 340, 100, "Embedded", "L1 penalty, tree importance", CYAN)
    b += "".join(arrow(x, 190, 600, 250) for x in (210, 600, 990)) + node(400, 250, 400, 70, "Validate inside each CV fold", "", PINK)
    diagram("feature-selection", 345, "Feature selection", b)

    b = ""
    for k in range(5):
        y = 80 + k * 46
        b += text(40, y + 25, f"Fold {k + 1}", 18, MUTED, 600)
        for j in range(5):
            b += node(140 + j * 204, y, 192, 36, "validate" if j == k else "train", "", PINK if j == k else BLUE, 17)
    b += text(600, 340, "score = mean ± standard deviation across folds; the test set stays untouched", 19, CYAN, 400, "middle")
    diagram("cross-validation", 365, "5-fold cross-validation", b)

    b = ""
    for off, label, rnd in ((40, "Grid search: every combination", False), (640, "Random search: sampled combinations", True)):
        b += glass(off, 76, 520, 230)
        r = random.Random(6)
        for i in range(25):
            x = off + 50 + (r.random() * 420 if rnd else (i % 5) * 105)
            y = 100 + (r.random() * 150 if rnd else (i // 5) * 37.5)
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{PAL[i % 3]}">{pulse(3, i * .12, .3)}</circle>'
        b += text(off + 260, 290, label, 19, TEXT, 600, "middle")
    diagram("hyperparameter-tuning", 330, "Hyperparameter tuning", b)

    b = ""
    for i, (t, kind, m) in enumerate((("Classification", "cluster", "precision · recall · F1 · ROC-AUC"), ("Regression", "scatter", "MAE · RMSE · R²"), ("Clustering", "cluster", "silhouette · Davies-Bouldin"))):
        x = 34 + i * 385
        b += glass(x, 76, 362, 260) + chart(kind, x + 34, 96, 294, 150, 31 + i)
        if i == 0:
            b += f'<path d="M{x + 40} 230Q{x + 200} 90 {x + 330} 200" fill="none" stroke="{TEXT}" stroke-width="2.5" stroke-dasharray="8 5"/>'
        b += text(x + 181, 288, t, 23, TEXT, 800, "middle") + text(x + 181, 318, m, 16, CYAN, 400, "middle")
    diagram("problem-types", 360, "Three core problem types", b)

    b = glass(34, 80, 540, 270) + text(60, 116, "Feature importance (illustrative)", 20, TEXT, 700) + chart("bars", 60, 134, 460, 190)
    b += glass(604, 80, 560, 270) + text(630, 116, "Questions to ask a model", 20, TEXT, 700)
    for i, s in enumerate(("Permutation importance: what matters overall?", "Partial dependence: how does output change?", "SHAP values: why this one prediction?", "Error analysis: where does it fail?", "Caution: importance is not causation")):
        b += f'<circle cx="640" cy="{150 + i * 40}" r="6" fill="{PAL[i % 4]}"/>' + text(658, 156 + i * 40, s, 18, MUTED)
    diagram("interpretability", 375, "Model interpretability", b)

    b = chart("deep", 60, 80, 640, 250)
    for i, s in enumerate(("1. Forward pass", "2. Compute loss", "3. Backpropagate", "4. Update weights")):
        b += node(820, 80 + i * 66, 320, 50, s, "", PAL[i % 4], 19) + (arrow(980, 130 + i * 66, 980, 146 + i * 66) if i < 3 else "")
    diagram("deep-learning", 365, "Deep learning training loop", b)

    b = ""
    for i, (t, s) in enumerate((("Notebook", "experiment"), ("Pipeline", "saved with model"), ("API", "Flask"), ("Container", "Docker"), ("Monitor", "data drift"))):
        b += node(30 + i * 234, 90, 204, 100, t, s, PAL[i % 4]) + (arrow(234 + i * 234, 140, 264 + i * 234, 140) if i < 4 else "")
    b += f'<path d="M1070 190C1070 260 130 260 130 196" fill="none" stroke="{PINK}" stroke-width="2" stroke-dasharray="6 5"/>' + text(600, 268, "retrain when monitoring says so", 18, PINK, 400, "middle")
    diagram("model-deployment", 295, "Path to deployment (learning goal)", b)


# ---------------------------------------------------------------- projects
PROJECTS = [("laptop-price", "Laptop Price Prediction", "REGRESSION", "scatter"), ("customer-churn", "Customer Churn Prediction", "CLASSIFICATION", "roc"),
            ("movie-recommender", "Movie Recommendation System", "RECOMMENDER", "reco"), ("plant-disease", "Plant Disease Detection", "COMPUTER VISION", "image"),
            ("emotion-recognition", "Facial Emotion Recognition", "DEEP LEARNING", "face"), ("sales-dashboard", "Sales Analytics Dashboard", "DATA ANALYSIS", "hist")]
TEMPLATES = [("nlp", "NLP Project", "LANGUAGE", "text"), ("time-series", "Forecasting Project", "PREDICTIVE ANALYTICS", "line"),
             ("data-viz", "Visualization Project", "DATA VISUALIZATION", "bars"), ("ai-app", "AI Application", "AI APPLICATIONS", "deep"),
             ("python", "Python Project", "PYTHON", "grid")]


def projects():
    for folder, items in (("projects", PROJECTS), ("projects/templates", TEMPLATES)):
        for i, (slug, title, tag, kind) in enumerate(items):
            b = backdrop(640, 360, 80 + i, 20, 26) + glass(20, 20, 600, 320, 18) + chart(kind, 80, 92, 480, 165, 40 + i)
            tw = len(tag) * 11 + 30
            b += f'<rect x="40" y="40" width="{tw}" height="32" rx="16" fill="{PAL[i % 3]}" fill-opacity=".25" stroke="{PAL[i % 3]}"/>' + text(40 + tw / 2, 62, tag, 15, TEXT, 700, "middle")
            b += text(40, 312, title, 30, TEXT, 800)
            save(f"{folder}/{slug}.svg", svg(640, 360, b, f"{title} ({tag.lower()})"))


def statistics_placeholders():
    """Honest placeholders; scripts/update_stats.py overwrites them with real numbers."""
    for name, w, h, title in (("overview", 600, 220, "Repository overview"), ("languages", 600, 220, "Most-used languages"),
                              ("calendar", 1200, 220, "Contribution calendar"), ("streak", 600, 220, "Contribution streak"),
                              ("activity", 600, 220, "Monthly activity"), ("snake", 1200, 180, "Contribution snake")):
        p = ASSETS / "statistics" / f"{name}.svg"
        if p.exists() and "awaiting-data" not in p.read_text():
            continue  # never overwrite real data
        b = f'<desc>awaiting-data</desc><rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>' + glass(6, 6, w - 12, h - 12)
        b += text(30, 46, title, 24, TEXT, 800) + text(w / 2, h / 2 + 12, "Waiting for the first workflow run", 22, CYAN, 600, "middle")
        wf = "Generate contribution snake" if name == "snake" else "Update profile graphics"
        b += text(w / 2, h / 2 + 46, f"Actions > {wf} > Run workflow", 16, MUTED, 400, "middle")
        save(f"statistics/{name}.svg", svg(w, h, b, f"{title}: waiting for first workflow run"))


def manifest():
    files = sorted(p for p in ASSETS.rglob("*") if p.is_file() and p.suffix in (".svg", ".gif", ".png"))
    data = {"count": len(files), "assets": [{"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size} for p in files]}
    (ASSETS / "manifest.json").write_text(json.dumps(data, indent=1) + "\n")
    return len(files)


def main():
    for step in (backgrounds, banners, typing, headers, dividers, decorations, nav, icons, specializations, concepts, projects, statistics_placeholders):
        step()
    generate_gifs.main()
    print(f"{manifest()} assets listed in assets/manifest.json")


if __name__ == "__main__":
    main()
