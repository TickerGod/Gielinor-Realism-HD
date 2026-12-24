#!/usr/bin/env python3
"""Validate generated 117 HD textures and build a labelled visual contact sheet."""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "materials"
PREVIEW = ROOT / "qa" / "material-contact-sheet.jpg"
SIZE = 128
COLS = 7

inventory = json.loads((MATERIALS / "117hd-material-inventory.json").read_text())
manifest = json.loads((MATERIALS / "manifest.json").read_text())
entries = inventory["materials"]
expected = {entry["filename"] for entry in entries}
actual = {p.name for p in MATERIALS.glob("*.png")}
assert len(entries) == 419, f"Expected 419 material owners, got {len(entries)}"
assert actual == expected, f"PNG set mismatch: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}"
assert len(manifest["materials"]) == len(entries), "Manifest entry count mismatch"

thumbs = []
seen = {}
for entry in entries:
    path = MATERIALS / entry["filename"]
    with Image.open(path) as source:
        assert source.format == "PNG" and source.size == (512, 512), f"Invalid image: {path.name}"
        assert source.mode in ("RGB", "L"), f"Invalid mode {source.mode}: {path.name}"
        image = source.convert("RGB")
        stats = ImageStat.Stat(image)
        role = manifest["materials"][next(i for i, x in enumerate(entries) if x["filename"] == entry["filename"])]["map"]
        if entry["material"] not in {"TRANSPARENT", "UNLIT_125"} and max(stats.stddev) < 1.0:
            raise AssertionError(f"Unexpectedly flat material texture: {path.name}")
        digest = __import__("hashlib").sha256(image.tobytes()).hexdigest()
        seen.setdefault(digest, []).append(path.name)
        image.thumbnail((SIZE, SIZE))
        thumbs.append((entry["material"], image.copy()))

duplicates = [names for names in seen.values() if len(names) > 1]
# Duplicate pixels are worth flagging, but not a hard failure: upstream owners can
# intentionally share a neutral/helper texture.
print(f"PASS: {len(entries)} owner textures validated; {len(duplicates)} exact duplicate groups.")

rows = (len(thumbs) + COLS - 1) // COLS
cell_h = SIZE + 30
sheet = Image.new("RGB", (COLS * SIZE, rows * cell_h), (27, 30, 34))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 10)
except OSError:
    font = ImageFont.load_default()
for index, (name, image) in enumerate(thumbs):
    x = (index % COLS) * SIZE
    y = (index // COLS) * cell_h
    sheet.paste(image.resize((SIZE, SIZE)), (x, y))
    draw.text((x + 3, y + SIZE + 4), name[:22], fill=(238, 238, 238), font=font)
PREVIEW.parent.mkdir(parents=True, exist_ok=True)
sheet.save(PREVIEW, quality=88, optimize=True)
print(f"Preview sheet: {PREVIEW} ({sheet.width}x{sheet.height})")
