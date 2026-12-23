# Testing recipes

Two emulators, two ROM builds. The stock co-op ROM (`build/log2-coop.gba`) runs in the Windows
mGBA (Qt, Lua scripting works there). The wide ROM (`build/log2-wide.gba`) needs the fork in
`tools/mgba-wide`, built and run inside WSL Ubuntu (Smart App Control blocks it on Windows); the
fork's Lua runtime never fires frame callbacks, so player 2 goes in through a native TCP pad and
inspection goes through the GDB stub.


**Recipes on this page** (pick the first that fits; story work is almost always headless):

| section | use it for |
|---|---|
| Full regression | before merging or handing Ryan a build: every chapter and tournament script, both modes, one command |
| Frame time and OAM probe | lag, frame budget, OBJ count, what vanished and why, which function eats the frame: alone vs with player 2, on any map |
| Story chapters, headless | any story chapter or scene: scripted input, Map Test with flag presets, screenshots, RAM peeks |
| Scene staging | who stands, walks and talks in our added scenes for every lineup (one player, two, any selectable character): `staging_*.txt` |
| Cinematic helpers | `CoopCall 37`'s moves (dash, strikes, exchange, charge, blasts, beam struggle, poses, looks): every op for many bodies, self-checking; filming a move or the demo scene and looking at it |
| Tournament moves | the opponents' kits, the move library, Rumble mode (test commands 26 / 27) |
| Tournament fight fixes | knock-back per punch, the fall at HP 0, a Rumble finished by real hits, Energy Steal, the playables' lead |
| Tournament flow films | a whole tournament filmed shot by shot with the engine's phase: transitions, pops, the curtain |
| Tournament perfecting pass (tny) | the Rumble announcer's captions, his walks off and on, the turn change's reload, walking speed per playable |
| Tournament bracket | 8, 16 and 8-team brackets filmed, the page's slide, the skip, BG2's map back, frame stalls on a screen |
| Tournament scenes | the ring's lines staged (who faces whom, the speaker's pose, the box clear of him, the announcer's microphone, the champions' hop) in every lineup, and the plaza's welcome |
| Tournament of 32 | 16 teams: the menu's locks, the draw, the blocks and the final four filmed, whole tournaments by pad presses |
| Tournament in co-op | every tournament with player 2 in, the director and picks by pad presses, to the record and the prize |
| Team combos: the runner | a team combo started directly (test command 33), filmed: the frozen fight, damage, the knock-down, control back |
| Team combos: the tuned eight | every combo once, filmed a shot every 8 frames, each with its damage at equal attacker stats |
| Team combos: the leftovers | the kits' own moves in their colours filmed, Android 16 and Super 13 held as bystanders, Cell Jr.'s copies' facings |
| Gero's computer / Broly chapter / Time Chamber waves and Roshi's sparring | the three ten-day-wait features, end to end |
| Hercule's beam pose | a sprite pose seen in a stock scene, other facings, player 2 in a control state |
| The ending to the title, The ending to Select Game, Player 2 joins in a scene | the ending's return to the title, then Load / New Game in both modes; a test command left pending over the ending (dropped by Select Game); player 2's pad on mid-scene |
| Power-on junk | our EWRAM full of junk at power-on (real hardware): cleared before use |
| Soft reset | A+B+Select+Start then a load (two players, one player) or a new game; the stale player-2 crash it fixed |
| Several fork instances at once (slots) | running the WSL fork beside other sessions |
| WSL fork (wide ROM), Fork helpers | real-time play, the wide view, gdb peeks, pad keys, teleport |
| Boss pairs, Android 16 boss fight, Super Android 13 | fights with the autopilot and hit logs; Super 13's specials, rage, explosion, rates against the twin Cells |
| Krillin / old Hercule tests | the playable-character test triggers |
| Tournament fighters (art-new) | the five new tournament bodies as opponents on AI set 21 and as player 1's body, portrait 127 |
| New maps (zone 15) | building and warping to the new maps |
| Arctic route (headless) | the post-game arctic: world-map landing and star, every exit, the save pad, OBJ VRAM |
| Tournament grounds (headless) | Papaya Island: the world-map landing, the welcome, both pads, every exit, the flight sign, the board, the director, the waiting room's fighters |
| Tournament art (Buu's Fury imports) | any new fighter sprite: spawn it as an opponent from a RAM record, fight, hit test, OBJ VRAM with giants |
| GDB stub | crash causes ("Jumped to invalid address"), breakpoints, traces |
| Windows mGBA (stock ROM) | the stock-size ROM with Lua helpers |
| Map visits | the map-visit bits kept out of the party entries, Super Saiyan 2 Gohan's four abilities after many map loads (the FFFFFFFE crash), an old save's repair and the bits' save record |
| Art checks: every frame in game | any changed sprite record: all its frames through the game's loader, the entity list checked; Hercule's flight |
| Hercule's shooting poses | the Gun's and the Ki Blast's poses in every facing, both players, both forms, old Hercule (`hercule_shoot.txt`) |
| The summit's flight spot during the fight | no world map while Super 13 fights, both players and alone; the flight back after his explosion and after the fight (`summit_flight.txt`) |
| Savestates, Reading screenshots, Ghidra headless | supporting tools |

Test commands (warp, spawn, win a fight) and RAM words: `docs/ids.md`.

## Art checks: every frame in game (headless, 2026-11-06, `docs/art-audit.md`)

```
wsl -d Ubuntu -u root -- bash -c "cd /mnt/f/MeltyCreations/<checkout> && gcc -O2 -o /root/st_headless tools/headless/st_headless.c ..."   # once: the runner needs `pose` / `entmove`
python -I tools/artsheet.py build/<dir>/log2-coop.gba build/<dir>/coop.sym OUT.png --ids 165,9 --scale 4      # the frames as data
python tools/headless/art_poses.py build/<dir>/log2-coop.gba build/<dir>/coop.sym build/<dir>/hl/menu.ss --ids 165,160 --out build/<dir>/hl
python tools/headless/st_expect.py tools/headless/hercule_fly.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4   # in regfull.sh
```

`art_poses.py` warps to the yard of zone 15 area 3 (as `tny_artnew.txt`), stands an actor of each sprite 48 px left of
player 1 (test command 3, then the runner's `entmove SPRITE DX DY`) and holds it in every group x facing x frame the
built record has with `pose SPRITE GROUP FACING FRAME [N]`: a standing body's state shows frame 0 of its group pointer
(+0x4C) while its timer (+0x12) is 0, so the runner writes a four-pointer group of its own into `coop2.boss_rec`
(0x0203FD6C, a test's scratch) whose frame 0 is the wanted descriptor, and re-pokes group, facing and timer before each
of N frames (3). The game's own loader decompresses every frame into the entity's OBJ slot, so a bad blob, a frame larger
than the record's slot or a descriptor past an array shows as garbage, a CRASH line or a damaged entity list. Out:
`art_<id>.png` (+ `_x3`), one row a group, each cell labelled facing and frame; `art_<id>.out` the runner's output. Pass
(the tool exits 1 otherwise): no CRASH, every pose "1 bodies", the `ents` list the same before, after and 120 frames
later, every vtable in the ROM. A private runner: `ST_HEADLESS=/root/<name>` (with `MSYS_NO_PATHCONV=1` in Git Bash).
2026-11-06: 72 (groups 3, 9, 12, 18), 157, 160, 163, 165, 175, 180, 240: ok. `hercule_fly.txt`: Hercule as player 1
takes a flight circle (zone 3 area 3); the fly state 0x03002130 is checked and his facing held left and right for a few
frames of the real flight (the circle flies him up the map).

## Map visits (headless, 2026-11-06, branch `nb-crash`; `docs/party-8-slots.md` "The map-visit bank")

```
python tools/headless/st_expect.py tools/headless/map_visits.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4   # in regfull.sh
```

Self-checking, 25 checks. A: Super Saiyan 2 Gohan as player 1 (slot 8 poked as `ssj2_join` leaves him, Map Test 13) through
eight real map loads chosen so each old bit hits a field (9/1 his fourth ability, 8/22 the first, 7/24 EXP bit 31, 7/25
flags bit 0, 13/2 flag 21, 2/27 and 2/33 slot 7's list, 3/11 his HP): his entry from +4, slot 7's tail and flags 0-63 as
they were, the bits in `g_map_visits` (found through the pause map's shadow table: `deref T 0x08017E40`, `deref V T+0x1C`,
the bit of map id n at `V + 0xE7 + n / 8`). B: his four abilities in a row with L between them (index 1, 2, 3, 0; EP spent
by each). C: a save as an old build left it (joined, bits in EP, the row, EXP, flags and abilities), saved through the town's
pad (Map Test 7, (540, 256): the tutorial's first save), soft reset, loaded: his entry back to the join's, 3/11's bit back from
the slot's record and 13/2's clear. D: a slot 8 that never joined (flag 195 clear) with bits in it loads empty. On the build
before the fix 20 of the 25 fail (and Ryan's crash itself: the summit's lineup S, `staging_arctic.txt`'s poke, three L presses:
`CRASH ... r15=fffffffe`, r6 = 0x08900400 the table entry of ability 64).

A real save's slots, before and after a fix that touches the load: `chamber_save.py load ROM SAVE --out DIR --base OLD_ROM` (it
works on a copy) and compare the party blocks.

## Video with sound (headless, 2026-12-21, `rec`)

`rec PATH` in a runner script writes every frame from then on to `PATH.rgb` (240x160 rgb24) and its sound to `PATH.pcm`
(s16le stereo 48000 Hz, read from mGBA's two audio channels) until `rec off`. Build a runner with it (st_headless.c
header, e.g. `-o /root/st_rec`), then mux with ffmpeg:

```
ffmpeg -f rawvideo -pix_fmt rgb24 -s 240x160 -framerate 59.7275 -i X.rgb -f s16le -ar 48000 -ac 2 -i X.pcm -vf scale=1440:960:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -shortest X.mp4
```

Raw files are large (about 115 KB a frame: 3.5 min is 1.4 GB); keep them in `build/`. A watchable boss fight: an
`A16_TEST=1` build, `poke16 0x0203FD44 1` (the autopilot), players' HP refilled every second, the boss's HP lowered
with test command 18 to reach each phase. The Super 13 before/after videos (2026-12-21) were made so.

## Workshop order (headless, `tools/headless/ws_order.py`, 2026-12-21)

The ten-day wait's two stock errands can be done in either order: Cell's TV broadcast (zone 6 area 16, flag 157) and
Bulma's Scouter talk in Dr. Briefs' workshop (zone 6 area 5, flag 156). The second of the two runs the stock
"Meanwhile..." scene (Goku joins as player 1, warp to the Lookout). The Gero chapter's workshop scene (flag 420) must
come after both. `ws_order.py` plays three cases from the story chain's save after Perfect Cell: broadcast first with
the Scouter Note in hand, broadcast first with nothing, Bulma first. It checks 156 / 158 / 420 and player 1 after each
step. Self-checking (FAIL lines, exit 1); in `regfull.sh` when the chain's save is there.

```
python -I tools/headless/ws_order.py build/<dir>/log2-coop.gba build/<dir>t/chain1/chain_1p_07_ch7_cell.sav --out build/<dir>/ws
```

It fails on v1.0.5 (the chapter started before Bulma's talk, and Goku took over in the middle of it).

## Full regression (headless, `tools/headless/regfull.sh`)

**The runner (2026-12-22):** the script exports `ST_HEADLESS=/root/st_rec` (the runner with `cartrw` and `rec`) unless you set
another; on the old default `/root/st_headless` every save step fails (`smoke_1p.sav: not an 8 KiB EEPROM file`, the
chain stops after its first stage, `ws_order` cannot load).

**Stopping a parallel run (2026-11-13):** stopping the background shell does not stop `xargs.exe`: it goes on launching tests, and a ROM
rebuilt meanwhile is seen stale in WSL (a state made on one ROM then jumps to an invalid address on the other). Kill it all first:
`taskkill //F //IM xargs.exe`, then `wsl -d Ubuntu -u root -- pkill -f st_headless`, then the cache drop, then rebuild `menu.ss`.

Every chapter and tournament script on a `DEBUG_MENU=1` build, co-op as written plus `arctic_summit`, `postgame` and
`ch9_gero` again with player 2 off (and `ch9_gero_1k` alone as Krillin, `ch9_gero_sw` co-op with 16 as player 1), then the prologue on the play ROM (`build/log2-coop.gba`, or `PLAY=<rom>`
for a private one, e.g. `make BUILD=build/<dir>/play` then `PLAY=build/<dir>/play/log2-coop.gba bash ...`). About
15 minutes; run it in the background.

```
make BUILD=build/<dir> DEBUG_MENU=1 && make
python tools/headless/st_test.py tools/headless/mkmenu.txt build/<dir>/log2-coop.gba --out build/<dir>/hl
bash tools/headless/regfull.sh build/<dir>
```

Out: `build/<dir>/hl/reg.log` (a `## name` block per script with its echoes, map lines and peeks). Pass: no
TIMEOUT / CRASH / FAIL line (the script greps them at the end; 37 blocks on 2026-10-25, 42 on 2026-11-01 with `wm_landmark`, 50 later that day, `softreset` the last). A new script goes into its
list. Known flaky: `tny_artbuu`'s hit test (one fighter may take no punch). Tests that depend on a seeded draw break
when code adds `rnd()` calls in the engine (2026-10-25: the Rumble announcer's variety now uses the frame counter).

**Release checks (2026-12-19):** the script also runs `trophy.txt`, `arctic_route.txt`, `release_smoke.py` and `chain.py 1p` on
the play ROM (`CHAIN=0` skips the chain, about 40 minutes), `chain.py 2p` when `FILM=<a FILM_BOT=1 build>` is given, and
`chamber_save.py load` on `SAVE` (default Ryan's play save, else the chain's `chain_1p_11_arctic.sav`; a missing file is a FAIL,
no longer "skipped"). The chain and the smoke need a runner with `cartrw` (below): `ST_HEADLESS=<it>` (from Git Bash also
`MSYS2_ENV_CONV_EXCL=ST_HEADLESS`, or the path is rewritten).

## Release smoke (headless, 2026-12-19, `tools/headless/release_smoke.py`)

What a player of the v1.0 patch does first, on the play ROM:

```
python -I tools/headless/release_smoke.py build/<dir>/play/log2-coop.gba roms/log2.gba --out build/<dir>/smoke
```

It makes `release.bps` with `tools/bps.py` (create, apply, SHA-1 of the result against the ROM), then four runs through
`st_expect.py`: `smoke_1p` (power-on with no savestate and an empty cartridge file, new game, difficulty Hard, 1 Player, free
movement, a warp to the town's save pad, a save, `reset`, the Select Game load, the map, party and difficulty checked),
`smoke_2p` (the same with player 2's pad: Easy, 2 Players, player 2's entity before the save and after the load, `coop.p2` set),
`smoke_lr` (L+R held at power-on: the game starts as usual) and `smoke_lrs` (L+R+Select: the controller mode's loop,
`controller_main`'s pc range from `coop.sym`). Exit 0 = clean; about a minute.

**`cartrw PATH` (st_headless.c, 2026-12-19):** the cartridge file the game writes, read at power-on and written by every save
(mGBA's `mCoreLoadSaveFile`, writable, then a reset), so a test can save, reset and load like a player and keep the file.
`cartout` does not work on this libmgba (its `savedataClone` reads the wrong slot of the core struct); use `cartrw`.
Rebuild the runner after pulling (`gcc ... tools/headless/st_headless.c`, the command at the top of the file).

## Transformed players (headless, 2026-12-21)

`super` puts player 1's and player 2's slots on their transformed display row (when they have one) with 900 EP, taken at the next map
load: put it before a story warp to play the scene as someone who transformed first. The runner prints `NULLPOSE` when a listed body
stands on a pose its record lacks, and `peek guard_log` (address in `coop.sym`) counts commands dropped and poses replaced by
`src/coop/guard.c`: both should stay 0 in our scenes.

## Story chain (headless, 2026-12-19, `tools/headless/chain.py`)

A new game played forward chapter by chapter on the play ROM (one player) and on a `FILM_BOT=1` build (two players), each stage
starting from the cartridge file the stage before saved: power-on, Select Game, the players question, then the chapter's
triggers by test warps, A through the dialogue, bosses won by test command 7 (or the Cell Games' queued wins), its end flags
checked, a save at the town's pad, and the file checked (slot 0's checksum, the pad's map, written by this stage).

```
python -I tools/headless/chain.py 1p build/<dir>/play/log2-coop.gba --out build/<dir>/chain1 [--from 05] [--to 09] [--list]
python -I tools/headless/chain.py 2p build/<film>/log2-coop.gba --out build/<dir>/chain2
```

Stages: 00 the new game to Krillin's visit, 01 chapter 1 (the spirit, Frieza's landing, Goku's arrival), 02 West City, 03
Vegeta (the space duel with two players), 04 Piccolo (Gero's stages, the lab, the road), 05 the Lookout, the fusion, Gingertown,
06 the basement, Goku's waking, the chamber duel, the island and the Lookout, 07 Semi-Perfect and Perfect Cell, 08 Cell's broadcast
(walked into: its trigger fires on entering, not on a spawn) running on into the stock "Meanwhile..." scene (Dende on the Lookout:
Goku joins, flag 158) and Gero's computer, 09 the Cell Games, 10 the wishes, 11 the Arctic summit, 12 the finale, the epilogue,
the title, Select Game (checked waiting: no question, no player entity, no test command), a load and a press in front of Dende. The side
modes branch off a stage's save and write none: x1 Papaya Island (landing, welcome, flight spot back), x2 the Time Chamber (door,
gate with six lights, Popo's room, Popo won, the door home), x3 Krillin's cliff (the beach pad there, the
cliff's bottom exit down to the shore, the pad there again, the cliff's pad back), x4
the trophy hall (the door's question, six statues, its door back), x5 the Broly ride (from 08's save: the ship there and home).
Out: `chain_<mode>_<stage>.txt / .log / .png / .sav`; the saves are fixtures for other tests (`chamber_save.py` uses 11's).
Run times (2026-12-19): 1-4 minutes a stage, about 40 minutes a mode.

Not played, set by flags (the "gap" lines in each log): the lessons and the parade, Trunks' zone 10 capsule, the basement's
entrance, the wait's opening at Capsule Corp (155, 156: 16's memory, Bulma's Scouter), the Dragon Ball hunt (191), the stock trophies
(302, 303, 305, 306) and Krillin's (383, which needs him at level 50), the Broly chapter's opening (400; x5 only).

Every test warp checks its command was taken (`coop2.cmd` reads 0 afterwards), pressing A while it waits (`stepz` on the command:
no press when it was taken): test commands are taken at the entity list's next update (`enemies.c` `coop_debug_tick`), which a
story scene or a box holds still, the scene word or not (a narration, Gohan's Super Saiyan 2 notice, King Triceratops' end), so a
warp poked under a box waited (2026-12-20: under Dende's "Come talk to me" box it waited through the whole ending and ran on
Select Game; `ending_select.txt`). Where A would answer a question (Dende's), the stage closes the box itself first.

**Findings of 2026-12-20 (branch `rel-fix`):** the "crash after the ending" and "Goku never joins before the Cell Games" were the
chain's own doing. Goku joins in the stock scene at 0x083DBDD4 ("Meanwhile... Goku and Gohan had emerged...": `SetCharacterInPartyFlag
4`, the selectable bit, level 35, player 1, flag 158), which Cell's broadcast jumps to when the Scouter is had (flag 156) and Bulma's
Scouter talk jumps to when the broadcast was seen (157): either order of the two errands reaches it, and our `broly_tv` keeps the
stock jump. The chain set 157 by hand and never saw it.

## Frame time and OAM probe (headless, 2026-11-02, `docs/perfect-pass.md` 11.4, 11.6)

Reads the emulated machine's own clock, so the numbers are what any mGBA runs the game at. mGBA caps at 60 fps: a frame
that does not reach the wait before the next VBlank is a lagged one and the game drops to 30 fps. Budget: 280896 cycles a
frame. What the host adds (Parsec, the Lua pad script, its own speed) is not in these numbers.

```
make BUILD=build/<dir> DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/<dir>/log2-coop.gba --out build/<dir>/hl
python tools/headless/perf_budget.py build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl     # self-checking, FAIL on a miss (in regfull.sh)
ST_HEADLESS=/root/st_perf python tools/headless/perf_probe.py table build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl [--spots wc_first,wc_talk]   # every spot alone and in co-op, as a table
python tools/headless/perf_probe.py hot TRACE build/<dir>/log2-coop.gba --top 25    # a `ptrace` rolled up by function
```

`perf_budget.py`'s forced evictions (West City's arrival, test command 45): 4 KB held, the pack makes the room and nobody on screen goes (since 2026-11-06); 8 KB held (`forced_full`), the pack cannot, some of the crowd goes one at a time and the players stay. `perf_budget.py` builds its own runner (`/root/st_perf`, from `st_headless.c`, when older than the source); the `perf`
commands are not in a `/root/st_headless` built before them. From Git Bash set `MSYS_NO_PATHCONV=1` before
`ST_HEADLESS=/root/...`, or the path gets rewritten. The spots are `tools/headless/perf_spots.txt` (runner scripts with
`{P2}` for `p2 0` / `p2 off`).

Runner commands (`st_headless.c`): `perf N LABEL`; `perfstart` / `perfstop LABEL` around any commands (a scene with A
mashed); `perflog FILE` / `perflog off` one line per frame (`frame busy vcount objs linecost cut ents`, `LAG` on a
missed frame); `oam` the OBJs on screen; `vram [all]` OBJ VRAM's free space, with `all` every block in address order and
its entity; `ptrace N FILE` the cycles per pc. To profile a spot: its script up to the `perf` line, then
`ptrace 3000000 FILE` (about 40 frames), then `perf_probe.py hot`.

A `perf` line: `frames` run, `ticks` (main-loop iterations, the runner hooks the Halt in the game's wait, swi at
0x08020D6E), `lag` (VBlanks the main loop missed), `busy avg` / `max` (cycles from VBlank to that wait, VBlank handler
included, and % of a frame), `oam max / avg` (OBJs hardware OAM showed, by mGBA's own culling rule), `shadow` (the fullest
OAM shadow at the wait; 0 while a modal draws without the list), `line max` (the worst scanline's OBJ cycles against the
hardware's 1210, 954 with H-blank free), `cut` (OBJs that limit cut), `ents max` and `drop` (the list's largest fall in
one frame: a text box's eviction shows here, a map change too; 1 is the map's name leaving).

The floor: the stock title screen runs 17 %, our empty map (zone 1 area 3, nothing on it) 30 % alone and 32 % in co-op
(`light`), so the probe reads sense on a known-light map. Numbers per spot before and after the 2026-11-02 fix:
`docs/perfect-pass.md` 11.6.

## Savestates

`build/log2-coop.ss1`: zone 2 area 7 (wolf map, debug Map Test), level-40 party, Piccolo is
player 1 (active slot 1), Gohan is player 2 (slot 0); Hercule is slot 5. `ss2`: prologue Flight
Circle. A state made with build A crashes under build B as soon as player 2 acts (its vtable copy in
EWRAM holds code addresses), so re-make states after rebuilding the same ROM name; the fork reports
"Savestate is for a different version" and still loads it. The debug menu (`DEBUG_MENU=1`) appears
after 30 s idle on the title (1800 frames, checked at 0x08000434), about 75 s from power-on; its Area number is the index inside the zone's entry block.

## Windows mGBA (stock ROM)

```
tools\mgba_run.ps1 [-NoStates]        # restarts mGBA on build\log2-run.gba (mGBA locks the file it runs)
python tools\p2_keys.py               # player 2: IJKL move, O=A, U=B, [ ]=L R, N=Select, M=Start; or the first XInput pad to press a button
python tools\mgba_cmd.py "seq('DOWN:4 WAIT:20 A:4')"   # focus-free pad/state/screenshot commands
```

A second instance beside another session's: start `mGBA.exe <your copy>` yourself (never
`mgba_run.ps1`, which kills every mGBA), load `cmd_server.lua` with `cmd_server_port = 7781` set first
(and a frame callback writing `p2_force` to `0x0203FF00` instead of `coop.lua`, whose bridge binds
7777), then `mgba_cmd.py --port=7781`. Lua typed through PowerShell loses double quotes: use single
quotes. `mgba_script.ps1` clicks Tools > Scripting by client coordinates, so the window must be in
front and unobstructed (pin it topmost first); it also fails if `mgba_window.ps1` was dot-sourced
earlier in the same process. The savestate you load may have the Dragon Radar open: `seq('START:4')`.

Console helpers (Tools > Scripting, `dofile(".../tools/mgba/coop.lua")`): `peek()` co-op state,
`ents()` entity list, `p2_force = 0x8001` pad override, `spd()`, `lowhp()`, `actor(n)`. Write Lua
with single quotes only when it goes through PowerShell. Another session may own this window: do not
SendKeys to it; use the TCP command server.

## WSL fork (wide ROM)

```
wsl -d Ubuntu -u root -- bash /mnt/f/MeltyCreations/log2/tools/mgba-wide/build-wsl.sh      # once / after fork edits
wsl -d Ubuntu -u root -- bash -c "cd /root/mgba-build/sdl && MGBA_P2=1 MGBA_P2_PORT=7778 ./mgba -2 -t /mnt/f/MeltyCreations/log2/build/log2-coop.ss1 /mnt/f/MeltyCreations/log2/build/ssj/log2-wide.gba > /root/mgba-runN.log 2>&1"
python tools\p2_keys.py --port 7778                                   # keep one sender running; it reconnects
tools\win_keys.ps1 "N:200 WAIT:1200 M:200 WAIT:500" -Title "mGBA (Ubuntu)"   # keys go to the focused window AND the global sender
tools\win_shot.ps1 build\x.png -Title "mGBA (Ubuntu)"
```

Before launching, stop the stale instance of *your* slot (`runfork.ps1 -Slot n` does): a stale instance
keeps its ports and the new one silently runs without pad or debugger. Never `pkill -x mgba` while other
sessions run forks. The log says `p2pad: sender connected` when the pad is live.
Select cycling for player 2 registers only every few presses; verify the slot instead of counting.

## Several fork instances at once (slots)

`tools/fork/runfork.ps1 <rom> [-Wait s] [-Slot n] [-State /mnt/f/.../x.ssN]` launches instance n with
`MGBA_GDB_PORT` 2345+n, `MGBA_P2_PORT` 7778+n and window title `mGBA-n` (slot 0 keeps 2345 / 7778 /
"mGBA"), stops only that slot's previous instance, installs `tools/fork/*.sh|*.gdb` into `/root`
and attaches the persistent gdb client. It installs the helpers of the checkout it lives in
(`install.sh`, `FORK_TOOLS`): slot 0 into `/root`, slot n into its own `/root/fork-sn`, so another
session reinstalling `/root/*.sh` never swaps scripts under a running slot; slots >= 1 run as
`mgba-sn` and `gdb-sn` (symlinks), out of reach of old helpers' `pkill -x mgba` /
`pkill -INT -x gdb-multiarch`. Every helper takes the slot from `FORK_SLOT` (`tools/fork/slot.sh`:
ports, `/tmp/gdbin-n`, `/root/gdb-n.log`) and finds its siblings next to itself, e.g.
`wsl -d Ubuntu -u root -- bash -c "FORK_SLOT=1 /root/fork-s1/peek.sh"`. Screenshots by title:
`tools\win_shot.ps1 out.png -Title "mGBA-1"` (slot 0: `-Title "mGBA (Ubuntu)"`). Player-2 pad:
`python tools/fork/p2hold.py --port 7779` for slot 1. Claim a slot before using it (check
`ss -ltn | grep 234` in WSL); sessions running in parallel should each use their own.

Finding entities with gdb: the scene list is `g_EntityList` 0x03001120, `count` at +4 and the item
pointers inline from +8; co-op enemies have vtable 0x0203FB04 (`coop2.enemy_vtable`).

**Audio sync stall:** with several forks running, a fork launched with sound can stall (a boot stuck on
the copyright screen for minutes, keys ignored). `runfork.ps1 ... -Mute` passes `-C mute=1 -C
audioSync=0` and runs at full speed (`-Quiet` and `-NoAudio` are the same switch); a state loaded with
sound on crawled at about 1 frame per second. **gdb "Disconnected from target"**: a SIGINT that reaches
gdb while it still waits for the stop reply of the previous one makes it give up and disconnect, and
the stub never accepts a client again for that run. Under load (several forks) the stub answers late,
especially while the CPU idles in the BIOS, so back-to-back `pause`s did it. `gdbsrv.sh pause` now
waits (up to 8 s) for the stop before returning; with that, keys.sh and q.sh cycles run for hours.
gdb's output reaches the log late (the line of one query can arrive after the next command), so
`q.sh` tags its `Q:` line and waits for that tag.

## Boss pairs (fork; `docs/coop-design.md` "Android 13, the Namekian servant and the boss-pair tests")

```
make BUILD=build/bt WIDE=1 DEBUG_MENU=1 A16_TEST=1              # A16_TEST: the autopilot fights any pair
tools\fork\runfork.ps1 /mnt/f/.../build/bt/log2-wide.gba -Slot 3 -Mute -Wait 1
python tools/fork/p2hold.py --port 7781 --cmd build/bt/p2cmd.txt    # keep running: player 2 present
wsl -d Ubuntu -u root -- bash -c "FORK_SLOT=3 /root/fork-s3/bootisland.sh 75"   # boot -> island, level-30 pair placed
tools\win_keys.ps1 "SHIFT+F1:300" -Title "mGBA-3"                  # save; F1 reloads it before each fight
wsl -d Ubuntu -u root -- bash -c "FORK_SLOT=3 /root/fork-s3/bossfight.sh 0x083FD3BC 150 10"   # 19 + 13
```

`bootisland.sh` waits for the debug menu (about 75 s from launch when muted), opens Map Test 11/6
through the pad word, lets player 2 join, writes the level-30 stats of the Android 16 tests (Piccolo
slot 1, Hercule slot 5) and places player 1 at (89, 347) and player 2 at (200, 330), either side of
where a spawned pair stands. `bossfight.sh RECORD [SECS] [STEP]` writes `COOP_CMD_SPAWN_RECORD` (8; 7 is `COOP_CMD_STORY_WIN`) with
the record address (any map's boss record: 19 `0x083FD3BC`, Gero `0x083FF970`, Cooler `0x083FB574`,
17 `0x08406494`), turns on the autopilot (`coop2.a16_bot`, +0x244) and prints both bosses' and both
players' HP every STEP seconds until both are down or a player's HP is 0. `bosstest.sh` peeks the pair,
sets a boss's HP (`hp orig|twin N`: drop both low to watch the both-down order and the defeat
script), `god`, `partner SPRITE` (twin model override), `off BITS`. Runs from the same state are
deterministic (identical numbers), so vary the start to sample. The autopilot walks to its boss and
punches, so results are a lower bound on two people.

## New maps (zone 15, `docs/maps.md`)

```
make BUILD=build/maps WIDE=1 DEBUG_MENU=1                       # MAPS=1 by default: builds data/maps/*.json
tools\fork\runfork.ps1 /mnt/f/.../build/maps/log2-wide.gba -Slot 4 -Mute
python tools/fork/p2hold.py --port 7782 --cmd build/maps/p2cmd.txt   # player 2 present; write "0x40:2" etc. to the file
wsl -d Ubuntu -u root -- bash -c "FORK_SLOT=4 /root/warp.sh 15 1 216 200"   # arctic (2: 312 280 Time Chamber, 3: 276 354 arena, 4: 240 340 crater)
```

The debug Map Test lists zone 15 too (zone field: Right x14 from 1). A savestate taken at the debug
menu (Shift+F1) loads on any rebuild with the same code, so map-data changes do not need a new boot.
Offline check of a built ROM: `python tools/mapexport.py 15 1 --rom build/maps/log2-wide.gba --table
<table address printed by patch_rom.py> --count 330`.

## Arctic route (headless, 2026-10-19)

```
make BUILD=build/arc DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/arc/log2-coop.gba --out build/arc/hl
python tools/headless/st_test.py tools/headless/arctic_route.txt build/arc/log2-coop.gba build/arc/hl/menu.ss --out build/arc/hl --cols 6 > build/arc/hl/route.out
python tools/headless/objfree.py build/arc/hl/route.out
```

`arctic_route.txt` (co-op from the landing on): flag 381 clear, A on the arctic landing does nothing and
the minimap has no icon there; flag 381 set, the star (shot with the flyer away from it), A lands on the
flight spot of zone 15 area 1; then the cave, both climbs (`ents`: every record and its twin), the ridge's
pad (Save / Switch Characters, "Game Saved!"), the summit, every exit back down, and both flight spots
back to the world map at (1100, 800). Pass: each `waitmap` reached, the `map` lines at the arrival spots
of `docs/maps.md` 9a, no CRASH line. `objfree.py` prints the OBJ VRAM free list (entity list + 0x694:
10-byte nodes, +4 u16 size in 64-byte units, +8 next; head = byte 0 of 0x03001120, `0x08006D71` reads
the same) for each dump: 15.6-15.9 KB and 18.2 KB largest free on the two climbs.

- Warps: `COOP_CMD_WARP` into a field map shows the player about 300 frames later (a `map` line reads
  -1, -1 until then); waiting less makes the next key press or warp go nowhere. The dim frames on
  arrival are the fade under the map-name banner.
- Press-A spots (pad, flight spots) after a warp: step into the rect first (`key 0x40 20`), then A.
- The star with flag 382 set turns into the plain marker (`flags +382`, re-warp to the world map).
- **Continue from the ridge save:** the runner's `reset` power-cycles and keeps the save data: after
  "Game Saved!", `reset`, `key 8 6` twice (intro), Start, A on the slot (the Select Game screen names it
  "THE ARCTIC"), A: the game resumes on the ridge's pad.
- Map previews: `build/arc/maps/arctic*.png` (and `_walk.png`), written by every build.

## Fork helpers (`tools/fork/`, used for the party-slots work)

The stub accepts one client per emulator run: a second `target remote` never completes, and a client
that quits while attached leaves the stub writing to a dead socket (SIGPIPE kills mGBA unless the
launcher ignores it). So keep one gdb attached for the whole run:

```
tools\fork\runfork.ps1 /mnt/f/MeltyCreations/log2/build/log2-coop.gba -Wait 14   # kill old, launch with -g + trap '' PIPE, attach, continue, wait
wsl -d Ubuntu -u root -- bash -c "/root/peek.sh"            # pause, dump party / player / EEPROM slots (peek.gdb), continue
wsl -d Ubuntu -u root -- bash -c "/root/keys.sh 8 0.25"      # hold Start 0.25 s through g_p1_remote (0x0203FF02): A=1 B=2 Sel=4 Start=8 R/L/U/D=0x10/20/40/80 R=0x100 L=0x200
wsl -d Ubuntu -u root -- bash -c "/root/tele.sh 544 215"     # teleport player 1 (pixels)
```

`runfork.ps1` installs the `.sh`/`.gdb` helpers itself (CR stripped; slot n into `/root/fork-sn`). `keys.sh`
pauses, writes the pad word, continues, sleeps, releases: the title, the debug menu, the Select Game
menu and in-game movement take it; the save pad's Save/Switch dialog, the switch screen and the pause
menu do not (they read the pad during a modal loop), so drive those with `win_keys.ps1` (arrows,
X=A, Z=B, A=L, S=R, Enter=Start, Backspace=Select; 250-300 ms holds register, shorter ones drop).
`win_keys.ps1` / `win_shot.ps1` restore a minimised window. `reset.sh` jumps the CPU to the ROM
entry: EWRAM survives, so the co-op state's stale player-2 pointer crashes the next map (the game's own soft
reset clears our RAM first since 2026-11-01, "Soft reset"; this jump does not); prefer a
relaunch (the `.sav` keeps the EEPROM). mGBA starts the EEPROM as a 512-byte device and zero-extends
it on the first wider access, so bytes beyond 0x200 read as zero until written. A `DEBUG_MENU=1` ROM
turns a new game into the debug menu (the patch replaces the intro video). A stale
`tools/p2_keys.py` from another session reconnects to the fork's port 7778 and injects player-2
buttons; kill it before testing.

## Android 16 boss fight (fork, scripted; `docs/coop-design.md` "Android 16 boss")

Build and helpers (merged into main 2026-10-18; the paths below that name the old `log2-a16` worktree now live in this checkout, and its savestate must be re-made with your own build):

```
make BUILD=build/a16 WIDE=1 DEBUG_MENU=1 A16_TEST=1        # Git Bash, toolchain PATH as above
wsl -d Ubuntu -u root -- bash -c "tr -d '\r' < /mnt/f/MeltyCreations/log2/tools/fork/a16install.sh | bash"   # copies a16*.sh/.gdb to /root
python tools/fork/p2hold.py --cmd build/a16/p2cmd.txt      # keep running (background): player 2 present, scripted pad
```

Savestate `build/a16/a16_base.ss1` (made with this build; re-make after a rebuild if player 2
misbehaves): island zone 11 area 6 (debug Map Test 11/6, no triggers, 17/18/16 actors stand
around), Piccolo player 1 (slot 1), Hercule player 2 (slot 5), both at level-30 stats: party
entries 0x0203F028 (Piccolo: hp 554, str 11955, pow 12750, end 10140, exp 382750) and 0x0203F098
(Hercule: hp 245, str 12030, pow 11650, end 16130), and the entity combat bytes written by hand
(player 1 entity +0x160 = 46 49 39, player 2 = 47 45 63; player 2's are otherwise player 1's, a bug).
To re-make it: boot the ROM, leave the title idle ~100 s for the debug menu, Map Test zone 11
area 6 (Down picks the field, Right increments; hold keys 0.3 s), A; start `p2hold.py`, nudge
player 1 so player 2 spawns (Hercule), poke the values above with gdb, then Shift+F1 in the window
(`tools\win_keys.ps1 "SHIFT+F1:300" -Title "mGBA (Ubuntu)"`) -> `build/a16/log2-wide.ss1`.

Run a fight (Git Bash; `MSYS_NO_PATHCONV=1` stops Git Bash rewriting `/mnt/...` and `/root/...`):

```
MSYS_NO_PATHCONV=1 powershell -NoProfile -File tools/fork/runa16.ps1 -State /mnt/f/MeltyCreations/log2/build/a16/a16_base.ss1
MSYS_NO_PATHCONV=1 wsl -d Ubuntu -u root -- bash -c "/root/a16fight.sh 0 1 300 10"   # FORCE BOT SECS STEP
MSYS_NO_PATHCONV=1 wsl -d Ubuntu -u root -- bash -c "/root/a16peek.sh"               # one readout
```

`a16fight.sh` spawns 16 (writes COOP_CMD_A16 = 4 to coop2.cmd at 0x0203FD08), sets the forced
special (0x0203FD40: 1 homing, 2 barrage, 3 bombs, 4 punch, 0 random) and the autopilot
(0x0203FD44), logs every hit a player takes and every hit 16 takes (`a16hits.gdb`, to
`/root/a16hits.log`), and stops at a KO. In game without gdb: player 1 holds L + R and presses Down
(`A16_TEST` builds). Readout fields: coop2 0x0203FB00 + 0x234 a16 entity, +0x238 fired/explosion
sprites, +0x23C blasts that hit/skipped art, +0x244 bot/specials, +0x248/+0x24C spawn/KO frame.

Notes: the fork's p2pad writes 0 to the player-2 pad word while no sender is connected, so a gdb
write of 0x8000 does not keep player 2 present (use `p2hold.py`). P1's Select opens the Dragon Radar.
`tools/fork/a16shots.sh` (pause, screenshot, continue) made the fork exit twice; plain
`win_shot.ps1` captures while running work.

## Super Android 13 (headless and fork; `docs/coop-design.md` "Super Android 13")

```
make BUILD=build/s13t DEBUG_MENU=1 A16_TEST=1                     # A16_TEST: the fight autopilot knows him
python tools/headless/st_test.py tools/headless/mkmenu.txt build/s13t/log2-coop.gba --out build/s13t/hl
python tools/headless/st_test.py tools/headless/super13.txt build/s13t/log2-coop.gba build/s13t/hl/menu.ss --out build/s13t/hl --cols 6
python tools/headless/bossfight.py build/s13t/log2-coop.gba build/s13t/hl/menu.ss s13 --strong --refill --delay 13 --delay 37 --secs 150 --out build/s13t/hl/fight
python tools/headless/bossfight.py build/s13t/log2-coop.gba build/s13t/hl/menu.ss cell --strong --refill --delay 13 --secs 150   # the twin Perfect Cells
```

`super13.txt` (Map Test 147, warp to zone 15 area 3, both players at 9000 HP so standing still is safe)
spawns him with test command 17, forces each special in turn with test command 18 (1 volley, 2 fan, 3
bomber, 4 wave, 5 nova), sets his HP to 3000 of 10000 (`arg` 0x100, `cmd_arg2` 3000: the roar, then rage bombers),
peeks `g_FrameCounter` across 600 frames of rage (equal = no lag), then gives him 1 HP and runs
`COOP_CMD_STORY_WIN` (7): light bursts out of him, explosions, the big blast, then he is gone (`s13.state` 3,
`gone_frame - dead_frame` = 96). The `s13` peek (11 words, found by its magic word 0x53313333 "S133";
its address moves with the `partyram` sections before it): magic, boss, fired / explosion sprites, hits / skipped (OBJ VRAM), specials / combos, force / state / hp% /
dmg%, spawn / dead / gone frames, player attacks received / landed, least largest-free OBJ VRAM block.

`bossfight.py ROM STATE KIND` (KIND `s13`, `cell` = record 0x084090F8, or any record address) runs Map Test,
warps (`--map Z,A,X,Y`, default New Planet Vegeta), spawns, puts player 2 on the boss's far side (the bot walks
straight at its spot and a giant blocks it), turns on the autopilot and logs HP every second. `--strong` gives
both players Cell Games-level stats (Piccolo 1500 HP, 72 / 75 / 62; Hercule 900 HP, 72 / 70 / 84),
`--refill` puts them back to full after every reading (the autopilot never retreats or dies, so the fight
runs on and the drops add up to the damage taken), and the summary is the rates over the active seconds:
players' damage per second on the boss, the estimated time to kill, the boss's damage per second.
`--delay` (frames idled before the spawn) varies the RNG between otherwise identical runs. Reads the `s13`
address from the build's `coop.sym`.

The twin-Cell autopilot fight used to hang in most runs: a crash, player 2 Hercule's held A playing the special
melee he has no frames for (fixed 2026-10-19, `docs/coop-design.md` "The twin-Cell stall"; regression test
`tools/headless/p2_special.txt` below). Since the fix the refilled pair kills the Cells in 37-49 s (6 delays). Fork:
`make BUILD=build/s13w WIDE=1 DEBUG_MENU=1 A16_TEST=1`, `runfork.ps1 ... -Slot n -Mute`, `p2hold.py --port
7778+n`, `bootisland.sh 80` (island, level-30 pair), then `gdbsrv.sh cmd 'set *(unsigned*)0x0203FD08 = 17'`
and `... 0x0203FD44 = 1` (autopilot); the level-30 pair dies to him in seconds (as to the twin Cells), so raise
their stats for longer footage.

### Player 2's special melee (`tools/headless/p2_special.txt`, 2026-10-19)

`python tools/headless/st_test.py tools/headless/p2_special.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl` (any
`DEBUG_MENU=1` build): Map Test 147, player 2 (Hercule, no pose group 16) holds A for 600 frames beside player 1
Piccolo (special melee page). Pass: three live entities (vtables `08025604`, `0802408c`, `0203fe00`), the frame
counter +0x3C over 60 frames, player 2's group pointer never `record + 0x14C`, and player 1 holding A reaching it.
Before the fix the game hung within 30 frames.

### Finding a hang or a memory stomp headless (`st_headless.c`, 2026-10-19)

The runner prints `CRASH at frame N regs: ...` and `Jumped to invalid address` when the CPU leaves mapped code; the
game can look merely frozen after it (IRQs keep `g_FrameCounter` going). Save a state a few hundred frames before,
then: `watch ADDR MAX` steps instructions until the word at ADDR changes and prints the pc, lr, registers and stack
(who wrote it); `breakpc PC MAX [HITS]` prints the registers (and the 8 words at r4 + 0x20) each time PC runs; `trace N
FILE` steps N instructions and writes every pc run with its count. Steps are instructions (about 100 000 per frame).

## GDB stub (fork, `-g`, port 2345) — the fastest way to a crash cause

`gdb-multiarch` is installed in WSL. Launch the fork with `-g`, then run a batch script:

```
wsl -d Ubuntu -u root -- bash -c "gdb-multiarch -q -batch -x /mnt/f/MeltyCreations/log2/build/trace.gdb > /root/gdb.log 2>&1"
```

Script skeleton (addresses from the matching `coop.sym`; write the file with the Write tool, not a
heredoc through `wsl.exe`, which strips `$`):

```
set pagination off
set confirm off
set architecture armv4t
set arm force-mode thumb
target remote 127.0.0.1:2345
break *0x08802098            # a coop function
commands
  silent
  printf "ssj_use c=%x\n", $r0
  continue
end
break *0x08802150            # a per-frame hook (wide_update): count frames, dump state at N
commands
  silent
  set $frames = $frames + 1
  if $frames == 150
    x/32wx *(unsigned int*)0x0203ff08
    dump binary memory /root/oam.bin 0x07000000 0x07000400
    detach
    quit
  end
  continue
end
continue
```

Tricks that worked: a jump trace (`stepi` loop printing `$last>$pc` when `$pc` is not `$last+2/+4`)
from a breakpoint pinpointed a crash to the exact `bx` in `install_behaviour`; `tbreak *($lr & ~1)`
inside breakpoint commands catches a function's return; `x/..` reads any address. Quirks: the stub
drops the connection at a fatal "Jumped to invalid address" (no post-mortem; trace before it),
`dump binary memory` returned zeros past 0x06014000 (read VRAM in small `x/` probes instead),
breakpoints on hot functions slow the game to a crawl (arm them from another breakpoint), and every
frame-stop makes emulated time lag real time, so wait longer before reading the log.

## Krillin / old Hercule tests (fork slot 2, `KR_TEST=1`, 2026-10-18)

**Headless, one player (2026-11-01):** `tools/headless/krillin_disc.txt` (in `regfull.sh`): Krillin's level-1 combat
bytes punch a snake (3 a hit) and the Destructo Disc cuts a stock snake in a one-player game (HP 0x20 -> about 0x15,
EP 40 -> 28); expected values in its header.


```
make BUILD=build/kn DEBUG_MENU=1 KR_TEST=1          # standard 240-wide ROM (the wide build's view can be wider than the window)
tools\fork\runfork.ps1 /mnt/f/.../build/kn/log2-coop.gba -Slot 2 -Wait 3 -State /mnt/f/.../dbgmenu.ss3 -Mute   # dbgmenu.ss3: a debug-menu state you make with this build (boot, idle on the title, save)
python tools\fork\p2hold.py --port 7780 --cmd F:/.../build/kn/p2cmd.txt          # background
tools/fork/padq.sh F:/.../build/kn/p2cmd.txt "0x30C:0.3 0:0.5 1:0.4 0:5"           # toggle the pad to player 1, A
```

- **Several forks at once**: with audio sync on, an instance can barely advance (its pad socket's
  Recv-Q grows, keys "don't register"); `-Mute` (= `-C mute=1 -C audioSync=0`) fixes it. Other
  sessions' scripts (`runa16.ps1`, older `runfork.ps1` copies) run `pkill -9 -x mgba` /
  `pkill -x gdb-multiarch`, which kills every instance or its gdb client; a dead gdb client leaves the
  stub halted (relaunch).
- **No window keys needed**: in `KR_TEST` builds player 2's pad pressing L+R+Select+Start toggles the
  fork pad between player 2 and player 1 (the combo itself reaches nobody), so menus with their own
  input loops (pause / status, save pad dialog, switch screen, level-up text) are driven through the
  TCP pad. Player 1's L+R opens the Dragon Radar (Start, B, B closes it). Test triggers on player 2's
  pad holding L+R: **Up** = slot 5 toggles old Hercule (rows 21 / 24), **Right** = Krillin becomes
  player 1, **Left** = Krillin's EXP one short of his next level, **Down** = 1 EXP to Krillin through
  the kill path's EXP event (a level-up on demand); row and player switches are refused inside
  dialogue loops. Party HP is refilled below a third, so idling tests survive.
- Debug-menu savestate: made once at the title-idle debug menu (Map Test row, zone 2 area 7
  selected); it loads under later builds (menu code is stock). Zone 2 area 6 = open field with
  snakes (an intro dialogue first: 6 x A), area 7 = wolves under trees, area 1 = town with the save
  pad at (540, 256).
- Helpers (`FORK_SLOT=n`): `kr_peek.sh` (party entries, active slot, player 2's slot), `kr_ents.gdb`
  (entity list with vtables, positions, sprite records), `kr_tele2.sh X Y` (both players; the
  shared-screen leash pulls one back otherwise), `kr_setidx.sh SLOT INDEX` (selected ability); state
  counters at `kr_state` (`coop.sym`). Screens: `tools\win_burst.ps1` (N frames from one process, start
  it ~1.7 s before the action; check each frame's title bar, another session's window may be on top).

## Tournament grounds (headless, 2026-10-25)

```
make BUILD=build/grounds DEBUG_MENU=1                                  # needs roms/buu.gba (the maps import Buu's Fury's)
python tools/headless/st_test.py tools/headless/mkmenu.txt build/grounds/log2-coop.gba --out build/grounds/hl
python tools/headless/st_test.py tools/headless/tny_grounds.txt build/grounds/log2-coop.gba build/grounds/hl/menu.ss --out build/grounds/hl --cols 5 > build/grounds/hl/grounds.out
```

`tny_grounds.txt` (co-op, from a Map Test of the world map with flag 441 clear): the landing at (1260, 1820) (the
flyer's shadow on a small island), A lands on the plaza's beach (232, 392); the welcome (caption, four announcer
lines; flag 441 set: `FLAGS+0x37` reads 02); the plaza's pad (Save / Switch Characters, "Game Saved!"); the
announcer's line; plaza -> street -> courtyard; the unlock board's fallback line (no ui piece); courtyard ->
infirmary -> waiting room with test command 30 arg 1 (the Rookie stand-in pool: six fighters in one player, five
in co-op when player 2's character is one of them); a fighter's greeting; the director's welcome and fallback
line (no engine piece); the waiting room's pad; the ring door -> the walkway and its "ring is for fighters" line;
then every exit back (ring -> waiting room -> infirmary -> courtyard -> street -> plaza, no second welcome) and the
flight spot to the world map at (1260, 1820); then `reset` and Continue: Select Game names the save "WORLD
TOURNAMENT", the players question (a black screen, A twice), the game resumes on the waiting room's pad (48, 268).
Pass: 14 `waitmap ... reached`, the arrival `map` lines of
`docs/tournament.md` 9b, the shots show each line, no CRASH. Dialogue pages are pressed one A each (an extra A
re-talks to the NPC in front, or flies off the beach's flight spot). Map previews: `build/grounds/maps/papaya_*.png`.
## World-map landmarks (headless, 2026-11-01, branch `pp-map`)

```
python tools/headless/st_test.py tools/headless/wm_landmark.txt build/pp-map/log2-coop.gba build/pp-map/hl/menu.ss --out build/pp-map/hl --cols 3
python -I tools/wmlandmark.py roms/log2.gba build/pp-map/landmark/preview.png     # the sheet's frames plus ours, x4
```

`wm_landmark.txt` (Map Test of the world map, test warps; `docs/maps.md` 9e): Papaya Island's landmark from 80 px
south (small on the horizon) and at the landing (over the flyer, the cone under it); the arctic's snowy mountain with
flag 381 set, the same two views, and gone with 381 clear; a stock landmark (Goku's house) unchanged; `ents` lists
the 15 decorations (vtables 0x08025FB8, 0x08025E5C). Pass by eye on `build/pp-map/hl/wm_landmark.png`. The world
map's free OBJ VRAM with the larger sheet: 10944 bytes (`peek8 0x03001120 8` + `peek 0x030017B4 330`, `objfree.py`).

## Tournament moves (headless, branch `tny-moves`, 2026-10-25)

```
make BUILD=build/moves DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/moves/log2-coop.gba --out build/moves/hl
python tools/headless/st_test.py tools/headless/tny_moves.txt build/moves/log2-coop.gba build/moves/hl/menu.ss --out build/moves/hl --cols 6
python tools/headless/st_test.py tools/headless/tny_rumble.txt build/moves/log2-coop.gba build/moves/hl/menu.ss --out build/moves/hl --cols 6
```

Both run on New Planet Vegeta's open ground (Map Test 147, then the test warp to zone 15 area 3 at 276, 354), two
players (drop `p2 0` for the one-player run). Test command 26 spawns a fighter with his kit, 27 forces a move,
turns the Rumble on, sets HP, adds a passive or clears the ring (`docs/ids.md`). The state `mv` is found by its
magic 0x4D4F5645 ("MOVE", `find mv` after the first spawn: it is set up then); kit `i` is the word at `mv + 8 + 4i`,
its entity at kit + 0x138, the entity's HP at +0x188 and sprite record at +0x48. Counters: `mv+0x28` the two stunned
players and their frames left, `+0x34` specials / projectiles fired, `+0x38` blasts that landed / Rumble hits,
`+0x3C` NPC-vs-NPC KOs / transforms, `+0x40` summons / stuns, `+0x44` drains / kits attached, `+0x50` the last spawn's
failure (1 no player, 2 no art in this build, 3 no stat, 4 the body lacks the AI set's pose groups) and the least
free OBJ VRAM seen.

- `tny_moves.txt`: every library kind forced on Perfect Cell (beam, ball, big ball, homing, volley, wave, nova, rush,
  teleport, Solar Flare, Stone Spit, Candy Beam, heal, power-up, Multi-Form), the players and Cell put back in place
  before each one (knock-backs move them); then kits: Frieza (Death Beam, Death Ball, the transform at 35 %: sprite 49
  does not fit set 21, so a stat boost until the playables' 238 is merged), Tien (Tri-Beam's HP cost, Solar Flare:
  both players frozen 85 frames), Yamcha (Spirit Ball, Wolf Fang Fist), Android 18 (Infinity Bullet), Android 13
  (Deadly Bomber), Perfect Cell with the Rumble on (two Cell Jr.), a Cell Jr.'s self-destruct (he is gone), Tien
  with regeneration (+5 % in 5 s) and drain (a melee hit takes 12 ki from Piccolo, `mv+0x44` counts it); finally a Rumble pack of three (Yamcha, Tien, Cell Jr.) for 20 s:
  all three lose HP (Yamcha 800 -> 686, Tien 2110 -> 1957, Cell Jr. 13473 -> 13320 in the 2026-10-25 run) while they fight each other and the players.
- `tny_rumble.txt`: seven packs of three, 20 s each, covering every AI set of the roster in the build (Mecha
  Frieza's pack plays with two: his sprite 49 is refused). No CRASH line = pass. Run 2026-10-25: no crash in co-op
  or alone.

## Tournament fight fixes (headless, branch `tny-fightfix`, 2026-10-25)

```
make BUILD=build/fightfix DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/fightfix/log2-coop.gba --out build/fightfix/hl
python tools/headless/st_test.py tools/headless/tny_fightfix.txt build/fightfix/log2-coop.gba build/fightfix/hl/menu.ss --out build/fightfix/hl --cols 6
```

`tools/headless/tny_fightfix.txt` (`docs/tournament.md` 21), seven parts from the debug-menu state (`load menu.ss`
between them): A. knock-back: a tournament Yamcha (test command 26, no specials) in the ring takes three combos of
three punches; test command 27 op 6 throws player 1's real punch (the A button's routine) after standing him 16 px to
the fighter's left, so each punch lands; his x (8.8, `e0+0x158`) after each: the finisher's jump is ~40 px. B. the
fall: Tien at 4 HP, one punch: HP 0, `mv+0x58` (falls) 1, lying (`fb1`, `fb2`), two more punches leave `mv+0x54`
(players' hits taken) unchanged. C. a Rookie Royal Rumble (engine, test command 25) with every kit fighter's HP poked
to 4 each round: punches (op 6 on kits 0-2) and the fighters' own hits end it; each round `eng+0x26..` (opp_in) all 2,
phase 5, result 1, then "The headliner is down!". D / E. Spopovich / Yamu: 600 frames at full HP with no steal
(`mv+0x5A` 0), then HP 40 % (op 2): one Energy Steal, both players 150 -> 125 ki, his HP +10 % per player, `mv+0x78`
(ki stolen) 50. F. the players' Energy Steal (ability 24, selected as ability index): player 1 as Spopovich (row 36 on
slot 7, a warp) at 400 / 1000 HP: 480 HP, ki 20 -> 60; above half HP only the ki; a miss nothing. Player 2 as Yamu (row
37): ki 30 -> 60. G. the engine's lead (co-op, both unlocked with test command 23): Yamu on slot 1 at the party's best
(HP 1216), Spopovich on slot 5 at 140 % of it. Pass: no CRASH, every stepz reached, the numbers as the echoes say.
Before the fix (the stock reaction alone) A's x stays put after the first punch (`docs/tournament.md` 21).

## Team combo meter (headless, branch `tny-combo-meter`, 2026-10-31)

```
make BUILD=build/cmeter DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/cmeter/log2-coop.gba --out build/cmeter/hl
python tools/headless/st_test.py tools/headless/tny_combo_meter.txt build/cmeter/log2-coop.gba build/cmeter/hl/menu.ss --out build/cmeter/hl --cols 6
```

`tools/headless/tny_combo_meter.txt` (`docs/tournament.md` 25.1; state offsets at test command 32 in `docs/ids.md`), from
Map Test 13 with every tier forced open: 1. a co-op Rookie 2 v 2 as Goku and Vegeta (test command 25 `arg2` 0x3537,
seed 9: Spopovich and Yamu, a listed pair): the bar full at the start (`cm1_full`), the AI slot. 2. Select on player 1's
pad, then player 2's: two tries, the weak runner refuses, the bar stays full; R does not fire it. 3. a 5400-frame
cooldown: hidden, 600 frames later 4800 left; a short one ends into filling, still hidden. 4. both players' real
punches (op 10: the A button's routine, each stood beside kit 0) alternate: +0x58 per shared hit, full again at the
11th (`cm4_filling` cyan, `cm5_full_again`). 5. a split (player 1 on kit 0, player 2 on kit 1): splits count, the bar
drains and hides; stopped, it holds 60 frames, then drains. 6. the AI pair from a fresh start fills from its hits on
the players (about 9 in 900 frames); forced full and stood 30 / 50 px from player 1 it fires by itself (side 1, target
player 1), retried every 30 frames while refused, not when one is 200 px away. 7. four captions: three shown 90 frames
each while player 1 walks right under them (his x keeps changing), the fourth dropped (`cm7_caption`). 8. co-op
Champion 2 v 2, seed 16: Frieza and Cooler drawn as the first opponents, their slot (combo 6) fills from their hits and
fires when forced full in reach. 9. Gohan and Vegeta: no combo, no bar, Select does nothing (their opponents still get
an AI slot). 10. one player: no bar, no AI slots. 11. a co-op Rookie Rumble: round 2 is a new fight (full again, the
round-1 cooldown gone). Pass: no CRASH, the numbers as the echoes say. The script runs on the runner's weak default
(`tny_combo_start` returns 0); with the runner merged a try starts a combo (the cooldown follows), so parts 2 and 6 then
show starts instead of tries.

## Team combos: the runner (headless, branch `tny-combo-run`, 2026-10-31)

```
make BUILD=build/crun DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/crun/log2-coop.gba --out build/crun/hl
python tools/headless/st_test.py tools/headless/tny_combo_run.txt build/crun/log2-coop.gba build/crun/hl/menu.ss --out build/crun/hl --cols 8
```

`tools/headless/tny_combo_run.txt` (`docs/tournament.md` 25.2), about 20 s. Fights are co-op Rookie 2 v 2s as Goku &
Vegeta (test command 25, `arg2` 0x3537, stand-in bodies), the opponents' specials off (27 op 3) and the target's HP
poked up (27 op 2) so a combo plays out; a combo starts with test command 33 (`docs/ids.md`) and is filmed with a shot
every 10 frames (`gv_*` Goku & Vegeta, `gb_*` the generic barrage, `vs_*` an opponent pair on player 1, `fc_*` / `fg_*`
Frieza & Cooler's own and the generic one, `bm_*` a frozen beam, `ph_*` Piccolo & Hercule, `hs_*` Hercule & Gohan's
father-son, `ko_*` / `pk_*` the lethal ones). The runner's state `cr` is found by its magic 0xC0B0A001 after the first
start; its `results` lines: busy / combo / side / reason (1 played out, 2 target down, 3 cut short), runs / frames,
the target's HP before / after, the damage of fighter 0 / 1, their positions and the target's after, hits / bodies
held / objects frozen / bystanders that moved. Parts: 1 Goku & Vegeta (`busy` 2 mid-combo, the other opponent's x / y
unchanged mid-combo, `moved` 0; after it nobody is back at his start spot; player 1's real punch lands after: `mv+0x54`
+1; the AI moves again); 2 the generic barrage with the other opponent's volley in flight (`frozen` 4, `moved` 0: the
shots hang in `gb_*`); 3 the opponents' generic barrage on player 1 (side 1; player 2 held where he was); 4 Frieza &
Cooler spawned by test command 26 on the ring map outside a tournament, player 1 against the wall (driven out first):
their own combo (6) and the generic one; 5 two strengths (both players' STR / POW and combat bytes 0x20, then 0x50:
1359 against 7286); 6 player 1's punch as fast as test 27 op 6 throws it, 264 frames (the comparison of
`docs/tournament-combos.md` section 2); 7 a target at 60 HP: reason 2, `mv+0x58` (falls) +1, the engine's `opp_in`
2; 8 a beam in flight frozen (`frozen` 1, `moved` 0) and going on after; 9 the meter end to end (test command 32: both
players punch, the bar full, player 1's Select: the meter's last call combo 3 / side 0 / result 1, the runner played
combo 3); 10 Piccolo & Hercule (damage B 0); 11 Hercule & Gohan on the father-son table (damage A 0, Gohan's beam);
12 every combo once (reason 1 each; 360 frames each since the tuned tables: here Goku & Vegeta's bodies play every table, and the game slows down by up to a fifth in some of them, so Cell & Cell Jr.'s 276 frames once overran 300); 13 player 1 at 30 HP under the opponents' combo: reason 2, the revive takes the
KO, the fight goes on (phase 4). Pass: every `stepz` reached, no CRASH, the numbers as the echoes say. The same script
on a build without the runner (the weak default) shows the "before": nothing stops, the opponents keep fighting.
Run 2026-10-31: `build/crun/hl/` (after) and `build/crun/base/hl/` (before), not committed.

## Team combos: the tuned eight (headless, branch `tny-combo-tune`, 2026-10-31)

```
make BUILD=build/ctune DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/ctune/log2-coop.gba --out build/ctune/hl
python tools/headless/st_test.py tools/headless/tny_combo_tune.txt build/ctune/log2-coop.gba build/ctune/hl/menu.ss --out build/ctune/hl --cols 8
```

`tools/headless/tny_combo_tune.txt` (`docs/tournament.md` 25.3, the colours 25.4), about 35 s: every combo plays once, filmed with a shot
every 8 frames (`TAG_start`, `TAG_00`..`TAG_36`, `TAG_after` one second after the end), and prints its damage. Tags:
`gk` Gohan & Krillin, `ph` Piccolo & Hercule, `gp` Goku & Piccolo, `fs` Goku & Gohan, `hs` Hercule & Super Saiyan 2
Gohan (slot 8 poked into the party first, as `ssj2_join` would: row 28, flags 0x7F), `gv` Goku & Vegeta: the players'
pair (test command 25's picks) on the first Rookie opponent, side 0; `fc` Frieza & Cooler, `bp` Broly & Paragus, `mc`
Mecha Frieza & King Cold, `cj` Perfect Cell & Cell Jr., `gn` Spopovich & Yamu (the generic barrage): spawned by test
command 26 on the ring map outside a tournament (as `tny_combo_run.txt` part 4) and run on player 1, side 1. Every
attacker's combat bytes are poked to 0x30 (players: their entry's STR / POW 0x3000 too) so the damage lines compare
the tables: the `0203eac0` line is the target's HP before / after, `0203eac8` fighter 0's / 1's damage; `0203eab4`
ends in reason 1 (played out) for each; the two `0203eab8` lines are the game's frame counter at the start and at the combo's last frame: their difference against the frames played (`0203eabc`'s second number) is the slowdown (2026-10-31: 0 to 7 %, the most in Goku & Piccolo and the generic barrage). The table of the 2026-10-31 run is `docs/tournament-combos.md` section 2. For
one sheet per combo, tile `TAG_start`, `TAG_NN` and `TAG_after` (`tools/headless/st_shots.py SHEET TAG_*.ppm --cols
8`). Pass: every `stepz` reached, no CRASH, reason 1 everywhere, Hercule's damage 0 in `ph` (B) and `hs` (A). Run
2026-10-31: `build/ctune/after/` (the tuned tables, sheets `sheet_TAG.png`) against `build/ctune/before/` (the first
drafts on the runner as merged; `hs` did not start there: its first version did not put Super Saiyan 2 Gohan in the
party), not committed.

The colour pass (25.4) was filmed with the same script: `build/combos/colour/` (sheets `sheet_TAG.png` and zoomed
strips `z_*.png`) against `build/combos/after/` (before it), not committed. Look for: each fighter's shots in his
colour (section 4 of the combos doc), the yellow Masenko, the Big Bang in Vegeta's palm then the cyan comet, white
sparks at teleports and punches, every body on screen, one disc only.

The copies' state (2026-11-01, `docs/tournament.md` 25.5): the `cj` part peeks `.combo.run` +0x88 after `cj_05`, `08`,
`11`, `14` and `17` (`0203eb38`: three modes, three facings, three "left of him" bytes, then the copies made with their
own VRAM): a copy left of him faces 3 (right), right of him 2 (left); modes 1 (his tiles) for Cell Jr.'s side facings.

## Team combos: the leftovers (headless, branch `pp-combo`, 2026-11-01)

```
make BUILD=build/pp-combo DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/pp-combo/log2-coop.gba --out build/pp-combo/hl
python tools/headless/st_test.py tools/headless/tny_pp_combo.txt build/pp-combo/log2-coop.gba build/pp-combo/hl/menu.ss --out build/pp-combo/hl --cols 6
```

`tools/headless/tny_pp_combo.txt` (`docs/tournament.md` 25.5), about 50 s, in `regfull.sh`. Part 1 films the kits' own
moves in their colours (`docs/tournament-combos.md` section 4, the kits' table) on New Planet Vegeta's open ground as
`tny_moves.txt` does (the fighter 64 px right of player 1, his move forced by test command 27 op 0): `kb_frieza_*`,
`kb_mecha_*`, `kb_cold_*` (pink, pink, red Death Beams), `kb_cooler_death_flash_*` (purple), `kb_cooler_supernova_*`
(gold), `kb_mgohan_masenko_*` (yellow), `kb_mgohan_kamehameha_*` (blue: the control), `kb_broly_eraser_*`,
`kb_broly_meteor_*` (green). Part 2 spawns Spopovich, Yamu, Android 16 and Super 13 on the ring map, turns the Rumble
on and runs Spopovich & Yamu's combo on player 1 (test command 33): 16's and 13's animation timer and frame (`+0x12`,
`+0x14`) and group (`+0x4C`) are peeked before (they change), five times during the combo (all equal) and after
(they change again); shots `by_*`. Part 3 is the `cj` part of `tny_combo_tune.txt` with the copies' state peeked
(`.combo.run` +0x88) and Cell Jr. poked to face down after `cj_06` (`cp_own`): the copies decode their own side frame
(modes `02 02`). Pass: no CRASH; part 2's lines during the combo equal; part 3's facings as above and `02 02` after
the poke. A build of the commit before (`build/pp-combo-base-src`, removed after) gave the same part 2 timers running
through the combo (the bystanders animated) and blue beams in part 1.

## Story chapters, headless (`tools/headless/`, 2026-10-18)

The fork's window and GDB link were too flaky for long scripted scenes (the stub dropped connections
after pauses, WSLg showed stale frames under other sessions' windows), so chapters are tested in a
headless runner built on the fork's own `libmgba`: no window, no debugger, deterministic frames,
about seven times faster than real time.

```
wsl -d Ubuntu -u root -- bash -c "cd /mnt/f/MeltyCreations/log2 && gcc -O2 -o /root/st_headless tools/headless/st_headless.c -I/root/mgba-build/include -I/mnt/f/MeltyCreations/tools/downloads/mgba/include -L/root/mgba-build -lmgba -Wl,-rpath,/root/mgba-build"
make BUILD=build/sth DEBUG_MENU=1                       # co-op tests (player 2 present with "p2 0")
python tools/headless/st_test.py tools/headless/mkmenu.txt build/sth/log2-coop.gba    # once per build: build/hl/menu.ss
python tools/headless/st_test.py build/hl/x.txt build/sth/log2-coop.gba build/hl/menu.ss --cols 4
```

`tools/headless/mkmenu.txt` boots, skips the intro (`key 8 6` twice), idles 5500 frames into the
debug menu and saves `build/hl/menu.ss` (bare `shot` / `save` / `load` names land in `build/hl/`). Commands (full list in the C file's header): `frames`, `key MASK N`, `keys MASK`,
`p2 MASK|off`, `mash N [F]`, `mashent NAME VTABLE MAX`, `mashmap ZONE AREA MAX`, `waitmap`,
`waitnz ADDR MAX`, `maptest ENTRY` (with the debug menu open: points Map Test at a map entry index
and presses A), `preset +N -N` (story flags Party_Init applies at that Map Test), `flags`, `peek`,
`poke8/16/32`, `find`, `findent`, `deref`, `ents`, `ssave NAME` (a savestate without the cartridge save), `cart PATH` / `cartout PATH` (a .sav into the cartridge, then a reset / the cartridge save out), `entrec RECORD` (how many entities on a sprite record: an actor's sprite id N has its record at the table `*0x0800959C` entry N - 7; sprite 55 = `0x0828FF38`), `map`, `shot NAME`, `save` / `load`, `reset`
(power-cycle the ROM keeping the cartridge save: another build's savestate, then `reset`, boots this ROM
with that build's EEPROM). Predefined variables: `PARTY` (0x0203F000), `SLOTS` (the ROM's party slot
count, from the default-table literal) and **`FLAGS`** (the story-flag bank, `0x0203F00C + SLOTS * 0x1C`:
0x0203F108 with 9 slots, 0x0203F0EC with 8); write `poke32 FLAGS+0x14 ...`, never the bank's address. The
runner prints the registers and frame of the first "Jumped to invalid address" (`CRASH at frame N regs`,
`r14` = the caller).
`st_test.py` resolves bare shot names next to the script and tiles them into one PNG.

Useful words: `coop2.cmd` 0x0203FD08 (7 = `COOP_CMD_STORY_WIN`: every boss fight and story enemy on
the map is won through its own OnHit; 5 = warp, `cmd_arg` 0x0203FD0C = zone | area << 8,
`cmd_arg2` 0x0203FD54 = x | y << 16), `coop2.a16` 0x0203FD34, `coop2.a16_bot` 0x0203FD44,
`coop.p2_slot` 0x0203FF84, party block 0x0203F000 (active slot byte 0, entries at +0xC + 0x1C * slot,
flags at entry +0x14), story flags `FLAGS` + n / 8 (0x0203F108 with the default 9 slots). A Map Test party has everyone in it and
player 1 is Piccolo (`poke8 0x0203F000 0` then a warp makes Gohan player 1). `STORY_TEST=1` builds
(the fork's TCP pad drives player 1, `tools/fork/st_pad.py`; story-flag preset in ROM at 0xC00000,
`tools/fork/st_preset.py`; player 1's L + R + Up wins the fights) are for interactive fork sessions;
`tools/fork/st_run.ps1` launches the fork without the debugger and `st_place.ps1` moves a window out
from under another session's.

## Scene staging (`tools/headless/staging_*`, 2026-11-05)

Ryan: "account for 1p mode or 2p mode and a combination of different characters that could arrive to our cutscenes". One script per chapter
(`staging_ch1`, `ch2`, `ch3`, `ch5`, `ch6`, `ch8`, `ch9`, `broly`, `arctic`), written by `staging_ch1_gen.py`, `staging_ch23_gen.py`, `staging_ch568_gen.py`,
`staging_ch9_gen.py` on `staging_lib.py`, run by regfull through the glob, or alone:
`python tools/headless/staging_run.py tools/headless/staging_broly.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6`. Each scene: Map Test the inert
entry 7, poke player 1 (and 2's slot), warp into the trigger (a Map Test of the scene's own map starts it before the poke), check sprite records, the scene's end
(`stepz`; 0x03001FDC is 0 after, a hung scene times out) and the map it ends on; shots for the eye.

- `staging_run.py` is `st_expect.py` plus the `ents` lists: an entity whose vtable is no ROM or EWRAM address fails. An actor animated on a pose group its
  sprite lacks writes through a null descriptor, the heap goes and the game crashes a little later, while the runner keeps going: "no CRASH line" is not enough.
- `entrec` counts a player on that record too: played Gohan shows 53, played Hercule 72, played Piccolo 103; a played Krillin shows 161, so 76 is his actor only. An EXPECT's count is a regex: `"[01]"` where a played character's own sprite may or may not be that record.
- **Only who is played (Ryan, 2026-11-05, `nb-presence`):** every generator now checks that no actor of an unplayed party member stands in a scene, as it opens and at its fight or end (`ch4_staging_gen.py`: Piccolo's 103 / 73 and Hercule's 72 by lineup, the lab's 13 from the first line, the road's end alone; `staging_ch1_gen.py`: Gohan 53 / 55 and Krillin 76 in the forest, Frieza's landing and the Goku-arrival talk; `staging_ch23_gen.py`, `staging_ch568_gen.py` (the basement's larva and computer by lineup), `staging_ch9_gen.py` (Gero's computer, Broly, the summit's watchers), `cell_staging_gen.py` (no Hercule at the start of fights 3, J1, 7, 8 alone)). The shots show the reworded lines. Test command 11 (16 joins) makes Krillin player 1: a lineup is poked again after it.
- **The cutscene pass, chapters 1-4 (2026-11-06, `nb-cs1`):** `staging_ch1` films Frieza's landing in four lineups (shots `c1_<n>_faceoff`, `fight0-8`; after it the first flag word is 00400010 and no actor of the fight is left) and Gohan's death alone and with two players (`c1_death1p_*`: 9, 11 and 158 stand, the exchange, the storm, the lying body, none of 9 / 11 after, on to zone 2 area 22). `staging_ch3`: the battlefield from the area's own entry point (468, 556) with the lead poked to Vegeta (`poke8 FLAGS+0x3A 3`: speaker 1 then shows his portrait), shots of the drain, the kick, the debut (`debut0-4`), 19's end (`end0-5`); at the fight the party header reads `00000602 00000000 00000000` (the form's meter 0: the debut is an actor) and no 140 stands; space alone to the landing and with two players to `duel_active`. It also films Amenbo Island (alone as Gohan, Piccolo + Hercule: 20's volley, the burning street: zone 5 area 4) and Goku's charge in the cutaway (61 stands, no 60). `ch4_staging`: the lab door through Gero's fall and 13's blasts (no 14 after, 9 / 11 / 165 stand), the road's end in six lineups (P, K, H, PH, HP, KH: shots `st_<n>_end_m0-m4` of the montage; after it exactly one 17, no actor of the fallen, player 2's slot as the stock rebinding leaves it). A scene's end state is compared with the build before by peeking the party block (`peek 0x0203F000 68`), the flags (`peek FLAGS 20`) and player 2's slot after the same script on both ROMs. **Never rebuild a ROM while a test runs on it** (the runner reads the stale file from WSL's cache and the next film shows the old scene): copy the ROM, `coop.sym` and `hl/menu.ss` to a second directory for a long run.
- The non-self-checking scripts `lead_scenes.txt`, `scene_actor.txt`, `ch9_actors.txt` and `ch1_notes.txt` print their expected counts in their echo lines: updated to the rule (0 for every unplayed party member's actor).
- Slot 8 for a test: `poke16 0x0203F0EC..F2` HP / EP, `poke8 0x0203F0F4 28` the row, flags `0x7F` at `0x0203F100` (as `ssj2_join` leaves him; only poking the flags
  leaves row 0 and an empty entry: the scene never starts).
- Real party at Krillin's visit: flags byte 0 on slots 1-8 (`flags_of`), `p2 off`, then `p2 0`: player 2's entity is born only when Krillin joins.

## Cutscenes of chapters 5 to 9 and Broly (headless, 2026-11-06, branch `nb-cs2`; `docs/cutscenes/batch2_ch5-9.md`)

The staging generators grew a block per changed scene (run alone by cutting the block out of the script: `sed -n '/^echo === NAME/,$p'`):
`staging_ch5` "fusion" (now with `+129 +131`: Kami stands; Kami 73 gone and Popo 93 there after it) and "gingertown" (alone, with
Hercule, as Hercule: Cell stands for the beam, nobody left after, Trunks player 1 / Krillin player 2's); `staging_ch6` "chamber"
(alone: Trunks' actor 134 on the floor during Vegeta's line and gone after; two players: the duel runs), "kame" (the flight pad:
Tien alone when Krillin is played), "island break" (player 1 on his mark (304, 168), then area 5), "island half" (Tien 121 and Cell
29 during the Tri-Beam, the Lookout after; about four minutes a lineup); `staging_ch8` (player 1 at (200, 298) under Cooler);
`staging_broly` (a shot of the power-up). `cell_staging` and `staging_broly` pass unchanged otherwise.

- **Films** (how each scene was looked at; not committed): `build/film/gen.py NAME [old]` writes a script per lineup that warps in,
  shoots every 10 to 15 frames and ends with a `STATE` block (party block, flags, player 2's slot, the map, `ents`); `sheet.py`
  tiles the changed frames; `cmpstate.py NEW OLD` compares the `STATE` blocks of the new ROM and a ROM built before the change,
  word by word (HP / EP and the HUD meter differ by the fight's luck; flags, rows, who plays and the map must not).
- **Traps met:** an idle player dies fast in zone 12 and on the island: win at once after `stepz`; a press count before a shot
  drifts when a scene gets longer (retune it by looking at the shot); `mashmap 9 1` needs about 80 presses for the island's end.

## Cutscene leftovers (headless, 2026-11-06, branch `nb-cs4`)

The generators grew blocks or checks per scene (run alone by cutting the block out: `sed -n '/^echo === NAME/,$p'`):
`staging_ch1` "training 1p / 2p" (old Hercule's actor during the talk, one body of him after), "knock-out 1p / 2p" (the chop, no actor
left on 1/5), "spirit" (player 2 at (72, 178) in the two-player lineups), "visit alone" (`c1_G_rumble`); `staging_ch2` "deal" (the view
at (168, 860)), "jungle" (`c2_<n>_stamp`); `staging_ch3` "battle" (`c3_<n>_open`); `staging_ch5` "gingertown" (the charge, the split:
two Cells in co-op, the stand-in gone); `staging_ch6` "kame" (player 2's knee and rise), "island half" (`c6_<n>_fall`, `_blow`, every
move ended); `staging_ch8` (Cooler's charge in every lineup, `c8_charge`); `cell_staging` (7.2's rise, 7.6's moves); `ch4_staging`
"end" presses 40 times, into Piccolo's exit.

- **`staging_lib.Script.cine_last(op, how=1)`** (and `cell_staging_gen.cine_last`): finds the cinematic helpers' RAM (`find CN
  0xC14E0001`) and expects the last blocking move was `op`, ended `how` (1 played, 5 quiet: no body), and every move started has ended.
  A non-blocking op (looks, a jolt, the held charge's end) does not set it.
- **Films** as `nb-cs2`'s (`build/film/gen.py` on `fl.py`, not committed), with the camera's view origin (`peek 0x030010AC 2`) beside
  each shot: that is how 7.2's drift was read. `cmpstate.py` compared the end states with the build before for 3.5, 5.7, 6.8, 7.6,
  1.1, 1.2, 1.6, 2.3 (the player's spot differs where the scene now ends him elsewhere: the training's knee, by 35 px).
- **Traps met:** a json `edits` / `pre_edits` entry on a stock entry stops applying once a sequence restates that entry (the build does
  not warn): move its steps into the restated entry. A Map Test straight into zone 3 area 6 parks the arrival's group at (672, 728),
  off the stage: film 1.8 from the real flight in. The stock lying bodies of the road's end and of zone 12 area 6 are map decorations
  (`FindEntityByType n` hides one); a body moving off one shows it. In this environment a Bash heredoc collapses `\\` to `\`: write
  Python that carries backslashes (`\x0b`, a regex `\1`) with the Write tool.

## Super Saiyan notes (headless, 2026-11-06, branch `nb-ssjfix`)

`staging_ch3` "battle": at 19's fight Vegeta's row is 11 (the entry's +8, `0x0203F04C`) and the meter filled, in four lineups, and still 11
five seconds in (the debut is his own transformation); "cutaway" waits out the stock power-up (about 140 frames) before it looks for 61.
`ch4_staging` "end": after 18's second kick no 140 and one 137 (alone his actor, with two players player 2) and player 2's row 8; the
lineup `PHs` pokes player 2's Vegeta gold (`poke8 0x0203F04C 11`, EP up) before the road. `cell_staging` zone 12: Vegeta's row 8 after 7.4.
`cine.txt`: the charge beside a transformation and the strike's flag 8. **Films** (not committed, `build/film/f.py` on `fl.py` from
`nb-cs4`, a shot every 6 frames with a press every 60): the transformation beats, the debut in four lineups, the road's end alone and
with player 2 gold, 7.4's blow and the flight into area 5; F8 beside a ROM built at `4a5e323` (before the pass) in a detached worktree,
tiled in time by `build/film/pair.py`. A film that sits on a text box (no presses) or warps without waiting (`S.warp(..., frames)`)
shows another scene: check the map line first.

## Cinematic helpers (headless, 2026-11-06, branch `nb-cine`; `docs/cutscenes.md` section 5 "Cine")

`src/coop/cine.c` (`CoopCall 37`) is driven two ways: from lscript, and by **test command 50** (`docs/ids.md`): `arg` = the op,
`arg2` = b | c << 16, called at the next input poll outside a scene exactly as a script's call (the op plays inside the command
modal, nested in that poll, so `frames N` after the poke runs it). `arg` 102 stands an actor of a sprite at an offset from
player 1, so any pair of bodies can be put on any map without a script.

```
python tools/headless/cine_gen.py            # writes cine.txt and cine_demo.txt
python tools/headless/staging_run.py tools/headless/cine.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
python tools/headless/st_test.py tools/headless/cine_demo.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl/cine --cols 8
```

- **`cine.txt`** (in `regfull.sh`; 647 checks, about three minutes): on New Planet Vegeta's basin (zone 15 area 3), every
  blocking op for seven pairs of sprites (Vegeta 137 and Android 17 both ways, Cooler's 64 x 64 body 34, King Cold 74 with
  five groups and no hit-stun, Piccolo's one-group NPC 73 with a bird 63), then a missing B, a missing A, an id past the
  sprite index, the point as the target, player 1 and player 2 as either party (two players, and one: player 2's moves play
  nothing), a party-slot code, the players on each other, a transformed player 1 (Goku on his Super Saiyan row), Start
  skipping an exchange, a struggle and a beam, the looks (player 1's facing byte), the camera's follow, a pan, a jolt, the
  held charge (and the charge beside a transformation, level + 4: nobody held, no hum of its own), a blow with flag 8 (the transformed
  player 1 back on his base row, a 140 actor on 137), and the demo scene in both modes. After each op: the last op and how it ended (`CineRam` +0xF / +0x10), ops
  started = ended (+0x18); after each block: nobody held (op 17), no hum left (test command 46), OBJ VRAM's largest free
  block back to its mark (`arg` 103 / 104), the `ents` lists' vtables sane (`staging_run.py`): a body animated on a group
  it lacks would corrupt the heap and show there. A player knocked down outside a scene is back in his idle state
  (0x08025A84 at his control state) 40 frames later.
- **`cine_demo.txt`** films the demo scene (`data/story/cine_demo.lscript`: Vegeta against 17, then Broly against
  everyone, players included, every op once), a shot every 6 frames; `st_test.py` tiles them into `cine_demo.png`. The
  demo is not in the story: its dialogue trigger on the basin has the condition `CoopCall 37, 99`, true only after test
  command 50 `arg` 100, and the scene disarms it.
- **Looking at one move:** poke the cast and an op, then `frames 2` / `shot` in a loop; crop and enlarge the shots round the
  bodies (a 240 x 160 sheet is too small to judge a strike: at 3x a punch, the star and the white frame read clearly).
- **Skips in a test:** player 1's Start outside a scene also opens the pause menu once the op is over, so `cine.txt` skips
  with player 2's pad (`p2 8`); in a real scene player 1's Start skips (checked on the demo: four moves skipped, the same
  end positions, the scene's end reached).
- **Frame cost** (the `perf` command of the probe's runner, two players on the basin, 2026-11-06): idle 35 % of a frame
  on average; an exchange 48 % (its busiest frame 78 %), a beam struggle 46 % (90 %: the frame both beams fire), a volley
  45 % (74 %), a charge held alongside 49 % (63 %); no lagged frame in any. A skip runs the rest of the timeline in one
  frame without poses or effects: a 300-frame exchange skipped 30 frames in cost four lagged frames (before the poses were
  written only on a change it froze the game for some 40, which is why `act_frame` caches them).
- **`regfull.sh` and `ST_HEADLESS`:** a private runner copy made from `/root/st_headless` has no `perf` command, so the
  `perf_budget` block fails under it; run that block by itself without `ST_HEADLESS` (it builds `/root/st_perf`).

## Time Chamber (headless, 2026-11-05, branch `nb-chamber`; `docs/time-chamber.md` 12)

```
python -I tools/headless/chamber_gen.py                     # writes chamber_run(_plain) / chamber_gate / chamber_tiers / chamber_room / chamber_rooms(_plain) / gohan_ssj1 / chamber_perf .txt
python tools/headless/staging_run.py tools/headless/chamber_run.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 8
python tools/headless/staging_run.py tools/headless/chamber_room.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 8
python tools/headless/staging_run.py tools/headless/chamber_rooms.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 8
python tools/headless/staging_run.py tools/headless/chamber_rooms_plain.txt build/<dir0>/log2-coop.gba build/<dir0>/hl/menu.ss --out build/<dir0>/hl   # a BUU=0 build
python tools/headless/chamber_save.py load build/<dir>/log2-coop.gba F:/MeltyCreations/log2/build/play/legacy-of-hercule.sav --out build/<dir>/hl [--base PLAYROM]
python -I tools/headless/chamber_save.py check SAVE.sav ...    # read only: each slot's checksum, map, flags 504-535
```

All self-checking and in `regfull.sh` (`chamber_save` skips when the save file is not there; `SAVE=` another). `staging_run.py`
adds the `ents` sanity (a heap stomp shows as garbage vtables). About 3 min (gate), 6 (tiers), 9 (room), 2 (gohan_ssj1); on 2026-11-05's
machine `chamber_rooms` (eleven cases, 356 checks) ran in about a minute.

- **The five rooms (`chamber_rooms.txt`, phase 4; `docs/time-chamber.md` 12.6):** `chamber_gen.py` `ROOMS` holds each room's door on
  the open map, its arrival's way back (a regex), the actors' sprites, ratings, the spot to walk into the intro from and the key, the
  plaque's spot, the seal's test spot and the key out; `PLAIN` the same for a `BUU=0` build (`chamber_rooms_plain.txt`, not in
  regfull: run it on a `make BUILD=build/<dir0> BUU=0 DEBUG_MENU=1` build). The crew (airship): state 7 after the intro, test
  command 13 kills them, Tao's scene, state 2. Frieza's Mecha form: test command 27 op 2 with `0x80000023` (35 %), then
  `entrec` of sprite 238. Broly's rage: Paragus (kit reg 1) to HP 1 and punched (op 2, op 6), the rage line's box, then test
  command 48 op 6 reads raged in bit 16 (**test commands wait while a box is up**: read it after `stepz`). A plaque is pressed
  twice before every fight: both clicks, still the room's map (a trigger resumes at its stop word's index).
- **A long EXPECT is cut by the runner** (2026-11-05): an alternation of 128 values lost its tail and the last `\w+:` matched
  anything. Keep a regex short (a flag bit is a character class on one hex digit: `chamber_gen.py` `flag_re`).
- **Test command 13 kills every standing regular enemy** on any map (`wave_clear_all`), not only in the old rounds: the
  airship's crew.

- **Ryan's first play (2026-11-05, `nb-chamber2`, `docs/time-chamber.md` 13):** `chamber_run.txt` (the opening in one and two players,
  its skip by Start and by player 2's B in a room's view, the training's end after Popo; `chamber_run_plain.txt` the same on a `BUU=0`
  build, not in regfull). **A new run plays the opening** when flag 510 is clear: `door()` sets it first with test command 48 op 7
  (`door(opening=True)` leaves it clear), and op 0 (the lights) sets it too. **Test commands wait while a scene runs**: read the open
  area's scene from RAM (`find CH 0x4348414D`, `peek CH+0x30 1`: kind | 0x40 running | 0x80 skip, then the bits) and the last prize
  at `CH+0x27`. The rooms' views: `mashmap 15 <area> 40` steps through the boxes to each (no player is built there: `map` shows
  -1, -1). **The lever's cut-away** now opens on the room's entrance (the camera's view top-left at `deref CAM 0x081DA974`,
  `peek CAM+0x1C 2`) and travels to the gate (908, 280): wait for the light with `stepz D+0x10 10`; through the sixth's line use
  `mashmap` back to the room; the prize's box is up 80 frames after the room's load. **The door home's question:** player 1 at
  (1012, 1262), Up 40 frames, `quiet()` first (the refill frozen, test command 13): B or A only once the text is out (about 120
  frames: a press while it types only speeds it). **The portal:** player 1 at (1028, 346), Up; it queues its own scene (a flash,
  a white fade), so the hidden room's scene starts about 60 frames later than it did. Out of Popo's room after a win (flag 530) the
  training's end plays: `stepz` through it. **The side rooms** (`chamber_rooms`): the doorways shut before the lever, then
  each entered, its find (A, the item count, flags 531-533), the look, out again.
- **Into the open area:** Map Test 263 with the wait's flags, test-warp to (96, 160), Up, A, `waitmap 15 18`, then **260 frames**:
  the door's `FadeFromWhite` scene runs about 230 frames after the map changes, and a test warp (`COOP_CMD_WARP`) issued inside
  that scene breaks the modal stack and crashes when the scene ends (frame 756 in the first runs): a test artefact, not the game.
- **The open area's load** is 78 frames of black (`waitmap` returns when the map state changes, before the load ends).
- **A stale `menu.ss` (found 2026-11-05):** a script's `load menu.ss` loads `--out`'s `menu.ss`, not the STATE argument. One made
  right after a rebuild while another run still read the old ROM (`docs/testing.md` "A stale ROM in WSL") differed from a fresh
  one and turned `pickup`, `regen` and `hercule_kit` red. Make the menu with nothing else of yours running, and compare two
  (`cmp`): mkmenu is deterministic.
- **Lights:** test command 48 op 0 sets flags 504-509 from `arg2`'s bits, then a test warp onto 15/18 reloads it (records too).
  A decoration's +0x10 is its "shown" word (0x08007298 / 0x080074D4, message 4); the list's first entries are decorations
  0..8 in order (`deref D 0x03001128 + 4n`).
- **Into the dojo:** poke both players to (1616, 1752) on the open map, hold Up, `waitmap 15 19`. The intro fires on the rect
  (24, 150)-(256, 200): poke player 1 to (140, 215) and walk Up. `stepz 0x03001FDC` ends the scene. The room's state is the low
  byte of `CH+4` (`find CH 0x4348414D`): 1 armed, 2 fight, 3 the fall, 4 the line, 5 the blink, 6 won. The fighters: `CH+8`, `CH+0xC`.
- **A win:** `COOP_CMD_STORY_WIN` (7), or by punches: test command 27 op 2 (HP := 1) then op 6 (player 1 punches kit `reg`).
- **The lever:** player 1 at (136, 96), Up, A. `waitmap 15 18` (the cut-away), the light still shown 120 frames later, out 70
  frames after that; with five lights out the beams 6, 7, 8 go 90, 115, 140 frames after the light. About 130 frames more and
  the room is back.
- **In the ring** (`ssj_ring.txt`, self-checking, 2026-11-25): Hercule transforms in a Champion 1 v 1 against Cell Jr., wins on his last EP (the freeze: the turn back started where states do not run), is Hercule again, round 2 starts.
- **The video set** (`dropins_showcase.py ... --video`, 2026-11-25): F1 Super Saiyan Hercule against Cell Jr. in the ring; only its keys are written, and it does not ask how many players (`docs/log.md` 2026-11-25).
- **Transformed:** `poke32 0x0300208C 1` (a Map Test leaves the switch 0), the ability index 2 and `poke32 PARTY+8 0`, then B
  (player 2: `p2 2`).
- **The measures** (`chamber_perf.txt`, not in regfull, about 20 minutes): `perf` lines per tier and records standing,
  idle and with both players holding B; `vram` and test command 48 op 1 (bodies, the smallest largest-free block).
- **A save:** `chamber_save.py load` copies the file into `--out` and loads each slot (Start, A, Down per slot, A, A, A) in
  the ROM, then compares the party block (`peek PARTY 110`) with the file; the file keeps every 8 bytes reversed (mGBA's
  EEPROM order). The runner's `cartout` does not work for this save type.

## Time Chamber: Mr. Popo (headless, 2026-11-05, branch `nb-chamber-popo`; `docs/time-chamber.md` 12.7)

```
python tools/headless/popo_gen.py                  # writes chamber_popo.txt (self-checking, in regfull.sh); --balance: chamber_popo_bal.txt
python tools/headless/staging_run.py tools/headless/chamber_popo.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
python tools/headless/st_test.py tools/headless/chamber_popo_bal.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

About a minute each. `--out` must be the directory that holds this build's `menu.ss` (a script's `load menu.ss` reads `--out`'s:
an empty one ran the balance's cases on from each other's state).

- **In:** test command 48 op 0 with `arg2` 0x3F, the door into the open area (`chamber_gen.py`'s recipe), player 1 at (1028, 346)
  between the pillars, Up, `waitmap 15 25`. The scene starts 20 frames after the load's fade: `waitnz 0x03001FDC`, then
  `stepz 0x03001FDC 60` to the fight. popo.c's state is the byte at `PO+4` (`find PO 0x4F504F50`): 1 waiting, 2 the scene, 3
  armed, 4 the fight, 5 his arms out, 6 the end scene, 7 done; the fighter at `PO+8`.
- **Test commands run between scenes only:** test command 49 during a scene does nothing until it ends (the scene's routes, op 8,
  are read during the fight).
- **A win:** `COOP_CMD_STORY_WIN` (7): his own OnHit, so no dodge; or op 1 (HP) and the autopilot (op 2), or test command 27 op 6
  (punches from beside him: kit 0; some miss, his dodge).
- **The questions** (only from talking to him after a win: player 1 at (244, 100), Up, A; player 2 the same with `p2`):
  `find CG 0xCE11CA3E` (`cellgames.c` `cg_state`), `poke8 CG+0x18 0`, then +0x18 is 0 for the 30 frames' beat and 1 once "Fight
  Popo again?" is armed; `key 1 6` fights, `key 2 6` goes on: `stepnz CG+0x18 30` presses A through his line to the loop's
  question, then `key 1 6` / `key 2 6`. Each question is a box of its own: on a page after the first, B only turned the page and
  the next A answered yes. The end of a fight asks nothing: `stepz 0x03001FDC` (A on both pads) runs it to its end.
- **The camera:** a scene that pans must end with `SetActiveEntity 0`, or the view stays where it left it (the first films:
  Piccolo walked off the top of the screen for the whole fight).
- **The balance:** `chamber_popo_bal.txt` runs the autopilot 7200 frames a case on the Map Test party's own bars and prints
  test command 49 op 5 (frames, his HP << 16) and the players' HP every 300 frames; numbers in `docs/time-chamber.md` 12.6.

## Time Chamber waves and Roshi's sparring (headless, merged 2026-10-19; the waves for tests only since 2026-11-05)

The Lookout's door now leads to the open area: start the old rounds with test command 48 op 5 on 15/2 (no captions), or
`CoopCall 13` from a script. What follows is the old recipe.

Build `make BUILD=build/lk DEBUG_MENU=1` (and `BUILD=build/lkw WIDE=1 DEBUG_MENU=1` for the lag check),
make the menu state per build, then Map Test the Lookout's chamber room (entry 263) with the wait's flags
`preset +143 +144 +148 +149 +151 +154 +157` (fewer flags replay the stock Goku / Vegeta cutscene there).
Mr. Popo stands at (64, 128): test-warp player 1 to (64, 150) (`COOP_CMD_WARP`, `cmd_arg` 0x0309,
`cmd_arg2` 0x00960040), tap Up, press A, and press A once per page **120 frames apart** (the text types
out; an extra A talks to him again). The door wants A while facing up inside (73, 113)-(120, 140): warp
to (96, 160), hold Up, press A, `waitmap 15 2`. "Round 1" shows about 220 frames later; A spawns it.

- `waves` (`src/coop/waves.c`; 0x0203F914 with 9 slots, 0x0203F880 with 8; it sits after `.party.kr` and moves when that grows, so read `$(BUILD)/coop.map`): +0 magic 0xC00B3A7E, +4 round sequence, +8 its action,
  +0x10 round / state (0 off, 1 pause, 2 caption, 3 fight, 4 done) / timer / standing enemies, +0x14
  records spawned, +0x16 the round's smallest largest-free OBJ VRAM block (32-byte units), +0x18
  input polls (game-loop iterations: against `g_FrameCounter`, which ticks in VBlank, they count lag),
  +0x1C the round's four records.
- `poke32 0x0203FD08 13` (`COOP_CMD_WAVE_CLEAR`): every standing enemy dies the regular death (EXP to
  player 1), except the bunker's Android 13 (so a run can clear his robot rounds: `0203E9DC` + 5 = the round); `poke32 0x0203FD0C N` then `poke32 0x0203FD08 14` (`COOP_CMD_WAVE_SKIP`): the next round
  announced is N (11 = completed). Refill the players between rounds (`poke16 0x0203F00C 999`, slot 1
  at 0x0203F028, Hercule 0x0203F098): an idle pair dies by round 5. Level-up dialogs need extra A.
- Leaving: warp to (308, 230) in the chamber and hold Up (the door rect (272, 200)-(344, 216)).
- Sparring: Map Test 147 with the gym done (`+212 +213 +214`, and `+215 +216 +217` so Roshi skips the
  technique lessons); Roshi at (488, 576): warp to (488, 604), Up, A, four pages. Into the dojo through
  the atrium door: warp to (268, 334), hold Up, `waitmap 6 70`; the mat trigger fires on arrival.
  `0x0203FD5C` = `duel_active`, `duel_winner`. A real final blow: player 2's HP to 1 (its slot from
  `coop.p2_slot` 0x0203FF84; a Map Test's player 2 is Hercule, slot 5), player 1 taps Left and A three
  times 6 frames apart (more A dismisses the winner caption); for player 2's win, player 1's HP to 1 and
  `p2 0x10` then `p2 1`.
- A private runner: build it to `/root/st_headless_lk` and set `ST_HEADLESS=/root/st_headless_lk` (from Git
  Bash also `MSYS2_ENV_CONV_EXCL=ST_HEADLESS`, or the path is rewritten to a Windows one).
- The fork: `tools/fork/st_run.ps1 -Slot 5 -State <headless .ss>` loads a headless savestate of the same
  ROM (the round-3 caption here); `p2hold.py --port 7783` keeps player 2 present.

## Broly chapter (headless + fork slot 6, 2026-10-19)

```
make BUILD=build/broly DEBUG_MENU=1                     # chapter tests; A16_TEST=1 (build/brolyt) for the autopilot fight
python tools/headless/st_test.py tools/headless/mkmenu.txt build/broly/log2-coop.gba --out build/broly/hl
```

- Broadcast: `preset +151 +156`, `maptest 160`; the Map Test spawns player 1 inside the broadcast's
  trigger rect, which fires only on entering: walk out and back in (`key 0x20 30`, `key 0x80 40`,
  `key 0x10 30`), mash; Bulma's three pages follow Cell's last line; flag 400 is bit 0 of `FLAGS+0x32` (0x0203F13A with 9 slots, 0x0203F11E with 8);
  the stock jump to "Meanwhile..." follows.
- Backyard: `p2 0`, `preset +151 +156 +157 +400`, `maptest 165`, walk right (the hint without Vegeta);
  for the scene make Vegeta player 1 (`poke8 0x0203F000 2`, then the test warp `poke32 0x0203FD0C
  0x1506`, `poke32 0x0203FD54 0x01100010`, `poke32 0x0203FD08 5`), walk right, mash about 36 presses
  to the landing zone; save a state there.
- New Planet Vegeta: dismiss the last caption first, then walk **both** pads north (`p2 0x40` with
  `key 0x40 ...`; player 1 alone stops at the co-op leash); about 14 presses through the
  confrontation. `deref B 0x0203FC24` = Broly (pair 0's original); `poke32 0x0203FD08 9` drops Paragus
  only (the rage: B+0x188 HP back to max, B+0x160 attack / defence bytes up), `7` wins the fight;
  then flags `FLAGS+0x32` = 0xff and the party as kept (player 1 0x0203F000, player 2 0x0203FF84).
- Autopilot fight (A16_TEST build): from the fight state `poke16 0x0203FD44 1`; the autopilot never
  presses A, so each cycle pause it, tap A (dialogue), resume; top up the players' HP (slot 2 at
  0x0203F044, slot 3 at 0x0203F060) to see the whole fight. In the fork the same with
  `runfork.ps1 ... -Slot 6 -Mute -State .../fight.ss` (a headless savestate loads in the fork) and a
  gdb loop (from Git Bash set `MSYS_NO_PATHCONV=1` before `wsl ... bash /mnt/...`).
- Single-player: the same scripts without `p2 0` (slower through the dialogue; one boss bar).
- The ship ride, end to end (2026-10-21): `tools/headless/broly_ride.txt` (alone; Paragus' scene, up the ramp
  into the doorway at x 344, the room route around the table to its door, out on New Planet Vegeta at 320,680,
  around the ship to the rim, test command 7, the ride home, out of the backyard ship's door at 344,412). Wait
  about 900 frames after "The ship lands." before walking: the others get off first. Two players: `p2 0`, and
  give player 2's pad the same direction as player 1's on every walk (`p2 0x40` beside `keys 0x40`) or the co-op
  leash stops player 1 halfway (the room's door, the walk to the rim). Player 2 is not drawn during scenes; he
  shows beside player 1 when the scene ends.

## Gero's computer (headless chapter run and the bunker fight in the fork, 2026-10-19)

```
make BUILD=build/gero DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/gero/log2-coop.gba --out build/gero/hl
python tools/headless/st_test.py tools/headless/ch9_gero.txt build/gero/log2-coop.gba build/gero/hl/menu.ss --out build/gero/hl --cols 6
```

`tools/headless/ch9_gero.txt` Map Tests the workshop with the wait's flags (151, 155-157), plays the
scene, checks the party (active slot 6, `coop.p2_slot` 7), sets flags 0-191, then warps (COOP_CMD_WARP)
to each beat and lets its trigger fire: the world map near the zone 8 landing (the star on the
minimap), area 47's top exit (the generators were dropped 2026-12-22), the rubble, the doors 61 -> 64 -> 63, the bunker; it
wins the fight with `COOP_CMD_STORY_WIN`, then the 13 file, the birds and home (active 6, player 2 slot
5, flags 420-425 set). Savestates `g_ws.ss`, `g_fight.ss`, `g_home.ss` land beside the shots.

Fork (bunker pair, Rocket Punch): `make BUILD=build/gerof WIDE=1 DEBUG_MENU=1 A16_TEST=1`, launch a
slot, `p2hold.py`, `bootisland.sh 75`, then `COOP_CMD_A16_PARTY` (write 11 to `coop2.cmd` 0x0203FD08:
the chapter's party without its scene) and `bossfight.sh <bunker record> 120 4 0x0203F0B4 0x0203F0D0`
(Krillin's and 16's entries). The record address is the `map 257 new enemy record 1` line of
`build/<dir>/hercule.patch.json`. Player 2's B (p2hold `--cmd` file, e.g. `0x20:0.2 0:0.2 2:0.1`) fires
the Rocket Punch; `a16p` (coop.sym) counts punches (+8) and hits (+10). Boot fresh for each build: a
state saved after the party switch sometimes left every boss idle.

**Krillin and 16 as actors** (`tools/headless/ch9_actors.txt`, 2026-11-01): four pairings (co-op Krillin / 16,
co-op 16 / Krillin, alone as Krillin, alone as 16), each Map Testing area 48 (entry 250) with flags 0-191 and 420
and `COOP_CMD_A16_PARTY`, then a pairing's slots (`poke8 0x0203F000`, `coop.p2_slot` 0x0203FF84). It warps to the
rubble and the bunker (the west generator until 2026-12-22) and counts the actors with `entrec` (Krillin's NPC set 76 = record
0x082E94B4, 16's actor sprite 8 = 0x081E07C4; a played Krillin or 16 has other sprites, 161 / 175): the one of the
two nobody plays stands in each scene (16 alone in the generator scenes, which have no Krillin lines), none after
each scene, both by the wall during the 19s' fight; the birds count the other one of the two beside player 1, who
stands in his own character's spot (x 168 Krillin, 196 16). `entrec` reads 0 while some text boxes are up (the
scene list is swapped out): the birds are counted 100 frames after the map loads. Expected numbers are in each
`echo` line.

## The story's lead in the other chapters (headless, 2026-11-01)

`tools/headless/lead_scenes.txt`: alone, Map Test 7 then a test warp into each scene's trigger with player 1 poked
first: the forest spirit as Krillin (Gohan's actor, sprite 53, 1 through the fight and the clearing, 0 after he runs
on), the lab basement's plans room and larva as Krillin (Trunks' actor 128: 1, Krillin's 76: 0; the lead noted as
Trunks with flag 466), the larva as Trunks (128 counts player 1's own body: 1; Krillin's actor 1), and the scenes
that hand their lead player 1: the Lookout's first visit as Gohan, Kame House's landing as Krillin and Gingertown as
Hercule (each `0x0203F000` = 01), Semi-Perfect Cell in co-op with Trunks player 1 and Vegeta player 2 (02, player 2
03). Actor records come from the sprite table (`deref TBL 0x0800959C`, entry (id - 7) * 4).

## Ryan's opening notes (headless, 2026-11-01)

`tools/headless/ch1_notes.txt` (`docs/perfect-pass.md` 8; alone, old Hercule the companion: slot 5 on row 24 by
`poke8 0x0203F0A0 24`): (1) Map Test 0, the training mashed through, flags 0 / 1 and the lead noted as Trunks
(flag 466), player 1 and the companion poked next to Future Gohan (144, 568), the talk: after "Right!  Cool!"
the knock-out shows `coop.p2` 0 and one actor on sprite 158 (its record read from the sprite table,
`deref TBL 0x0800959C`, `deref OH TBL+0x25C`: it is in our blob and moves between builds), then the two new
lines and "Sorry about that"; (2) Map Test 1 with Trunks warped in: the death scene leaves `coop.p2` 0 and the
actor beside Trunks; (3) Frieza's landing and the Goku-arrival site alone as Gohan: Krillin's actor (76) 1, none
after the scene, 0 alone as Krillin; (4) talking to old Hercule from his left (184, 444, facing right); (5) / (6)
Trunks' whole talk to the "Psst!" lines (shots); (8) map 11 with flags 12 and 27, A at the sign: Goku's line.

`tools/headless/player_lines.txt` (2026-11-01, notes 8.9-8.11): alone as Krillin, Map Tests the armor cave (10),
West City's arrival (65, the opening's flags), a missing child (126) and Yajirobe (135); shots only: each line
reads "KRILLIN:" with Krillin's portrait, Yajirobe says "What's up, Krillin?".

## Hercule's beam pose (headless, 2026-10-19)

```
make BUILD=build/hb DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/hb/log2-coop.gba --out build/hb/hl
python tools/headless/st_test.py tools/headless/beam_hercule.txt build/hb/log2-coop.gba build/hb/hl/menu.ss --out build/hb/hl --cols 8
```

`beam_hercule.txt` replays the stock struggle (map 325's record 12 defeat sequence) with Hercule as
player 1 (no player 2): the beam clash (shots 05-08) and `NPCFireKamehameha 0, 140` (41-42); with
`poke8 0x0203F000 0` instead of 5 it is Gohan, for a side-by-side. How the scene is reached without
the earlier fights is in the script's header (spawn record 12 with `COOP_CMD_SPAWN_SCRIPT`, a no-op death
action for record 0's Cell, `COOP_CMD_STORY_WIN`); the run ends on map 326.

- **Other facings with the real opcode:** cut the script after `shot herc_40`, then `findent pl
  0x08025604`, `mash 1` and about 70 x (`poke8 pl+0x10 F`, `frames 1`): the facing byte is read when
  the beam fires 8 frames in (right fires from the palms; down / up fire from the body centre for
  Gohan too: the engine's offset there is 0, 0).
- **Any entity in the pose without a script** (player 2 here; `p2 0`, Map Test 147): `findent p2e
  0x0203FE00` (player 2's vtable copy), `deref rec p2e+0x48`, then `poke8 p2e+0x10 F`, `poke16 p2e+0x12
  0`, `poke16 p2e+0x14 0`, `poke8 p2e+0x8 0x28`, `poke32 p2e+0x4C rec+0x16C`, `poke32 p2e+0x18
  0x03002268` (state 30's enter, by hand); shots 4, 16 and 24 frames later show charge, thrust, hold.
  Move the entity first (`poke32 p2e+0x158 X<<8`, `+0x15C`) if the BG draws over it.
- Map Test 323 (zone 14 area 1): player 2 Hercule's second A press crashes the game ("Jumped to invalid
  address 8B396A16", r14 `0x08006C05`) with the stock record 72 as well; use another map for player-2
  tests until that is understood.

## Super Saiyan 2 Gohan (headless + fork slot 9, 2026-10-19)

```
make BUILD=build/ssj2t DEBUG_MENU=1 SSJ2_TEST=1          # test triggers on player 2's pad (below)
python tools/headless/st_test.py tools/headless/mkmenu.txt build/ssj2t/log2-coop.gba --out build/ssj2t/hl
python tools/headless/st_test.py tools/headless/ssj2_gohan.txt build/ssj2t/log2-coop.gba build/ssj2t/hl/menu.ss --out build/ssj2t/hl --cols 6
python tools/headless/st_test.py tools/headless/ssj2_save.txt build/ssj2t/log2-coop.gba build/ssj2t/hl/menu.ss --out build/ssj2t/hl --cols 4
python tools/headless/st_test.py tools/headless/ssj2_duel.txt build/ssj2t/log2-coop.gba build/ssj2t/hl/menu.ss --out build/ssj2t/hl --cols 2
```

- `SSJ2_TEST=1`: player 2's pad (`p2 MASK`) holding L + R: **Select** = `ssj2_join` (what CoopCall 20 runs),
  **Start** = he becomes player 1 (refused while player 2 plays him), **Up** = player 2 plays him, **Down** =
  his EXP one short of his next level. His entry is at `PARTY+0xEC` (slot 8; ability index at `+0xF5`),
  Gohan's at `PARTY+0x0C`. The ability gate word 0x0300208C is 0 on a Map Test: set it before each B.
  The Kamehameha fires after 24 frames of B held (a tap cancels it); snakes and wolves interrupt
  abilities (hurt state), so expect a missed one now and then in the wolves map.
- `ssj2_gohan.txt`: Map Test 13 (zone 2 area 7) warped to the open path (500, 430), the join, player 2
  then player 1 as him: walks, the A combo, all four abilities (EP drops 2 + 4 + 10 + 2, the held
  Kamehameha drains more). `ssj2_save.txt`: the town's save pad (Map Test 7, zone 2 area 1, pad at 540,
  256; its tutorial and a first save play first, the pad menu opens on the second A, Down = Switch),
  Switch Characters scrolled to him (8 members: the six-wide window scrolls twice), A, Save, soft reset
  (`key 0xF 6`), Select Game (two Starts, Start through the intro, A on START), load: active slot 8, his
  entry and the flags intact. `ssj2_duel.txt`: a clone duel (`COOP_CMD_DUEL`, arg 0x300) with him as player
  1: player 2's slot 7 holds a copy of slot 8, the final blow gives winner 1.
- **CoopCall 20 from a script**: a build whose data patch adds the test-only
  `tools/headless/ssj2_join_test.json` (a dialogue trigger above the Map Test spawn in zone 2 area 1: the
  CoopCall, then the join message):
  ```
  python -c "import json; d=json.load(open('data/hercule.json')); d['include'].append('tools/headless/ssj2_join_test.json'); json.dump(d, open('build/hercule_jointest.json','w'), indent=2)"
  python -I tools/romdata.py build build/hercule_jointest.json build/ssj2j.patch.json roms/log2.gba --party-slots 9
  make BUILD=build/ssj2j DEBUG_MENU=1 DATA_PATCH=build/ssj2j.patch.json
  python tools/headless/st_test.py tools/headless/ssj2_join.txt build/ssj2j/log2-coop.gba build/ssj2j/hl/menu.ss --out build/ssj2j/hl --cols 2
  ```
  (mkmenu for `build/ssj2j` first.) Slot 8 is zero before and filled after the message; player 2's Select
  then cycles Hercule -> Krillin -> him.
- **Old saves**: `ssj2_oldsave1.txt` on an eight-slot build (main before 2026-10-19, or `PARTY_SLOTS=8`)
  saves at the pad and keeps `old_saved.ss`; `ssj2_oldsave2.txt` on the nine-slot build loads that state,
  `reset`s and loads slot 1 twice. Pass: both loads land on the pad with Krillin's entry and the tutorial
  flag (bit 13 of `FLAGS`) intact, slot 8 zero, and the EEPROM mirror (`deref m 0x03003898`) holds the new
  checksum at `m+0x1C8` (0x10 + 0x1B8) while the old one at `m+0x1AC` is gone.
- Status screen: Start opens it on player 1's page; Right / Left step through the members, Up / Down
  through pages. With 8 members it showed garbage beside Gohan's title and crashed stepping onto him
  (main too, with `COOP_CMD_A16_PARTY`) until `status_tabs_hook` (`docs/party-8-slots.md`).
- Fork: `make BUILD=build/ssj2f WIDE=1 DEBUG_MENU=1 SSJ2_TEST=1`, a headless state of the wide ROM (Map
  Test 13, the join), `tools\fork\runfork.ps1 /mnt/f/.../build/ssj2f/log2-wide.gba -Slot 9 -Mute -State
  /mnt/f/.../f_joined.ss`, `p2hold.py --port 7787 --cmd build/ssj2f/p2cmd.txt` (write `MASK:SECONDS` steps
  into the file), player 1 through `FORK_SLOT=9 /root/fork-s9/keys.sh`, the gate word and ability index
  through `gdbsrv.sh pause` / `cmd 'set ...'` / `cmd continue`, `COOP_CMD_WAVE_CLEAR` (13) clears the
  map's enemies first; `win_shot.ps1` needs an absolute output path.

## Tournament art: Buu's Fury imports (headless, art-buu, 2026-10-25)

```
make BUILD=build/art-buu DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/art-buu/log2-coop.gba --out build/art-buu/hl
python tools/headless/st_test.py tools/headless/tny_artbuu.txt build/art-buu/log2-coop.gba build/art-buu/hl/menu.ss --out build/art-buu/hl --cols 6 > build/art-buu/hl/artbuu.out
python tools/headless/objfree.py build/art-buu/hl/artbuu.out
grep -E "^hit|0202....: " build/art-buu/hl/artbuu.out | paste - -      # the hit test: HP per fighter
```

- **Spawning any sprite as an opponent:** poke an enemy record into `coop2.boss_rec` (0x0203FD6C: handler 0x0800E77F,
  flags 1, stat, x, y, sprite id, action 0x086D66BC = a stock no-op action, behaviours 0) and run test command 8
  SPAWN_RECORD with `cmd_arg` = 0x0203FD6C (EWRAM records are accepted since 2026-10-25). Stat 29 is Cooler's
  numbers on AI set 21 (boss melee: groups 0, 1, 2, 5-8); in one-player (`p2 off`) he comes alone (in co-op stat
  29 brings the Namekian twin). The fighter stands 48 px right of player 1. `findent E 0x080252a4` finds the first
  enemy (the co-op enemy vtable); his HP is at `E+0x188` (10200 for stat 29 at the spawn).
- `tny_artbuu.txt`: the 28 fighters two at a time (8 s each, player 1 turning and punching; shots and `ents` at 3 s
  and 8 s; `entrec` 1 each = the entity uses our record; command 13 clears the pair), the OBJ VRAM free list with
  two giants on screen (three pairs), a **hit test** per fighter (alone, 24 px right of player 1, six punches facing
  him; 34 Cooler and 9 Android 17 as stock controls: every HP must drop below 10200) and the announcer (230) as an
  actor (test command 3). Pass: no CRASH, every `entrec` 1 then 0, every hit-test HP below 10200, objfree's largest
  block >= 4096 with two giants.
- Result (2026-10-25): all 28 spawn, walk, attack and take hits; HP after six punches 9605-10133 (Cooler 9797, 17
  10131); OBJ VRAM with two giants: 20992 / 17920 / 15104 bytes free (largest 20992 / 17152 / 12032). The free
  total falls by 512 bytes per spawn because each command 8 leaves its boss bar behind (a test artifact).
- **Portraits load:** `python -I tools/tnyportraits.py roms/log2.gba /dev/null --buu roms/buu.gba --check
  build/art-buu/log2-coop.gba $(TNY_PORTRAITS)` (the pairs from the Makefile) reads the built ROM's portrait table
  through the getter's literal (0x0800BE10, word id + 1) and decodes every id: "29 portraits load" (2026-10-25).
- **Portraits 169-172** (2026-11-01): `python -I tools/ppportraits.py roms/log2.gba /dev/null --buu roms/buu.gba
  --check build/<dir>/log2-coop.gba $(PP_PORTRAITS)` ("4 portraits load"); `--compare BUILT.gba coop.sym OUT.png` draws
  each beside its source, the sprite-face recipe and two stock portraits. In the game: `tny_talk.txt` t8 (Android 13,
  Cell Jr.) and t9 (the Namekian Warrior, Evil Buu): each box shows the speaker's face. Yakon's lying pose:
  `tny_polish.txt` section 12 (`p12_yakon_down`, his frame group = record + 0x10C) and `tnysheet.py --lying --ids 198`.
- **Portrait 173** (the mother dinosaur, 2026-11-05): `--check` as above with `173=dino` in the pairs ("5 portraits
  load"); in the game: `ch4_eggs.txt`'s two-player pass shoots every page of her lines (`eg2p_mother1` .. `eg2p_babiesb`,
  her box with the portrait) and the walk-off every 30 frames (`eg2p_out0` .. `eg2p_out14`: the second baby looks back,
  runs off late, then the player's line).
- Previews of every conversion (Buu colours left, ours right, the hurt box in red on group 0):
  `build/art-buu/tny/buu_preview_<id>.png`; portraits: `build/art-buu/tny_portraits.png`.
## Tournament fighters (art-new, headless, 2026-10-25)

```
make BUILD=build/art-new DEBUG_MENU=1          # previews build/art-new/tny_preview_<name>.png (+ _x3)
python tools/headless/st_test.py tools/headless/mkmenu.txt build/art-new/log2-coop.gba --out build/art-new/hl
python tools/headless/st_test.py tools/headless/tny_artnew.txt build/art-new/log2-coop.gba build/art-new/hl/menu.ss --out build/art-new/tny --cols 8
```

One player, Map Test 147, warped to New Planet Vegeta (zone 15 area 3) afresh before each fighter. King Cold (185),
Roshi (186), Chi-Chi (187), Videl (188) and Chiaotzu (189) each spawn 48 px right of player 1 through
`COOP_CMD_SPAWN_RECORD` (8) from the test enemy record after their sprite record (record + 0x1A0; the record is the
sprite index entry: the word at 0x0800959C is `sprite_index + 0x1C`, entry id - 7), fight player 1 (Piccolo, 9000 HP,
punching every 20 frames) for 10 s and fall to `COOP_CMD_WAVE_CLEAR` (13). Pass: no `CRASH`, `entrec` 1 while he stands
and 0 after, and the 30 `peek e+0x48 2` lines per fighter (record, current group pointer: group = (pointer - record -
0x4C) / 16) show the set-21 poses: 0 idle, 1 walk, 2 hit-stun, 5 charge, 6-8 attacks (2026-10-25: each showed idle, walk, charge
and attacks, together all of 0, 1, 2, 5, 6, 7, 8; 2 when Piccolo's punch landed). Then the four normal bodies play as player 1 (his
entity's record word +0x48 pointed at theirs): walk four ways, the A combo (group 6), B, a hit from Chi-Chi as an enemy
(group 2). Last, portrait 127: `portrait_module` word 128 points at a kind-1 blob of 0x1000. Shots `<name>_0..6`,
`<name>_ko`, `p<name>_*` in `build/<dir>/tny/`. Each spawn starts on a fresh map: in a first version, which spawned
them one after another on the same map, a body spawned after the previous fighter's 10-s fight and knock-out showed in
pieces or not at all for one to two seconds (not reproduced after a short fight; cause not found: the dead one's test
boss bar, which stays in the entity list, or an OBJ VRAM slot of the fight's effects are the suspects).

## Haloed Goku (headless, 2026-10-19)

```
make BUILD=build/hb DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/hb/log2-coop.gba --out build/hb/hl
python tools/headless/st_test.py tools/headless/halo_goku.txt build/hb/log2-coop.gba build/hb/hl/menu.ss --out build/hb/hl --cols 6
```

`halo_goku.txt` Map Tests Roshi's island (entry 147), puts Goku (slot 4, entry at 0x0203F07C) on row 26
(`poke8 0x0203F084 26`; the story does it with `SetCharacterTransformation 4, 176`), warps in place so
the player entity is rebuilt, then walks, punches, transforms (ability index 2 = Transformation B, B)
and transforms back, printing the row and the entity's sprite record (`halo_goku_record` /
`halo_ssj_record` in `coop.sym`) after each. The run must read rows 1a, 1b, 1a with no CRASH line.

- The transformation abilities are ready only while the word at **0x0300208C** is nonzero (0 on a Map
  Test); the script sets it before each B. EP must be >= 10 (entry +4).
- Island 147 is a town (A talks, no attacks) and its floor's bottom edge is an exit: attacks were seen
  on the desert (Map Test 325, warp to (256, 320); Cell's beam interrupts after a few seconds).
- Control: the same script with `poke8 0x0203F084 19` (Goku's stock rows 19 / 20).

## Super Saiyan Hercule (headless, 2026-11-01)

```
make BUILD=build/<dir> DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/<dir>/log2-coop.gba --out build/<dir>/hl
python tools/headless/st_expect.py tools/headless/ssj_hercule.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
```

`tools/headless/st_expect.py` runs a script through `st_test.py` and checks it: each `echo EXPECT <regex>` line must
be followed by an output line matching the regex (`{symbol}` = its address from the build's `coop.sym`); it prints
`ok` / `FAIL` per check and a summary, exits 1 on a failure, and `regfull.sh` runs `ssj_hercule.txt` through it (56
checks, about 3 minutes). The script, in the town (Map Test 7): **A** player 2 Hercule with ability 18 poked in
(as `hercule_awaken` does): the stock transform state 0x23 on his group 9, row 22 / `ssj_record` / the Super Saiyan
class / combat bytes +10 with no EP spent; 10 EP in 200 frames from his slot and none from player 1's; the ability
again turns him back; refused while the party meter is not empty and under 10 EP; at 0 EP he turns back by himself.
**B** the same as player 1 (active slot 5, a warp rebuilds the entity). **C** player 2 to Goku (Select x3), both
transform (Goku: stock record 61), save at the pad (both Super Saiyans), a soft reset (`key 0xF 6`), Select Game,
load, B (two players) and A: player 1 Hercule is still row 22 with the class, draining, and turns back; Goku is
row 19 (`Party_DetransformOthers`). **D** player 2 to Goku, transform, Select on: Goku's slot turns back (the
hand-off counter). Words to poke: the ability gate 0x0300208C := 1 before each use (0 on a Map Test), the party
meter PARTY+8 := 0. `S` = `find S 0x53534A48` (`.party.ssj`, `docs/ids.md`).

- C3 used `reset` (a power cycle) while a soft reset then a load crashed (fixed 2026-11-01, "Soft reset" below); it
  is the soft reset again. `ssj2_save.txt` (an `SSJ2_TEST` build, not in `regfull.sh`) uses the soft reset too.
- `SSJ_TEST=1` builds: player 2's Start uses ability 18 (`input.c`).

## Power-on junk (headless, 2026-12-19, branch `rel-fix`)

```
python tools/headless/st_expect.py tools/headless/poweron.txt build/<dir>/log2-coop.gba --out build/<dir>/hl --cols 2
```

No savestate: the runner boots the `DEBUG_MENU=1` ROM, and the script's pokes before the first `frames` land in RAM before the
first instruction runs (the stock boot never clears our EWRAM: `docs/coop-design.md` "Power-on clears our RAM too"). Junk
in every region of ours, `coop2.cmd` 5 (a warp), both pad words with bit 15; then the intro skip, the debug menu, a Map
Test in the town. 16 checks (about 2 minutes, in `regfull.sh`): the junk gone, the party block as `Party_Init` wrote it (its save position too, which `Party_Init` does not write),
no warp, no player 2. Before the fix 10 failed (the menu was still reached). To probe what the boot writes before a
hook, `breakpc <hook> 20000000` from boot, then `peek 0x0203E900 1472`. The same pokes in front of
`prologue_companion.txt` on the play ROM gave the clean run's lines.

## The ending to the title (headless, 2026-12-19, branch `rel-fix`)

```
python tools/headless/st_expect.py tools/headless/ending_title.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

Dende's question (yes, yes) plays the talk show, the credits and the epilogue, and `ReturnToTitleScreen` brings the title back.
Four runs (28 checks, about 4 minutes, in `regfull.sh`), each from the town's pad saved to slot 1 with the finale's flags (`+382 +483`):
the ending with player 2 in, then Load and B (two players): a new player 2 on `g_p2_vtable`, the town; the same, then New Game
(Down, A) and B: player 2 in the prologue; the ending alone, then Load with player 2's pad turned on and B: he joins; the ending
alone, New Game, A: one player (`coop.p2` is then old Hercule, the prologue's companion). On Select Game `coop.p2` reads 0. The
players' mode byte (`players.c`, 0x0203FA48) is poked nonzero after the Map Test; after the epilogue's map (`mashmap 1 2`)
`stepz 0x0203FA48 60` presses A every 100 frames (The End, Thanks for playing!, the intro video, the title) until Select
Game's slot load clears it (`players_reset`). A fixed count of presses broke when the boot's timing moved by a frame (the
power-on clear's first try). Clean (2026-12-19): nothing to fix.

## The ending to Select Game (headless, 2026-12-20, branch `rel-fix`)

```
python tools/headless/st_expect.py tools/headless/ending_select.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

The release chain's "crash after the ending": after the finale, Start on the title seemed to skip Select Game and resume the game
in memory (the Lookout and the players question), and A in front of Dende about 160 frames after the answer jumped to E92D4FF0
(frame 27570, deterministic with that rhythm). Cause: a test warp (`coop2.cmd` 5 to zone 9 area 1) the chain poked while Dende's
"Come talk to me when you're ready!" box was open. Commands are taken by `coop_debug_tick` at the entity list's update, which a
story scene holds still, so it waited through the talk show, the credits and the epilogue. Select Game updates the entity list
too (its menu update, 0x0800145B), so the warp ran there: `Map_Enter` built the Lookout under the menu screen (the garbled slot
rows), `players_tick` saw a player entity and asked the question, and the old map's state under the menu crashed on a press.
`ending_title.txt` never left a command pending, which is why it saw Select Game. Not a player's bug (only a RAM poke makes a
command); `save_menu_load_hook` (`party_save.c`) now drops a pending command anyway, and the chain checks every warp was taken.

Facts from Ghidra on the way: `Scene_Run` 0x0801F2F4 pushes a scene (stack at 0x03000E1C: current, +8 depth, +0xC saved) and runs
`FUN_0801F294` (the loop: slot 3 update, until slot 5 returns nonzero) then pops; `Scene_Transition` 0x0801F2CE swaps the current
scene (old slot 2, new slot 1); main 0x08000158 loops intro (0x0801ED3C) -> title for ever; the save menu's start action
(0x0800180C, ours `save_menu_start_hook`) runs the game inside a pushed `Scene_Run`, in the stock game too; `ReturnToTitleScreen`
(VM step 97, 0x0800A3E8) destroys the current scene and every pushed one (0x0801F346), then makes the intro current, without
unwinding the C stack: the game's nested loop runs the intro and the title, and returns when the intro's update ends, back
through the menu's start action into main's loop (seen in a stack at Select Game). Harmless, and stock.

The script (10 checks, about 4 minutes, in `regfull.sh`): the town's pad saved to slot 1 with the finale's flags, a warp poked
under Dende's question (checked still pending in the epilogue), the ending, A until Select Game opens; there: `coop2.cmd` 0, no
player entity (0x03001FA8), the players' mode and asking bytes 0; slot 1, one player, the town; the warp to Dende and A 160 frames
after: his talk, no crash. On the 2026-12-19 build 3 checks fail (Select Game's three).

## Super Saiyan ki out in a scene (headless, 2026-12-19, branch `rel-fix`)

```
python -I tools/headless/summit_ssj_gen.py      # writes tools/headless/summit_ssj.txt
python tools/headless/st_expect.py tools/headless/summit_ssj.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 8
```

The "screen stuck after the Super 13 win" report (`docs/log.md` 2026-12-07) against the audit's guess: a Super Saiyan whose ki
runs out as a scene starts would hang in the turn back (`ssj.c` ends the form at once only in the tournament ring). 80 runs
(512 checks, about 11 minutes; not in `regfull.sh`): Gohan (teen row 2), Vegeta, Trunks, Goku and Hercule (flag 480) as player 1,
alone and with player 2 (Hercule transformed too, Piccolo when player 1 is Hercule), transformed on the summit, the fight won
by the queued boss win with 1 and 6-12 EP left; after the end scene: the scene byte clear, player 1's row back to the base
form, his state idle, and he walks. **Not reproduced: all pass.** Facts found: no EP drains while a scene runs (the class
update does not run: EP held at 21 through the whole end scene), so the ki can only run out in the 160-200 frames between the
win and the scene; with 9 EP Goku's turn back (state `0x03002180`) starts 10 frames before the scene and finishes inside it
(row 0x13, idle again before the scene ends). Outside the ring the bodies' states keep running in a story scene.

## Player 2 joins in a scene (headless, 2026-12-19, branch `rel-fix`)

```
python tools/headless/staging_run.py tools/headless/p2_join_scene.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

A scene started alone, player 2's pad turned on (`p2 0`) a few lines in: the summit's arrival (cinematic moves), West City's
arrival (the camera's pan), the Lookout's finale (Hercule an actor until then). `ensure_p2` runs from player 1's idle update,
and player 1 is not idle while a scene holds him, so player 2 is built when the scene ends, 12 px to player 1's left (seen
in all three); no crash, sane entity lists, the summit's fight then runs with both. 13 checks, about a minute, in `regfull.sh`.

## Soft reset (headless, 2026-11-01, branch `pp-reset`)

```
python tools/headless/st_expect.py tools/headless/softreset.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

A+B+Select+Start (`key 0xF 6`) clears all our EWRAM before the stock reset (`input.c` `soft_reset`, `docs/coop-design.md`
"Session logic"). The script (12 checks, about 3 minutes, in `regfull.sh`): **A** two players in the town, player 2
Hercule a Super Saiyan, save at the pad, soft reset (`coop.p2` reads 0 on the title), load, B: a new player 2 on
`g_p2_vtable`, no crash 600 frames on; **B** a soft reset with player 2 in, load, A (one player): no player 2; **C** a
soft reset, then a new game in slot 2 (Down, A), B: player 2 joins in the prologue. After a reset: `key 8 6` twice
(the intro), `key 8 6` (the title), `key 1 6` (Select Game), `key 1 6` (load slot 1); the players question then waits
(`stepnz 0x0203FA49 10`): A or B, then A closes the answer's line. The town stays black under the question until
then, after a power cycle too.

- The bug (before the fix, same registers on every build): `CRASH ... r0=0 r1=e55ec002 r5=0202c3f0 r14=080109bf`
  about 50 frames after the load's A. `r5` is an enemy-death event (vtable `0x080238FC`, fire slot 3
  `0x080109AC`: copies its x, y and calls `action->func`) that `players_tick` had queued for the players question
  (`coop_run_sequence`); it sat at the old player 2's entity + 0x174. `p2_sync_combat` (every input poll) saw the
  loaded slot's stats differ from its key and ran `install_behaviour` (the class init) on the stale `coop.p2`:
  entity + 0x180 (the class, `0x030021E0`) and + 0x184 (0) overwrote the event's y and its action pointer, and the
  fire read address 0 (the BIOS, read-protected: `0xE55EC002`). Found with `breakpc 0x080109AC` (the caller: our
  `entity_list_update_hook`'s event loop), the event's words against the old `coop.p2`, and `breakpc` on
  `install_behaviour` (r0 = the old entity, lr in `p2_sync_combat`).
- Needs player 2's entity at the reset (two players, or a Map Test with `p2 0`); a transformation plays no part.
  One player (`coop.p2` 0) left nothing stale, which is why the one-player repro never crashed.

## Frame counts (headless, 2026-10-19)

```
make BUILD=build/frames DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/frames/log2-coop.gba --out build/frames/hl
python tools/headless/st_test.py tools/headless/ssj_tumble.txt build/frames/log2-coop.gba build/frames/hl/menu.ss --out build/frames/hl --cols 6
```

`ssj_tumble.txt` makes Super Saiyan Hercule (slot 5 on row 22) player 1 on Roshi's island and plays
group 20 (tumble) facing right through the detransform state (anim 0x24, state `0x03002180`: frame =
counter / 16 for 64 frames of whatever group quad +0x4C points at, then the row's link back to
Hercule): poke `+0x10` facing, `+0x12` counter, `+0x14` frame, `+0x8` anim, `+0x4C` group quad
(record + 0x4C + 16 * group), `+0x18` state object. Pass: four tumble frames, the party block and entity
list words the same before and after, no CRASH line. Any other record and group: replace
`rec+0x18C` with the address of that group's quad from `coop.sym` (with `paragus_record` group 20 the
pre-fix build crashed with the party block overwritten; a 2-frame group must stop before counter 32).

## Cell Games (headless, 2026-10-19)

```
make BUILD=build/cg DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/cg/log2-coop.gba --out build/cg/hl
python tools/headless/st_test.py tools/headless/cell_games.txt build/cg/log2-coop.gba build/cg/hl/menu.ss --out build/cg/hl --cols 6
```

`tools/headless/cell_games.txt` plays the whole Games: Map Test 323 with flags 191 and 421, the barrier opened
with A, both players walk up into the ring, then nine fights, each queued by writing its stat + 1 to
`cg_state + 5` (0x0203F9B5 in the current build; read `$(BUILD)/coop.map` for `.party.cg`) and the magic
0xCE11CA3E to `cg_state`; `stepz 0x0203F9B5 140` presses A on both pads every 100 frames until the fight has
won itself (once that stat's enemy stands and player 1 is free to move, so never during a scene). After each
win `cg_state + 7` holds who fought: player 1's slot | solo << 4 | 0x80 when player 2's entity stood (expected
14, 24, 80, 16, 21, 12, 23, 80, 80). The end: `mashmap 6 99`, Goku (slot 4) on row 0x1a (26, the halo). The
script saves `cg_pre8.ss` before the final fight; filming the struggle from it: queue stat 25 (write 26), stepz,
`frames 1500` (the long white fade-in), then shots.

- `COOP_CMD_STORY_WIN` (7) is not usable in the desert: every map reload respawns the always-present stat-22 Cell
  (record 0) until the scene's `DespawnEntity 30`, and a win in that gap replays fight 2's end.
- In a solo-2 fight player 1's pad is ignored, so the title card and the next scene are advanced by player 2's A.
- Savestates break whenever the chapter data or code changes (the enemies' record copies hold sequence
  addresses): rerun from the menu state.

**The six Cell Juniors** (`tools/headless/cell_juniors.txt`, 2026-11-01): the Cell Games' setup and wins as
`cell_games.txt` through fight 3, then 45 A presses 120 frames apart reach the scene's last Junior: `entrec
0x08246D80` (sprite 31) reads 6. Each Junior fight is won by the queue as before; at every such test win
`cg_note_win` (`cellgames.c`, `.party.pp`) records the enemies standing: the word "JRWN" 0x4E57524A (`find JR
0x4E57524A`), +4 standing and the queued stat, +8 the first two enemies' x, y. Seen in co-op (2026-11-01): J1 and J2 one
Junior each (stat 26 at 432, 359, 63 px below the fighter at 432, 296), J3 and J4 two each (the 141 / 142 pair at
432, 359 and 451, 359-368): 1 + 1 + 2 + 2, no co-op twin on top (solo fights), all six seen in the scene.

## Cell saga staging (headless, 2026-11-05)

**Since 2026-11-06 (`nb-cs3`, the cutscene pass)** the Games part also checks: Goku on his spot after a fight 2 that ended elsewhere (player 1 is poked to
(250, 330) before the win; expected (358, 440): his spot and the step back); Android 18's sprite 11 on the field after the bomb's lines and gone at fight
8; at the beam struggle Goku's spirit (one entity on sprite 176), the clash's x (`cgb` at `.party.bv` + 0x38, 0x0203FAD8 in the current build: two s16,
now / target) 440 at the start, pushed toward Gohan after Cell's line, 384 at the end, and no spirit left (+0x3D = 0). Fight 7's end is given 200
presses (it is the Games' longest scene, about 145 at 100 frames apart; `cell_games.txt` and `cell_games_1p.txt` 190). A scene's end is read from `stepz`'s own line, not from a peek after it (while an idle fighter is being hit the word reads 1 for a moment). **Jumping straight to a scene**
(for a film or a drop-in; not in the committed tests). On the desert: `preset +191 +421 +193`, **plus `+192 +194` for every scene after fight 3** (fights 2 and 3 set them: without them Gohan's actor 56 and 16's actor 8 stay on the cliff, out of view, and take OBJ VRAM the later scenes need; F8 lacked them until 2026-11-06), `maptest 325`, `frames 200`, `poke8 0x0203F000 SLOT`
(player 1), `poke8 0x0203FF84 5` (player 2 Hercule; `p2 off` alone), a test warp to zone 14 area 3 at (368, 440) (`cmd_arg` 0x030E), test command
15 with the solo mode, `findent CELL 0x0203fb04` and `poke32 CELL+0x188 0` (fight 2's Cell, always on the map, must not be won too; not for fight 2's
own end), test command 1 with the scene's record, then the queued win (`poke32 0x0203F9B0 0xCE11CA3E`, `poke8 0x0203F9B5 QUEUE`, `poke8 0x0203F9B6 0`,
`stepz 0x0203F9B5 150`):

| scene | player 1's slot | solo (two players / alone) | record | QUEUE |
|---|---|---|---|---|
| fight 2's end: "I give up", Hercule called out | 4 Goku | 2 / 1 | none (record 0 stands) | 23 |
| 16's head, Super Saiyan 2 | 3 Trunks (the scene makes Gohan player 1) | 2 / 1 | 13 | 142 |
| fight 7's end: the bomb, Goku's goodbye, Cell's return, Vegeta's charge | 0 Gohan (for the real Super Saiyan 2 body go through 16's head first, then queue 25) | 0 / 1 | 11 | 25 |
| the beam struggle, the aftermath, Hercule and the announcer | 0 Gohan | 0 / 1 | 12 | 26 |

The ring and fight 1's end are reached the real way (`cell_games.txt`'s first lines, then queue 22). The summit: `preset +195 +191 +480 +381`,
`maptest 261`, poke who plays, a test warp to zone 15 area 8 at (336, 464), Up on both pads. The finale: the same preset `+382`, `maptest 7`, a test
warp to zone 9 area 1 at (760, 448). The wishes, Hercule's stomach and the explosion: `preset +195 +191`, `maptest 261`, the same warp, Up, A. The
talk show and the epilogue: the finale's preset `+483`, the warp, Up, then A four times (the question, yes, yes).

**Cell's return, the Cells kept (2026-11-06, `nb-vis`, `docs/engine.md` "OBJ VRAM and the text box"):** in every Games lineup `cells_stay`
presses 30 times through Cell's return (from about press 92 of fight 7's end) and checks at each: `bodies cells` (both Perfect Cells, 30 and 162, on
the list, nothing with a sprite on the aside pile), `drawn 30` / `drawn 162` (on the list 1, drawn 1: an OBJ of the frame at its tile) and
`vramcheck ok`. On the build before the fix it fails with two players (the second Cell aside for every portrait box). These need a runner built
from the current `st_headless.c` (`/root/st_headless` from before 2026-11-06 lacks `bodies`, `drawn`, `vramcheck`, `asidewatch`: rebuild it, or
`ST_HEADLESS=` a private one). Runner commands for vanishing bodies: `bodies [TAG]` one line, every entity's sprite id and x,y on the list and on
the aside pile; `drawn SPRITE`; `vramcheck` (OBJ VRAM's blocks tile it end to end, every body holds a used block of its own size, every OBJ of
the frame's OAM shadow draws from a used block; an empty entity list, a fade or a modal screen, is skipped); `asidewatch on` prints the aside
pile's bodies whenever they change ("aside fN: id@x,yv": v = in the view, a body seen to vanish). How the bug was filmed: a shot, `bodies`,
`vram` and `vramcheck` every 10 frames through the scene, frame by frame around the box that evicted.

`tools/headless/cell_staging_gen.py` writes `cell_staging.txt`, self-checking: zone 12 for Vegeta alone, Trunks alone, Vegeta + Trunks and Trunks + Vegeta (in by the real pad of area 15), the Games for alone and player 2 as Hercule, Krillin or Vegeta at the ring (since 2026-11-05 also sprite 72 at the start of fights 3, J1, 7 and 8: none alone, player 2's Hercule with two players); every scene pressed through until `0x03001FDC` clears, so a hung walk fails the next EXPECT. Run it with `st_expect.py` into a log, then `python tools/headless/cell_staging_gen.py check LOG`: every vtable in the `ents` lists must be sane (a sprite without the group an animation needs corrupts the heap and the runner keeps going). About ten minutes. In a solo-2 scene only player 2's A advances the text, and `load` forgets the runner's `p2`: write `p2 0` after it. An actor sprite's groups: `*0x0800959C + (id - 7) * 4` is the record, +2 the group count, +0x4C the four pointers per group.

## Gohan's Super Saiyan from the Time Chamber (headless, 2026-11-01; since 2026-11-05 at the first lever)

Now generated by `chamber_gen.py` and self-checking (`regfull.sh`'s `st_expect` list): Gohan as player 1, then as player 2,
through Roshi's dojo to the first lever; "Gohan can now transform into a Super Saiyan!" after the cut-away, row 2, flag 468,
then B: row 5 (the other player's row untouched). The old recipe below is the rounds' version.

`tools/headless/gohan_ssj1.txt`: Map Test the chamber room (263) with the wait's flags, Gohan player 1 (row 0, kid
Gohan), through the door, round 1, then `COOP_CMD_WAVE_SKIP` 11 and `COOP_CMD_WAVE_CLEAR`: "Training completed!",
"Gohan can now transform into a Super Saiyan!", Gohan on row 2 (`0x0203F014`), flag 468 (`FLAGS+0x3A` bit 4). The
Transformation (ability index 2, B) takes him to row 5 (Super Saiyan teen Gohan, sprite 59); out of the chamber
and back in for round 1, he fights it transformed (row 5 after, his EXP up from the kills). A Map Test leaves the
transformation gate 0x0300208C at 0 (`halo_goku.txt`): the script sets it before B. Second run: player 2 as Gohan,
player 1 Piccolo: Gohan's row 2 and flag 468 the same, Piccolo's row untouched (6). Known gap, not this piece's:
player 2's B on a stock Transformation turns player 1's slot (Piccolo to row 7), not his own.

## Post-game on the Lookout (headless, 2026-10-19)

**Post-game staging (2026-11-06, `nb-cs3`):** `tools/headless/postgame_staging_gen.py` writes `staging_postgame.txt` (run by regfull's `staging_*.txt`
glob; alone: `python tools/headless/staging_run.py tools/headless/staging_postgame.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6`, about
two minutes). The finale for 18 lineups (the eight player-1 choices alone and ten pairs): Map Test the inert entry with flags 195, 191, 480, 381, 382,
poke who plays, a test warp below Dende (760, 448): the arrival trigger plays the finale. Checked on the Lookout's edge: one body per character (the
map's actors 103 / 137 / 132 / 76 by who player 1 is, Gohan's actor 56 or 58 unless player 1 plays a Gohan, an actor for player 2 as Goku 176 or
Hercule 72), then the scene's end, the map, FLAGS+60 = 0x09 and that players 1 and 2 are who they were. The talk show for four lineups: Dende's question
answered yes twice, on zone 4 area 20 player 1 is slot 5 and one Hercule stands. A played Piccolo or Vegeta shows the actor's own record, so their counts
read 1 either way and a double would read 2; a Map Test party's Trunks and Krillin show other records (0 when played).

`python tools/headless/st_test.py tools/headless/postgame.txt ROM build/<dir>/hl/menu.ss --out build/<dir>/hl` (a
`DEBUG_MENU=1` build): Map Test 261 with flags 191 and 195, a test warp to just below Dende's record 4 (760, 448), Up,
A. Checks: after the wishes FLAGS+47 = 0x20 (381) and FLAGS+60 bit 0 (480); the reminder; `flags +382` stands in
for the summit's fight; after the finale FLAGS+60 = 0x09 (483); the question answered B then A (No keeps the players
on the Lookout), then A twice: `mashmap 1 2` reaches the epilogue's future city. Never send a test warp while a scene
runs (a warp mid-cutscene crashes, r0 = player 2's vtable): close each dialogue page exactly once and let each stage
settle; FLAGS is the runner's variable (0x0203F108 with 9 party slots).

## The Arctic summit (headless, 2026-10-19)

**Since 2026-11-06 (`nb-cs3`):** `staging_arctic.txt` (from `staging_ch9_gen.py`) also checks both players' spots mid-scene (player 1 at (324, 372),
player 2's entity at (350, 372)), the boss and no 13 / 17 / 18 once the scene is over, and for two lineups a retry in the same session (a test warp
back to the arrival: Super 13 stands at once, the scene is over in a few presses). The mark behind it (`cgb` + 0x3F, 0x5A) was watched by hand through a real loss (it stays through "You have died!" and the title) and a warp to the Lookout (dropped within a second). The scene's end is read from `stepz`'s own line (`EXPECT stepz
03001fdc: zero`): the fight starts as the scene ends and a hit shows the same word for a moment, so a peek after it is not reliable there.

`tools/headless/arctic_summit.txt`: Map Test 261 with flags 191, 195, 480 and 381, a test warp to the summit's arrival
(15/8, (336, 464)), both pads walk up into the scene's rect, A through the scene, then the boss stat is queued the way
the Cell Games test does it (`cg_state + 5`, stat + 1 = 146 for Super 13's 145; stepz) and FLAGS+47 bit 6 (382)
is checked. `PanCameraToPosition` names the view's top-left corner, not its centre.

## The summit's flight spot during the fight (headless, 2026-11-06, branch `nb-hgun`)

`tools/headless/summit_flight.txt` (self-checking, in `regfull.sh`, 23 checks): A, the story fight on the summit after its
scene (`stepz 0x03001FDC`): player 1 and then player 2 stand on the flight spot and press A: still on 15 / 8, Super 13
fighting (`S13 + 0x15` = 1, the block found by its magic 0x53313333), player 1's A a swing (control state not the idle
0x03001F64); the win queued as `arctic_summit.txt` does, the end scene to the Lookout, 382 set. B, on the arctic landing
(15 / 1) with Super 13 by test command 17: A on the sign does nothing; his HP poked to 0, the explosion, state 3: A on
the sign flies to the world map. C, the summit with 382 set: A flies. D, part A alone (`p2 off`). The same part A on a
build without the fix flies to the world map at the first A (the test sees Ryan's bug).

```
python tools/headless/st_expect.py tools/headless/summit_flight.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

## Revive and difficulty (headless, 2026-10-20)

`tools/headless/revive.txt`: Map Test 261, test command 10 downs a player (`arg` 0 / 1); `key 1 200` is player 1
holding A for one revive (a `key` releases for 4 frames afterwards, so two shorter holds never add up), `p2 1` ...
`p2 0` player 2's. Checks `rv` (0x0203F9F8) and the revived HP (30 %), then lets a countdown run out into "You have
died!". `tools/headless/difficulty.txt`: Map Test 0 plays the training scene with the question; B, B answers Hard
(FLAGS+57 = 0x20).

## One player (headless, 2026-10-20)

`p2 off` at the top of a script plays alone: player 2's pad never speaks, so after the 3 s timeout there is no
player 2 (`stepz` presses only player 1's A then). `tools/headless/cell_games_1p.txt` is the Cell Games alone,
`tools/headless/dropout.txt` player 2 leaving and returning. Any chapter test runs alone by changing its first
`p2 0` to `p2 off` and dropping its other `p2` lines (the summit, post-game and Gero chapter pass that way).

## The players question (headless, 2026-10-20)

It only appears after a Select Game, so chapter tests (Map Test) never see it. On the play ROM: power on, Start,
A, A (Select Game, new game), then `stepnz 0x0203FA49 40` (A until `players.asking` is set), then `key 1 6`
(one player) or `key 2 6` (two). `players.mode` is 0x0203FA48; with `p2 0` (a second pad) mode 1 leaves
`coop.p2` 0 and mode 2 brings player 2 in.

## Tournament playables (headless, 2026-10-25)

```
make BUILD=build/playables DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/playables/log2-coop.gba --out build/playables/hl
python tools/headless/tny_play_gen.py            # after a kit or roster change: rewrites tny_play.txt (--only TF_A,TF_B: tny_play_sub.txt)
python tools/headless/st_test.py tools/headless/tny_play.txt build/playables/log2-coop.gba build/playables/hl/menu.ss --out build/playables/hl --cols 6
```

Map Test 13 (zone 2 area 7, wolves cleared with test command 13). Each of the 38 fighters' entries (row, kit, numbers
at a fixed lead: what `tny_play_entry` writes) is poked into party slot 7 (`PARTY+0xD0`); player 2 is bound to slot 7
(`poke8 0x0203FF84 7`; a new row re-binds through `p2_sync_combat`), then player 1 alone (`p2 off`, active slot 7, a
warp per fighter). Each: walk left, the A combo, abilities 0-3 (gate word 0x0300208C set before each, B held 6
frames, 30 for the Kamehameha), EP peeked after each. Pass: no `CRASH`, every EP line drops (or rises for a Taunt),
the bodies right in the sheet (fighters whose art is not in the build show Hercule). 342 shots: the sheet's command
line has to stay under Windows' 32 K limit (P1 shots only the walk, the punch and ability 0). About a minute.

## The tournament in co-op at each story stage, and crowded blast fights (headless, 2026-11-02)

`tools/headless/tny_stages_gen.py` writes both scripts. `tny_stages.txt` (self-checking, about 10 minutes; not in `regfull.sh`): five stages by the real story flags (no forced tiers, Rookie only through every tier open), the highest tier's 1 v 1, 2 v 2 and Rumble from the director's menu to the record, a `perf` line over each. `tny_blasts.txt` (read its `perf` lines): Rookie, Z-Fighter and Legend Rumble rounds watched, then with both players holding B, ki topped up, and Map Test 13's doubled wolves the same way. Both need the `perf` runner, and from Git Bash the path kept as it is:

```
MSYS_NO_PATHCONV=1 ST_HEADLESS=/root/st_perf python tools/headless/st_expect.py tools/headless/tny_stages.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
MSYS_NO_PATHCONV=1 ST_HEADLESS=/root/st_perf python tools/headless/st_test.py tools/headless/tny_blasts.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 4
```

Reach a Rumble's fight with `stepz 0x0203ECFC 120` (no fight flag): frames alone leave the test behind the announcer's line, and its numbers measure a text box.

## The generator's eggs (headless, 2026-11-04)

`tools/headless/ch4_staging.txt` (from `ch4_staging_gen.py`; self-checking, in `regfull.sh`; 45 blocks, about 25 minutes run alone): Gero's stages and the road for seven lineups, the second generators, the trigger rects' far corners, the lab (13 on the map from Gero's first line), the road's end alone as Piccolo, Krillin and Hercule: every scene ends, the player sits at a sane position, no Piccolo or Hercule actor where nobody plays him (2026-11-05). Split at its `===` lines to run it in parallel.

`tools/headless/ch4_eggs.txt` (from `ch4_eggs_gen.py`; self-checking, in `regfull.sh`): two players and one, the door of area 44, the first egg, the scene, the fight's flags, an egg pressed during the fight (nothing), her end, the other eggs, the three tubes to the generator's end. **No test warp once in the room:** a load spawns her record and tests the tube items by itself, and an early version only worked because the test warped. `ReloadMap` (step 74) does neither: it does not bring a record in or test an item again.

## Tournament bracket (headless, 2026-11-05, branch `nb-bracket`)

`tools/headless/tny_bracket.txt` (self-checking, in `regfull.sh`; `docs/tournament.md` 26): every bracket through the ui's stand-ins (test command 29, 3: arg2 size (8, 16; 32 with 2 v 2) | coop << 8 | 2 v 2 << 9), filmed: Full one player (the first look at each half, the slide's frames, the results, the sweep, A at once, the final page, the champion), Full two players (player 1 loses: his road goes), 8 teams, Quick and 4 teams, a Rumble board; the map's registers after the wide BG1, the plaza's BG2 map (blanked by `ui_bg1_wide`) back after a Full bracket; last the real thing by pad presses, one player, Legend, 16 fighters: the engine's draw, a decided fight, its results, A to the end of the tournament. Shots `b*`, `c*`, `d*`, `e*`, `f*`, `g*`.

```
python tools/headless/st_expect.py tools/headless/tny_bracket.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
```

**Does the screen stand still?** `UiState.anim_frames` (UI+0x82) counts the bracket's steps: `frames 1` and `peek16 UI+0x82 1` in a loop across a screen, and any frame where it does not move is a frame the screen stood still (one frame at a page's empty middle and at a landing is what it does now). For where the time goes, the hardware timer: `*(u16 *)0x0400010E = 0x83` starts timer 3 at 16,384 Hz (274 ticks a frame), read 0x0400010C around a piece of code into RAM past `UiState` and peek it. Temporary code, not committed.

## Tournament scenes (headless, 2026-11-05, branch `nb-tny-polish`)

`tools/headless/tny_scenes.txt` (from `tny_scenes_gen.py`; self-checking, the `ents` lists checked by `staging_run.py`, in `regfull.sh`; about a minute; `docs/tournament.md` 27). Each block loads `menu.ss` again (it must be in the `--out` folder; `maptest` only works from the debug menu). A 1P Rookie 1 v 1 on seed 42 (Spopovich against the debug party's Piccolo) line by line: on Spopovich's line the announcer faces right, Spopovich left, Piccolo right, one pose held (`eng` +0x152) with the flags 0xC0 on group 4 / 14 / 5 (+0x12C); on Piccolo's the announcer left; on the call everyone squared up, the announcer facing down with his microphone (0xC4). B the 2 v 2 (Mecha Frieza and King Cold): King Cold looks up at his partner, player 2 up at Piccolo. Then whole tournaments by test command 40 (a fight decided after 30 frames): the 1 v 1, the 2 v 2, the co-op 1 v 1 to the duel final (player 2 wins), the Rumble alone and in teams, both players on Piccolo, Yamu and Yamcha, Legend 1 v 1, a loss with Start on the first line (one line staged, then the call); each ends in the waiting room with no pose held and the counts in `.combo.st` (`find ST 0x47415453`, +4 lines, the announcer's lines, the highest hop: 6 on a win, 0 on a loss, boxes moved to the bottom). Last the plaza's welcome, one and two players: the players face right, to the announcer beside the sign. Shots `a*` to `j*` in `tny_scenes.png`. **Since 2026-11-05 (`docs/tournament.md` 28):** the winners' celebration in A (Piccolo's pose group 4 standing, `ST+8` one celebration, a 6 px hop, one body), B (four boxes now: Mecha Frieza opens, King Cold and Piccolo their exchange, player 2 last, line by line; every fight's winners two at a time), I (the opponent cheers), K (Android 16 picked with flag 421: the built group 0x3F); L the 2 v 2 talk by test command 31 (the number of lines at `TK+0x58` and each line's seat at `TK+0x31 + 12 i`, seven lineups); M every body's win pose (test command 38 op 6 for 73 sprites: frame 0, a group the body has, every frame drawable; 16, Gohan and Krillin the built 0x3F, its frame 8 times; then four actors at a time posed with op 7, shot hopping and held, `ents` checked, op 8 removes them). 193 checks. Its line-by-line checks follow the seeded draw: a change to the pool, the seed's use or the dialogue tables can move them (rerun the generator, look at the shots).

**A timing-sensitive neighbour (found 2026-11-05):** `staging_ch9`'s bunker blocks (KA, AK) expect no scene 30 frames after the bunker's intro, while the androids already fight; a few more cycles in every frame (the trophy hop's check in the frame tick, before it moved under `eng.npose`) moved the first hit enough for a pick-up box to open there. The same padding elsewhere did not. If those two blocks fail after an unrelated change, look at their `ka` shots before looking for a bug.

**Test command 40 and hit-stops (found 2026-11-05, on the merged head):** a player's hit-stop (the stock hurt event's one-frame modal, `FUN_08008660`) sets the scene flag, so `t_nofight` blips; test command 40 reset its count on every blip, so once the AI landed a hit within each `arg` frames a fight was never decided and an idle team was worn down (`tny_n32`'s whole bracket: a player down in round 4). Whether the AI hits that early is chaos (on the bracket branch's own ROM, starting the same block 1 or 2 frames later did it too). The count now pauses through a hit-stop. `tny_n32`'s lost first fight is decided after 120 frames (was 60): `stepz` on `t_nofight` looks every 100 frames and caught a 60-frame fight only while the resets stretched it.

```
python tools/headless/tny_scenes_gen.py
python tools/headless/staging_run.py tools/headless/tny_scenes.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
```

## Tournament of 32 (headless, 2026-11-05, branch `nb-bracket32`)

`tools/headless/tny_n32.txt` (from `tny_n32_gen.py`; self-checking, in `regfull.sh`; about a minute; `docs/tournament.md` 2b, 26). On the ui's stand-in, filmed (shots `f*`): the first look at blocks A to D, a round's results, the sweep, a slide, the skip, the final four, the champion, the players out in the first round; OBJ VRAM back as it was, no allocation failure, the map's registers. By pad presses on the story's flags, test command 40 deciding the fights: the menu's locks (Rookie, Z-Fighter, Champion with everything open, Legend at 30 with somebody pickable; A refused, B back); Legend at exactly 30 (every seat taken); 1 v 1 without the line; three draws (seats all taken, nobody twice, the division's all in, the 13 strongest from below in, the weakest out); picks out of the pool (test command 25, `full` 2); the whole bracket, both players up, filmed to the champion (`w*`, nobody went down, the record's wins and Full win); real fights with both pads mashing, then **player 2 at 1 HP standing still until he falls** (`koed` 1, `out` 0), the team fights on and wins (`k*`); three more real first fights for a crash; the team out in the first round, the rest to a champion, no prize (`l*`; A until `eng.out` is set since 2026-11-05: looking every 100 frames for the 120-frame lost fight missed it once the 2 v 2 talk grew). A press on a locked line is checked by the phase and B going back.

```
python tools/headless/tny_n32_gen.py
python tools/headless/st_expect.py tools/headless/tny_n32.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
```

## Tournament sizes (headless, 2026-11-04)

`tools/headless/tny_sizes.txt` (from `tny_sizes_gen.py`; self-checking, in `regfull.sh`): the size menu by pad presses, Rookie's 16 locked, the seats and rounds of each size, real 2 v 2 v 2 Rumble fights on three tiers for a crash.

## Tournament EXP (headless, 2026-11-03)

`tools/headless/tny_xp.txt` (from `tny_xp_gen.py`; self-checking, in `regfull.sh`): a Rookie won with test command 40 in six pick combinations, one and two players, the game's characters and tournament-only fighters: who gets what, paid in the waiting room, player 1 intact.

## A stale ROM in WSL (2026-11-03)

A headless run still going (a stopped task's children go on; `xargs` starts new ones) holds the ROM mapped, and WSL serves later runs that file's old pages after a rebuild: the numbers of the last build, with no error. Before trusting a run after a stopped one: `wsl -d Ubuntu -u root -- pgrep -fa st_headless` empty, then `sync; echo 3 > /proc/sys/vm/drop_caches`.

## Tournament pools (headless, 2026-11-03)

`tools/headless/tny_pools.txt` (from `tny_pools_gen.py`; self-checking, in `regfull.sh`): three draws of each tier on the story's flags: the tops in the bracket's seats, nobody from outside the pool; a real first fight each tier, and three Legend 2 v 2 draws, both players mashing, for a crash.

## Player 2's level-up box (headless, 2026-11-03)

`tools/headless/p2_levelup.txt` (from `p2_levelup_gen.py`; self-checking, in `regfull.sh`): ten pairings of player 1 and player 2, player 2 levels up: player 1's entity intact, the EXP on player 2's slot, both slots unchanged.

## Balance (headless, 2026-11-02)

`tools/headless/balance.txt` (from `balance_gen.py`; self-checking, in `regfull.sh`): one boss hit on a level 17 Hercule's endurance in the Android 19 + 13 fight (7-25, by `watch` on his HP), 13's HP, a Rookie first round's opponent's HP. To measure a real save: copy the `.sav`, `cart` it, Start, A, Down per file, A, A, B, then `poke32 0x0203FA44 0x91A7E250`, `poke32 0x0203FA48 2` (`players`: two players), HP 9000 and log the HP deltas every 12 frames.

## Scenes and player 2 (headless, 2026-11-02)

`tools/headless/p2_scenes.txt` (self-checking, in `regfull.sh`): zone 7 area 15 (Vegeta flown into the arena, player 2 brought beside him, both walk, the flash holds no boss, bullets hit), zone 8 area 40 (the door's seal with player 2 inside its rect), zone 7 area 19 (one Android 20, nobody left after his scene). `waitnz 0x03001FDC N` then `stepz 0x03001FDC N`, or the steps run before the scene starts; pressing A past a scene's end leaves idle players to die and the game goes back to the title.

## Hercule's kit (headless, 2026-11-02)

`tools/headless/hercule_kit.txt` (self-checking, in `regfull.sh`): the flags and list of a new game, L between the Flash and the Gun, the flash's two seconds and a punch thawing one enemy (test command 47 counts the held), the Ki Blast's and the Gun's damage at the same stats (printed: the bullet about 3/4), player 2's level-up box and status page, and the three-year scene from its trigger (flag 66 set, 68 clear: Hercule's flags 0x4B -> 0x5B). `ssj_lock.txt` takes an old save's Hercule through the load.

## Hercule's shooting poses (headless, 2026-11-06, branch `nb-hgun`)

`tools/headless/hercule_shoot.txt` (self-checking, in `regfull.sh`; written by a loop, 153 checks): in the town (Map Test
7) player 2 Hercule fires the Gun (index 3) and the Ki Blast (index 1) facing down, up, left and right; each shot checks
the entity's group pointer (+0x4C) is the move's group by its four facing arrays (`{herc_gun_d0}` ... `{herc_ki_d3}`),
the facing byte, frame 1 eight frames later, and that the pose is gone when the state ends. Then the same as Super
Saiyan Hercule (`ssj_gun_d*`, `ssj_ki_d*`), as player 1 (both forms; `poke8 PARTY 5` and a warp), and old Hercule (row
24) as player 2: the Gun's `buu158_g22_d*`, the Ki Blast's group 5 kept. Shots `hs_<who>_<move>_<facing>_0` (the wind-up)
and `_1` (the shot, the bullet or blast leaving).

```
python tools/headless/st_expect.py tools/headless/hercule_shoot.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 8
python tools/headless/art_poses.py build/<dir>/log2-coop.gba build/<dir>/coop.sym build/<dir>/hl/menu.ss --ids 72,157,158 --groups 5,22,23 --out build/<dir>/hl
```

## Tournament screens (headless, 2026-10-25)

`tools/headless/tny_ui.txt` opens every ui screen through test command 28 on a co-op Map Test (149) and drives it
with key presses (player 2's select with `p2 MASK`): the two list boxes, the select for player 1 (tabs, a locked
fighter refused, pages, a pick) and player 2, the Quick and Full brackets round by round (phase 0, then each round
played by test command 29, 4 and shown with phase 1: mid-slide shots, the page turns, the final page, the
champion), the Rumble board, the unlock board (some unlocked, then everyone), both pop-ups (shown from
`tny_ui_frame`, the engine's context), then the courtyard's real board object (CoopCall 28, 1). The test stand-ins
(fake unlocks, tiers, a fake bracket) are test command 29; the engine's own data replaces them once merged. The last
section: the tier list with locked lines (28, 8) and the champion's screen, one and two (28, 9). Wait
for a screen with `waitnz UI+0x88` (UI = `find UI 0x7A1C0002`, the ui's RAM): it is nonzero while a screen waits
for a button. Leave about 100 frames after a screen closes before the next test command: commands run in the map's
entity update, which is paused while a screen or a fade runs (a second poke before that overwrites the first).

```
make BUILD=build/ui DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/ui/log2-coop.gba --out build/ui/hl
python tools/headless/st_test.py tools/headless/tny_ui.txt build/ui/log2-coop.gba build/ui/hl/menu.ss --out build/ui/hl --cols 4
```

Pass: the peeks as the echo lines say (answers 1 and -1, picks 0x32 and 0x33, OBJ VRAM before = after every
screen, the display registers at the end as at the start, no allocation failures) and no CRASH line. On the merged
build (2026-10-25) the regression scripts `ch9_gero`, `cell_games_1p`, `duel_end`, `a16_moves` printed the same as
main's.

## Tournament engine (headless, 2026-10-25)

```
make BUILD=build/engine DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/engine/log2-coop.gba --out build/engine/hl
python tools/headless/st_test.py tools/headless/tny_engine.txt build/engine/log2-coop.gba build/engine/hl/menu.ss --out build/engine/hl --cols 6
```

`tools/headless/tny_engine.txt` plays, from Map Test 13: the director in the waiting room (a talk, CoopCall 23) into a
Rookie 1 v 1 and its challenger; a real loss (player 1 at 1 HP, the opponent's hits: no game over); a lost challenge
(the attempt in the record); a tournament playable (Yamcha's entry in player 1's slot, restored); a Champion Full
bracket as Gohan; the Champion Rumble as Hercule (Uub challenges); the story notice (flags 441, 85); then with player 2:
a co-op 1 v 1 (turns, the duel final), 2 v 2, a co-op Rumble; a power cycle reads the record back. Every fight is
waited for with `stepz` on `eng.t_nofight` (0x0203ECFC: 0 while a fight runs and no line is up; A on both pads
closes lines and screens) and won with test command 22; the end of a tournament with `stepz` on `eng.t_busy`
(0x0203ECFD). A test command needs about 10 frames to be taken (the entity list's update): wait `frames 10` between
two. Test command 24 `arg2` 2 gives a fighter whose art is missing Tien's body, so the flow runs on any build. Pass:
every stepz reached, no CRASH, the record lines as the echoes say.

## Tournament polish (headless, 2026-10-25)

```
make BUILD=build/polish DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/polish/log2-coop.gba --out build/polish/hl
python tools/headless/st_test.py tools/headless/tny_polish.txt build/polish/log2-coop.gba build/polish/hl/menu.ss --out build/polish/hl --cols 6
```

`tools/headless/tny_polish.txt` (`docs/tournament.md` 14), from Map Test 13: a Rookie 1 v 1 caught mid walk-in
(`waitnz` on the announcer entity, `eng` +0x14C: shot `p1_walkin`), the announcer's call (speaker 0x8C, the text at
`eng` +0x1B8), the fight without him; the end of a won fight (phase 5, two poses held) and of a real loss (player 1 at
1 HP, lying: `p3_end_lost`); Android 16 forced into a Z-Fighter first match (test command 21 `arg2` 0x7E000013:
`coop2.a16` set, the tier's 4620 HP, lying after the blow: his frame group = record + 0x10C, group 12); Super 13 in a
Legend first match (10400 HP; beaten he kneels: group 23 = record + 0x1BC, `s13.state` 3, no death explosion); the
Z-Fighter Rumble with 16 as the headliner (`opp_id` ends 0x13), Janemba's challenge; the Champion Rumble as Gohan:
Majin Vegeta challenges (`chal` 0x1E), unlocked, no Uub; the Legend 1 v 1 as Gohan: Goku (Buu saga, 0x1D), lost, no
attempt recorded; the Legend Rumble: Super Buu's final form (`eng` +0x153 = 1, his body = sprite 207's record, compared
with the sprite index), won: the record's `extra` bit 0 (+0x38); the select's Villains and Buu Saga tabs (cropped giants:
`p10_*`); co-op Legend 2 v 2: Goku (Buu saga) alone challenges (Majin Vegeta is unlocked by then), won; Yakon forced
as a first opponent and beaten (`p12_yakon_down`: flat on his back, group 12). The screens:
`build/<dir>/hl/tny_polish.png`. Pass: every `stepz` / `waitnz` reached, no CRASH, the peeks as the echoes say.
`tny_ui.txt`'s bracket shots (`u18`-`u29`) show King Cold and the other giants at half size.

**Overhead HP bars** (`docs/tournament.md` 19): `tools/headless/tny_hpbars.txt` on a `DEBUG_MENU=1` build's
`menu.ss` (`--out` the folder holding it): a Rookie Rumble (`hb_rumble*`: a small bar over each fighter), kits 0-2
set to 60 / 40 / 15 % (`hb_hit`: green, yellow, red, shorter; one may be off screen), a 2 v 2 (`hb_2v2`: boss bars
only) and a Champion Rumble (`hb_champ*`). Pass: every `stepz` reached, no CRASH, the shots as described.

## Tournament flow films (headless, 2026-10-25, branch `tny-polish2`)

```
python tools/headless/tny_flow.py build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss build/<dir>/flow --len 4000 --name r1v1
python tools/headless/tny_flow.py ... --div 2 --name rumble               # Royal Rumble (1P)
python tools/headless/tny_flow.py ... --div 1 --p2 --name t2v2           # 2 v 2 (co-op)
python tools/headless/tny_flow.py ... --div 0 --p2 --len 6000 --name c1v1  # co-op 1 v 1: turns, the duel final
python tools/headless/tny_flow.py ... --div 0 --p2 --pick1 9 --unlock 9 --win 100000 --every 3 --name yamu   # a pick
```

A whole tournament as the players see it (`docs/tournament.md` 23): Map Test 13, stand-in bodies, the record wiped,
seed 42, the waiting room's director spot, then test command 25 (`--div`, `--tier`, `--full`, `--pick1` / `--pick2`;
`--director` talks to him instead and takes the first choice of every menu; `--unlock` sets record bits first). While
filming, A goes in on both pads every `--a` frames (60: a player closing the lines) and test command 22 every `--win`
frames (240: a fight lasts up to that; `--lose` loses it). A shot every `--every` frames (4), each labelled with its
index, frame, the engine's phase (`eng` +4) and sub-step (`pres`). Out: `<name>_NN.png` (48 shots a sheet),
`<name>.txt` (per shot: phase, pres, `t_nofight`, `t_busy`, the mean change from the shot before; JUMP / CUT mark the
big ones, a lead to look at, not a verdict: the camera scrolling shows as change too). A 4000-frame film takes about a
minute; four run side by side. The phase numbers: 1 director, 2 to the ring, 3 next, 4 fight, 5 the end, 6 the duel,
7 trophy, 8 prize, 9 challenge, 10 intro, 11 restage, 12 exit, 13 exiting.
Run 2026-10-25 (before / after `tny-polish2`): `build/polish2/flow/` and `build/polish2/flow2/` (not committed).
`--pads KEYS` (2026-11-02) talks to him and presses the menus by pad, `KEYS` a comma list of `pad:mask`, one every 80 frames;
`--early` the party of an early save (Gohan and Krillin, Krillin player 1).

## Tournament perfecting pass: captions, the announcer's walks, the turn change, walking speed (headless, 2026-11-01, branch `pp-tny`)

```
make BUILD=build/pp-tny DEBUG_MENU=1
python tools/headless/st_test.py tools/headless/mkmenu.txt build/pp-tny/log2-coop.gba --out build/pp-tny/hl
for t in tny_caption tny_annwalk tny_turn tny_walk; do
  python tools/headless/st_test.py tools/headless/$t.txt build/pp-tny/log2-coop.gba build/pp-tny/hl/menu.ss --out build/pp-tny/hl --cols 6
done
```

All four are in `regfull.sh`. Their checks are test commands that answer into the argument word (0x0203FD0C) and a
`waitnz` on it: a wrong answer (0) or a command never taken (the posted 0 stays) times out. Post a check while no line
is up, or `stepz 0x0203FD08 10` first (a line holds the command until A closes it). `docs/tournament.md` 24.1 / 24.4
/ 24.5 / 24.7 say what each item does; `docs/ids.md` test commands 37 / 38 the arguments and offsets.

- `tny_caption.txt` (24.1): a 1P Rookie Royal Rumble with Super Buu forced as headliner (test command 21 arg2
  0x7E000023): a fighter punched down at 4 HP shows "[NAME] IS DOWN!" (or one of the other three) at the bottom while
  the other fights on (the fight's counter `eng` +0x16 keeps counting, +0xFC 0); two punched 12 frames apart: "WHAT A
  FLURRY!"; the headliner round's kits to 55 % then 25 %: "HE'S CHANGING!", "NOT AGAIN!"; a player-down line queued
  for SSJ2 Gohan (two rows); a co-op Rumble with player 2 downed (test command 10): "HERCULE IS DOWN!  CAN THE PARTNER
  HOLD ON?". Shots `c_*` in `tny_caption.png`. The caption state is found by its magic (`find cap 0x504E5954`).
- `tny_annwalk.txt` (24.4): a 1P Rookie 1 v 1: the fight runs while he walks off (he is gone by the first check: the
  waits press A every 100 frames), back on in the end's pause (`eng` +0x155 1, x falling to his mark) before the result
  line; a Rookie Rumble: the pack comes in after he is gone; the check answers walks off | on.
- `tny_turn.txt` (24.5): a co-op Rookie 1 v 1: player 2's first match reloads the ring (P_RESTAGE); the check wants the
  reload within 40 frames (it takes 21; it was 90), again for the later turns. The films: `tny_flow.py --div 0 --p2
  --len 6000 --name c1v1` (the black between the two players' fights is 7 shots of 4 frames).
- `tny_walk.txt` (24.7): player 1 (the debug party's Piccolo) walks right 30 frames from one spot with his own row and
  with slot 1's display row poked to tournament rows: 36 px at 100 % (his own, Yamcha), 30 at 85 % (Spopovich, Cooler),
  39 at 110 % (Goten, Videl); the double-tap dash 75 / 63 (own / Spopovich). The dash comes first: after about 1000 idle
  frames the idle fidget takes the second tap.

The films of 24.4 (`tny_flow.py` 1 v 1, Rumble and co-op): `build/pp-tny/flow/` (not committed): the announcer walks
right along the ring's top edge after "Begin!" while the fight starts, comes back from the view's right edge in the
end's pause, and leaves the duel final the same way.

## Tournament in co-op (headless, 2026-11-02, branch `pp2-tny`)

```
python tools/headless/tny_coop_gen.py     # the script is generated; rerun after changing the generator
python tools/headless/st_expect.py tools/headless/tny_coop.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6
```

Self-checking, in `regfull.sh`; about 5 minutes. Every menu and pick is a pad press (`key` for player 1, `p2` for player 2:
**`p2 2` is what his brother's pad's labelled A sends**, `docs/perfect-pass.md` 11.5); test command 40 only decides the fights
(after 30 frames, the listed ones lost), through test command 22's own ways. Blocks: 1 an early save's party (Gohan and
Krillin only, one tier): 2 v 2, player 2 picks with B, the bracket's banner, the whole tournament, the record, the prize, own
characters back; 2 the way back (player 1's B on player 2's screen, on his own, on the list; player 2's B on a list);
3 both players down by real hits, no game over; 3b player 1 down, player 2 wins alone; 4 the Rumble, a co-op 1 v 1 with
player 1 out early, one to the duel final won by player 2; 4b tournament playables picked on the screens' second tab by both;
5 a two-player game over with player 1 down first; 6 every tier x every division; 6b a Full bracket (Champion, 16 seats). On the code before it block 1 ends on map
15 / 15 with player 2's pick empty, Ryan's report. `stepz`'s limit counts steps of 100 frames, not frames.

To replay a real save as a player would: copy a `.sav` next to the build, `cart /mnt/f/.../x.sav`, `frames 900`, Start, A, A,
then `p2 0` and B at "How many players?". `tny_flow.py --pads 1:0x80,1:1,1:1,2:2 --early --p2` films the same by pad (each
`pad:mask` one press). Keep `find UI 0x7A1C0002` for the ui's state: `UI+141` the last banner's two seats.

## Reading screenshots

`win_shot.ps1` captures the window at 2x. For a region, crop and upscale with PIL (`Image.open(...)
.crop(box).resize(..., Image.NEAREST)`) and view the result; OBJ VRAM / OAM dumps render with
`tools/sprites.py`'s Canvas and the OBJ palette (0x05000200).

## Ghidra headless (decompile before guessing)

```
$env:JAVA_HOME="C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot"
& "F:\MeltyCreations\tools\ghidra\ghidra_12.1.4_PUBLIC\support\analyzeHeadless.bat" F:\MeltyCreations\log2\build\ghidra log2 -process log2.gba -noanalysis -scriptPath F:\MeltyCreations\log2\tools\ghidra -postScript DecompileFunctions.java F:\MeltyCreations\log2\build\decomp 0800A8EC 080042BC
```

Output lands in `build/decomp/<addr>_FUN_<addr>.c`. `FindRefs.java` lists references to an address.
Literal pools: search the ROM for a 32-bit value to find every code literal that loads a table
(that is how the 18 display-row literals and the one sprite-index literal were found).

## Drop-in savestates for Ryan (2026-10-20)

`tools/headless/a16_moves.txt` (Android 16 as a player, from a debug-menu state): test command 11 (16 on player 2), player
2's L cycles 0 -> 1 -> 2 -> 3 -> 0 (slot 7's ability index, PARTY+0xD9), each move with B (Rocket Punch 6 EP, Afterimage
Rush 4, Big Bang 10, Ki Blast 2), an older save's entry (flags 0x43, the old numbers) fixed once, then player 1 alone as
16. In Map Test 13 the snakes interrupt moves (hurt state); the same steps in the town (Map Test 7, `mash 60 20`
first) show every EP drop.

**Test drop-ins for the latest pieces (2026-11-06):** `python -I tools/headless/dropins_test.py PLAY_ROM DEBUG_ROM MENU_SS OUTDIR` writes
`<rom>.ss1`-`.ss9`, each just before one new thing (its docstring lists them; `build/play/DROP-INS.txt` says what to do at each):
Map Test and test warps on the debug ROM, re-saved on the play ROM, every party member full, "How many players?" asked again
on load, no cartridge save inside. Check each with a walk-in (`build/drops/verify.txt` pattern) before installing: a spot can be
off the walkable ground (the road's was: F4 there is saved while the map loads, so its scene plays as it fades in).

`python tools/headless/dropins.py PLAY_ROM DEBUG_ROM MENU_SS SAV OUTDIR` writes `<rom>.ss1`-`.ss7` next to the play
ROM: mGBA loads slot n with Fn (Shift+Fn saves over it). F1 his save on the Northern Wastelands save pad (Krillin),
F2 Goku's landing site as the group flies in, F3 Gero's computer, F4 the Cell Games path (Goku player 1 for the
ring's barrier), F5 the Arctic summit, F6 the post-game Lookout below Dende, F7 the Broly chapter's backyard (Vegeta player 1, flag 400: the ship is there;
walk left into the trigger by the ship). F3 / F4 / F7 are made by Map Test on the
DEBUG_MENU=1 build (the same code but for the 4-byte title patch); F6 and F5 play the Cell Games through alone
(`cell_games_1p.txt`), land at the Lookout's world-map site (the test warp only moves the flyer on the world map,
and the Games' last "Journal Updated!" holds it until A), and F5 makes the wishes (`postgame.txt`), so their party
is the real one (Goku's halo, Super Saiyan 2 Gohan). All are re-saved on the play ROM. Each is saved 300 frames after its warp or Map Test, with the map fully loaded (Ryan, 2026-10-21: F7 saved
30 frames after its warp opened mid-load on the Map Test spot and stayed there in mGBA; check a new one with `load`, `frames 2`, `map`: real player coordinates, not -1,-1). Every one gets the story
before the ten-day wait as done (`EARLY` in dropins.py, worked out from the world map's on-load: no stale stars,
the Lookout landing open) and flag 400 (Bulma's news: the Broly ship waits in the backyard). Since 2026-11-02 every state is saved with every party member at full HP and EP (`fill` in `dropins.py`; F1's Krillin and
Gohan carried 40 / 70 and 64 / 96 from the save it was made from, which Ryan took for the resting cap). Since 2026-11-01 (night) every state is saved with the players question armed and unanswered (`players` from the play
ROM's `coop.sym`: the magic word, mode 0), so "How many players?" shows as soon as a drop-in loads: F1, F2 and F8 were
made from his save answered "1 Player", which kept a second pad out (Ryan's first two-player session). The states hold no cartridge save, so loading one leaves the .sav alone (an
in-game save inside one still writes it). Savestates break with every rebuild: rerun after each, with mGBA closed.
`build/play/DROP-INS.txt` lists the keys for Ryan.

## Playable bodies: floating heads and the dash (2026-10-25)

`python -I tools/headcheck.py BUILT.gba coop.sym 161,175,...` flags frames whose second-largest pixel blob sits above
the body with empty rows between (a pasted head off its shoulders). The dash, which the checker cannot judge for a head
that still touches, is filmed in the ring for every playable row: poke slot 1's display row (`PARTY+0x30`), make it player
1 (`PARTY` = 1), warp to zone 15 area 16 at (248, 384), then `keys 0x10` / `frames 4` / `keys 0` / `frames 6` / `keys 0x10`
(a double tap; the runner's `key` releases after each press, so holds need `keys`) and shots every few frames.

## Tournament bodies: sheets and films (headless, 2026-10-25, branch `tny-artfix`)

Two tools check every body the tournament shows by eye (Ryan's playtest: Chi-Chi's head, the lying poses, Spopovich):

```
python -I tools/tnysheet.py build/<dir>/log2-coop.gba build/<dir>/coop.sym build/<dir>/sheet_lying.png --lying
python -I tools/tnysheet.py ... sheet_cheer.png --cheer             # the winner's pose
python -I tools/tnysheet.py ... last.png --last 12,3 --ids 72,57    # candidates: each group's last frame per facing
python -I tools/tnysheet.py ... groups.png --groups 1,13 --ids 187  # every frame of these groups
python tools/headless/tny_film.py build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss build/<dir>/film --rows 29-66 --name rows
python tools/headless/tny_film.py ... --opp 195 --name spo          # an opponent on AI set 21, his pose per shot
```

- `tnysheet.py` reads the built ROM (the relocated sprite index through `coop.sym`; the engine's lying table `tny_lie`
  from the ROM) and draws, per body, the frame the engine would show, h-flip applied, at the descriptor's offset on a
  ground line with a grey cross at the entity's position. Bodies: the roster's opponent sprite and play sprite
  (`tourney_data.c`) and the story playables. `--lying` mirrors `tny_engine.c` `pose_hold` (side facings only);
  `--cheer` the winner's (facing down). Result (2026-10-25): every body lies on the ground but Super 13 (kneels by
  design); before, the Buu imports stood in their recoil and Cooler / King Cold stood on end.
- `tny_film.py --rows`: each display row played as player 1 in the ring (zone 15 area 16): idle, walk, a double-tap dash
  each way, up, down, the A combo; every shot cropped around the entity's own screen position (entity +0x158 / +0x15C
  minus the view at camera +0x1C, the camera object through 0x081DA974), so a lagging camera never cuts a body (giants
  need `--big`: 80 px). Six rows per headless run; a row takes about 1.5 s. `--opp`: the sprite spawned on AI set 21
  (stat 29, test command 8 from `coop2.boss_rec`) on New Planet Vegeta for 6 s, player 1 punching; each shot is
  labelled with his pose group and frame (`E+0x4C` against the record, `E+0x14`).
- Result (2026-10-25, rows 29-66): no head off its body; Chi-Chi's head over her shoulders with its face whole in all
  four facings. Spopovich (`--opp 195`): the lean-forward charge firing his ki, the grab, the walk's full cycle.
- The regression scripts on this branch (2026-10-25): `tny_play` (every ability changes EP, 76 blocks), `tny_artnew`
  (set-21 poses 0, 1, 2, 5-8 seen; entrec 1 then 0), `tny_artbuu`, `tny_engine`, `tny_polish` (every stepz reached; the
  loser's group 12 for 16, Super 13's 23; no CRASH). `tny_artbuu`'s hit test is history-dependent: in the full run
  Goku (216) took no punch; run from fighter 214 on, Uub (215) takes none and 216 does, on main's build exactly the
  same (the AI walks him 28 px off between the test's repositioning pokes), so it is not this branch's.
- `tools/headcheck.py` on 185-189 / 235-244 flags only Chiaotzu's halo (group 17, a ring above the head by design) and
  one swing arc over Roshi's back-view kick.


## Resting heals (2026-11-01)

`python tools/headless/st_expect.py tools/headless/regen.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out
build/<dir>/hl` (96 checks, about 3 minutes to run; `docs/perfect-pass.md` 11.1, 11.2 have the rules). The numbers are the macros at the top of `src/coop/regen.c`; test command 44 sets both ki timers. Blocks: **A** the
town (Map Test 7), player 1 Piccolo, player 2 Hercule, Gohan and Krillin on the bench, everybody at 10 HP and 0 EP: no EP at
29 s, rising at 31 s, both at exactly 2/3 HP, at 1/3 EP by 70-75 s and not above at 225 s, the bench at its stock pace and
then full; a poked start above the caps stays put; the party meter falls 1 a frame. **B** the pairing the other way
round. **C** Super Saiyan 2 Gohan (slot 8, poked in as `ssj2_join` leaves him) as player 2 and as player 1: both at their
caps (this pairing is what took player 1 to full). **D** a real Ki Blast by player 1 restarts his count and not player
2's, and Hercule's punch by player 2 the other way. **E** among wolves (Map Test 13): hit, and the ki rises anyway; no
resting; then test command 13 kills them all and both rest to the cap. **F** player 2 on Piccolo's form (row 7): HP for EP on
his own slot, player 1's EP at 0. **G** a downed player 2: no HP, no ki. **H** one player: the same rules, Hercule on the
bench. **I** a duel by test command 6, **J** a Rumble in the ring: nothing rises.

## Player 2's pickups (2026-11-01)

`python tools/headless/st_expect.py tools/headless/pickup.txt ...`: Map Test 13, test command 13 kills the wolves and
their defeat scripts drop one item at 228-244 x 256-272 (deterministic in the runner); its touch box is the last
pointer of the list at 0x03001FE0 (`docs/engine.md` "Dropped items and touch boxes"). The box is moved onto player 2,
who stands alone at 540,424 after 24 frames of walking left; within 60 frames his HP goes 100 -> 149, the list is one
shorter, the item entity is gone and player 1's HP and the active slot are untouched. Moving the players by poke does
not work for this (the leash and the camera pull them back): move the box.

## West City's arrival (2026-11-02)

`python tools/headless/st_expect.py tools/headless/wc_arrival.txt ...`: Map Test 65 with the chapter-1 flags, Gohan
player 1 and player 2 in, the test warp to the landing (352, 1248) and a step down into trigger 1 (Goku's arrival).
Both players hold up with A mashed through the scene; after it they are still near the landing's row (y 0x4A0-0x4FF: at 60 fps, since the frame-time fix, they walk a little further in the frames the script leaves after the scene).
Before the fix both ended at y 1077: the scene ends with the view panned up to Piccolo, and while it glided back the
leash snapped both players into it, past the parade float. The leash now moves nobody more than 8 px a frame.

## The corn maze's triceratops (2026-11-02)

`python tools/headless/st_expect.py tools/headless/corn_maze.txt ...`: Map Tests 103 and 104 (zone 4 areas 56 / 57)
with player 2 in list their triceratops parked at (-256, -256), still there 300 frames on (18 and 15 entities; 26 and 27
with twins before), and Map Test 13's wolves still twin (25 entities).

## Player 2's agency (2026-11-02)

`python tools/headless/st_expect.py tools/headless/p2_agency.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out
build/<dir>/hl --cols 6` (about a minute, in `regfull.sh`). Every block that tests him presses only `p2`; entities are placed by poke.
1. Scenes: the town pad's tutorial (Map Test 7) started by his step in; four presses close it (three do not), with his A, with his B,
   with both in one frame, with the other pad 5 frames after, either way round; a held A does not press; Right does not move him.
2. Save pad: the menu on his A (player 1's Down does nothing), "Game Saved!", the saved spot his (`PARTY+0x1B4` x, `+0x1B6` y with 9
   slots) and player 1 not moved; Switch: six Lefts from Hercule end on Gohan (Piccolo's slot skipped), a 64 x 64 row rebuilt after
   the screen, Cancel, player 1's own switch with the trade.
3 + 5. Fly: his A at Gohan's house (Map Test 145), both rising in their states (`0x03002130` flying, `0x03001F48` Hercule's run, read at
   +0x18), the world map, his Up steers and player 1's Right does not, his A lands (flag 30), player 1's pad back; player 1's take-off
   (his pad on the map), player 1 as Hercule, a flight circle (Map Test 51), the one-player take-off with no flight.
4. Exits: Capsule Corp's door by his Up, arrival and respawn; a walk-off and its offset; none with a scene, a duel, player 1 down
   (revived by his A, then it fires) or himself down.
6. Barriers: zone 8 area 9, the three pairings and alone, punch and ki blast; zone 4 area 50 (`maps.md`: the route from map 103); zone 4
   area 5's script barrier on the refusal's rect.
7. Choices: a soft reset, the save he made, "How many players?" answered and closed by his B and A; player 1 loads on his spot.

`tools/headless/p2_cases.txt` (self-checking, in `regfull.sh`): a Super Saiyan going down, player 2's Start; the rarer cases: a downed player at a fly pad, a take-off during a move, Super
Saiyans at a save pad and the hum (test command 46 counts it), rows 10 / 14 on player 2, the companion's bench slot, Dende's yes / no on his pad,
zone 4 area 50's line. A Map Test's ability gate is 0: `poke32 0x0300208C 1` before a B; the party meter (`poke32 PARTY+8 0`) before a second transformation.

Traps when editing it: the runner's `NAME+OFFSET` takes one offset; `load` leaves variables as they were, so `deref P2` again after a
map change; text timing counts (a press while a line prints is another press), so keep cycles the same length; Map Test 7's and 13's
barrier items for two players shift the random draws (`pickup.txt`'s drop count).

## Filming co-op alone (FILM_BOT, 2026-12-11)

For the making-of's B-roll Ryan films two-player shots by himself. `make BUILD=build/fp FILM_BOT=1` (and `BUILD=build/fd
FILM_BOT=1 DEBUG_MENU=1` for the keys' debug ROM, its `menu.ss` from `mkmenu.txt`) builds a ROM where player 2 is always
present and driven by `src/coop/filmbot.c`: he follows player 1, walks to the enemy nearest him within 120 px of player 1,
punches in reach (bodies collide at about 32 px, so "in reach" is level and up to 38 px off), steps out of melee swings and
falls back below a third of his HP. A real player 2 pad takes over while it sends buttons; scenes, the solo fights, the
revive and menus are not driven. No state of its own (the party RAM's sections stay as they are).
Keys: `python -I tools/headless/dropins_showcase.py build/fp/log2-coop.gba build/fd/log2-coop.gba build/fd/hl/menu.ss
build/fk --broll [--film]`, installed apart from the play ROM in `../log2/build/film/` with its own `DROP-INS.txt`.
**A two-player key made on the debug ROM must load its map again on the play ROM before the save** (`--broll` does): the
first film of the snow key crashed at frame 46 (pc e55ec002) once the autopilot made player 2 act; the same state ran clean
on the debug ROM and after a test warp on the play ROM. Objects made on the debug ROM (player 2's panel and the like) kept its
code addresses; the warp respawns them.

## Items and the revived player (headless, 2026-12-21)

In `regfull.sh`: `items.txt` (capsules from both players' pause menus: count, stat, story flags), `revive_hit.txt` (a revived player loses HP to
the snakes of Map Test 13 again), `item_save.py ROM SAVE.sav --out DIR` (damaged and sound copies of a late save, loaded: `ITEM_SAVE=` picks it).
To get a downed player up on the spot in a test, set the scene word `0x03001FDC` to 1 for six frames, then 0.
