"""Check README paths, SVG XML, GIF animation and the manifest. Exit code 1 on any problem."""
import json
import re
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageSequence

from common import ASSETS, ROOT

errors = []
readme = (ROOT / "README.md").read_text(encoding="utf-8")
visible = re.sub(r"<!--.*?-->", "", readme, flags=re.S)

sources = re.findall(r'<img[^>]+src="([^"]+)"', visible) + re.findall(r"!\[[^\]]*\]\(([^)\s]+)", visible)
for src in sources:
    if re.match(r"(https?:)?//|data:", src):
        errors.append(f"remote or inline image: {src}")
    elif not (ROOT / src).is_file():
        errors.append(f"missing file: {src}")
for tag in re.findall(r"<img[^>]*>", visible):
    if "alt=" not in tag:
        errors.append(f"no alt attribute: {tag}")

files = sorted(p for p in ASSETS.rglob("*") if p.suffix in (".svg", ".gif", ".png"))
for p in files:
    rel = p.relative_to(ROOT).as_posix()
    if p.suffix == ".svg":
        try:
            ET.parse(p)
        except ET.ParseError as e:
            errors.append(f"bad XML in {rel}: {e}")
        if re.search(r'<script|(href|src)="https?:|url\(\s*[\'"]?https?:', p.read_text(encoding="utf-8")):
            errors.append(f"script or remote reference in {rel}")
    elif p.suffix == ".gif":
        with Image.open(p) as im:
            frames = [f.convert("RGB") for f in ImageSequence.Iterator(im)]
            if len(frames) < 2 or all(ImageChops.difference(frames[0], f).getbbox() is None for f in frames[1:]):
                errors.append(f"does not animate: {rel}")
            if im.info.get("loop") != 0:
                errors.append(f"does not loop forever: {rel}")
    if p.stat().st_size > 2_000_000:
        errors.append(f"over 2 MB: {rel}")

listed = {a["path"] for a in json.loads((ASSETS / "manifest.json").read_text())["assets"]}
actual = {p.relative_to(ROOT).as_posix() for p in files}
errors += [f"not in manifest: {p}" for p in sorted(actual - listed)]
errors += [f"in manifest but missing: {p}" for p in sorted(listed - actual)]
if len(files) < 50:
    errors.append(f"only {len(files)} assets")

print(f"{len(files)} assets, {len(set(sources))} used by README, {len(actual - set(sources))} spare in the library")
print("\n".join(errors) if errors else "All checks passed.")
sys.exit(bool(errors))
