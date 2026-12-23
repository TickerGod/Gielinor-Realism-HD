# Visual development roadmap

Material identifiers below were checked against the current upstream 117 HD `materials.json`. Names are renderer identifiers; not every material is used in every region.

## Completed alpha asset pass

The generator now creates 86 original seamless 512×512 maps:

- **42 base-color maps:** grass variants, dirt, gravel, seven rock families, bark, wood grain and planks, brick and tile families, stone, marble, sand, roof shingles, concrete, and related masonry.
- **31 normal maps:** for supported materials that already reference a normal-map material.
- **12 displacement maps:** for supported materials that already reference displacement.
- **1 ambient-occlusion map:** the existing Cam Torum tile AO slot.

No unsupported roughness slots or new material definitions are invented. Foliage alpha textures and specialized water/flow maps remain a later pass because they require separate transparency and shader-specific validation.

## Art direction

- Ground: natural green variation, earthy soil, fine granular breakup, subtle sand ripples.
- Rock and stone: mineral variation, restrained strata, fissures, and readable masonry.
- Timber: directional grain, weathered planks, bark grooves, and low-gloss natural color.
- Roofs and bricks: staggered tile patterns, mortar separation, and restrained bevel detail.
- Normal and height maps: modest relief intended to respond to 117 HD's existing lighting and displacement systems without glittering or exaggerated bumps.

## Asset rules

- Use original artwork or assets with explicit redistribution permission.
- Keep every filename matched to a real 117 HD material identifier.
- Preserve transparency for foliage and other cutout materials.
- Use seamless tileable textures and test them at in-game scale.
- Do not replace normal maps with color textures or invent unsupported channels.
- Record the asset type and provenance in `materials/manifest.json`.

## Remaining validation

- [x] Confirm the pack folder and metadata format against the 117 HD example pack.
- [x] Check material identifiers against upstream definitions.
- [x] Generate 512×512 PNG maps and validate dimensions and image modes in CI.
- [x] Package a resource-pack ZIP artifact.
- [ ] Inspect the refined normal maps and displacement maps for visible artifacts.
- [ ] Test in RuneLite/117 HD in Lumbridge, Varrock, Falador, forest, desert, cave, and coastal scenes.
- [ ] Compare day, dawn, dusk, night, and indoor lighting.
- [ ] Check texture tiling, alpha behavior, shadows, and performance at 1920×1080 / 60 Hz.
- [ ] Complete official resource-pack recognition and publish a versioned release.

## Current status

The alpha asset pipeline is in place and automated. The project is not yet an in-game-tested release. The final visual quality can only be confirmed after loading the pack in the actual RuneLite client.
