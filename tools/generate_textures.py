from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw

OUT = Path("materials")
SIZE = 512
SEED = 1172026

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

def cellular_detail(seed, cell_size):
    # Periodic Worley/Voronoi field for stone fractures and small gravel/soil clasts.
    cells = SIZE // cell_size
    rng = np.random.default_rng(seed)
    jitter_x = rng.uniform(.18,.82,(cells,cells))*cell_size
    jitter_y = rng.uniform(.18,.82,(cells,cells))*cell_size
    y,x=np.mgrid[0:SIZE,0:SIZE]
    cx=x//cell_size; cy=y//cell_size
    nearest=np.full((SIZE,SIZE),np.inf,dtype=np.float32)
    second=np.full((SIZE,SIZE),np.inf,dtype=np.float32)
    owner=np.zeros((SIZE,SIZE),dtype=np.int32)
    for oy in (-1,0,1):
        for ox in (-1,0,1):
            ix=(cx+ox)%cells; iy=(cy+oy)%cells
            px=ix*cell_size+jitter_x[iy,ix]
            py=iy*cell_size+jitter_y[iy,ix]
            dx=(x-px+SIZE/2)%SIZE-SIZE/2
            dy=(y-py+SIZE/2)%SIZE-SIZE/2
            dist=np.sqrt(dx*dx+dy*dy)
            closer=dist<nearest
            second=np.where(closer,nearest,np.minimum(second,dist))
            nearest=np.minimum(nearest,dist)
            owner=np.where(closer,iy*cells+ix,owner)
    return nearest,second-nearest,owner

BASE = {
    "grass_1":(76,108,51),"grass_2":(87,112,58),"grass_3":(63,94,46),
    "dirt_1":(112,82,56),"dirt_2":(96,71,51),"gravel":(119,113,99),
    "rock_1":(119,116,106),"rock_2":(105,102,96),"rock_3":(126,121,111),
    "rock_4":(97,98,94),"rock_5":(135,126,110),"rock_6":(112,119,119),"rock_7":(123,115,101),
    "bark":(91,62,39),"wood_grain":(126,85,51),"wood_grain_2":(119,79,48),"wood_grain_3":(107,70,43),
    "brick_path":(124,105,83),"falador_path_brick":(133,112,88),"hd_brick":(133,91,68),
    "jagged_stone_tile":(111,106,95),"lassar_undercity_tiles":(105,100,94),
    "sand_1":(177,153,111),"sand_2":(190,164,118),"sand_3":(164,143,104),
    "marble_1":(160,151,137),"marble_2":(137,145,149),"marble_3":(151,138,125),"marble_4":(171,166,154),
    "hd_roof_shingles_red":(100,63,52),"hd_roof_shingles_gray":(100,105,106),
    "hd_wood_planks_1":(118,82,54),"hd_wood_planks_2":(102,73,49),
    "hd_stone_pattern":(120,116,107),"hd_simple_grain_wood":(120,82,51),
    "hd_concrete":(132,129,119),"stone":(119,116,106),"smooth_stone":(143,140,130),
    "wall_stone":(119,115,104),"hd_sand_brick":(166,139,101),
    "hd_roof_brick_tile":(126,81,61),"cam_torum_tiles":(110,105,98),
}

NORMALS = {
    "dirt_1_n":"dirt_1","dirt_2_n":"dirt_2","gravel_n":"gravel",
    "sand_1_n":"sand_1","sand_2_n":"sand_2","sand_3_n":"sand_3",
    **{f"rock_{i}_n":f"rock_{i}" for i in range(1,7)},
    "brick_path_n":"brick_path","falador_path_brick_n":"falador_path_brick",
    "jagged_stone_tile_n":"jagged_stone_tile","marble_4_n":"marble_4",
    "bark_n":"bark","wood_grain_2_n":"wood_grain_2","wood_grain_3_n":"wood_grain_3",
    "hd_brick_n":"hd_brick","hd_roof_shingles_n":"hd_roof_shingles_red",
    "hd_simple_grain_wood_n":"hd_simple_grain_wood","hd_stone_pattern_n":"hd_stone_pattern",
    "stone_n":"stone","wall_stone_n":"wall_stone",
    "hd_wood_planks_1_n":"hd_wood_planks_1","hd_wood_planks_2_n":"hd_wood_planks_2",
    "hd_roof_brick_tile_n":"hd_roof_brick_tile","hd_sand_brick_n":"hd_sand_brick",
    "lassar_undercity_tile_n":"lassar_undercity_tiles","hd_concrete_n":"hd_concrete",
}

