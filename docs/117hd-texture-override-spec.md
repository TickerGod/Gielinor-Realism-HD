# 117 HD texture override compatibility specification

Status: source-verified against the current 117 HD `master` implementation on 2026-12-23.

## Confirmed loader contract

117 HD does not load a generic manifest of arbitrary texture names. Its material definitions determine the texture names:

- `Material.getTextureName()` returns the material's name in lowercase (unless the material is `NONE` or a vanilla fallback).
- `TextureManager` searches the configured texture folder for `<lowercase-material-name>.png`, then `.jpg`.
- The default folder is the plugin's bundled `scene/textures` resource folder. The folder can be redirected in development using the JVM property `rlhd.texture-path` (see `TextureManager.TEXTURE_PATH` and `ResourcePath.path`).
- A material's `normalMap`, `displacementMap`, `roughnessMap`, `ambientOcclusionMap`, `flowMap`, and `shadowAlphaMap` properties reference other material definitions. Their corresponding lower-case material names are loaded as separate texture files.
- 117 HD's texture resolution setting scales loaded images to the configured square texture size at runtime. The current implementation uses a single image per material texture name; it does not read a generic `manifest.json` to associate arbitrary map filenames with material IDs.

Relevant upstream source:
- `src/main/java/rs117/hd/scene/materials/Material.java` — `getTextureName()`
- `src/main/java/rs117/hd/scene/TextureManager.java` — supported extensions and texture-folder loading
- `src/main/java/rs117/hd/scene/MaterialManager.java` — material map resolution and upload
- `src/main/java/rs117/hd/utils/ResourcePath.java` — `rlhd.texture-path` folder override
- `src/main/resources/rs117/hd/scene/materials.json` — material definitions and map relationships

## Consequence for Gielinor Realism HD

The current alpha's generic filenames and manifest are useful as a generated-artifact inventory, but they are **not by themselves a verified drop-in 117 HD texture override layout**. Before calling the alpha directly compatible, the build must emit the exact lower-case filenames that match real 117 HD material names, with the correct image format and folder structure. Do not rename map types into guessed suffixes and assume the loader will consume them.

The generator should therefore use a checked-in material inventory extracted from the upstream material definitions. For each target material, record:
- exact upstream material identifier;
- exact lower-case filename;
- whether the material is a color texture or a map-only helper;
- map relationships declared by 117 HD;
- project generation status and validation status.

Do not invent new material identifiers or assume the renderer will load a texture merely because a PNG exists.

## What this enables

This contract makes it possible to target far more than terrain: building surfaces, timber, roof materials, foliage, rocks, ores where separately mapped, ropes, cloth, crates, tools/equipment materials, and many other model surfaces can be overridden **when the corresponding 117 HD material is actually assigned to those models**.

It does not mean every item or model has its own texture. Many OSRS models use flat vertex colors, shared vanilla textures, or materials not uniquely associated with an item. A resource texture override cannot change geometry, model UVs, item icons, model topology, rigging, or animations.

## Map and renderer limitations

The material class supports references to normal, displacement, roughness, ambient-occlusion, flow, and shadow-alpha maps, but only where the upstream material definition declares and uses those references. A standalone file named `<material>_n.png` is not automatically used as a normal map unless a material definition references a normal-map material by name.

Water appearance is split between material textures and renderer-owned water-type definitions. Texture files can improve supported water surface/detail maps, caustics, foam, and flow maps where referenced. They cannot independently change water-type colors, opacity, Fresnel/specular settings, animation timing, or other water renderer parameters.

## Development gate

Before expanding the alpha archive, update the generator and validation to use the verified material inventory. Keep development on the `world-overhaul` branch and preserve the existing alpha and `pack-release` branch. Do not submit to the official resource-pack registry until redistribution licensing is explicitly settled.
