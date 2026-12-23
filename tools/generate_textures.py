from pathlib import Path
import json
import numpy as np
from PIL import Image

OUT = Path("materials")
SIZE = 512
SEED = 1172026

def periodic_noise(rng, size, max_freq, components):
    y, x = np.mgrid[0:size, 0:size]
    fx = rng.integers(1, max_freq + 1, size=components).astype(np.float32)
    fy = rng.integers(1, max_freq + 1, size=components).astype(np.float32)
    phase = rng.random(components).astype(np.float32) * (2 * np.pi)
    amp = rng.uniform(0.35, 1.0, size=components).astype(np.float32) / ((fx*fx + fy*fy) ** 0.32)
    field = np.zeros((size, size), dtype=np.float32)
    for start in range(0, components, 8):
        sl = slice(start, min(start + 8, components))
        angles = (2*np.pi/size) * (fx[sl,None,None]*x[None,:,:] + fy[sl,None,None]*y[None,:,:]) + phase[sl,None,None]
        field += np.sum(np.sin(angles) * amp[sl,None,None], axis=0)
    field -= field.mean()
    field /= field.std() + 1e-6
    return field

def build(kind, seed):
    rng = np.random.default_rng(seed)
    broad = periodic_noise(rng, SIZE, 8, 48)
    mid = periodic_noise(rng, SIZE, 28, 72)
    fine = periodic_noise(rng, SIZE, 90, 96)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    if kind == "grass_1":
        base = np.array([76,108,51], np.float32)
        blades = 1.7*np.sin(2*np.pi*(x*11+y*3)/SIZE+1.4*np.sin(2*np.pi*y*7/SIZE))
        value = 6.5*broad + 3.2*mid + 1.7*fine + blades
        rgb = base + value[...,None]*np.array([.95,1.08,.72])
        rgb += np.maximum(fine-1.1,0)[...,None]*np.array([1.2,3.0,.3])
    elif kind == "dirt_1":
        base = np.array([112,82,56], np.float32)
        value = 8*broad + 4*mid + 2.1*fine
        rgb = base + value[...,None]*np.array([1.16,.98,.76])
        rgb -= np.maximum(fine-1.15,0)[...,None]*np.array([4,3,2])
    elif kind == "rock_1":
        base = np.array([119,116,106], np.float32)
        strata = 2*np.sin(2*np.pi*(x*6+y*2)/SIZE+broad*.8)
        value = 8*broad + 4.3*mid + 1.8*fine + strata
        rgb = base + value[...,None]*np.array([1,1,.93])
    elif kind == "bark":
        base = np.array([91,62,39], np.float32)
        grain = 4.8*np.sin(2*np.pi*x*13/SIZE+broad*1.2)+2.3*np.sin(2*np.pi*x*39/SIZE+mid)
        rgb = base + (grain+3.8*broad+1.5*fine)[...,None]*np.array([1.2,.92,.68])
    elif kind == "wood_grain":
        base = np.array([126,85,51], np.float32)
        grain = 5.5*np.sin(2*np.pi*y/46+broad*1.3)+2.2*np.sin(2*np.pi*y/15+mid)
        knots = np.exp(-(((x-150+10*np.sin(y/31))**2)/450+((y-280)**2)/1600))*10
        rgb = base + (grain+3.5*broad+1.3*fine-knots)[...,None]*np.array([1.15,.92,.67])
    elif kind == "brick_path":
        base = np.array([124,105,83], np.float32)
        yy = np.mod(y+4*np.floor(x/128),64)
        mortar = np.minimum(yy,64-yy)+np.minimum(np.mod(x,128),128-np.mod(x,128))
        edge = np.clip((mortar-5)/7,0,1)
        value = 6*broad+2.5*mid+1.2*fine
        rgb = base+value[...,None]*np.array([1.05,1,.88])-(1-edge)[...,None]*np.array([24,22,18])
    elif kind == "hd_brick":
        base = np.array([133,91,68], np.float32)
        row = np.floor(y/64)
        offset = np.mod(x+np.mod(row,2)*64,128)
        d = np.minimum.reduce([offset,128-offset,np.mod(y,64),64-np.mod(y,64)])
        edge = np.clip((d-3)/6,0,1)
        value = 6*broad+2.5*mid+1.2*fine
        rgb = base+value[...,None]*np.array([1.15,.92,.75])-(1-edge)[...,None]*np.array([27,24,20])
    elif kind == "sand_1":
        base = np.array([177,153,111], np.float32)
        ripple = 2.2*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad)
        value = 5.2*broad+2.6*mid+1.2*fine+ripple
        rgb = base+value[...,None]*np.array([1.05,1,.82])
    elif kind == "gravel":
        base = np.array([119,113,99], np.float32)
        value = 7*broad+3*mid+1.6*fine
        rgb = base+value[...,None]*np.array([1,.98,.86])
        rgb += np.maximum(fine-1.3,0)[...,None]*5*np.array([1,.9,.72])
    else:
        raise ValueError(kind)
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)), "RGB")

OUT.mkdir(parents=True, exist_ok=True)
names = ["grass_1","dirt_1","rock_1","bark","wood_grain","brick_path","hd_brick","sand_1","gravel"]
manifest = {"project":"Gielinor Realism HD","generator":"tools/generate_textures.py","texture_size":f"{SIZE}x{SIZE}","color_space":"sRGB","method":"Original deterministic procedural tileable base-color textures; no third-party source assets.","materials":[]}
for i,name in enumerate(names):
    image = build(name, SEED+i*101)
    path = OUT/f"{name}.png"
    image.save(path, format="PNG", optimize=True)
    manifest["materials"].append({"name":name.upper(),"file":str(path),"size":f"{SIZE}x{SIZE}","license":"Original project-generated asset"})
Path("materials/manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(f"Generated {len(names)} original tileable base-color maps at {SIZE}x{SIZE}.")