DISPLACEMENT = {
    "rock_3_d":"rock_3","rock_4_d":"rock_4","rock_5_d":"rock_5",
    "falador_path_brick_d":"falador_path_brick","jagged_stone_tile_d":"jagged_stone_tile",
    "lassar_undercity_tile_d":"lassar_undercity_tiles","wood_grain_3_d":"wood_grain_3",
    "hd_brick_d":"hd_brick","hd_roof_shingles_d":"hd_roof_shingles_red",
    "hd_simple_grain_wood_d":"hd_simple_grain_wood","hd_stone_pattern_d":"hd_stone_pattern",
    "hd_concrete_d":"hd_concrete",
}

def fields(name, seed):
    rng = np.random.default_rng(seed)
    return (periodic_noise(rng,SIZE,6),periodic_noise(rng,SIZE,22),
            periodic_noise(rng,SIZE,75),periodic_noise(rng,SIZE,175))

def height_field(name, seed):
    broad,mid,fine,micro = fields(name,seed)
    y,x=np.mgrid[0:SIZE,0:SIZE]
    h=.34*broad+.40*mid+.20*fine+.06*micro
    if name.startswith("rock") or name in ("stone","smooth_stone","wall_stone","hd_stone_pattern","jagged_stone_tile","hd_concrete"):
        dist,gap,owner=cellular_detail(seed+17,64)
        h += .22*np.sin(owner*12.9898)-.38*np.exp(-gap/1.6)
    elif name == "gravel":
        dist,gap,owner=cellular_detail(seed+19,16)
        h += .14*np.clip((7.5-dist)/4.0,0,1)-.04*np.exp(-((dist-7.5)**2)/2.0)
    elif name.startswith("dirt"):
        dist,gap,owner=cellular_detail(seed+23,16)
        h += .08*np.clip(gap/4.0,0,1)-.05*np.exp(-gap/1.0)
    if name.startswith("grass"):
        h += .12*np.sin(2*np.pi*(x*13+y*3)/SIZE)
    elif name.startswith("rock") or name in ("stone","smooth_stone","wall_stone","hd_stone_pattern","jagged_stone_tile"):
        h += .24*np.sin(2*np.pi*(x*6+y*2)/SIZE+broad)
        h += .10*np.maximum(0,.22-np.abs(np.sin(2*np.pi*(x*17+y*5)/SIZE+mid)))
    elif "brick" in name or name in ("cam_torum_tiles","lassar_undercity_tiles"):
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        h += .45*np.clip((d-2)/10,0,1)
    elif "wood" in name or name == "bark":
        h += .24*np.sin(2*np.pi*x*13/SIZE+broad)
    elif name.startswith("hd_roof_shingles") or name == "hd_roof_brick_tile":
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        h += .45*np.clip((d-2)/10,0,1)
    elif name.startswith("sand"):
        h += .18*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad)
    elif name.startswith("marble"):
        h += .10*np.exp(-np.abs(np.sin(2*np.pi*(x*5+y*2)/SIZE+broad*2))*12)
    return h.astype(np.float32)

