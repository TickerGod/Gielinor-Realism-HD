#!/usr/bin/env python3
"""Validate material coverage, declared map roles, image integrity, and tiling seams."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT=Path(__file__).resolve().parents[1]
MATERIALS=ROOT/"materials"
PREVIEW=ROOT/"qa"/"material-contact-sheet.jpg"
THUMB, COLS, SEAM_LIMIT=128,7,3.5
FLAT_EXEMPTIONS={"TRANSPARENT","UNLIT_125","BLACK","PURE_BLACK","WHITE"}
inventory=json.loads((MATERIALS/"117hd-material-inventory.json").read_text(encoding="utf-8"))
manifest=json.loads((MATERIALS/"manifest.json").read_text(encoding="utf-8"))
entries,manifest_entries=inventory["materials"],manifest["materials"]
expected={e["filename"] for e in entries}
actual={p.name for p in MATERIALS.glob("*.png")}
assert len(entries)==419 and len(expected)==len(entries),"Inventory count/filename duplication failure"
assert actual==expected,f"PNG inventory mismatch: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}"
by_name={e["material"]:e for e in entries}
manifest_by_name={e["name"]:e for e in manifest_entries}
assert len(manifest_by_name)==len(manifest_entries) and set(manifest_by_name)==set(by_name),"Manifest/material inventory mismatch"

reference_count=0
for owner in entries:
    for key in ("normalMap","displacementMap","roughnessMap","ambientOcclusionMap","flowMap","shadowAlphaMap"):
        target=owner.get("declared_maps",{}).get(key)
        if target:
            reference_count+=1
            assert target in by_name,f"Unresolved {key} target {target} from {owner['material']}"

thumbs,seen,seams,role_counts=[],{},[],{}
for entry in entries:
    name,filename=entry["material"],entry["filename"]
    path,meta=MATERIALS/filename,manifest_by_name[entry["material"]]
    roles=meta.get("map")
    assert isinstance(roles,list) and len(roles)==1,f"Missing/ambiguous role for {name}: {roles}"
    role=roles[0]; role_counts[role]=role_counts.get(role,0)+1
    with Image.open(path) as im: im.verify()
    with Image.open(path) as im:
        assert im.format=="PNG" and im.size==(512,512),f"Invalid PNG: {filename}"
        assert im.mode in ("RGB","L"),f"Invalid mode: {filename}"
        pixels=np.asarray(im).copy()
        rgb=im.convert("RGB")
        if name not in FLAT_EXEMPTIONS and max(ImageStat.Stat(rgb).stddev)<1.0:
            raise AssertionError(f"Unexpectedly flat texture: {filename}")
        if role=="normal":
            assert im.mode=="RGB" and int(pixels[:,:,2].min())>=128 and float(pixels[:,:,2].mean())>175,f"Invalid tangent normal map: {filename}"
        elif role=="flow":
            assert im.mode=="RGB" and 80<=float(pixels[:,:,0].mean())<=175 and 80<=float(pixels[:,:,1].mean())<=175,f"Invalid flow map: {filename}"
        elif role in {"displacement","roughness","ambient_occlusion","shadow_alpha"}:
            assert im.mode=="L",f"{role} map must be grayscale: {filename}"
        elif role=="color":
            assert im.mode=="RGB",f"Color map must be RGB: {filename}"
        else:
            raise AssertionError(f"Unknown map role {role}: {filename}")
        arr=pixels.astype(np.float32)
        if arr.ndim==2: arr=arr[:,:,None]
        h_inside=np.abs(arr[:,1:,:]-arr[:,:-1,:]).mean()
        v_inside=np.abs(arr[1:,:,:]-arr[:-1,:,:]).mean()
        h_edge=np.abs(arr[:,0,:]-arr[:,-1,:]).mean()
        v_edge=np.abs(arr[0,:,:]-arr[-1,:,:]).mean()
        for axis,edge,inside in (("horizontal",h_edge,h_inside),("vertical",v_edge,v_inside)):
            if inside>0.05:
                ratio=float(edge/inside)
                seams.append((ratio,filename,axis))
                assert ratio<=SEAM_LIMIT,f"Potential {axis} tiling seam in {filename}: ratio {ratio:.2f}>{SEAM_LIMIT}"
        seen.setdefault(hashlib.sha256(pixels.tobytes()).hexdigest(),[]).append(filename)
        thumb=rgb.copy(); thumb.thumbnail((THUMB,THUMB))
        thumbs.append((name,thumb))

duplicates=[names for names in seen.values() if len(names)>1]
print(f"PASS: {len(entries)} textures; {reference_count} upstream map references resolve.")
print(f"PASS: map-role semantics: {json.dumps(role_counts,sort_keys=True)}")
print(f"PASS: {len(seams)} horizontal/vertical tiling checks; worst ratios: {sorted(seams,reverse=True)[:5]}")
print(f"INFO: {len(duplicates)} exact duplicate groups (reported for review).")
rows=(len(thumbs)+COLS-1)//COLS; cell_h=THUMB+30
sheet=Image.new("RGB",(COLS*THUMB,rows*cell_h),(27,30,34)); draw=ImageDraw.Draw(sheet)
try: font=ImageFont.truetype("DejaVuSans.ttf",10)
except OSError: font=ImageFont.load_default()
for i,(name,img) in enumerate(thumbs):
    x=(i%COLS)*THUMB; y=(i//COLS)*cell_h
    sheet.paste(img.resize((THUMB,THUMB)),(x,y))
    draw.text((x+3,y+THUMB+4),name[:22],fill=(238,238,238),font=font)
PREVIEW.parent.mkdir(parents=True,exist_ok=True)
sheet.save(PREVIEW,quality=88,optimize=True)
print(f"Preview sheet: {PREVIEW} ({sheet.width}x{sheet.height})")
