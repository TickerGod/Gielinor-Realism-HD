#!/usr/bin/env python3
"""Generate missing original 117 HD material-owner textures from the checked-in inventory.

Existing hand-tuned alpha textures are preserved. New materials receive deterministic,
tileable procedural textures based on their material family. All outputs use the exact
lower-case filenames resolved by the upstream 117 HD material loader.
"""
from __future__ import annotations
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "materials"
INVENTORY = OUT / "117hd-material-inventory.json"
ALPHA_FILES = ROOT / "tools" / "alpha-material-files.json"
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
    if any(k in n for k in ("bark", "wood", "plank", "door", "crate", "bookcase", "tree_rings", "log", "timber", "beam", "barrel", "furniture")): return "barkwood"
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

def material_palette(name: str, fam: str) -> np.ndarray:
    """Give named materials distinct, deterministic color identities within their family."""
    n = name.lower()
    profiles = [
        (("sandstone", "desert_stone"), (177, 139, 91)),
        (("marble_dark", "black_marble"), (77, 79, 82)),
        (("marble", "polished_stone"), (166, 160, 147)),
        (("granite", "grey_rock", "rock_grey"), (112, 113, 108)),
        (("slate", "roof_slate"), (76, 86, 96)),
        (("brick_red", "red_brick"), (151, 75, 57)),
        (("brick_brown", "brown_brick"), (119, 79, 57)),
        (("brick",), (145, 91, 69)),
        (("roof_shingles_red",), (117, 52, 45)),
        (("roof", "shingle"), (104, 91, 79)),
        (("concrete",), (132, 132, 125)),
        (("oak",), (132, 91, 52)),
        (("willow",), (151, 135, 100)),
        (("maple",), (157, 83, 48)),
        (("tropical",), (49, 105, 48)),
        (("dark_wood", "ebony"), (65, 45, 34)),
        (("bark",), (91, 61, 39)),
        (("wood", "plank", "tree_rings"), (128, 86, 48)),
        (("gold",), (176, 133, 48)),
        (("silver",), (164, 169, 174)),
        (("bronze",), (143, 99, 57)),
        (("iron", "steel", "blade"), (103, 113, 120)),
        (("rune", "abyssal"), (82, 76, 133)),
        (("leather", "hide", "burlap"), (113, 78, 53)),
        (("carpet", "cloth", "cape", "fur"), (111, 76, 91)),
        (("rope", "net", "sail"), (151, 128, 87)),
        (("swamp", "murky"), (65, 91, 69)),
        (("underwater", "deep_water"), (35, 76, 111)),
        (("ice", "frost"), (169, 204, 219)),
        (("lava", "magma", "infernal"), (158, 54, 24)),
    ]
    for tokens, color in profiles:
        if any(token in n for token in tokens):
            return np.array(color, dtype=np.float32)
    # Stable small hue/value variation prevents unrelated names in one family
    # from collapsing to identical-looking swatches.
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[4:8], "little")
    rng = np.random.default_rng(seed)
    base = np.array(PALETTES[fam], dtype=np.float32)
    return np.clip(base + rng.integers(-13, 14, size=3), 24, 230).astype(np.float32)