def draw_grass_blades(image, seed):
    # Draw fine, curved blades on a supersampled canvas; wrap copies keep edges tileable.
    scale=2
    canvas=image.resize((SIZE*scale,SIZE*scale),Image.Resampling.BICUBIC)
    draw=ImageDraw.Draw(canvas)
    rng=np.random.default_rng(seed+991)
    palette=[(43,78,31),(54,94,37),(70,112,43),(91,130,51),(111,143,62),(128,151,70)]
    for _ in range(1400):
        x=float(rng.uniform(0,SIZE)); y=float(rng.uniform(0,SIZE))
        height=float(rng.uniform(8,30)); curve=float(rng.uniform(-7,7))
        width=int(rng.integers(1,3))*scale
        color=palette[int(rng.integers(0,len(palette)))]
        points=[(x*scale,y*scale),
                ((x+curve*.45)*scale,(y-height*.55)*scale),
                ((x+curve)*scale,(y-height)*scale)]
        highlight=tuple(min(255,int(c*1.22+8)) for c in color)
        for sx in (-SIZE,0,SIZE):
            for sy in (-SIZE,0,SIZE):
                shifted=[(px+sx*scale,py+sy*scale) for px,py in points]
                draw.line(shifted,fill=color,width=width,joint="curve")
                if width>=4:
                    draw.line(shifted[1:],fill=highlight,width=1)
    return canvas.resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def draw_gravel_pebbles(image, seed):
    # Small irregular, wrapped stones rather than a cracked-earth Voronoi pattern.
    scale=2
    canvas=image.resize((SIZE*scale,SIZE*scale),Image.Resampling.BICUBIC)
    draw=ImageDraw.Draw(canvas)
    cell_size=16
    cells=SIZE//cell_size
    rng=np.random.default_rng(seed+19)
    jitter_x=rng.uniform(.18,.82,(cells,cells))*cell_size
    jitter_y=rng.uniform(.18,.82,(cells,cells))*cell_size
    for iy in range(cells):
        for ix in range(cells):
            cx=ix*cell_size+jitter_x[iy,ix]
            cy=iy*cell_size+jitter_y[iy,ix]
            rx=float(rng.uniform(4.0,7.0))
            ry=float(rng.uniform(3.0,5.8))
            angle=float(rng.uniform(0,2*np.pi))
            angles=np.linspace(0,2*np.pi,8,endpoint=False)+angle
            radii=rng.uniform(.78,1.12,8)
            points=[]
            for a,radius in zip(angles,radii):
                px=cx+np.cos(a)*rx*radius
                py=cy+np.sin(a)*ry*radius
                points.append((px*scale,py*scale))
            delta=int(rng.integers(-17,18))
            fill=(int(np.clip(119+delta,0,255)),
                  int(np.clip(113+delta*.92,0,255)),
                  int(np.clip(99+delta*.72,0,255)))
            outline=tuple(max(0,c-14) for c in fill)
            highlight=tuple(min(255,c+12) for c in fill)
            for sx in (-SIZE,0,SIZE):
                for sy in (-SIZE,0,SIZE):
                    shifted=[(px+sx*scale,py+sy*scale) for px,py in points]
                    draw.polygon(shifted,fill=fill,outline=outline)
                    p1,p2=shifted[0],shifted[1]
                    draw.line([p1,p2],fill=highlight,width=1)
    return canvas.resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def color_texture(name, seed):
    broad,mid,fine,micro=fields(name,seed)
    y,x=np.mgrid[0:SIZE,0:SIZE]
    base=np.array(BASE[name],dtype=np.float32)
    value=2.8*broad+4.0*mid+4.0*fine+2.2*micro
    rgb=base+value[...,None]*np.array([1.0,.98,.86])

    if name.startswith("grass"):
        blades=sum(a*np.sin(2*np.pi*(x*fx+y*fy)/SIZE+phase+mid*.25)
                   for fx,fy,phase,a in [(13,3,.4,2.2),(19,5,1.7,1.6),(29,2,2.4,1.1),(37,7,.9,.8)])
        rgb+=blades[...,None]*np.array([.8,1.15,.55])
        rgb+=np.maximum(fine-.55,0)[...,None]*np.array([1.5,3.8,.35])
    elif name.startswith("dirt"):
        dist,gap,owner=cellular_detail(seed+23,16)
        clod=np.clip(gap/4.0,0,1)
        edge=np.exp(-gap/1.0)
        shade=np.sin(owner*12.9898)*2.5
        rgb+=clod[...,None]*np.array([6.0,4.8,3.2])+shade[...,None]*np.array([.8,.65,.45])
        rgb-=edge[...,None]*np.array([5.0,4.0,2.8])
        rgb+=np.maximum(fine-.5,0)[...,None]*np.array([3.5,2.6,1.5])
        rgb-=np.maximum(-micro-.8,0)[...,None]*np.array([3.0,2.2,1.4])
    elif name.startswith("rock") or name in ("stone","smooth_stone","wall_stone","hd_stone_pattern","jagged_stone_tile","hd_concrete"):
        dist,gap,owner=cellular_detail(seed+17,64)
        shade=np.sin(owner*12.9898)*8.0
        crack=np.exp(-gap/1.7)
        strata=2.8*np.sin(2*np.pi*(x*6+y*2)/SIZE+broad*.9+mid*.25)
        rgb+=shade[...,None]*np.array([1.0,1.0,.92])+strata[...,None]*np.array([1.0,1.0,.93])
        rgb-=crack[...,None]*np.array([24.0,22.0,19.0])
    elif name in ("bark","wood_grain","wood_grain_2","wood_grain_3","hd_wood_planks_1","hd_wood_planks_2","hd_simple_grain_wood"):
        grain=16.0*np.sin(2*np.pi*x*13/SIZE+broad*.7)+8.0*np.sin(2*np.pi*x*39/SIZE+mid*.5)
        rgb+=grain[...,None]*np.array([1.2,.92,.64])
        if name=="bark":
            grooves=np.sin(2*np.pi*x*29/SIZE+broad*1.2)
            rgb+=grooves[...,None]*np.array([5.0,3.5,2.0])
        else:
            dx=np.minimum(np.mod(x-128,256),np.mod(128-x,256))
            dy=np.minimum(np.mod(y-128,256),np.mod(128-y,256))
            knots=np.exp(-((dx**2)/520+(dy**2)/1700))*7.0
            rgb-=knots[...,None]*np.array([1.2,1.0,.7])
            if name not in ("wood_grain",):
                seam=np.minimum(np.mod(x,128),128-np.mod(x,128))
                board_edge=np.clip((seam-2)/5,0,1)
                rgb-=(1-board_edge)[...,None]*np.array([13.0,10.0,7.0])
    elif name.startswith("hd_roof_shingles") or name=="hd_roof_brick_tile":
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        rgb-=(1-np.clip((d-2)/9,0,1))[...,None]*np.array([36.0,32.0,28.0])
        rgb+=np.exp(-((d-5.0)**2)/12.0)[...,None]*np.array([4.0,3.0,2.0])
    elif "brick" in name or name in ("cam_torum_tiles","lassar_undercity_tiles"):
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        edge=np.clip((d-2)/9,0,1)
        rgb-=(1-edge)[...,None]*np.array([40.0,36.0,31.0])
        rgb+=np.exp(-((d-5.0)**2)/12.0)[...,None]*np.array([4.5,3.5,2.5])
    elif name.startswith("sand"):
        ripple=3.2*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad*1.2+mid*.3)
        rgb+=ripple[...,None]*np.array([1.05,1.0,.82])
    elif name.startswith("marble"):
        vein=np.exp(-np.abs(np.sin(2*np.pi*(x*5+y*2)/SIZE+broad*2.1+mid*.4))*13)
        rgb+=(vein*8.0)[...,None]*np.array([1.0,1.0,1.05])

    image=Image.fromarray(np.uint8(np.clip(rgb,0,255)),"RGB")
    if name.startswith("grass"):
        image=draw_grass_blades(image,seed)
    elif name=="gravel":
        image=draw_gravel_pebbles(image,seed)
    return image

