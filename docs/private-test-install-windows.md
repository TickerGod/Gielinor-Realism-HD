# Private Windows test setup (117 HD)

This is a local development override for testing Gielinor Realism HD before any official resource-pack submission. It does not install a RuneLite plugin, modify the game client, or change account/gameplay data.

## What this uses

The current 117 HD source supports two separate developer JVM properties:
- `rlhd.texture-path` points to a folder containing material texture images.
- `rlhd.materials-path` points to a replacement material-definition JSON file.

For this pack, use **only** `rlhd.texture-path`. Keep 117 HD's bundled material definitions unchanged. The pack's PNG filenames already match the lowercase material texture names in those definitions. Do not set `rlhd.materials-path`.

## Setup when a private test archive is provided

1. Close RuneLite.
2. Extract the test archive to a simple folder such as `C:\\Gielinor-Realism-HD`.
3. Confirm the extracted folder contains a `materials` folder with the pack's PNG files.
4. Open the Windows Start menu and launch **RuneLite (configure)**.
5. Find **JVM arguments**. Add this as one separate line (adjust the path only if you extracted elsewhere):

   `-Drlhd.texture-path=C:\\Gielinor-Realism-HD\\materials`

6. Save the launcher configuration and start RuneLite normally.
7. Confirm 117 HD is enabled. If the client logs show missing material files or fails to start, close RuneLite and remove the JVM argument to return to the normal setup.

## Reverting

Close RuneLite, open **RuneLite (configure)** again, and remove the `-Drlhd.texture-path=...` line. Save and relaunch. This returns 117 HD to its normal bundled texture folder.

## Important limits

- This is a developer-oriented 117 HD override, not a custom-pack option in the 117 HD settings panel.
- It changes only material textures that 117 HD actually loads by matching material name. It cannot remodel objects or change game geometry, icons, animations, or renderer-owned water settings.
- This document is for the future private test package. Do not distribute the package publicly until licensing and release checks are complete.