def generate(name: str, category: str, role: str = "color") -> Image.Image:
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], "little")
    rng = np.random.default_rng(seed)
    fam = family(name, category)
    base = material_palette(name, fam)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    broad = periodic_noise(rng, SIZE, .018)
    medium = periodic_noise(rng, SIZE, .075)
    fine = periodic_noise(rng, SIZE, .22)
    grain = 3.8*broad + 2.6*medium + 1.3*fine
    rgb = base[None,None,:] + grain[...,None] * np.array([1.0,.98,.9])[None,None,:]
    n = name.lower()

    if fam == "foliage":
        # Layered, warped leaf masses use independent periodic fields rather than
        # a dominant pair of sine bands. The low-frequency mask gives clustered
        # canopy depth; finer veins and edge flecks add scale without hard tiling.
        cluster_field = .36*broad + .43*medium + .21*fine
        cluster_warp = .14*np.sin(2*np.pi*(x*5+y*3)/SIZE + medium*1.4)
        leaf_mass = np.clip((cluster_field + cluster_warp - .04)*1.30, 0, 1)
        leaf_shadow = np.clip((-.58-cluster_field + .12*medium)*1.25, 0, 1)
        # Fine, broken vein traces and edge flecks keep the canopy from reading
        # as a smooth cloud of green noise at normal game-camera distance.
        vein_phase = 2*np.pi*(x*27-y*19)/SIZE + broad*2.1 + medium*1.2
        veins = np.maximum(0, np.sin(vein_phase)-.94)
        edge_speckle = np.maximum(0, fine-.72)
        rgb += leaf_mass[...,None]*np.array([4.0,6.5,2.0])
        rgb -= leaf_shadow[...,None]*np.array([3.5,4.5,1.8])
        rgb -= veins[...,None]*np.array([3.0,3.8,1.8])
        rgb += edge_speckle[...,None]*np.array([1.5,2.6,.8])
        if any(k in n for k in ("autumn", "maple")):
            rgb += leaf_mass[...,None]*np.array([2.8,-.8,-1.2])
        elif any(k in n for k in ("winter", "frost")):
            rgb += (leaf_shadow-leaf_mass)[...,None]*np.array([1.2,2.0,2.8])
        elif any(k in n for k in ("moss", "swamp", "diseased")):
            rgb += (broad-.2)[...,None]*np.array([-1.0,1.8,-1.0])
    elif fam == "barkwood":
        is_bark = "bark" in n or "log" in n or "tree_rings" in n
        # Longitudinal grain is strongly directional for timber; bark gets
        # irregular fissures and raised ridges rather than polished wood grain.
        # Keep trunk grain directional and understated: strong two-dimensional
        # warping creates a synthetic marbled/water-ripple appearance.
        warp = broad*.62 + medium*.18
        # Vary grain frequency deterministically by species while keeping the
        # texture periodic and the fibers predominantly longitudinal.
        frequency = (20 + (seed % 5)) if is_bark else (8 + (seed % 5))
        cross_warp = .065*np.sin(2*np.pi*y*3/SIZE + broad*.7)
        grain_phase = 2*np.pi*x*frequency/SIZE + warp + cross_warp
        lines = (4.8 if is_bark else 4.0)*np.sin(grain_phase)
        fine_grain = np.sin(2*np.pi*x*(frequency*2)/SIZE + medium*.75 + broad*.35)
        rgb += lines[...,None]*np.array([.95,.72,.48])
        rgb += fine_grain[...,None]*np.array([.45,.34,.22])
        # Broad low-contrast fibers break up mechanically even stripes.
        fiber = .9*broad + .35*medium
        rgb += fiber[...,None]*np.array([1.4,1.05,.72])
        if is_bark:
            # Irregular fissures are warped along the trunk and modulated by
            # the material noise, avoiding evenly spaced engraved stripes.
            fissure_phase = 2*np.pi*x*31/SIZE + warp*1.35 + .22*medium + cross_warp
            fissures = np.clip((np.sin(fissure_phase)-.79)*2.5,0,1)
            fissures *= np.clip(.52 + .22*broad + .16*fine,0,1)
            rgb -= fissures[...,None]*np.array([23,18,13])
            ridges = np.maximum(0, np.sin(grain_phase*.62 + medium*.5)-.58)
            rgb += ridges[...,None]*np.array([3.2,2.6,1.5])
            if "stonepine" in n:
                # Stonepine bark is plate-like and scaly, not a smooth set of
                # narrow parallel grooves. Build long, broken vertical plates
                # from periodic fields so both axes still wrap seamlessly.
                plate_phase = 2*np.pi*x*8/SIZE + .62*np.sin(2*np.pi*y*3/SIZE + medium*1.05) + .28*broad
                plate_wave = np.sin(plate_phase)
                plate_fissures = np.clip((.17-np.abs(plate_wave))*4.2,0,1)
                plate_fissures *= np.clip(.58 + .22*medium + .12*fine,0,1)
                plate_lift = np.maximum(0,np.sin(plate_phase + .72 + .18*fine)-.70)
                # Give the broad plates a readable color silhouette as well
                # as normal-map relief. Keep the value shift restrained so the
                # bark remains natural at game-camera distance.
                rgb -= plate_fissures[...,None]*np.array([23.0,18.0,13.0])
                rgb += plate_lift[...,None]*np.array([5.2,4.0,2.4])
                # Broken transverse checks split long plates into irregular
                # scales. Integer spatial frequencies and periodic noise keep
                # the pattern seamless at all four texture edges.
                cross_phase = 2*np.pi*y*12/SIZE + .48*np.sin(2*np.pi*x*5/SIZE + broad*1.1) + .24*medium
                cross_checks = np.clip((np.sin(cross_phase)-.91)*7.0,0,1)
                cross_checks *= np.clip(.30 + .45*(1.0-np.abs(plate_wave)) + .12*fine,0,1)
                rgb -= cross_checks[...,None]*np.array([5.0,4.0,3.0])
                # Subtle warm/cool variation across plate faces prevents a
                # flat striped look while preserving the species' bark palette.
                plate_mottle = .65*broad + .30*medium + .12*fine
                rgb += (plate_mottle*np.clip(1.0-plate_fissures,0,1))[...,None]*np.array([2.2,1.7,1.1])
                # Fine vertical fibers sit inside each plate, not across the
                # dark seams, to preserve a readable bark scale at game distance.
                plate_fiber = np.sin(2*np.pi*x*43/SIZE + medium*.55 + .18*broad)
                rgb += (plate_fiber*np.clip(1.0-plate_fissures,0,1))[...,None]*np.array([1.15,.82,.48])
        else:
            # Wrapped knot rings stay seamless at every texture edge.
            knot_mask = np.zeros((SIZE,SIZE),dtype=np.float32)
            for cx, cy in ((128,128),(384,256),(192,416)):
                dx = np.minimum(np.abs(x-cx), SIZE-np.abs(x-cx))
                dy = np.minimum(np.abs(y-cy), SIZE-np.abs(y-cy))
                radius = np.sqrt(dx*dx + dy*dy)
                knot_mask += np.exp(-((radius-13.0)/2.7)**2)*7.0
                knot_mask -= np.exp(-(radius/5.5)**2)*5.0
            rgb += knot_mask[...,None]*np.array([1.0,.72,.43])
        if any(k in n for k in ("plank","floor","wood","beam","timber")):
            seam = np.minimum(np.mod(x,128),128-np.mod(x,128))
            rgb -= (1-np.clip((seam-2)/6,0,1))[...,None]*np.array([18,14,10])
    elif fam in ("stone","brick"):
        if any(k in n for k in ("slate","shingle")):
            # Overlapping roof slates: staggered courses, softened lower lips,
            # dark overlap shadows and small edge chips. The course dimensions
            # divide the 512px canvas so the pattern wraps without a hard seam.
            course_y = y + 1.8*broad + .7*medium
            row = np.floor(course_y/64)
            local_y = np.mod(course_y,64)
            stagger = np.mod(row,2)*64
            course_x = x + stagger + 1.6*medium
            local_x = np.mod(course_x,128)
            edge_x = np.minimum(local_x,128-local_x)
            lower_lip = np.clip((local_y-54.0)/5.0,0,1)
            side_edge = np.clip((3.0-edge_x)/2.5,0,1)
            top_edge = np.clip((4.0-local_y)/3.0,0,1)
            slate_shadow = np.maximum(lower_lip,side_edge*.55)
            slate_face = np.clip(1.0-slate_shadow,0,1)
            chips = np.clip((np.sin(2*np.pi*(x*7+y*3)/SIZE + fine)-.985)*18,0,1)
            rgb -= slate_shadow[...,None]*np.array([19.0,18.0,16.0])
            rgb += top_edge[...,None]*np.array([5.0,5.2,5.0])
            rgb -= chips[...,None]*slate_face[...,None]*np.array([8.0,7.0,6.0])
            rgb += (2.0*broad + 1.1*medium)[...,None]*np.array([.9,.94,1.0])
        elif fam == "brick" or any(k in n for k in ("tile","roof","brick")):
            # Staggered masonry courses with gently irregular mortar joints.
            # All coordinate fields repeat at the texture boundary.
            course_y = y + 2.4*broad + 0.8*medium
            row = np.floor(course_y/64)
            local_y = np.mod(course_y,64)
            stagger = np.mod(row,2)*64
            course_x = x + stagger + 2.0*medium
            local_x = np.mod(course_x,128)
            joint_y = np.minimum(local_y,64-local_y)
            joint_x = np.minimum(local_x,128-local_x)
            horizontal_joint = np.clip((4.0-joint_y)/3.0,0,1)
            vertical_joint = np.clip((4.0-joint_x)/3.0,0,1)
            joints = np.maximum(horizontal_joint,vertical_joint)
            # Slightly varied mortar and chipped brick edges keep the courses
            # from reading as perfectly machined rectangles.
            mortar = np.clip(0.78 + 0.10*broad + 0.05*fine,0.48,1.0)
            rgb -= (joints*mortar)[...,None]*np.array([34,31,27])
            edge_wear = np.maximum(0,0.68-np.abs(fine))*np.clip(1.0-joints,0,1)
            rgb -= edge_wear[...,None]*np.array([4.5,3.8,3.0])
            face_mottle = 2.4*medium + 1.2*fine
            rgb += face_mottle[...,None]*np.array([1.0,0.94,0.82])
        else:
            # Natural stone uses broad mineral mottling, subtle strata and
            # occasional mineral seams rather than a repeated brick grid.
            strata = np.sin(2*np.pi*(y*3.0 + 3.0*broad + 0.7*medium)/SIZE)
            mineral = np.maximum(0, broad - 1.05) + np.maximum(0, -broad - 1.25)
            fissure = np.maximum(0, np.abs(np.sin(2*np.pi*(x*2.0+y*1.3)/SIZE + medium*1.4))-0.965)
            rgb += strata[...,None]*np.array([2.8,2.7,2.4])
            rgb += (2.8*medium + 1.5*fine)[...,None]*np.array([1.0,0.96,0.88])
            rgb += mineral[...,None]*np.array([3.8,3.6,3.0])
            rgb -= fissure[...,None]*np.array([11,10,8])
            pits = np.maximum(0,fine-1.45)
            rgb -= pits[...,None]*np.array([3.5,3.3,2.8])
    elif fam == "metal":
        # Metal families get different manufacturing and weathering signatures.
        # All fields are periodic so oxidation, grain and pits wrap cleanly.
        is_gold = "gold" in n
        is_silver = "silver" in n
        is_bronze = "bronze" in n or "copper" in n
        is_rune = "rune" in n or "abyssal" in n
        is_blade = any(k in n for k in ("blade", "sword", "steel", "iron"))
        if is_gold:
            # Soft hammered/cast variation with fine polishing marks.
            polish = 2.1*np.sin(2*np.pi*(x*31+y*3)/SIZE + medium*.7)
            rgb += polish[...,None]*np.array([1.0,.82,.48])
            rgb += (np.maximum(broad-.85,0)*2.0)[...,None]*np.array([1.2,.9,.3])
        elif is_silver or is_blade:
            # Directional fine abrasion, faint long scratches and restrained edge wear.
            polish = 3.0*np.sin(2*np.pi*(x*67+y*1.5)/SIZE + broad*.45)
            scratch = np.maximum(0,np.sin(2*np.pi*(x*9+y*0.7)/SIZE + medium*1.8)-.985)
            rgb += polish[...,None]*np.array([.88,.98,1.08])
            rgb -= scratch[...,None]*np.array([8,8,7])
            rgb += np.maximum(fine-1.0,0)[...,None]*np.array([2.2,2.4,2.6])
        elif is_bronze:
            # Aged copper alloy: soft dark oxide islands with restrained green-brown patina.
            patina = np.clip((broad + .45*medium - .72)*1.8,0,1)
            rgb = rgb*(1-.19*patina[...,None])
            rgb += patina[...,None]*np.array([-1.0,3.0,-2.0])
            cast = 2.0*np.sin(2*np.pi*(x*17+y*11)/SIZE + broad)
            rgb += cast[...,None]*np.array([1.0,.72,.42])
        elif is_rune:
            # Enchanted alloy remains mineral and metallic rather than glowing neon.
            bands = 2.3*np.sin(2*np.pi*(x*5-y*3)/SIZE + medium)
            rgb += bands[...,None]*np.array([.55,.5,1.25])
            rgb += np.maximum(fine-.9,0)[...,None]*np.array([2,2,4])
        else:
            # Forged iron: subtle hammer-scale mottling, fine abrasion and oxidation.
            scale = 2.0*np.sin(2*np.pi*(x*19+y*13)/SIZE + broad*1.2)
            oxide = np.clip((broad + .35*medium - 1.0)*1.7,0,1)
            rgb += scale[...,None]*np.array([1.0,.88,.72])
            rgb -= oxide[...,None]*np.array([5.0,3.2,1.8])
            rgb += np.maximum(fine-1.05,0)[...,None]*np.array([2.0,2.0,1.8])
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

    # Map role comes from reverse references in the upstream material inventory.
    if role == "normal":
        # Derive relief from the same named surface features used by the color
        # map. This keeps lighting response attached to visible seams, plates,
        # grain and mineral fractures instead of unrelated generic noise.
        h = .55*broad + .35*medium + .10*fine
        if fam == "barkwood":
            is_bark = "bark" in n or "log" in n or "tree_rings" in n
            warp = broad*.62 + medium*.18
            if is_bark:
                frequency = 20 + (seed % 5)
                cross_warp = .065*np.sin(2*np.pi*y*3/SIZE + broad*.7)
                grain_phase = 2*np.pi*x*frequency/SIZE + warp + cross_warp
                fissure_phase = 2*np.pi*x*31/SIZE + warp*1.35 + .22*medium + cross_warp
                fissures = np.clip((np.sin(fissure_phase)-.79)*2.5,0,1)
                fissures *= np.clip(.52 + .22*broad + .16*fine,0,1)
                ridges = np.maximum(0,np.sin(grain_phase*.62 + medium*.5)-.58)
                h += .055*ridges - .12*fissures
                if "stonepine" in n:
                    plate_phase = 2*np.pi*x*8/SIZE + .62*np.sin(2*np.pi*y*3/SIZE + medium*1.05) + .28*broad
                    plate_wave = np.sin(plate_phase)
                    plate_fissures = np.clip((.17-np.abs(plate_wave))*4.2,0,1)
                    plate_fissures *= np.clip(.58 + .22*medium + .12*fine,0,1)
                    plate_lift = np.maximum(0,np.sin(plate_phase + .72 + .18*fine)-.70)
                    h += .075*plate_lift - .16*plate_fissures
            else:
                frequency = 8 + (seed % 5)
                grain_phase = 2*np.pi*x*frequency/SIZE + warp + .065*np.sin(2*np.pi*y*3/SIZE + broad*.7)
                h += .045*np.sin(grain_phase) + .018*np.sin(2*np.pi*x*(frequency*2)/SIZE + medium*.75 + broad*.35)
        elif fam in ("stone", "brick"):
            if any(k in n for k in ("slate","shingle")):
                course_y = y + 1.8*broad + .7*medium
                row = np.floor(course_y/64)
                local_y = np.mod(course_y,64)
                stagger = np.mod(row,2)*64
                course_x = x + stagger + 1.6*medium
                local_x = np.mod(course_x,128)
                edge_x = np.minimum(local_x,128-local_x)
                lower_lip = np.clip((local_y-54.0)/5.0,0,1)
                side_edge = np.clip((3.0-edge_x)/2.5,0,1)
                top_edge = np.clip((4.0-local_y)/3.0,0,1)
                overlap = np.maximum(lower_lip,side_edge*.55)
                h += .085*(1.0-overlap) - .11*overlap + .035*top_edge
            elif fam == "brick" or any(k in n for k in ("tile","roof","brick")):
                course_y = y + 2.4*broad + .8*medium
                row = np.floor(course_y/64)
                local_y = np.mod(course_y,64)
                stagger = np.mod(row,2)*64
                course_x = x + stagger + 2.0*medium
                local_x = np.mod(course_x,128)
                joint_y = np.minimum(local_y,64-local_y)
                joint_x = np.minimum(local_x,128-local_x)
                joints = np.maximum(np.clip((4.0-joint_y)/3.0,0,1),np.clip((4.0-joint_x)/3.0,0,1))
                h += .10*(1.0-joints) - .12*joints
            else:
                strata = np.sin(2*np.pi*(y*3.0 + 3.0*broad + .7*medium)/SIZE)
                fissure = np.maximum(0,np.abs(np.sin(2*np.pi*(x*2.0+y*1.3)/SIZE + medium*1.4))-.965)
                pits = np.maximum(0,fine-1.45)
                h += .045*strata - .10*fissure - .025*pits
        dx = (np.roll(h,-1,1)-np.roll(h,1,1))*.5*2.2
        dy = (np.roll(h,-1,0)-np.roll(h,1,0))*.5*-2.2
        dz = np.ones_like(dx)
        length = np.sqrt(dx*dx+dy*dy+dz*dz)
        arr = np.stack([dx/length*.5+.5,dy/length*.5+.5,dz/length*.5+.5],axis=-1)
        return Image.fromarray(np.uint8(np.clip(arr*255,0,255)), "RGB")
    if role in ("displacement", "roughness", "ambient_occlusion", "shadow_alpha"):
        h = .55*broad + .3*medium + .15*fine
        center, amplitude = {"displacement": (.50, .10), "roughness": (.68, .08), "ambient_occlusion": (.82, .06), "shadow_alpha": (.85, .06)}[role]
        v = np.clip(center+h*amplitude,0,1)
        return Image.fromarray(np.uint8(v*255), "L")
    if role == "flow":
        u = .5 + .08*np.sin(2*np.pi*(x*2+y)/SIZE + broad)
        v = .5 + .08*np.cos(2*np.pi*(x+y*2)/SIZE + medium)
        z = np.full_like(u, .5)
        return Image.fromarray(np.uint8(np.clip(np.stack([u,v,z],axis=-1)*255,0,255)), "RGB")
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)), "RGB")