def normal_height_field(name, seed):
    broad,mid,fine,micro=fields(name,seed)
    y,x=np.mgrid[0:SIZE,0:SIZE]
    # Keep high-frequency grain out of the normal map; it creates glitter rather than believable relief.
    h=.60*broad+.32*mid+.08*fine
    if name.startswith("grass"):
        h += .20*np.sin(2*np.pi*(x*13+y*3)/SIZE)+.08*np.sin(2*np.pi*(x*29+y*7)/SIZE)
    elif name.startswith("rock") or name in ("stone","smooth_stone","wall_stone","hd_stone_pattern","jagged_stone_tile","hd_concrete"):
        dist,gap,owner=cellular_detail(seed+17,64)
        h += .22*np.sin(owner*12.9898)-.38*np.exp(-gap/1.6)
        h += .28*np.sin(2*np.pi*(x*6+y*2)/SIZE+broad)
        h += .12*np.maximum(0,.22-np.abs(np.sin(2*np.pi*(x*17+y*5)/SIZE+mid)))
    elif name == "gravel":
        dist,gap,owner=cellular_detail(seed+19,16)
        h += .14*np.clip((7.5-dist)/4.0,0,1)-.04*np.exp(-((dist-7.5)**2)/2.0)
    elif name.startswith("dirt"):
        dist,gap,owner=cellular_detail(seed+23,16)
        h += .08*np.clip(gap/4.0,0,1)-.05*np.exp(-gap/1.0)
    elif "brick" in name or name in ("cam_torum_tiles","lassar_undercity_tiles"):
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        h += .70*np.clip((d-2)/10,0,1)
    elif "wood" in name or name=="bark":
        h += .34*np.sin(2*np.pi*x*13/SIZE+broad)+.14*np.sin(2*np.pi*x*39/SIZE+mid)
    elif name.startswith("hd_roof_shingles") or name=="hd_roof_brick_tile":
        row=np.floor(y/64); off=np.mod(x+np.mod(row,2)*64,128)
        d=np.minimum.reduce([off,128-off,np.mod(y,64),64-np.mod(y,64)])
        h += .65*np.clip((d-2)/10,0,1)
    elif name.startswith("sand"):
        h += .20*np.sin(2*np.pi*(x*7+y*2)/SIZE+broad)
    elif name.startswith("marble"):
        h += .12*np.exp(-np.abs(np.sin(2*np.pi*(x*5+y*2)/SIZE+broad*2))*12)
    return h.astype(np.float32)

