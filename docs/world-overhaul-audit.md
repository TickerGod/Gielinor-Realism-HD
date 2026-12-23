# Gielinor Realism HD — full-world material audit

Status: development planning and upstream compatibility audit. This document is based on the current 117 HD `materials.json` and `water_types.json` definitions. It is not a claim that every listed identifier is already overridden by this pack.

## Scope

The goal is to cover every material family that the external 117 HD resource-pack format can safely replace, while preserving OSRS's original visual identity. Work must target existing upstream identifiers only. No new shaders, renderer code, game assets, geometry, animations, gameplay logic, or client modifications are in scope.

## Tree and vegetation materials

The current upstream material definitions expose these useful families:

- General foliage: `LEAVES_1`, `LEAF_VEINS`, `LEAF_VEINS_LIGHT`, `LEAF_VEINS_VERY_LIGHT`, `LEAF_VEINS_DARK`, `LEAF_VEINS_DARKER`, `LEAF_VEINS_DARKEST`.
- Existing tree/leaf variants: `LEAVES_SIDE`, `LEAVES_SIDE_ALT`, `LEAVES_TOP`, `LEAVES_TOP_ALT`, `SEASONLESS_LEAVES_SIDE`, `SEASONLESS_LEAVES_TOP`, `SEASONLESS_WILLOW_LEAVES`, `SEASONLESS_MAPLE_LEAVES`.
- Seasonal foliage: yellow, orange, red, autumn, winter, and diseased leaf variants.
- Species-specific families: acacia, stonepine, jatoba, camphor, ironwood, rosewood, darkwood, frosty, and autumn tree families.
- Bark: `BARK`, `BARK_N`, `BARK_STONEPINE`, `BARK_STONEPINE_N`, `BARK_STONEPINE_2`, `SEMI_LIGHT_BARK`, `LIGHT_BARK`, `VERY_LIGHT_BARK`.
- Timber: `WOOD_GRAIN`, `WOOD_GRAIN_2`, `WOOD_GRAIN_3` and their normal/light/dark variants; `WOOD_PLANKS_1`, `HD_WOOD_PLANKS_1`, `HD_WOOD_PLANKS_2`, `HD_SIMPLE_GRAIN_WOOD`, `DARK_WOOD`, `CLEAN_WOOD_FLOOR`.

Target look: believable bark fissures, species-appropriate leaf structure and color, leaf translucency preserved, subtle veins, natural seasonal variation, weathered cut timber, and distinct wood species. Alpha/transparency and double-sided foliage behavior must remain intact.

## Mining, ores, gems, and rock

Existing upstream rock families include:

- `ROCK_1` through `ROCK_7`, with supported normal/height and light/dark/smooth variants.
- Ore variants: `ROCK_3_ORE`, `ROCK_4_ORE`, `ROCK_5_ORE`.
- Gem material: `GEM_STONE`.
- Metallic families: `METALLIC_1`, `METALLIC_2`, their normal, gloss, semi-gloss, smooth, and lighting variants.
- Additional cave and geological surfaces: `STONE`, `SMOOTH_STONE`, `WALL_STONE`, `JAGGED_STONE_TILE`, `LASSAR_UNDERCITY_TILES`, `GRAVEL`, and `SANDSTONE`.

Target look: distinct geological strata and fracture scales; ore-bearing rock should read as stone first with embedded mineral seams/crystals. Preserve the original ore identity and palette rather than inventing new item art. Copper/tin/iron/coal/silver/gold/mithril/adamantite/runite and gem deposit appearances must be individually checked in-game to determine which supported material identifiers they actually use. Do not assume every ore has its own texture identifier.

## Water and underwater environments

The upstream material list includes water flow, underwater flow, caustics, foam, water normals, open water, shelf, drop-off, deep, trench, stormy, sunbaked, profane, cursed, scalding, icy, endless, crystal, fetid, tangled, and jagged water material families. The separate water-type definitions include:

- General: `WATER`, `WATER_FLAT`, `PLAIN_WATER`, `DARK_BLUE_WATER`, `LIGHT_BLUE_WATER`, `CAVE_WATER`, `CAVE_WATER_MURKY`, `CAVE_WATER_SWAMP`.
- Special: swamp, Motherlode Mine, poison waste, black tar, blood, ice, muddy water, sludge, abyssal bile, Whisperer water, Araxxor waste, and fish-tank water.
- Region/environment families: open, shelf, drop-off, deep, trench, stormy, sunbaked, profane, cursed, scalding, icy, endless, crystal, fetid, tangled, and jagged variants.

Water appearance is not texture-only. Water type parameters control surface/depth colors, opacity, Fresnel, specular response, normal strength, foam, and animation duration. Those definitions are renderer-owned and are not editable by a standard external material texture pack. Only supported texture assets can be changed in this project.

## Ships, docks, and sailing-related surfaces

Existing material families that can contribute to boats and waterfront structures include timber/planks, `ROPE` and its light/dark variants, `SAIL_CLOTH` and its light/smooth variants, `BURLAP`, `NET`, `CRATE`, `IRON_BARS`, stone, brick, and the water families above.

Whether a specific boat hull, sail, mast, dock prop, or sailing object changes depends on which material identifier its model actually uses. A resource pack cannot remodel the vessel or change rigging geometry/animation. Verify representative in-game assets before assigning a material family.

## Other world materials

Continue coverage across grass, dirt, gravel, sand, snow, ice, mud, lava/magma, stone, marble, brick, roof tiles, roads, carpets, cloth, rope, metal, glass, hay, crates, pottery, webbing, bones, and cave/undercity surfaces where the upstream material definitions expose a replaceable identifier.

## Production and QA rules

1. Read the current upstream material and water-type definitions before each generation pass.
2. Generate only for confirmed upstream identifiers; never invent IDs.
3. Preserve transparency, alpha cutouts, UV orientation, tiling, and expected normal-map convention.
4. Use distinct material palettes and scale-appropriate detail; avoid a single generic rock/wood texture reused everywhere.
5. Validate seams, mipmaps, normal direction, contrast, and texture scale.
6. Test in RuneLite/117 HD at 1080p/60 Hz in representative regions: forest, deciduous forest, mining sites, caves, coastal water, rivers, harbors, boats, snowy areas, swamp, and underwater scenes.
7. Record any material that cannot be changed because it is baked into model geometry, uses unsupported renderer logic, or is not exposed to resource packs.

## Explicit exclusions

No standalone plugin, modified RuneLite client, game-code changes, botting, macros, automation, packet manipulation, login/session access, new geometry, model replacement, or animation replacement. The project remains an external 117 HD resource pack.
