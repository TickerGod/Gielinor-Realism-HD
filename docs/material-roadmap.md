# Visual development roadmap

## Current whole-world pass

The checked-in upstream 117 HD material inventory contains **419 root material owners**. The generator emits one 512×512 PNG for each inventory filename:
- 84 protected original alpha-pass maps are preserved.
- 335 additional material maps are generated or refreshed by `tools/generate_world_materials.py`.
- 100 upstream material-map references resolve to root owners.

The pack covers supported material families across architecture and POH surfaces, vegetation, timber, mining/geology, water-related textures, snow/ice, lava/magma, equipment-related shared materials, fabrics, ropes, props, and decorative materials.

## Art direction

- **Ground and vegetation:** believable natural color variation, readable leaf/canopy breakup, grass detail, and species/seasonal distinctions without noisy blotches.
- **Bark and timber:** longitudinal fibers, species-specific color, restrained knots, weathering, and irregular bark fissures; avoid synthetic wavy or marbled grain.
- **Rock and stone:** mineral mottling, scale-appropriate fracture and pits, restrained strata, and distinct geology.
- **Brick and roofs:** staggered courses, mortar separation, edge wear, and subtle relief.
- **Metals and fabrics:** material-specific manufacturing, abrasion, weave, and weathering.
- **Water and environmental surfaces:** use only texture/detail maps referenced by existing 117 HD materials; renderer-owned water behavior remains out of scope.
- **Normal and displacement maps:** restrained relief intended to work with existing 117 HD lighting and displacement behavior.

## Asset rules

- Generate original artwork or use assets with explicit redistribution permission.
- Use only exact material identifiers in the checked-in upstream inventory.
- Preserve the 84 protected alpha maps and their transparency.
- Keep map roles correct; do not substitute color textures for normal, flow, displacement, roughness, AO, or shadow-alpha maps.
- Keep textures periodic and validate horizontal and vertical seams.
- Do not invent unsupported material definitions or renderer features.
- Record file, map role, category, and provenance in `materials/manifest.json`.

## Automated validation

Build 84 passed:
- Exact 419-file inventory and 512×512 PNG checks.
- 100 upstream map-reference resolution checks.
- 838 horizontal/vertical tiling comparisons.
- Material quality checks and preview-sheet generation.
- Dependency and static security checks.

Build 85 refines foliage variation and reduces excessive wood/bark warping. Its results must pass the same pipeline before being considered a better candidate.

The Pillow scan currently has one documented advisory exclusion because a patched PyPI release was not identified; this is a known limitation, not a claim of zero vulnerabilities.

## Remaining release gates

- [ ] Review Build 85 preview and compare it with Build 84.
- [ ] Inspect normal and displacement maps for artifacts at realistic viewing scale.
- [ ] User private in-game test in Lumbridge, Varrock, Falador, forests, desert, mines, caves, coastal scenes, and POH.
- [ ] Compare day, dawn, dusk, night, and indoor lighting.
- [ ] Check alpha cutouts, tiling, shadows, texture resolution, and performance.
- [ ] Fix issues from the private test and prepare a clean private test archive.
- [ ] Finalize project licensing before public redistribution.
- [ ] Obtain explicit user approval before any official registry submission.

## Current status

Automated whole-world material coverage is in place. Build 84 passed and Build 85 is the current refinement build. The project is **not yet in-game-tested, not release-certified, and not officially recognized**. A generated texture only affects models that actually reference its material; this is not a guarantee of unique texture coverage for every game object or item.
