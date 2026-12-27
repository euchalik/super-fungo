# Fungo 64 held to N64 limits (v1217) and NES letter coins (v1216), Dec 26 2026

Eric: "The n64 needs to match the style and art limitations of that system can you make sure it does?" and "The coins in nes are too big and can you make them more tall like yoshi coins"

## Rules for anything new in Fungo 64
- Textures: 32x32 or 32x64 at 16-bit color (`R64_FIT`, `r64Fit`); soft-edged ones get 8 levels of clear. Two textures at most on a triangle.
- `r64Mat` gives every basic material the three-point filter and corner fog. Anything added after `r64Build` needs `r64Mat(material)` called on it.
- Light at the corners only. Shine = a 32x32 picture looked up by surface angle (`r64CoinTex`).
- The picture is drawn at 320x240 on the TV, 240 across on an upright phone, 15-bit dithered (`r64LowOn` / `r64LowOff`), pause menu and logo included.
- Letter coins: `R64_COIN`, 266-308 triangles each, built in Blender (tools/fungo64/coin64.py). Letters colored like the coin, not white.

## Numbers
- Whole scene 72,771 -> 18,372 triangles. Ground 48,670 -> 7,370. Drawn per frame in test views: 3,500-12,200, average 7,700. A real N64 game drew roughly 500-5,000, so the widest views are still over. Fungo himself is about 2,600 of that.
- Walkable heights in `R64_TERR.h` are read off the low mesh (tools/fungo64/terr_lo.py), so feet meet the ground.

## NES letter coins
- 14 x 22 ovals, three colors each, letters 8 x 10 drawn by hand (`LETTER_PIX`, `LTR8`, `__ltrPix`), spin every 2.4 s.

## Not checked
- A real phone, frame rate, the tree climbed by hand.

## v1218-v1219 (Dec 26): his sky, and Hood as a second character
- Sky (Eric's picture, "Use this for the sky box for n64"): `R64_SKY`, `R64_CLOUD`, `R64_SUN`; built by sky64.py. Six pictures round the horizon, every other one mirrored; imgflip strip cropped off; the sun is one sprite on the side the baked light comes from (behind him at the start); a cloud floor for looking down from the tree.
- Hood 64 ("Make n64 version of Hood as a playable character at the start screen"): character id `h64`, file `hood64_add.json` laid over `hood_zb.json`, so his bones, clips, Tune, eyes and shoes are Hood's own. 1,274 triangles, one continuous body (Blender: voxel remesh + QuadriFlow, hood64.py), four 64x46 pictures at 16 colors.
- `window.__isHd()` is true for Hood in both forms, `window.__is64()` for both 64 characters. Use these, not `__charId==="scout"`.
- Pick screen: `R64S`, `r64SelStart/Draw`, `r64Pick`, after the logo. Pictures `models/f64_sel.png` (16 turns each, 104x128) captured from the game by cap.js. The last pick is remembered (`fungo64Char`).
- Ground: rock now blends into grass by corner weight (the v1217 hard edge left sawteeth at the foot of the cliffs).
