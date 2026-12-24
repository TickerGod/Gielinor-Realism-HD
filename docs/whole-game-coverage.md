# Whole-game visual coverage plan

Gielinor Realism HD targets every material texture exposed by the current approved 117 HD renderer inventory, rather than limiting the project to terrain.

## Material families included

- Architecture and POH surfaces: brick, stone, marble, concrete, roofs, slate, tiles, roads, doors, wood, floors, bookcases, glass, iron bars, paintings, and decorative surfaces.
- Vegetation: grass, foliage, species-specific leaves, seasonal leaves, bark, moss, and timber.
- Mining and geology: rock families, stone, gravel, sand, sandstone, gems, metallic surfaces, and cave/undercity materials.
- Water and environmental effects: open/shelf/deep/trench water families, stormy and biome-specific waters, water normals, caustics, foam, flow, droplets, ice, snow, lava, and magma.
- Equipment and item surfaces: all equipment/item material identifiers present in the upstream material inventory, including cape, blade, whip, staff, metallic, fabric, hide, and other shared materials.
- Skilling, sailing, and world props: rope, net, burlap, hay, crates, planks, wooden fittings, and all other shared prop materials exposed by 117 HD.
- Decorative and special materials: clan icons, paintings, hieroglyphics, webs, skulls, fog and other special material owners.

## Important distinction: material coverage is not model coverage

The upstream material inventory contains material definitions, not a complete list of every object or item that uses them. One shared material may be used by many models; many OSRS models use vertex colors or vanilla textures and do not expose a replaceable 117 HD material texture. A generated texture therefore improves every model that actually references that material, but it does not mean every item, POH object, armour piece, or building has an individually replaceable texture.

This project does not modify model geometry, UVs, animations, game code, item icons, object definitions, or gameplay. It remains a visual-only external texture pack for the approved RuneLite/117 HD renderer.

## Water-specific limitation

The texture pack can replace material textures and referenced detail maps. Water colors, transparency, Fresnel/specular response, animation parameters, and other water-type behavior are renderer-owned settings and cannot be fully changed by an external texture pack.

## Build validation

The development build compares the actual PNG filenames against the checked-in upstream 117 HD material inventory, checks every image is a 512x512 PNG, and packages the generated set as a GitHub Actions artifact. The build is isolated to the `world-overhaul` branch; it does not update the existing `main` or `pack-release` branches.