def normal_texture(height, strength=10.0):
    dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.5
    dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.5
    # The pack texture loader mirrors color textures horizontally; invert that tangent axis here.
    nx=dx*strength
    ny=-dy*strength
    nz=np.ones_like(nx)
    length=np.sqrt(nx*nx+ny*ny+nz*nz)
    nx,ny,nz=nx/length,ny/length,nz/length
    rgb=np.stack([(nx*.5+.5),(ny*.5+.5),(nz*.5+.5)],axis=-1)
    return Image.fromarray(np.uint8(np.clip(rgb*255,0,255)),"RGB")

def gray_texture(height, contrast=0.18):
    v=np.clip(.5+(height-height.mean())*contrast,0,1)
    return Image.fromarray(np.uint8(v*255),"L")

OUT.mkdir(parents=True,exist_ok=True)
manifest={"project":"Gielinor Realism HD","generator":"tools/generate_textures.py","texture_size":f"{SIZE}x{SIZE}","color_space":"sRGB","method":"Original deterministic seamless procedural color, tangent-space normal, and height textures. No third-party source assets.","materials":[]}
for i,name in enumerate(BASE):
    seed=SEED+i*101
    color_texture(name,seed).save(OUT/f"{name}.png",format="PNG",optimize=True)
    manifest["materials"].append({"name":name.upper(),"file":f"materials/{name}.png","map":"base_color","size":f"{SIZE}x{SIZE}","license":"Original project-generated asset"})
for i,(map_name,base_name) in enumerate(NORMALS.items()):
    height=normal_height_field(base_name,SEED+(list(BASE).index(base_name))*101)
    normal_texture(height, strength=3.5).save(OUT/f"{map_name}.png",format="PNG",optimize=True)
    manifest["materials"].append({"name":map_name.upper(),"file":f"materials/{map_name}.png","map":"normal","size":f"{SIZE}x{SIZE}","license":"Original project-generated asset"})
for i,(map_name,base_name) in enumerate(DISPLACEMENT.items()):
    height=height_field(base_name,SEED+(list(BASE).index(base_name))*101)
    gray_texture(height,contrast=.24).save(OUT/f"{map_name}.png",format="PNG",optimize=True)
    manifest["materials"].append({"name":map_name.upper(),"file":f"materials/{map_name}.png","map":"height_displacement","size":f"{SIZE}x{SIZE}","license":"Original project-generated asset"})
# Existing 117 HD AO slot for Cam Torum tile materials.
h=height_field("cam_torum_tiles",SEED+(list(BASE).index("cam_torum_tiles"))*101)
ao=np.clip(0.78-(h-h.mean())*.16,0,1)
Image.fromarray(np.uint8(ao*255),"L").save(OUT/"cam_torum_tile_ao.png",format="PNG",optimize=True)
manifest["materials"].append({"name":"CAM_TORUM_TILE_AO","file":"materials/cam_torum_tile_ao.png","map":"ambient_occlusion","size":f"{SIZE}x{SIZE}","license":"Original project-generated asset"})
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(f"Generated {len(manifest['materials'])} original 512px material maps.")
