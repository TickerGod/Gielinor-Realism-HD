#!/usr/bin/env python3
"""Generate missing original 117 HD material-owner textures from the checked-in inventory.

Existing hand-tuned alpha textures are preserved. New materials receive deterministic,
tileable procedural textures based on their material family. All outputs use the exact
lower-case filenames resolved by the upstream 117 HD material loader.
"""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "materials"
INVENTORY = OUT / "117hd-material-inventory.json"
SIZE = 512

PALETTES = {
    "foliage": (75, 111, 54),
    "barkwood": (112, 77, 48),
    "water": (49, 105, 130),
    "stone": (125, 121, 111),
    "brick": (139, 94, 74),
    "metal": (112, 119, 124),
    "fabric": (125, 105, 83),
    "sand": (178, 151, 106),
    "snowice": (190, 204, 210),
    "lava": (166, 67, 28),
    "glass": (118, 163, 174),
    "decor": (127, 107, 86),
    "neutral": (128, 126, 120),
}

def family(name: str, category: str) -> str:
    n = name.lower()
    if any(k in n for k in ("water", "caustic", "foam", "flow", "droplet", "drop")): return "water"
    if any(k in n for k in ("lava", "magma", "fire", "infernal")): return "lava"
    if any(k in n for k in ("snow", "ice", "frost", "winter")): return "snowice"
    if any(k in n for k in ("leaf", "leaves", "grass", "moss", "flower", "tree", "plant")): return "foliage"
    if any(k in n for k in ("bark", "wood", "plank", "door", "crate", "bookcase", "tree_rings")): return "barkwood"
    if any(k in n for k in ("metal", "iron", "blade", "steel", "bronze", "gold", "silver", "rune", "gem")): return "metal"
    if any(k in n for k in ("cloth", "carpet", "burlap", "fur", "net", "rope", "cape", "sail")): return "fabric"
    if any(k in n for k in ("sand", "dune")): return "sand"
    if any(k in n for k in ("brick", "tile", "roof", "slate", "wall", "stone", "rock", "marble", "concrete", "gravel", "road", "path")): return "brick" if "brick" in n or "tile" in n or "roof" in n else "stone"
    if "glass" in n: return "glass"
    if any(k in n for k in ("painting", "hieroglyph", "skull", "clan", "web", "bone", "icon")): return "decor"
    return "neutral"

def periodic_noise(rng, size, scale):
    a = rng.normal(0, 1, (size, size)).astype(np.float32)
    f = np.fft.fftfreq(size)
    xx, yy = np.meshgrid(f, f)
    radius = np.sqrt(xx*xx + yy*yy)
    kernel = np.exp(-0.5 * (radius / scale)**2)
    a = np.fft.ifft2(np.fft.fft2(a) * kernel).real
    a -= a.mean()
    a /= a.std() + 1e-6
    return a.astype(np.float32)

