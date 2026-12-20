# Playing The Legacy of Hercule

**Players:** the player manual is `release/README.md` (patching your own ROM, one and two players on Windows and
Mac, Parsec, controls, difficulty, the side modes, known issues, credits). What changed from the original game is
`release/CHANGELOG.md`.

This page is for people who build the game from source. How it works inside is in `README.md` and `docs/`.

## Build the game

From Git Bash in the repo (the toolchain line is in `CLAUDE.md` "Build"):

```
make
```

That writes `build/log2-coop.gba`. It needs `roms/log2.gba` (Legacy of Goku II, USA; the checksums are in
`docs/roms.md`). Put `roms/buu.gba` (Buu's Fury) next to it too: without it, old Hercule, Broly, Super 13 and the
tournament's Buu's Fury fighters fall back to stand-in art or are left out.

Play the plain `make` build. The test flags (`DEBUG_MENU`, `WIDE`, `P2_MODE=1/2`, `SSJ_TEST`, `A16_TEST`,
`KR_TEST`, `SSJ2_TEST`, `STORY_TEST`, `FILM_BOT`, `HERCULE=0`) are for development only.

## Make the release patch

`tools/bps.py` writes and applies the BPS patch (`docs/release.md`):

```
python -I tools/bps.py create roms/log2.gba build/log2-coop.gba build/legacy-of-hercule.bps
python -I tools/bps.py apply  roms/log2.gba build/legacy-of-hercule.bps build/check.gba
python -I tools/bps.py info   build/legacy-of-hercule.bps
```

`create` applies the patch back and compares; `apply` refuses a base ROM with the wrong CRC32.

## Connect the second player (from a source checkout)

The steps are the same as in `release/README.md` section 5, with the files at their repo paths:

1. Open `build/log2-coop.gba` in mGBA 0.10 or newer (Qt).
2. Tools > Scripting, File > Load script: `tools/mgba/p2_input.lua`. (`tools/mgba/coop.lua` loads the same bridge
   plus the console helpers `peek()`, `ents()` and `p2_force`: `dofile("<repo>/tools/mgba/coop.lua")`.)
3. In a terminal: `python tools/p2_keys.py` (Windows) or `python3 tools/p2_pad.py` (macOS, Linux, Windows).

Lockstep netplay between two PCs (`tools/mgba/netplay.lua`, `tools/netplay_relay.py`) and the wide view are
developer features: `README.md` "Playing online" and "Wide view".

Savestates break after every rebuild (player 2's vtable copies hold code addresses): make new ones.
