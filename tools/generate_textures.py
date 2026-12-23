from pathlib import Path
import json
import numpy as np
from PIL import Image

OUT = Path("materials")
SIZE = 512
SEED = 1172026

# Periodic Fourier-filtered noise gives seamless opposite edges.
def periodic_noise(rng, size, max_freq):
    white = rng.normal(0.0, 1.0, (size, size))
    fy = np.fft.fftfreq(size) * size
    fx = np.fft.fftfreq(size) * size
    xx, yy = np.meshgrid(fx, fy)
    radius = np.sqrt(xx*xx + yy*yy)
    spectrum = np.exp(-0.5 * (radius / max(max_freq, 1))**2)
    field = np.fft.ifft2(np.fft.fft2(white) * spectrum).real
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
    broad = periodic_noise(rng, SIZE, 6)
    mid = periodic_noise(rng, SIZE, 22)
    fine = periodic_noise(rng, SIZE, 75)
    micro = periodic_noise(rng, SIZE, 175)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    base = np.array(BASE[name], dtype=np.float32)
    value = 3.4*broad + 4.0*mid + 3.2*fine + 1.8*micro
    rgb = base + value[...,None] * np.array([1.0, 0.98, 0.86])

    if name.startswith("grass"):
        blades = np.zeros((SIZE,SIZE), dtype=np.float32)
        for fx, fy, phase, amp in [(13,3,.4,1.7),(19,5,1.7,1.2),(29,2,2.4,.8),(37,7,.9,.6)]:
            blades += amp*np.sin(2*np.pi*(x*fx+y*fy)/SIZE+phase+mid*.25)
        rgb += blades[...,None]*np.array([.8,1.15,.55])
        rgb += np.maximum(fine-.65,0)[...,None]*np.array([1.1,3.2,.25])
        rgb -= np.maximum(-micro-1.0,0)[...,None]*np.array([1.0,1.5,.4])
    elif name.startswith("dirt"):
        grains = np.maximum(fine-.55,0)
        rgb += grains[...,None]*np.array([2.5,1.9,1.1])
        rgb -= np.maximum(-micro-.8,0)[...,None]*np.array([2.8,2.1,1.3])
    elif name.startswith("rock") or name == "hd_stone_pattern":
        strata = 2.4*np.sin(2*np.pi*(x*6+y*2)/SIZE+broad*.9+mid*.25)
        fissures = np.maximum(0, .24-np.abs(np.sin(2*np.pi*(x*17+y*5)/SIZE+mid*.7)))
        rgb += strata[...,None]*np.array([1.0,1.0,.93])
        rgb -= fissures[...,None]*np.array([8.0,7.5,6.5])
        rgb += np.maximum(micro-1.1,0)[...,None]*np.array([2.2,2.0,1.5])
    elif name == "bark":
        grooves = np.sin(2*np.pi*x*17/SIZE + broad*1.2) + .45*np.sin(2*np.pi*x*41/SIZE+mid)
        rgb += grooves[...,None]*np.array([4.8,3.5,2.1])
        rgb -= np.maximum(-fine-.6,0)[...,None]*np.array([2.8,2.0,1.2])
    elif name in ("wood_grain","hd_wood_planks_1","hd_wood_planks_2"):
        grain = 4.8*np.sin(2*np.pi*x*13/SIZE+broad*1.15) + 2.4*np.sin(2*np.pi*x*39/SIZE+mid)
        rgb += grain[...,None]*np.array([1.2,.92,.64])
        if name != "wood_grain":
            seam = np.minimum(np.mod(x,128),128-np.mod(x,128))
            board_edge = np.clip((seam-2)/5,0,1)
            rgb -= (1-board_edge)[...,None]*np.array([13,10,7])
        dx = np.minimum(np.mod(x-128,256),np.mod(128-x,256))
        dy = np.minimum(np.mod(y-128,256),np.mod(128-y,256))
        knots = np.exp(-((dx**2)/520+(dy**2)/1700))*4.5
        rgb -= knots[...,None]*np.array([1.0,.82,.58])
    elif name in ("brick_path","hd_brick"):
        row = np.floor(y/64)
        offset = np.mod(x+np.mod(row,2)*64,128)
        d = np.minimum.reduce([offset,128-offset,np.mod(y,64),64-np.mod(y,64)])
        edge = np.clip((d-2)/9,0,1)
        bevel = np.exp(-((d-5.0)**2)/12.0)
        rgb -= (1-edge)[...,None]*np.array([27,24,20])
        rgb += bevel[...,None]*np.array([3.0,2.3,1.5])
    elif name.startswith("sand"):
        ripple = 2.8*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad*1.2+mid*.3)
        rgb += ripple[...,None]*np.array([1.05,1.0,.82])
        rgb += np.maximum(micro-.8,0)[...,None]*np.array([1.3,1.1,.75])
    elif name.startswith("marble"):
        vein_wave = np.sin(2*np.pi*(x*5+y*2)/SIZE+broad*2.1+mid*.4)
        veins = np.exp(-np.abs(vein_wave)*13.0)
        rgb += (veins*5.0)[...,None]*np.array([1.0,1.0,1.05])
    elif name.startswith("hd_roof_shingles"):
        row = np.floor(y/64)
        offset = np.mod(x+np.mod(row,2)*64,128)
        d = np.minimum.reduce([offset,128-offset,np.mod(y,64),64-np.mod(y,64)])
        edge = np.clip((d-2)/9,0,1)
        rgb -= (1-edge)[...,None]*np.array([28,25,22])
        rgb += np.exp(-((d-5.0)**2)/14.0)[...,None]*np.array([2.5,2.2,1.8])
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)), "RGB")

OUT.mkdir(parents=True, exist_ok=True)
names = list(BASE)
manifest = {
    "project": "Gielinor Realism HD",
    "generator": "tools/generate_textures.py",
    "texture_size": f"{SIZE}x{SIZE}",
    "color_space": "sRGB",
    "method": "Original deterministic Fourier-noise procedural seamless base-color textures with material-specific detail; no third-party source assets.",
    "materials": []
}
for index, name in enumerate(names):
    path = OUT / f"{name}.png"
    build(name, SEED+index*101).save(path, format="PNG", optimize=True)
    manifest["materials"].append({
        "name": name.upper(), "file": str(path),
        "size": f"{SIZE}x{SIZE}", "license": "Original project-generated asset"
    })
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
print(f"Generated {len(names)} original seamless material maps at {SIZE}x{SIZE}.")
