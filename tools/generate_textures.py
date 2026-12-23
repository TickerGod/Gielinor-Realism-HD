from pathlib import Path
import json
import numpy as np
from PIL import Image

OUT = Path("materials")
SIZE = 512
SEED = 1172026

# Fourier-filtered noise is naturally periodic, so opposite texture edges tile.
def periodic_noise(rng, size, max_freq):
    white = rng.normal(0.0, 1.0, (size, size))
    fy = np.fft.fftfreq(size) * size
    fx = np.fft.fftfreq(size) * size
    xx, yy = np.meshgrid(fx, fy)
    radius = np.sqrt(xx*xx + yy*yy)
    cutoff = np.exp(-0.5 * (radius / max(max_freq, 1))**2)
    field = np.fft.ifft2(np.fft.fft2(white) * cutoff).real
    field -= field.mean()
    field /= field.std() + 1e-6
    return field.astype(np.float32)

BASE = {
    "grass_1": (76,108,51), "grass_2": (87,112,58), "grass_3": (63,94,46),
    "dirt_1": (112,82,56), "dirt_2": (96,71,51), "gravel": (119,113,99),
    "rock_1": (119,116,106), "rock_2": (105,102,96), "rock_3": (126,121,111),
    "rock_4": (97,98,94), "rock_5": (135,126,110), "rock_6": (112,119,119), "rock_7": (123,115,101),
    "bark": (91,62,39), "wood_grain": (126,85,51),
    "brick_path": (124,105,83), "hd_brick": (133,91,68),
    "sand_1": (177,153,111), "sand_2": (190,164,118), "sand_3": (164,143,104),
    "marble_1": (160,151,137), "marble_2": (137,145,149), "marble_3": (151,138,125),
    "hd_roof_shingles_red": (100,63,52), "hd_roof_shingles_gray": (100,105,106),
    "hd_wood_planks_1": (118,82,54), "hd_wood_planks_2": (102,73,49),
    "hd_stone_pattern": (120,116,107),
}

def build(name, seed):
    rng = np.random.default_rng(seed)
    broad = periodic_noise(rng, SIZE, 7)
    mid = periodic_noise(rng, SIZE, 25)
    fine = periodic_noise(rng, SIZE, 78)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    base = np.array(BASE[name], dtype=np.float32)
    value = 6.0*broad + 3.0*mid + 1.35*fine
    rgb = base + value[...,None] * np.array([1.0, 0.97, 0.84])

    if name.startswith("grass"):
        blades = 1.7*np.sin(2*np.pi*(x*11+y*3)/SIZE + 1.2*np.sin(2*np.pi*y*7/SIZE))
        rgb += blades[...,None]*np.array([0.9,1.05,0.7])
        rgb += np.maximum(fine-1.1,0)[...,None]*np.array([1.0,2.8,0.25])
    elif name.startswith("dirt"):
        rgb -= np.maximum(fine-1.0,0)[...,None]*np.array([4.0,3.0,2.0])
    elif name.startswith("rock") or name == "hd_stone_pattern":
        strata = 2.1*np.sin(2*np.pi*(x*6+y*2)/SIZE + broad*0.8)
        rgb += strata[...,None]*np.array([1.0,1.0,0.92])
    elif name in ("bark","wood_grain","hd_wood_planks_1","hd_wood_planks_2"):
        grain = 4.2*np.sin(2*np.pi*x*13/SIZE+broad*1.15) + 2.0*np.sin(2*np.pi*x*39/SIZE+mid)
        rgb += grain[...,None]*np.array([1.15,0.92,0.66])
        if name != "bark":
            # Four repeated knots make the pattern periodic at all borders.
            dx = np.minimum(np.mod(x-128,SIZE), np.mod(128-x,SIZE))
            dy = np.minimum(np.mod(y-128,SIZE), np.mod(128-y,SIZE))
            knots = np.exp(-((dx**2)/520+(dy**2)/1700))*4.5
            rgb -= knots[...,None]*np.array([1.0,0.82,0.58])
    elif name in ("brick_path","hd_brick"):
        row = np.floor(y/64)
        offset = np.mod(x + np.mod(row,2)*64, 128)
        d = np.minimum.reduce([offset,128-offset,np.mod(y,64),64-np.mod(y,64)])
        edge = np.clip((d-3)/7,0,1)
        rgb -= (1-edge)[...,None]*np.array([24,22,18])
    elif name.startswith("sand"):
        ripple = 2.0*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad)
        rgb += ripple[...,None]*np.array([1.05,1.0,0.82])
    elif name.startswith("marble"):
        veins = np.sin(2*np.pi*(x*5+y*2)/SIZE + broad*1.8 + mid*0.3)
        rgb += (veins*3.0)[...,None]*np.array([1.0,1.0,1.04])
    elif name.startswith("hd_roof_shingles"):
        row = np.floor(y/64)
        offset = np.mod(x + np.mod(row,2)*64, 128)
        d = np.minimum.reduce([offset,128-offset,np.mod(y,64),64-np.mod(y,64)])
        rgb -= (1-np.clip((d-3)/8,0,1))[...,None]*np.array([25,23,21])
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)), "RGB")

OUT.mkdir(parents=True, exist_ok=True)
names = list(BASE)
manifest = {
    "project": "Gielinor Realism HD",
    "generator": "tools/generate_textures.py",
    "texture_size": f"{SIZE}x{SIZE}",
    "color_space": "sRGB",
    "method": "Original deterministic Fourier-noise procedural tileable base-color textures; no third-party source assets.",
    "materials": []
}
for index, name in enumerate(names):
    path = OUT / f"{name}.png"
    build(name, SEED + index*101).save(path, format="PNG", optimize=True)
    manifest["materials"].append({
        "name": name.upper(), "file": str(path),
        "size": f"{SIZE}x{SIZE}", "license": "Original project-generated asset"
    })
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
print(f"Generated {len(names)} original tileable base-color maps at {SIZE}x{SIZE}.")
