# 117 HD quality preset (1080p / 60 Hz)

Reference system: RTX 4070, Intel Core i9-12900K, 32 GB RAM, 1920×1080 display at 60 Hz.

This is a quality-first starting point. The settings below use options present in the current upstream 117 HD configuration. Actual performance and visual quality still need to be checked in-game.

## Recommended settings

| 117 HD setting | Starting value | Why |
|---|---:|---|
| Unlock FPS | On | Removes the 50 FPS cap affecting some game content and dynamic lighting. |
| VSync mode | Adaptive | Lets the client synchronize to the display when supported. |
| FPS target | 60 if VSync is Off | The FPS target only applies when Unlock FPS is On and VSync is Off. |
| Draw distance | 120 tiles | Noticeably wider view without immediately using the maximum. |
| Detail distance | 100 tiles | Keeps animated models visible at a slightly shorter range. |
| Anisotropic filtering | 16 | Reduces blur on angled ground and wall textures. |
| Normal mapping | On | Uses material surface normals for lighting. |
| Parallax occlusion mapping | On | Adds apparent depth to supported materials; uses more GPU. |
| Model textures | On | Enables HD model materials. |
| Ground textures | On | Enables HD ground materials. |
| Texture resolution | 256 px | Highest resolution currently exposed by 117 HD. |
| Ground blending | On | Blends ground colors and textures between neighboring tiles. |
| Shadow quality | Ultra (8K) | High-quality shadow maps. |
| Shadow filtering | Smooth high | Good shadow edge quality without the extra cost of soft-shadow PCSS. |
| Water sun & moon reflections | On | Retains water highlights. |
| Underwater caustics | On | Adds underwater light patterns. |

## If performance drops

Change only one setting at a time:

1. Reduce Draw distance from 120 to 100, then 80 if needed.
2. Reduce Shadow quality from Ultra (8K) to High (4K).
3. If needed, turn Parallax occlusion mapping Off.

Keep texture resolution at 256 and anisotropic filtering at 16 unless you have a specific performance problem.

## Notes

- These are 117 HD renderer settings, not settings added by this resource pack.
- The pack replaces supported material maps; it does not add geometry or change the renderer.
- The 512×512 source maps are downscaled by 117 HD to the selected in-game texture resolution.
- Validate the preset in Lumbridge, Varrock, Falador, a forest, a desert, a cave, and a coastal area before treating it as final.
