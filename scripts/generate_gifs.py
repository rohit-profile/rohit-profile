"""Twelve seamless-looping GIFs drawn with Pillow. The ML ones run the real algorithm."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from common import ASSETS

W, H, S, N = 480, 270, 2, 30  # output size, supersampling, frames
PUR, BLU, CYA, PNK = (168, 85, 247), (59, 130, 246), (34, 211, 238), (232, 121, 249)
WHT, DIM, BG = (241, 245, 255), (60, 70, 120), (7, 10, 26)
PAL = [PUR, BLU, CYA, PNK]


def font(size):
    for name in ("DejaVuSansMono.ttf", "consola.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(name, size * S)
        except OSError:
            pass
    return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), (0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, c, w=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=c, width=max(1, int(w * S)), joint="curve")

    def dot(self, x, y, r, c):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)

    def ring(self, x, y, r, c, w=1, a=0, b=360):
        self.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], a, b, fill=c, width=int(w * S))

    def rect(self, x, y, w, h, c, outline=None):
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], 5 * S, fill=c, outline=outline, width=S)

    def text(self, x, y, s, c=WHT, size=12):
        self.d.text((x * S, y * S), s, font=font(size), fill=c)

    def finish(self, label):
        glow = self.im.filter(ImageFilter.GaussianBlur(7 * S))
        base = Image.new("RGB", self.im.size, BG)
        out = ImageChops.add(ImageChops.screen(base, glow), self.im)
        d = ImageDraw.Draw(out)
        d.text((14 * S, 248 * S), label, font=font(10), fill=(163, 173, 207))
        d.rounded_rectangle([S, S, (W - 1) * S, (H - 1) * S], 12 * S, outline=(62, 48, 120), width=S)
        return out.resize((W, H), Image.LANCZOS)


def mix(c, k):
    return tuple(int(v * k) for v in c)


def write(name, frames, ms=90):
    strip = Image.new("RGB", (W, H * 5))
    for i in range(5):
        strip.paste(frames[i * len(frames) // 5], (0, H * i))
    pal = strip.quantize(colors=96, method=Image.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    (ASSETS / "gifs").mkdir(parents=True, exist_ok=True)
    q[0].save(ASSETS / "gifs" / name, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True, disposal=1)


def ai_brain(t, c, st):
    rng = random.Random(1)
    nodes = []
    while len(nodes) < 70:
        x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
        if x * x + y * y < 1 and abs(x) > .07:  # two hemispheres
            nodes.append((240 + x * 135, 130 + y * 92))
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if math.dist(a, b) < 40:
                c.line([a, b], mix(BLU, .45))
                if (i % 5) == 0:
                    k = (t + i * .137) % 1
                    c.dot(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 1.8, CYA)
    for i, (x, y) in enumerate(nodes):
        k = .5 + .5 * math.sin(2 * math.pi * (t + i * .061))
        c.dot(x, y, 2 + 2 * k, mix(PAL[i % 4], .45 + .55 * k))


def neural_network(t, c, st):
    layers = [4, 6, 6, 3]
    pos = [[(70 + i * 113, 130 + (j - (n - 1) / 2) * 36) for j in range(n)] for i, n in enumerate(layers)]
    for i in range(3):
        for j, a in enumerate(pos[i]):
            for k, b in enumerate(pos[i + 1]):
                c.line([a, b], mix(DIM, .8))
                if (j + k) % 3 == 0:
                    u = (t * 3 - i) % 3
                    if u < 1:
                        c.dot(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 2.4, CYA)
    for i, layer in enumerate(pos):
        for x, y in layer:
            on = max(0, 1 - abs(((t * 3 - i + 1.5) % 3) - 1.5) * 1.4)
            c.dot(x, y, 9, mix(PAL[i], .35 + .65 * on))
            c.ring(x, y, 9, mix(WHT, .5))


def data_processing(t, c, st):
    rng = random.Random(3)
    for x, label in ((60, "raw"), (210, "clean"), (360, "features")):
        c.rect(x, 62, 62, 140, mix(BLU, .18), mix(PUR, .9))
        c.text(x + 6, 210, label, size=11)
    for seg, x0 in enumerate((122, 272)):
        for i in range(14):
            u = (t + i / 14 + rng.random() * .03) % 1
            y = 80 + (i * 37 % 104)
            yy = y + (132 - y) * math.sin(math.pi * u) * .55
            c.rect(x0 + u * 84 - 4, yy, 8, 8, PAL[(i + seg) % 4] if seg else (PNK if i % 4 == 0 else BLU))
    for col, x in enumerate((60, 210, 360)):
        for r in range(6):
            for k in range(3):
                missing = col == 0 and (r * 3 + k) % 7 == 2
                c.rect(x + 7 + k * 18, 70 + r * 21, 12, 14, (0, 0, 0) if missing else mix(PAL[col], .45 + .4 * ((r + int(t * 6)) % 6 == k)))


def python_typing(t, c, st):
    lines = ["import pandas as pd", "from sklearn.model_selection \\", "    import train_test_split", "",
             "df = pd.read_csv('data.csv')", "X = df.drop(columns='target')", "y = df['target']",
             "X_tr, X_te, y_tr, y_te = \\", "  train_test_split(X, y)"]
    total = sum(len(s) for s in lines)
    shown = int(min(1, t / .8) * total)
    c.rect(20, 18, 440, 224, mix(BLU, .1), mix(PUR, .8))
    for i, col in enumerate((PNK, PUR, CYA)):
        c.dot(36 + i * 14, 31, 4, col)
    for i, s in enumerate(lines):
        part = s[:max(0, shown)]
        c.text(38, 46 + i * 21, part, CYA if s.startswith(("import", "from", "    ")) else WHT, 13)
        if 0 <= shown <= len(s) and int(t * 20) % 2 == 0:
            c.rect(38 + len(part) * 7.8, 47 + i * 21, 7, 15, PNK)
        shown -= len(s)


def gradient_descent(t, c, st):
    def f(x):
        return 215 - 165 * ((x - 250) / 190) ** 2

    xs = [60 + i * 4 for i in range(96)]
    c.line([(x, f(x)) for x in xs], PUR, 2.5)
    path = [70.0]
    for _ in range(N - 1):
        g = 2 * (path[-1] - 250) / 190 ** 2 * 165
        path.append(path[-1] - 9 * g / 1.0)
    i = min(N - 1, int(t * N))
    for k in range(i + 1):
        c.dot(path[k], f(path[k]) - 7, 2.5, mix(CYA, .6))
    c.dot(path[i], f(path[i]) - 7, 7, CYA)
    c.text(182, 30, f"step {i:02d}", size=13)
    c.text(182, 48, f"loss {((path[i] - 250) / 190) ** 2:.3f}", CYA, 13)


def code_scroll(t, c, st):
    rng = random.Random(8)
    rows = [(rng.randint(0, 3), [rng.randint(20, 80) for _ in range(rng.randint(1, 4))]) for _ in range(12)]
    off = t * 12 * 22
    for i in range(26):
        ind, toks = rows[i % 12]
        y = 14 + i * 22 - off
        if 8 < y < 232:
            c.text(20, y - 4, f"{i % 12 + 1:02d}", DIM, 10)
            x = 52 + ind * 20
            for k, w in enumerate(toks):
                c.rect(x, y, w, 8, mix(PAL[(i % 12 + k) % 4], .85))
                x += w + 10


def analytics_bars(t, c, st):
    base = [62, 104, 78, 140, 112, 168, 134, 186]
    pts = []
    for i, v in enumerate(base):
        h = v * (.82 + .18 * math.sin(2 * math.pi * (t + i / 8)))
        x = 48 + i * 50
        c.rect(x, 226 - h, 30, h, mix(PAL[i % 3], .6))
        pts.append((x + 15, 206 - h))
    c.line(pts, CYA, 2.5)
    for p in pts:
        c.dot(*p, 4, WHT)
    c.line([(36, 228), (450, 228)], DIM, 1.5)
    c.text(36, 18, "illustrative data", DIM, 11)


def particles(t, c, st):
    rng = random.Random(5)
    for i in range(150):
        x0, y0, sp = rng.uniform(0, W), rng.uniform(0, H), rng.choice((1, 1, 2))
        x = (x0 + t * W * sp) % W
        y = y0 + 22 * math.sin(2 * math.pi * (t + x0 / 200))
        c.dot(x, y, rng.uniform(.8, 2.6), mix(PAL[i % 4], .55 + .45 * math.sin(math.pi * ((t + i / 37) % 1))))


def cyber_rings(t, c, st):
    for i, r in enumerate((34, 56, 78, 100)):
        a = (360 * t * (1 if i % 2 == 0 else -1) + i * 55) % 360
        for k in range(i + 2):
            s = a + k * 360 / (i + 2)
            c.ring(240, 130, r, PAL[i], 3, s, s + 200 / (i + 2))
    c.dot(240, 130, 13 + 4 * math.sin(2 * math.pi * t), PUR)
    c.text(233, 123, "AI", size=13)


def tech_orbit(t, c, st):
    c.dot(240, 130, 30, mix(PUR, .7))
    c.text(232, 122, "ML", size=15)
    names = ["Python", "SQL", "Pandas", "NumPy", "sklearn", "TF"]
    for rx, ry in ((110, 52), (185, 96)):
        c.d.ellipse([(240 - rx) * S, (130 - ry) * S, (240 + rx) * S, (130 + ry) * S], outline=DIM, width=S)
    for i, n in enumerate(names):
        rx, ry, d = (110, 52, 1) if i % 2 else (185, 96, -1)
        a = 2 * math.pi * (d * t + i / 6)
        x, y = 240 + rx * math.cos(a), 130 + ry * math.sin(a)
        c.dot(x, y, 5, PAL[i % 4])
        c.text(x - len(n) * 3.4, y + 7, n, size=11)


def kmeans(t, c, st):
    if "steps" not in st:
        r = np.random.default_rng(4)
        pts = np.vstack([r.normal(m, 24, (45, 2)) for m in ((120, 90), (340, 80), (240, 190))])
        cen = np.array([[60, 200], [200, 40], [420, 200]], float)
        st["pts"], st["steps"] = pts, []
        for _ in range(6):
            lab = np.argmin(((pts[:, None] - cen) ** 2).sum(2), 1)
            st["steps"].append((cen.copy(), lab))
            cen = np.array([pts[lab == k].mean(0) if (lab == k).any() else cen[k] for k in range(3)])
    i = min(5, int(t * 6))
    cen, lab = st["steps"][i]
    for p, k in zip(st["pts"], lab):
        c.dot(p[0], p[1], 3, mix(PAL[k], .9))
    for k, (x, y) in enumerate(cen):
        c.line([(x - 9, y - 9), (x + 9, y + 9)], WHT, 3)
        c.line([(x - 9, y + 9), (x + 9, y - 9)], WHT, 3)
        c.ring(x, y, 15, PAL[k], 2)
    c.text(16, 14, f"iteration {i + 1}", size=12)


def decision_boundary(t, c, st):
    if "pts" not in st:
        r = np.random.default_rng(9)
        x = r.uniform((30, 30), (450, 230), (110, 2))
        y = (x[:, 1] - 130 > 55 * np.sin((x[:, 0] - 30) / 420 * math.pi * 2)).astype(float)
        u = (x - (240, 130)) / (210, 100)
        F = np.c_[np.ones(len(u)), u, np.sin(math.pi * u[:, 0])]
        w, hist = np.zeros(4), []
        for _ in range(600):
            p = 1 / (1 + np.exp(-F @ w))
            hist.append(w.copy())
            w -= 1.2 * F.T @ (p - y) / len(y)
        st["pts"], st["y"], st["hist"] = x, y, hist
    w = st["hist"][min(599, int((t ** 2.2) * 640))]
    for p, lab in zip(st["pts"], st["y"]):
        c.dot(p[0], p[1], 3.2, PNK if lab else CYA)
    if abs(w[2]) > 1e-6:
        line = []
        for px in range(30, 451, 6):
            u = (px - 240) / 210
            v = -(w[0] + w[1] * u + w[3] * math.sin(math.pi * u)) / w[2]
            py = 130 + v * 100
            if 10 < py < 245:
                line.append((px, py))
        if len(line) > 1:
            c.line(line, WHT, 2.5)


GIFS = [
    (ai_brain, "ai-brain", "AI · signals across two hemispheres"),
    (neural_network, "neural-network", "forward pass"),
    (data_processing, "data-processing", "raw > clean > features"),
    (python_typing, "python-developer", "python"),
    (gradient_descent, "gradient-descent", "gradient descent"),
    (code_scroll, "code-stream", "coding"),
    (analytics_bars, "data-analytics", "analytics"),
    (particles, "digital-particles", "particle flow"),
    (cyber_rings, "cyber-rings", "system online"),
    (tech_orbit, "tech-orbit", "toolkit loop"),
    (kmeans, "kmeans-clustering", "k-means, k = 3"),
    (decision_boundary, "decision-boundary", "logistic regression learning a boundary"),
]


def main():
    for fn, name, label in GIFS:
        state, frames = {}, []
        for i in range(N):
            c = Canvas()
            fn(i / N, c, state)
            frames.append(c.finish(label))
        slow = name in ("kmeans-clustering", "gradient-descent", "decision-boundary", "python-developer")
        write(f"{name}.gif", frames, 150 if slow else 90)
    print(f"{len(GIFS)} GIFs written")


if __name__ == "__main__":
    main()
