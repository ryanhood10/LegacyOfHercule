# The public release (started 2026-12-19)

Ryan: "It is time to launch our ROM hack to the people. its not perfect, but its in demand ... clean it, update docs, then
turn it into a patch i can release and download and they can play. we would have to test that too."

## Decisions

| question | decision |
|---|---|
| Patch format | **BPS**, written by our own `tools/bps.py` (Smart App Control blocks Flips): `create` applies the patch back and compares, `apply` refuses a wrong base ROM by its CRC32. The 2026-12-19 build's patch is 2.8 MB. |
| Base ROM | Dragon Ball Z - The Legacy of Goku II (USA), 8 MiB, CRC32 `204142e1`, SHA-1 `18e0715dec419f3501c301511530d2edcd590f8b` (`docs/roms.md`). Players bring their own dump; no ROM links. |
| Buu's Fury art (the `BUU` build flag: the tournament's imported fighters, old Hercule, Broly...) | **Kept in the patch** (Ryan, 2026-12-19: "definitely keep the buus fury art ... im not making money. they could just get me to take it down"). Free, non-commercial, with credits and a disclaimer in the README. |
| Two players | **One PC hosts the game.** The host runs mGBA (Windows) with the player-2 bridge (`p2_input.lua` + `p2_keys.py`); a second pad on that PC is player 2. Over the internet the friend joins through **Parsec**: the guest's pad shows up on the host as an XInput pad, so the same bridge reads it (Ryan: "one person hosts the game"). How Ryan and his brother play. **Mac:** the same patch and Lua; player 2's controller through `tools/p2_pad.py` (pygame), written 2026-12-19, sent to Ryan's Mac to test (`p2_keys.py` is Windows only: Win32 keyboard and XInput). `p2_input.lua` now listens on 127.0.0.1 only. |

## Research (2026-12-19)

- **Packaging:** BPS is the standard (IPS tops out at 16 MiB and has no checksum). Players patch with Rom Patcher JS
  (marcrobledo.com/RomPatcher.js, in the browser), Flips, or soft-patching (mGBA and RetroArch load `name.bps` beside
  `name.gba`). romhacking.net is read-only since 2024; homes now: GitHub Releases, itch.io, ROMhack.ing. Keep the header's
  `ALFE`: emulators and flashcarts pick the save type (8 KiB EEPROM) by it. The README tells players to give the patched ROM
  its own name and not to reuse a stock Legacy of Goku II save (our layout differs).
- **Two-player access:** in a release build player 2 comes in by the RAM word `g_p2_remote` (the Lua bridge) or the link
  cable. RetroArch and phone emulators cannot do two players (no Lua, one pad). Real hardware with a link cable and a second
  GBA in controller mode is possible in principle, never tried.
- **Hazards found:** holding L+R in the first ~10 s after power-on entered controller mode, a screen the game never leaves
  (`input.c`, `controller.c`): **fixed 2026-12-19, it now takes L+R+Select**; all our EWRAM (`coop2.cmd`, `g_p2_remote`...) was not cleared at power-on (only matters on real hardware): **fixed 2026-12-19**, `coop_ram_power_on` (`docs/coop-design.md`); the bridge
  listens on 0.0.0.0 (should be 127.0.0.1 unless remote).

## Building the release

`python -I tools/release.py <play ROM> v1.0` writes `build/release/legacy-of-hercule-v1.0.zip`: the `.bps` (applied back and
compared), `release/README.md` and `CHANGELOG.md`, `two-player/` (the Lua script, `p2_keys.py`, `p2_pad.py`, a Windows `.bat`
and a Mac `.command`) and `CHECKSUMS.txt`. It checks the base ROM's CRC32 and that no ROM-like file is in the zip. The play
ROM is a plain `make BUILD=build/<dir>` (no DEBUG_MENU, FILM_BOT or `*_TEST`).

## Plan

1. Research team (four audits): packaging, two-player access, gameplay open items for one and two players, test coverage
   and docs. Then the team is reshaped from the findings.
2. Fix pass for one and two players.
3. Docs: a player README (setup, both players' controls, the side modes, known issues, credits, disclaimer), a changelog,
   the internal docs brought up to date.
4. The patch: built from a clean release build, applied to a clean ROM three ways (our tool, Rom Patcher JS, mGBA's
   soft-patch), then a new game from the title in one and two players, save and reload.
