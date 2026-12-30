# ffresonance-lsfg-nvn

**LSFG x2** frame generation for **Final Fantasy Resonance**, a native Switch game, on the original Nintendo Switch.

Author: **Ninh Trần** · [Tiếng Việt](README.vi.md)

> This is source code for reference, not a ready-to-install build. It has not been rebuilt from this repository yet.

## Why it is hard

Ports come with source code, so LSFG can be built in. A native game does not: it draws with NVN, Nintendo's closed graphics library, with no source and no public documentation. The work has to hook the running game and work out the shader format.

LSFG has run in this game since **21 December 2026**. At that point we knew of no one else who had done it for this game. The first public test release of leaven_nx, an LSFG tool for NVN games in general, came on 30 December 2026.

## Results, no overclock

| Where | Before | After |
|---|---|---|
| Title screen, displayed fps | 30 | **60** (30 real + 30 generated) |
| In game, displayed fps | 30 | **48** (24 real + 24 generated) |

In game the GPU is nearly full, so real frames drop from 30 to 24. This was the first in-game measurement, taken before several later fixes; reducing the GPU load is the remaining work.

## Solved

- A shader instruction decoder, written to understand the NVN format.
- LSFG shaders converted to the way NVN loads images.
- No more stripes and noise: data tables must be aligned to 256 bytes, and shared shader memory must be declared in full.
- No more flicker: the game alternates two window images by itself, so it is moved to three before generated frames are inserted.
- Status Monitor shows both real and displayed fps.

## Use

This is research code, not an installable package. It needs [SaltyNX](https://github.com/masagrator/SaltyNX) 2.1.4, `Lossless.dll` and your own copy of the game. Script paths must be edited by hand.

**There are no game files, game shaders or `Lossless.dll` here.**

## Credits

- [SaltyNX](https://github.com/masagrator/SaltyNX) by masagrator: the base for hooking the game.
- LSFG is the technology of Lossless Scaling (THS). The generation chain builds on lsfg-vk and lsfg-deko3d (GPL-3.0).

## Licence

Copyright (C) 2026 Ninh Trần, for the code of this project. GPL-3.0-or-later.

## Copyright and disclaimer

- Code written in this project is copyright Ninh Trần. **Anyone reusing it must credit "Ninh Trần" with a link to https://github.com/galasat1/ffresonance-lsfg-nvn**, keep the [NOTICE](NOTICE) file and follow GPL-3.0 (additional terms under section 7b).
- Game names, art, sound, content and trademarks belong to their respective owners. This project is not affiliated with or endorsed by the game companies, Nintendo or Lossless Scaling.
- This repository does not provide games and does not support piracy. Use it only with a copy you legally own, and check the law where you live.
- The code is provided as is, **without any warranty**. Running homebrew or overclocking can cause freezes, data loss, hardware damage or account bans. You use it at your own risk; to the extent the law allows, the author is not liable for any resulting damage.
- If you are a rights holder and believe something should be removed, please open an issue.
