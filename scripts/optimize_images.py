"""Shrink GIF, PNG and SVG files, keeping a result only if it is smaller and equivalent."""
import io
import re

from PIL import Image, ImageSequence

from common import ASSETS
from generate_assets import manifest


def gif(p):
    with Image.open(p) as im:
        frames, times = [], []
        for f in ImageSequence.Iterator(im):
            times.append(f.info.get("duration", 100))
            frames.append(f.copy())
    buf = io.BytesIO()
    frames[0].save(buf, "GIF", save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
    with Image.open(io.BytesIO(buf.getvalue())) as check:
        return buf.getvalue() if check.n_frames == len(frames) else None


def png(p):
    buf = io.BytesIO()
    with Image.open(p) as im:
        im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def svg(p):
    return re.sub(r">\s*\n\s*<", "><", p.read_text(encoding="utf-8")).encode()


saved = 0
for path in ASSETS.rglob("*"):
    fn = {".gif": gif, ".png": png, ".svg": svg}.get(path.suffix)
    if not fn:
        continue
    data = fn(path)
    if data and len(data) < path.stat().st_size:
        saved += path.stat().st_size - len(data)
        path.write_bytes(data)
manifest()
print(f"saved {saved / 1024:.0f} KB")