def generate(name: str, category: str) -> Image.Image:
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], "little")
    rng = np.random.default_rng(seed)
    fam = family(name, category)
    base = np.array(PALETTES[fam], dtype=np.float32)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    broad = periodic_noise(rng, SIZE, .018)
    medium = periodic_noise(rng, SIZE, .075)
    fine = periodic_noise(rng, SIZE, .22)
    grain = 3.8*broad + 2.6*medium + 1.3*fine
    rgb = base[None,None,:] + grain[...,None] * np.array([1.0,.98,.9])[None,None,:]
    n = name.lower()

    if fam == "foliage":
        canopy = 3.5*np.sin(2*np.pi*(x*17+y*11)/SIZE + broad)
        rgb += canopy[...,None]*np.array([.55,1.0,.38])
        rgb += np.maximum(fine-.65,0)[...,None]*np.array([4,7,2])
    elif fam == "barkwood":
        lines = 12*np.sin(2*np.pi*x*(17 if "bark" in n else 9)/SIZE + broad*1.5)
        rgb += lines[...,None]*np.array([1.1,.82,.55])
        if "plank" in n or "floor" in n or "wood" in n:
            seam = np.minimum(np.mod(x,128),128-np.mod(x,128))
            rgb -= (1-np.clip((seam-2)/6,0,1))[...,None]*np.array([18,14,10])
    elif fam in ("stone","brick"):
        freq = 6 if fam == "stone" else 8
        cell = np.sin(2*np.pi*(x*freq+y*(freq//2+1))/SIZE + broad*1.8)
        rgb += cell[...,None]*np.array([5,5,4])
        if fam == "brick" or any(k in n for k in ("tile","roof","brick")):
            row = np.floor(y/64)
            off = np.mod(x+np.mod(row,2)*64,128)
            d = np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
            rgb -= (1-np.clip((d-2)/10,0,1))[...,None]*np.array([33,30,26])
    elif fam == "metal":
        brushed = 5*np.sin(2*np.pi*(x*53+y*2)/SIZE + broad)
        rgb += brushed[...,None]*np.array([.9,1.0,1.05])
        rgb += np.maximum(fine-.8,0)[...,None]*np.array([8,8,8])
    elif fam == "water":
        waves = 5*np.sin(2*np.pi*(x*3+y*2)/SIZE + broad*1.4)
        rgb += waves[...,None]*np.array([.4,.9,1.15])
        rgb += np.maximum(medium-.7,0)[...,None]*np.array([2,5,8])
    elif fam == "fabric":
        weave = 3.0*np.sin(2*np.pi*x*48/SIZE)*np.sin(2*np.pi*y*48/SIZE)
        rgb += weave[...,None]*np.array([1,1,.9])
    elif fam == "sand":
        ripple = 4*np.sin(2*np.pi*(x*5+y*2)/SIZE+broad)
        rgb += ripple[...,None]*np.array([1,.95,.78])
    elif fam == "snowice":
        rgb += (3*np.sin(2*np.pi*(x*7+y*3)/SIZE+medium))[...,None]*np.array([1,1.1,1.2])
    elif fam == "lava":
        veins = np.maximum(0,np.sin(2*np.pi*(x*5+y*3)/SIZE+broad*2))
        rgb += veins[...,None]*np.array([35,12,1])
    elif fam == "glass":
        rgb += (3*np.sin(2*np.pi*(x*4+y*2)/SIZE+broad))[...,None]*np.array([.5,1,1.2])
    else:
        rgb += (2.5*np.sin(2*np.pi*(x*11+y*7)/SIZE+medium))[...,None]

    # Helper maps are separate upstream material owners and are generated in the
    # convention expected by their declared map role, rather than suffix guessing.
    role = "color"
    if any(k in n for k in ("_n", "normal", "caustic", "flow_map")):
        role = "normal"
    elif any(k in n for k in ("_d", "displacement", "_ao", "ambient_occlusion")):
        role = "gray"
    if role == "normal":
        h = .55*broad + .35*medium + .10*fine
        dx = (np.roll(h,-1,1)-np.roll(h,1,1))*.5*2.2
        dy = (np.roll(h,-1,0)-np.roll(h,1,0))*.5*-2.2
        dz = np.ones_like(dx)
        length = np.sqrt(dx*dx+dy*dy+dz*dz)
        arr = np.stack([dx/length*.5+.5,dy/length*.5+.5,dz/length*.5+.5],axis=-1)
        return Image.fromarray(np.uint8(np.clip(arr*255,0,255)), "RGB")
    if role == "gray":
        h = .55*broad + .3*medium + .15*fine
        v = np.clip(.5+h*.12,0,1)
        return Image.fromarray(np.uint8(v*255), "L")
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)), "RGB")

def main():
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    entries = inventory["materials"]
    generated = []
    for entry in entries:
        filename = entry["filename"]
        path = OUT / filename
        if path.exists():
            continue
        image = generate(entry["material"], entry["category"])
        image.save(path, format="PNG", optimize=True)
        generated.append(filename)
    # Remove two known non-material legacy names from the original alpha.
    for stale in ("lassar_undercity_tiles.png", "cam_torum_tiles.png"):
        p = OUT / stale
        if p.exists():
            p.unlink()
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest.update({
        "project": "Gielinor Realism HD",
        "generator": "tools/generate_textures.py + tools/generate_world_materials.py",
        "texture_size": f"{SIZE}x{SIZE}",
        "color_space": "sRGB",
        "method": "Original deterministic tileable procedural textures. Existing alpha maps preserved; missing upstream material-owner textures generated from the checked-in 117 HD inventory.",
        "upstream_material_inventory": "materials/117hd-material-inventory.json",
        "materials": [
            {"name": e["material"], "file": f"materials/{e['filename']}", "map": "upstream_material_texture", "size": f"{SIZE}x{SIZE}", "category": e["category"], "license": "Original project-generated asset"}
            for e in entries
        ]
    })
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(f"Inventory: {len(entries)} root texture owners; newly generated: {len(generated)}; preserved existing: {len(entries)-len(generated)}")
    print(f"New texture files: {', '.join(generated)}")

if __name__ == "__main__":
    main()
