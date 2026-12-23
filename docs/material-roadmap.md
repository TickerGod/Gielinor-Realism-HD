# Visual development roadmap

This document records the first-pass material targets checked against the current 117 HD `materials.json`. Names are identifiers from upstream, not promises that every surface in-game uses each material.

## Pass 1: high-visibility overworld surfaces

| Visual family | 117 HD material identifiers | Art direction |
|---|---|---|
| Grass | `GRASS_1`, `GRASS_2`, `GRASS_3`, `COLORED_GRASS` | Natural green variation, fine organic detail, restrained saturation |
| Soil | `DIRT_1`, `DIRT_2` | Earthy brown, subtle granular breakup, no noisy high-contrast speckling |
| Gravel | `GRAVEL` | Small irregular stones, neutral warm-grey palette |
| Rock | `ROCK_1` through `ROCK_7` | Layered mineral tones, believable roughness, distinct families |
| Bark | `BARK`, `BARK_STONEPINE` | Vertical grain, varied brown values, low gloss |
| Timber | `WOOD_GRAIN`, `WOOD_GRAIN_2`, `WOOD_GRAIN_3`, `HD_WOOD_PLANKS_1`, `HD_WOOD_PLANKS_2` | Weathered timber with readable grain and restrained highlights |
| Masonry | `BRICK_PATH`, `FALADOR_PATH_BRICK`, `HD_BRICK`, `STONE`, `WALL_STONE` | Believable medieval stonework, mortar separation, controlled contrast |
| Roofs | `HD_ROOF_SHINGLES_RED`, `HD_ROOF_SHINGLES_GRAY`, `HD_ROOF_BRICK_TILE` | Aged slate, clay tile, and weathered shingles |

## Pass 2: regional materials

- Sand and sandstone: `SAND_1` through `SAND_5`, `SANDSTONE`, `HD_SAND_BRICK`.
- Marble and polished stone: `MARBLE_1` through `MARBLE_4`, with existing gloss variants preserved where appropriate.
- Foliage: preserve the separate leaf and seasonal material families; avoid replacing them with a single generic leaf texture.
- Snow and ice: retain the existing normal-map relationships and seasonal variants.
- Water: preserve 117 HD's water rendering and flow maps; tune only assets and material properties that the supported pack format actually exposes.

## Asset rules

- Use original artwork or assets with explicit redistribution permission.
- Keep base-color and normal-map naming consistent with the 117 HD material identifiers.
- Preserve transparency for foliage and other cutout materials.
- Use seamless tileable textures and test them at in-game scale; avoid obvious repeating stamps.
- Do not replace normal maps with color textures or invent unsupported channels.
- Record the author, source, and license for every imported asset.

## Validation checklist

- [ ] Pack metadata parses and is accepted by the 117 HD pack workflow.
- [ ] Every texture filename maps to a real current material identifier.
- [ ] Texture dimensions and formats load correctly.
- [ ] No visible seams, stretching, excessive tiling, or alpha halos.
- [ ] Compare day, dawn, dusk, night, and indoor lighting.
- [ ] Check Lumbridge, Varrock, Falador, forest, desert, cave, and coastal scenes.
- [ ] Check frame pacing at 1920×1080 / 60 Hz with the RTX 4070 reference system.
- [ ] Confirm no crashes, missing textures, or persistent visual artifacts.

## Current status

The repository has its initial pack metadata and documentation. No texture overrides have been added yet, so this is not an installable visual release.
