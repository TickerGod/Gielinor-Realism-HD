# Gielinor Realism HD

A community-made 117 HD external resource pack exploring a richer, more atmospheric medieval-fantasy presentation for Old School RuneScape.

> **Status: foundation in progress.** This repository is not yet a finished or installable release. Do not install it as a completed pack until a tagged release and tested instructions are published.

## Design goals

- Grounded medieval-fantasy art direction: natural stone, timber, soil, foliage, water, and believable lighting.
- Preserve OSRS's recognizable visual identity rather than turning Gielinor into a different game.
- Use only documented 117 HD external resource-pack capabilities.
- Aim for smooth 1920×1080 gameplay at 60 FPS on the project's reference PC (RTX 4070, Core i9-12900K, 32 GB RAM).
- Keep visual changes modular and reversible; test each material group and region before expanding.

## Compatibility and safety

This is a **resource pack**, not a standalone RuneLite plugin or modified game client. It is intended to be loaded by the official 117 HD plugin in RuneLite.

It does not contain botting, macros, input automation, gameplay assistance, packet manipulation, credential handling, account access, or game-communication changes. It should never ask for a RuneScape password, Jagex login, session token, or authenticator code.

Use the official RuneLite client and official 117 HD plugin. Never install executable files or unknown third-party clients for this project.

## Current development scope

The recognized 117 HD resource-pack workflow uses a Git repository containing pack metadata and supported resource overrides. The upstream example pack currently demonstrates a `materials/` directory and a `pack.properties` file. We will add only original or properly licensed assets, with provenance recorded.

Planned work:
1. Establish the resource-pack metadata and repository structure.
2. Create original, license-cleared material textures.
3. Add and validate material overrides against the current 117 HD material names.
4. Test appearance and performance in representative areas (Lumbridge, Varrock, Falador, forests, caves, coastlines, and varied lighting).
5. Publish a versioned release and simple installation guide only after testing.

## Reference hardware and target

- GPU: NVIDIA GeForce RTX 4070
- CPU: Intel Core i9-12900K
- RAM: 32 GB DDR4
- Display target: 1920×1080 at 60 Hz

The target is visual quality with stable frame pacing, not maximum benchmark numbers.

## Upstream references

- [117 HD source and schemas](https://github.com/117HD/RLHD)
- [Officially recognized 117 HD resource packs](https://github.com/117HD/resource-packs)
- [117 HD example resource-pack repository](https://github.com/Mark7625/rlhd-custom-resource-packs)
- [Jagex rules for client features and macros](https://legal.jagex.com/docs/rules/macro-and-client-features-not-permitted)

## Licensing

No blanket license is granted for this repository yet. Each added asset must have a recorded author/source and license. Do not assume upstream 117 HD assets or third-party textures may be redistributed.