def infer_role(name: str, declared: set[str]) -> str:
    if len(declared) > 1:
        raise ValueError(f"Conflicting upstream map roles for {name}: {sorted(declared)}")
    if declared:
        return next(iter(declared))
    n = name.lower()
    if "ambient_occlusion" in n or n.endswith("_ao") or "_ao_" in n:
        return "ambient_occlusion"
    if "normal" in n or n.endswith("_n"):
        return "normal"
    if "flow_map" in n:
        return "flow"
    if "shadow" in n or "alpha" in n:
        return "shadow_alpha"
    if n.endswith("_d"):
        return "displacement"
    return "color"


def main():
    parser = argparse.ArgumentParser(description="Generate missing or refreshed 117 HD material maps.")
    parser.add_argument("--refresh-generated", action="store_true",
                        help="Regenerate all inventory maps except the 84 protected root-owner alpha maps.")
    args = parser.parse_args()
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    alpha_data = json.loads(ALPHA_FILES.read_text(encoding="utf-8"))
    protected = set(alpha_data["files"])
    entries = inventory["materials"]
    filenames = [entry["filename"] for entry in entries]
    if len(filenames) != len(set(filenames)):
        raise ValueError("Duplicate filenames in material inventory")
    for filename in filenames:
        if Path(filename).name != filename or not filename.endswith(".png") or filename != filename.lower():
            raise ValueError(f"Unsafe or non-canonical material filename: {filename}")
    expected = set(filenames)
    if not protected.issubset(expected):
        raise ValueError(f"Protected alpha maps missing from inventory: {sorted(protected-expected)}")

    role_keys = {"normalMap":"normal", "displacementMap":"displacement",
                 "roughnessMap":"roughness", "ambientOcclusionMap":"ambient_occlusion",
                 "flowMap":"flow", "shadowAlphaMap":"shadow_alpha"}
    declared_roles = {}
    for owner in entries:
        for key, role in role_keys.items():
            target = owner.get("declared_maps", {}).get(key)
            if target:
                declared_roles.setdefault(target, set()).add(role)
    roles = {
        entry["material"]: {infer_role(entry["material"], declared_roles.get(entry["material"], set()))}
        for entry in entries
    }

    generated = []
    for entry in entries:
        filename, name = entry["filename"], entry["material"]
        path = OUT / filename
        if filename in protected and path.exists():
            continue
        if path.exists() and not args.refresh_generated:
            continue
        image = generate(name, entry["category"], next(iter(roles[name])))
        image.save(path, format="PNG", optimize=True)
        generated.append(filename)

    for path in OUT.glob("*.png"):
        if path.name not in expected:
            path.unlink()
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest.update({
        "project":"Gielinor Realism HD",
        "generator":"tools/generate_textures.py + tools/generate_world_materials.py",
        "texture_size":f"{SIZE}x{SIZE}",
        "color_space":"sRGB",
        "method":"Original deterministic tileable procedural textures. The 84 protected root-owner alpha maps are preserved; remaining upstream material-owner maps are generated or refreshed from the checked-in 117 HD inventory.",
        "upstream_material_inventory":"materials/117hd-material-inventory.json",
        "materials":[{"name":e["material"],"file":f"materials/{e['filename']}",
                      "map":sorted(roles[e["material"]]),"size":f"{SIZE}x{SIZE}",
                      "category":e["category"],"license":"Original project-generated asset"}
                     for e in entries]
    })
    manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"Inventory: {len(entries)} owners; refreshed/generated: {len(generated)}; preserved alpha maps: {len(protected)}; unchanged: {len(entries)-len(generated)-len(protected)}")
    print(f"Updated files: {', '.join(generated)}")



if __name__ == "__main__":
    main()
