# Gielinor Realism HD

An original external material resource pack for the approved RuneLite + 117 HD renderer. Its goal is a more believable, natural medieval-fantasy world while preserving Old School RuneScape's recognizable visual identity.

> **Development status:** whole-world material inventory coverage is generated and Build 84 passed automated validation. Build 85 is testing a refinement to foliage and wood grain. The project is still a private development build, has not been tested in live gameplay by the user, and is not officially recognized by the 117 HD resource-pack registry.

## Visual direction

Prioritize convincing real-world material character within 117 HD's existing rendering and resource-pack limits:
- Natural variation and restrained surface detail rather than obvious procedural repetition.
- Distinct wood species, bark, masonry, stone, metals, fabrics, vegetation, and water-related textures.
- Seamless tiling and correct map roles.
- Preserve OSRS proportions, silhouettes, colors, and overall identity.

## Material coverage

The checked-in upstream inventory contains **419 root material owners**. The generated pack provides one 512×512 PNG for each inventory owner:
- **84 protected original alpha-pass maps** retained from the initial hand-tuned texture set.
- **335 additional inventory maps** generated or refreshed by the whole-world material generator.
- **100 upstream map references** resolve to inventory owners in the automated build.

Coverage includes architecture and POH surfaces, roofs and masonry, timber and doors, vegetation and seasonal foliage, rock and geological materials, water-related textures and detail maps, snow and ice, metals, fabrics, ropes, props, equipment-related shared materials, and decorative/special materials.

**Material coverage is not model coverage.** A shared material can affect many models, while other objects use vertex colors, vanilla textures, or materials not uniquely assigned to that object. The pack cannot guarantee a unique texture change for every building, POH object, ore, tool, weapon, armour piece, boat, or item.

## Technical limits

This is an external 117 HD resource pack, not a standalone plugin or modified game client. It replaces only texture files loaded by existing 117 HD material definitions. It cannot remodel geometry, change UVs, edit animations or item icons, add shaders, or change renderer-owned water parameters such as water-type colors, opacity, Fresnel/specular response, or animation settings.

The texture sources are generated at 512×512; 117 HD applies its configured runtime texture resolution. Actual visual quality, alpha behavior, mipmapping, lighting, and performance must be checked in the RuneLite client.

## Build and validation

The GitHub Actions workflow on the `world-overhaul` branch:
- Generates original material maps and preserves the protected alpha assets.
- Verifies all 419 inventory files are present as 512×512 PNGs with supported image modes.
- Checks 100 upstream map references and 838 horizontal/vertical seam comparisons.
- Runs material quality checks, dependency auditing, and a static security audit.
- Produces a private ZIP artifact and labelled contact sheet.

A passing automated build is not proof of perceptual quality in-game or proof of zero security vulnerabilities. The current dependency scan has one documented Pillow advisory exclusion because no patched PyPI release was identified when the workflow was last checked; the affected ImageMath path is not used by this project.

## Private testing and release gate

Use only the official RuneLite client and official 117 HD plugin. The Windows private-test guide uses the supported `rlhd.texture-path` developer override and does not replace 117 HD material definitions.

Before calling the pack complete:
1. Inspect normal and displacement maps at realistic viewing scale.
2. Load it in RuneLite/117 HD and check representative cities, forests, mines, caves, desert, coastal areas, buildings, and POH.
3. Compare day, night, and indoor lighting; check alpha cutouts, seams, shadows, and frame pacing.
4. Fix issues found during the user's private test.

No official registry submission or public redistribution is authorized until the project license is finalized and the user explicitly approves that release step.

## Project references

- [117 HD source and schemas](https://github.com/117HD/RLHD)
- [Official 117 HD resource-pack registry](https://github.com/117HD/resource-packs)
- [117 HD example resource-pack repository](https://github.com/Mark7625/resource-packs)
