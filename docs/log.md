# Progress log

Newest first. One entry per landed piece or decision; details live in the linked docs.

## 2026-12-23: v1.0.6 published (Android 16's chapter reworked)

Android 13 in Gero's bunker, the Dragon Radar ending, the Snowy Highlands barrier at 25, 16's level and the rest of the
16-chapter work (CHANGELOG). Full regression on `build/v106t` with `PLAY=build/v106`: exit 0, no TIMEOUT / CRASH / FAIL.
Published on GitHub (release `v1.0.6`, public repo commit `fde23bb`: README, MANUAL, CHANGELOG), itch.io (v1.0.5
hidden) and, for the first time, eldrinstudios.com (download, current version and changelog; `F:\EldrinStudiosSite`,
`npm run deploy`). Zip SHA-256 `056a7f27...b633d`, patched ROM CRC32 `d690d190`, SHA-1 `4a6e9cf0...`.

## 2026-12-22: a bug sweep of the 16-chapter work (not released yet)

Ryan: "lets do one last sweep for bugs on all our recent updates". An independent read of the diff since v1.0.5 found no
crash; two hardenings landed: `bunker.c`'s robot slots also need a co-op enemy (a freed robot's address could come back
as an item drop before its slot is looked at), and `enemy_of_stat` / `enemies_of_stat_remove` read the stat only from
co-op copies (a stock enemy has no record behind it). Checked headless: both players down in 13's fight -> the revive
countdown -> game over to the last save, the rounds off; leaving by the bunker door mid-fight ends the rounds and the
scene starts over on return; walking out of the start trigger and back in fires nothing (once per load); Goku's join
scene's stock entries 29-33 push no indexes (the inserted line is safe); all four lineups, the three rounds, 13's body
and bar gone at his defeat. A crash seen while testing (a jump to 0xE55EC002) was a savestate from before a rebuild,
like the robot-spawn crash of the 13 build's first tests.

## 2026-12-22: the Dragon Balls' one barrier opens to anyone at 25; Rocket Punch facing north (not released yet)

Ryan, after 13's fight: Rocket Punch "doesnt have the sprite for facing norht"; and the Dragon Ball quests: "i dont want
them level gated too high like the game originally has them". The seven balls (items 29-35) from the map data: only the
Snowy Highlands one had a barrier on its way, Goku level 40 (no scene past it, only enemies); now anyone at level 25
("Open it to anyone", "lower level too"; `data/story/dragon_balls.*`, mapedit's new item `condition` and `gates` fields).
Its open script was shared with zone 8 area 15's barrier, so it gets its own. The label: slot 255 or colour 2 draws "?",
so 25 is yellow (colour 8) on Hercule's slot. Checked headless: level 2 is refused ("You must be level 25 ...") and
blocked, level 34 opens it and walks into area 6. The punch facing up is a back view (`tools/a16sprites.py`), checked
headless at Capsule Corp. The full regression ran clean except `ch9_actors`, still timed for the 19s' scene: its
bunker presses fixed, all four lineups pass.

## 2026-12-22: 16's chapter: Android 13 in Gero's bunker, with his robots (not released yet)

Ryan's plan (done 2026-12-22): 13 replaces the two Android 19s. He is at the computer, tells Krillin and 16 that his
last stage is to take in two androids and that Cell got 17 and 18 first; one base-form 13, much stronger (stat 120,
9000 HP, 38/32/30, `BOSS_NO_TWIN`: "make him stronger instead of duplicating"); "3 rounds of 4 robots total" called
"with an animation and a flash" (`src/coop/bunker.c`, CoopCall 39, stat 121 = the lab robot, `.cine.bk`); beaten, "a
huge blast (both players if there is 2 or just 1 if 1)", the players down, 13 gone in a flash; Krillin / 16 on where
he went and Cell first; the computer smashed. The 19 captions and the 13 file caption are gone. Checked headless in
all four lineups (co-op, 16 as player 1, alone as 16, alone as Krillin): the chapter ends at home with the usual
flags; the three rounds (the wave-clear test command now spares 13), OBJ VRAM 20.7 KB largest free with four robots.
`ch9_gero.txt` waits for the first round. Ideas: `docs/coop-design.md` "Gero's bunker", `docs/story.md` 4g.

## 2026-12-22: 16's chapter: Bulma hands over the Dragon Radar in the closing scene; every lineup checked (not released yet)

Ryan: "can we just receive [it] in this cutscene?" (after the earlier fix he walked up, got the Radar, and had no idea
what was next). `ch9_bunker_won` 26-30: Bulma gives the Radar (`PickUpItem 45`, "@^You received the Dragon Radar!") and
says where to go: "The Dragon Balls show up on your minimaps. / Find all seven and bring them to Dende on Kami's
Lookout." (Dende's count is what sets flag 191, the Cell Games' landing.) Her own talk then skips the Radar offer (it
asks for no item 45). The file caption is now entry 32. Ryan also asked for every lineup: the chapter passes alone as
16, alone as Krillin (he says 16's lines and blasts the rubble himself), co-op Krillin + 16, and co-op with 16 as player
1; `regfull.sh` now runs the last two as `ch9_gero_1k` / `ch9_gero_sw` (the lineup poked after the workshop scene).

## 2026-12-22: 16's chapter: the bunker's lines cleaned up; the birds scene's stray box piece (not released yet)

From Ryan's play ("clean up the dialogue in f4"; his F7: a piece of a text box at the right edge of the birds
scene). `ch9_bunker` entry 3: the assembly captions read "ANDROID 19, BODY A:  ASSEMBLY COMPLETE." (the old wording
wrapped "A." onto a line of its own). `ch9_bunker_won`: the Android 13 file is a caption box (new entry 29, after a
`stop` that ends the scene at 27, reached from 3 / 4) instead of a page of 16's box that read as 13 talking:
"FILE:  ANDROID 13." / "STATUS:  UNFINISHED." / "FINAL STAGE PAUSED."; Krillin's answer no longer cites a meeting
with 13 that the game no longer has ("Android 13?  Gero was building ANOTHER one?"); 16: "At his final stage, he
absorbs two other androids. / The rest of the file has been erased."; Krillin's "...I don't" lost its dots. The stray
piece: the clearing's breakable rock (decoration 7, at the view's right edge) kept drawing after the first text box
took its OBJ VRAM, so the box's own tiles showed there; the scene now hides decorations 7-9 after the warp (back at
the next load). Lesson: a new entry after a sequence's last entry runs after it unless a `stop` comes first (the first
try replayed the birds scene after Bulma's line alone). `ch9_gero` passes in both modes, ending at the workshop.

## 2026-12-22: 16's chapter: he walks up and blasts the rubble; harder 19s; Bulma points the way (not released yet)

From Ryan's play of the new savestates. The cave rubble (zone 8 area 48): the scene's trigger now covers the
clearing (81, 265)-(300, 520), so it starts as the players come in from the right; the players stay visible, Krillin
(when played) walks into view beside the cave mouth, then whoever plays 16 walks up to (152, 322) and fires Cine's big
blast into the rocks; the boulders (decoration 10) now go with the tiles (they stayed, walkable, before). The walk is
a new Cine op, **18 walk** (`CoopCall 37, 18, x, y`: the stock walk command on body A, players included, since
`WalkToPosition` only reaches player 1). The bunker's two 19s (stats 120 / 121): 5400 HP, 32/28/26 each (were 3600,
23/17/16: Ryan found them easy against the boosted 16). The chapter's end: after Krillin's "16 is coming to the Cell
Games" (and Hercule's lines with two players) Bulma says to come talk to her, she has something to find the Dragon
Balls with (Ryan: no direction after it). F1 now starts at the workshop door (it stood Goku on a machine) and F3 at
the clearing's entrance from area 47.

## 2026-12-22: 16's chapter: he gets up off the table; the pods open (not released yet)

A pass over the chapter in both modes (Ryan: "spot areas ... where there could be bugs in 1p or 2p ... if any
cutscenes, make them amazing"): `ch9_gero.txt` co-op and alone, the chain's stage 08, the ending's journal and
world map (see the entry below) all as they should be. Two scenes were still: in the workshop 16 only "stirred"
(a sound) on the table and spoke lying down; now after the sound his body (decorations 6 / 7) goes and his actor
(sprite 8) sits up on the table and steps down in front of it, facing the room, for his lines (the warp at the
scene's end clears him as before). In the bunker the two 19s appeared on the text box's close; now a hum, a white
flash and a shake, and they step out on it. Headless, both modes: the shots show 16 standing by the empty table.

## 2026-12-22: 16's chapter: no generators, a line at the landing (not released yet)

Ryan: the two waterfall scenes where 16 shuts down a generator: "Remove the whole step". The scenes, their triggers
(zone 8 areas 27 and 40) and the rubble's "generators first" branch are gone: the rubble at the cave mouth clears at
the first visit (flags 423 / 424 unused). Ryan then: "i got to geros lab and nothing happened". On the first walk off
the landing pad (zone 8 area 1, a dialogue trigger on the clearing west of the pad, flag 427) 16 says (Claude's
lines): "Gero's computer is in a bunker under his lab. The lab is west of here, then north through the mountains.
The blast sealed the cave behind it. I will open it." (player 1 says it, ending "We'll open it.", when nobody plays
16). The route from the landing (BFS over the exits): 1 -> 7 -> 8 -> 9 -> 12 -> 13 -> 14 -> 16 (the lab's gate) ->
47 -> 48. Headless: the line shows on walking west, 427 set, the rubble scene sets 422. The chain's stage 08,
`ch9_gero.txt` and `ch9_actors.txt` no longer visit the generators.

## 2026-12-22: Krillin catches up when 16's chapter starts (not released yet)

Checked how 16's chapter ends (headless, the chain's save after it): Krillin lands beside Bulma, the journal's story
quests are "Get the Dragon Radar from Bulma" and "Collect the seven Dragon Balls", the lab's star is gone and West
City's is the one story star; with the Radar the Dragon Balls' stars show. Krillin was still level 1 (70 HP, strength
2): player 1 for the chapter with two players, and the one played after it. Ryan: "Yes, level him up". At the
chapter's start (`a16_join`, and the once-only rebuild of an older save inside the chapter) Krillin's EXP is raised to
the strongest fighter's and the stock level-up (`Party_LevelUp` 0x08003CA1, his own growth draws) runs quietly, no box,
then full HP and EP. 16 is made first, so he still copies the strongest (a tie would make Krillin his base). Headless:
Krillin 503 HP, strength 12,822; 16 1,073 HP as before.

## 2026-12-22: Android 16 joins at the strongest fighter's level (not released yet)

Ryan, playing 16's chapter alone: a snake killed 16 in two hits; "hes supposed to be extremely powerful". 16's entry
(`a16player.c` `a16_fill`, also the island fight's) copied Krillin's level and numbers (x1.4 HP, x1.3 strength and
endurance), and Krillin only gains levels when played: in the test save he was level 1, so 16 had 98 HP and strength 832
beside Goku's 767 and 12,317. Ryan chose "Strongest, plus boost": 16 is now made on the party member with the most EXP
(Goku at this point: 16 has 1,073 HP, strength 16,012, endurance 15,223), with the same percentages. Krillin stays as he
is (the weaker fighter; with two players he is player 1 in the chapter at his own level). Flag 426 marks a 16 made this
way; a save from inside the chapter without it is rebuilt once at the next frame (`a16_frame`; headless: a 16 poked back
to 98 HP came back at 1,073).

## 2026-12-22: Goku names the workshop; one story star at a time (not released yet)

Ryan checked the order fix in mGBA and asked for clearer direction after Goku joins. The stock "Meanwhile..." scene
(0x083DBDD4) is now `ch9_goku_joins` (`data/story/ch9_gero.lscript`): the stock entries with one line of Goku's after
"bring them back here": "Oh, and Dr. Briefs called. He wants us in his workshop at Capsule Corporation. It's about
Android 16." Both ways in jump to it (Cell's broadcast, `broly_tv` entry 8; Bulma's Scouter talk, zone 6 area 5
record 3 entry 23; `ch9_gero.json` edits). `jump` entries in lscript now take `seq:NAME` (`tools/script_asm.py`).
The world map: West City's star (193, 25; lit after Goku joins until the Dragon Radar, which Bulma gives in the
workshop, past the chapter's trigger) is off while the chapter runs (420 and not 421), so the lab is the one story
star during the chapter and West City the one before it (headless, real flags). The extra stars Ryan saw came from
the drop-in states: the story chain's save after Perfect Cell lacks stock flags a real player has (30 West City's
arrival, 66, 68 the three-year skip, 69, 86), so West City's arrival scene played again and old stars stayed lit;
the states now set them.

## 2026-12-21: the Gero chapter waits for Bulma's Scouter talk (bug fix, not released yet)

Found by testing the wait's errands in the journal's order (`tools/headless/ws_order.py`, `docs/testing.md` "Workshop
order"). The workshop scene's condition (`ch9_ws_cond`) took a Scouter item in hand (22 / 23 / 24) in place of Bulma's
Scouter talk (156). Most players carry the Scouter Note from West City's errand, and the journal lists the broadcast
above Bulma's talk. So watching the broadcast first and walking into the workshop started the chapter (16 joins), with
Bulma standing beside the scene and her journal line still up. Talking to her then gave the Scouter and ran the stock
"Meanwhile..." scene: Goku joined as player 1 and the warp went to the Lookout, in the middle of the locked chapter. Now the scene
needs 155, 157 and 156, and its journal line ("See Dr. Briefs in his workshop") shows from 156 and 157. All three
orders end the same: Bulma's talk, Goku joins, then the workshop starts the chapter. The story chain warps to each
trigger, so it never took this path; it is why `ws_order.py` exists.

## 2026-12-21: v1.0.5 published (Super Android 13's new look)

The Buu's Fury prototype Super 13 (below), nothing else. Full regression on `build/v105t` with `PLAY=build/v105`: exit 0,
no TIMEOUT / CRASH / FAIL, the one-player chain clean. Published on itch.io (v1.0.4 hidden) and GitHub (release `v1.0.5`;
README, MANUAL, CHANGELOG updated). Zip SHA-256 `e81cf892...5c77a`, patched ROM CRC32 `051d9274`, SHA-1 `f7dccec8...`.

## 2026-12-21: the headless runner records video with sound

`rec PATH` / `rec off` (`tools/headless/st_headless.c`, `docs/testing.md` "Video with sound"): every frame's picture and
sound to raw files for ffmpeg. Used for the Super 13 old-vs-new fight videos and side-by-side clips for YouTube.

## 2026-12-21: Super Android 13's new body, the one Buu's Fury cut

- Players' comments: our Super 13 (Buu's Fury Broly recoloured) was not good. The Buu's Fury prototypes have the real one;
  his sheet (`roms/sheets/super13.png`, Makefile `S13_SHEET`) is converted by `super13sprites.py` `build_sheet_record`
  (`docs/sprites.md` "Super Android 13"). Same moves, timing and hurt box; `super13.txt` and `arctic_summit.txt` run
  through on it. Not released yet. Recording material for a video: `F:\DBZYoutube\SuperAndroid13`.

## 2026-12-21: infinite capsules, and enemies that chase but never hit (YouTube), both ours; v1.0.4

- **Capsules never ran out.** The Items page's use step (`0x0800463A`, in no Ghidra function, so the 9-slot move missed it) lowered
  the count at the 6-slot offset: a byte of story flags, `(0x23 + item) * 8`. A zero byte became eight set flags. Fixed by a shadow
  pool word (`docs/party-8-slots.md` "The use step"). Loading a save repairs what is provably wrong (`mapvisit.c` `repair_item_flags`).
- **Always player 1's.** The item handlers work on the active slot; in player 2's pause menu it is now his (`agency.c` `item_menu_handler`).
- **Enemies chase but do not attack.** After any revive (`revive.c`, since 2026-10-20), either player: the death state zeroes the
  resistance bytes (+0x163 / +0x164) and we cleared +0x168 (can be hit), and getting up gave neither back. The reach test
  `0x0801BEB8` never let an enemy swing, and what did land did 0 damage, until the next map. `vulnerable()` restores both.
- Tests: `items.txt`, `revive_hit.txt`, `item_save.py`, in `regfull.sh`. Published 2026-12-21 (itch.io, GitHub; ROM CRC32 `0e5241ad`).

## 2026-12-21: two crash reports on v1.0.2 (YouTube), both ours

- **"Crashing after I beat Cell with Piccolo" (Gingertown).** Reproduced every time the fight is won as Super Namek (sprite 104):
  the scene after it makes him go Super (`SetEntityAnimation 0, 35`, ours, 2026-11-08), whose pose group 9 the record 104 lacks; a
  null descriptor overwrote the heap. He now turns back in the scene's opening fade; `a16_island`'s power-up had the same hole
  and checks `PushActiveCharIsTransformed`, as the other scenes did.
- **"Crashes when Goku arrives on Earth".** Not reproduced in mGBA. The landing posed Krillin's actor 76, who has not stood there
  since 2026-11-05: `Cmd_Queue` (0x0800E04C) walked a null entity through BIOS reads (0x150, then 0xE55EC006 on mGBA) and wrote
  there. What BIOS reads return differs by emulator, so this is the likely cause, not a proven one. The step is gone.
- **Found by the transformed sweep:** `ch4_piccolo`'s end moves the player as sprite 103; as Super Namek ten orders went to nobody.
  He turns back there too. (The two drops left, in the finale's run, are the stock prologue's own, after the credits.)
- **Both classes are closed in the engine:** `src/coop/guard.c` (entry jumps on 0x0800E04C and 0x08007A84).
- **v1.0.3 is public** on itch.io and GitHub (zip SHA-256 `2bf4504b...`, patched ROM SHA-1 `d8ec11e8...`); GBAtemp's text says v1.0.3.
  The guards cost a few cycles a body: `regen` reached its cap a few frames later and `hercule_kit` held 16 enemies, not 15 (guards
  idle in both, `guard_log` 0); the two checks are loosened.
- **Why the tests missed them:** every boss was won untransformed by the test command, and mGBA survives the null command. New in
  `st_headless.c`: `super` (the players' slots on their transformed rows at the next load) and a `NULLPOSE` line per frame. Build the
  runner from source: an old `/root/st_headless` has no `cartrw` and silently starts a new game.

## 2026-12-20: v1.0.2 built (script loaded twice)

`p2_input.lua` refuses a second copy (`_G.p2_input_loaded`, cleared by File > Reset). `socket.bind` fails for the second
copy on macOS but succeeds on Windows, where the idle copy wrote 0 to `g_p2_remote` every frame and player 2 never
joined (measured on mGBA 0.10.5). ROM unchanged.

Published 2026-12-20 on itch.io and GitHub. Ryan's Mac retest (M2, simulated pad): everything passed, including a
helper killed during fast-forward (dropped after 2.4 s). For the next release: the Mac launcher's retry line now reads
"That didn't work. Trying the Mac's own Python ...", because it also prints with no internet or a full disk. Still
needs a person: a physical controller on a Mac (and that it does not move player 1), sound, macOS's exact block text.

## 2026-12-20: v1.0.1 (two-player helper fixes from the Mac test)

Ryan's Mac test (M2, macOS 26.5.2, simulated pad): `p2_input.lua` now drops a client that has been silent for 180
frames and 3 s (mGBA on macOS leaves a closed socket in CLOSE_WAIT and never reports it); the Mac launcher checks
`pygame._sdl2.controller`, reinstalls over a broken pygame and falls back to `/usr/bin/python3`; `tools/release.py`
marks zip entries as Unix so the mode bits count. Tested on Windows mGBA 0.10.5 (8 join / leave / silent cases). The
ROM is unchanged (SHA-1 c950c6d7...).

## 2026-12-20: v1.0 built

The release tests (`rel-tests`: `release_smoke.py`, `chain.py` playing a new game forward chapter by chapter, saving and
reloading the cartridge between stages, plus the side modes) found four things. A real trap: the trophy hall had no way
out (its bottom border stopped the player short of the exit door; opened under it). A real map bug: Krillin's cliff's
bottom exit never fired (now a door exit; the fly pad worked, so no trap). Two came from the test itself: the "crash after
the ending" was a test warp left pending through the ending's scenes and run on Select Game (Select Game now drops any
pending test command, `ending_select.txt`), and Goku joins the party by the stock "Meanwhile..." scene, which the chain had
skipped by setting a flag. Ryan, on the untested Mac two-player kit: "fuck it i say we just upload it"; the manual marks
two players on a Mac and a Mac Parsec host as untried. Built: `tools/release.py` on the play ROM, the patch applied to a
clean USA ROM gives the play ROM exactly (SHA-1 in the zip's `CHECKSUMS.txt`); release smoke clean. The story chain on the merged code: 1P all
18 stages clean (play ROM); 2P (FILM_BOT build) every stage but 12's two checks at Select Game after the ending (the
players' asking byte and player 1's entity pointer not zero: the 1P chain's expectations, not met on the filming build,
whose autopilot pad stays on); `ending_title.txt` (player 2 in and alone) and `ending_select.txt` are clean on the same
code, so it is left as a chain expectation to revisit.

## 2026-12-19: release fixes (rel-fix)

The release audit's open items, done in `log2-rel-fix` and merged. Dende's finale question no longer offers the dropped
Buu's Fury campaign: "DENDE: Are you ready to see how it all ends?" / "Are you sure?  This plays the ending."
(`gen_postgame.py`; Ryan: "keep Dende's new lines"). Power-on now zeroes all our EWRAM (`coop_ram_power_on`, from
`coop_init_once`'s first run, then Party_Init again): the stock boot clears IWRAM only, and junk there on real hardware ran
a test command or put in a phantom player 2 (`poweron.txt`; clearing earlier, in `party_init_hook`, moved the boot a frame
and changed frame-seeded tests). The Super 13 stuck screen was not reproduced in 80 runs (`summit_ssj.txt`, not in
`regfull.sh`: 11 minutes); ki does not drain during scenes. The ending back to the title then Load / New Game
(`ending_title.txt`) and player 2 joining mid-scene (`p2_join_scene.txt`) are clean. Details in `docs/testing.md`.

## 2026-12-19: the trophy hall has six statues

Ryan, asked whether to give Hercule and Android 16 trophy quests or drop their pedestals: "Remove the pedestals". Their
statues, pedestals, triggers and fights are gone (`trophy.c` `TH_STATUES` 6, `trophy_hall.json`, `trophy.lscript`,
`statueart.py`); Goku and Krillin move to the front row's inner pedestals beside the carpet, so the room stays even. Flags
385, 386, 388, 389 are free. Before it, the full regression of the current code was clean (103 blocks); `trophy.txt` after
it (nine checks, six statues standing with the old flags set, Krillin's fight at his new pedestal).

## 2026-12-12: B-roll set 2, the tournament

Ryan filmed set 1; the Time Chamber and Popo requests are closed ("enough footage"). Set 2, `dropins_showcase.py --broll2`, is
made and played on the `FILM_BOT=1 DEBUG_MENU=1` build itself (the ring cannot be reloaded by a warp, and one ROM needs no
conversion), installed in `../log2/build/film2/`: the roster, Krillin vs Vegito, Goku vs Majin Vegeta, the two-player
Rumble's 2 v 2 v 2 start, two champion screens (Champion 2 v 2 Krillin and Piccolo, Legend 2 v 2 Goku and Vegeta: the final's
win queued in the key), the fighter board at 34 and 35 of 38 (Ryan: "we should definitely have more fighters unlocked at the
fighter menus"). Found: in a 1 v 1 bracket the other quarterfinals play on screen (an NPC Hercule among them), so a key
saved by stepping through the screens can land in one of those; the 2 v 2 keys do not.

## 2026-12-11: B-roll for the making-of (set 1)

The editor's capture list (32 requests) for the cut video. Ryan films alone and no longer as Hercule ("lets use krillin"),
so the Hercule-only requests (22 the pose, 23 the gun, 24 the old moustache, 29 the transformation) are dropped. Built:
`FILM_BOT=1` (player 2 on autopilot, `src/coop/filmbot.c`, `docs/testing.md` "Filming co-op alone"), `dropins_showcase.py
--broll` (F1-F3 co-op fights in the Northern Wastelands, Snowy Highlands and Tropical Islands, F4 the Mushroom Cavern dragon
and its twin, F5 Krillin alone, F6-F8 the Time Chamber in two-player: Popo's carpet tour and the exit, Frieza's ship, Popo),
installed in `../log2/build/film/`; `tools/headless/demo_readout.py` for the terminal recording. Found: a debug-ROM key's
two-player state crashes on the play ROM once player 2 acts, unless the map is loaded again there (fixed in `--broll`).

## 2026-12-07

- **The making-of video: the Time Chamber and Mr. Popo get their own act (Ryan: "maybe we should talk more about building mr
  popos battle and the hyperbolic time chamber challange").** `docs/making-of.md` Act 6 (2.5 min: the brief, the stock pieces
  found in the ROM, the 2048 x 2048 void and six rooms, the sprite-memory limit and the refill, Popo's spec and fight, what his
  playtests changed) with times in the raw runs (`run10.avi` a whole run with Popo, `run11.mp4` Frieza's ship's three rooms;
  run 11 was listed as Popo before), and the same act in `docs/voiceover.md`; later acts move 2 minutes on (about 22 minutes).
  Also today: `dropins_showcase.py --extra` (F3 West City's mansion deal, F4 the roster at select, F5 the three-year skip,
  F6 Hercule's Ki Blast), all filmed by Ryan; the voiceover's first draft.

- **Super Saiyan Hercule moves to the Shenron wish scene (Ryan: "hercule was supposed to unlock super sayain after the shenron
  wish scene").** The notice and CoopCall 4 now follow the wish scene's "Journal Updated!" (`tools/gen_postgame.py`,
  `postgame.lscript`; its later entries renumber by two), and `hercule_lock` grants it at the load from flag 480 (the wishes)
  instead of 382. The summit's ending is back to what it was before 2026-12-06. Ryan saw the screen stick after the Super 13
  win; not reproduced headless (a lethal hit and the test win both end with control back, as Hercule too, on both ROMs), and
  the summit code that changed that day is gone again. `postgame.txt` checks the unlock (flags 0x6B, abilities 14 15 18 25). The filming keys (`dropins_showcase.py --unlock`) are re-keyed to the wish scene (F1 the scene, F2 after it), filmed headless: the notice shows, no bad vtables; not installed in `build/play` (Ryan not playing). Docs: `scripts.md` and `ids.md` CoopCall 4, `hercule.md`, `perfect-pass.md`, `INDEX.md`, `making-of.md`.

## 2026-12-06

- **Super Saiyan Hercule unlocked in the post-game (Ryan: "we can turn the unlock on and record it").** When Super 13 falls
  (flag 382, the post-game's last fight, so Cell is beaten too), `arctic_summit.lscript` calls CoopCall 4 after "Journal
  Updated!" and shows "Hercule has learned Super Saiyan!" / "(L picks it, B transforms.)". `ssj.c`: `SSJ_HERCULE_UNLOCK` is
  gone; `hercule_awaken` puts ability 18 in his third slot with its learned bit (0x20, also the charged A attack);
  `hercule_lock` grants it at the load to a save that has flag 382 and still takes it from a save without it. Test:
  `arctic_summit.txt` now ends on the notice and peeks his abilities (14, 15, 18, 25; flags 0x6B). Full regression clean.
  Filming keys: `dropins_showcase.py --unlock` (F1 the summit as Hercule, F2 the fight won as it loads, F3 after it, B to
  transform).
- **Two-player keys for the making-of video** (`dropins_showcase.py --coop`, F1-F8): made with player 2 present so the twins
  are in the states, saved in two-player mode. Ryan and a friend filmed them; the clips are in
  `F:\DBZYoutube\LongFormVideo\coop` and listed in `docs/making-of.md` Part 0, which now carries his story notes (the West
  City offer, the pose that freezes the screen, why Android 13 joined the story).

## 2026-12-05

- **Krillin's trophy and the Time Chamber's trophy hall (Ryan, built on camera for the making-of video).** A fly pad (the
  prologue's own) on Master Roshi's island's east beach flies Krillin to a cliff whose cave mouth only Krillin at level 50 can
  open (the stock "Only Vegeta" barrier made his, orange 50); his cave of strong enemies, his stone statue at the back ("You
  found the Krillin Trophy!", the cut to the hall); a pad back. The hall (one screen, behind the Time Chamber door's new
  question, B): a statue per playable character, standing once its trophy is found (Hercule's and 16's have no quest yet);
  A at one and that character comes alive and fights you (his kit, a boss bar, a +3 capsule the first time). New: `trophy.c`
  (CoopCall 38, test command 51, stat 157), `tools/statueart.py`, three maps, `trophy.lscript`, `tools/headless/trophy.txt`.
  Found on the way: `mapbuild.py`'s `"like"` enemy records read the stock behaviours wrong (the arctic route's and Broly's
  arena's enemies lost their behaviour arguments; a two-behaviour record crashed): fixed; and the chamber's open area is at the
  engine's 32 trigger boxes, so nothing more may be added there. `docs/time-chamber.md` 14.

## 2026-11-25

- **The video set's F3: the tournament with the whole roster (Ryan: "lets do the tournament rumble one next").** The waiting room
  just above the director, every tier open (`dropins_showcase.py --video`); test command 24 gets a new bit, `TFORCE_UNLOCKED` (4):
  every beat-to-unlock fighter and challenger is playable (`tny_unlocked`) and `rec_save` writes nothing, so the record on his
  own save (EEPROM 0x1E00, which the key reads, not the state) never takes the showcase's unlocks or its wins. The force is set
  before the flags: while it is on the engine announces no new tiers (four pop-ups otherwise). Filmed by pad presses
  (`build/ssjh/r6.txt`, `r7.txt`): the director, Legend, Royal Rumble, 8 fighters, the select's four tabs full and in colour, the
  Rumble's rounds (the announcer, packs of three fighting each other and Piccolo).

- **After Super 13 the players stay on the summit (Ryan: "after i defeat him, it shouldnt transport me to kamis lookout. the
  cutscene should have everyone celebrating, and then the player says 'we should get back to Kamis lookout' and thats it! DONT
  teleport the player to kamis lookout! theres a world map in the arena that should become active AFTER you defeat super
  andriod").** `summit_13_end` (`arctic_summit.lscript`): after the white lifts the camera comes back to the players, Tien and Yamcha
  dash over from the rim, and each body in turn throws up his victory pose with a hop and holds it (a new cine pose, `CoopCall 37,
  10, who, 3`, the cheer: `tny_win_group`, the tournament's win poses, built ones too), a jolt; Vegeta's line when he is played;
  player 1's `fmt 250 "%s: We should get back to Kami's Lookout."` (his words; the capitals, the apostrophe and the full stop
  mine); "Journal Updated!"; Super 13's body is despawned and that is all. The summit's sign was dark only while he fought
  (`flight_hold`): it flies to the world map again, and the Lookout's star is back there with 382. **The finale's arrival
  trigger** (`postgame.json`, below Dende) was 48 px wide, made for the warp that landed inside it: walking up from the
  world-map landing (768, 832) a player passed it at x 731. It spans the walkway now, (560, 424)-(980, 476); talking to Dende
  plays the finale too. Tests: `summit_flight.txt` (the players stay, 382, the sign flies), `staging_arctic.txt` (regenerated:
  15 / 8 and 382 for every lineup). Filmed: `build/ssjh/kr4.txt` (the win as 16, the celebration, the line, the sign),
  `kr5.txt` (the Lookout: walking up from the landing plays the finale).

- **Super 13's explosion never played (Ryan, after the F2 key: "after i killed super 13 there was no big explosioin. the transition
  AFTER the fight was terrible").** The stock fires a record's action the moment HP reaches 0, the action was the summit's end
  scene, and a scene stops the world: `dying` (`super13.c`) froze after its first bursts, usually off the view since the camera
  follows the player, and the script's white came down over a Super 13 still standing. It had been so since the summit was
  built; the tests only checked flag 382. Now `s13_spawn` holds the record's action back (the entity's and the record copy's are
  the no-action object) and `dying` queues it (`coop_run_sequence`) when he is gone; while he explodes the follow camera goes to
  him (`s13_camera`, `camera.c`); the blast is bigger (after the 96 frames of bursts his body goes and three rings of six
  explosions spread out over `S13_FINALE_FRAMES` 48, a jolt each); the end script (`arctic_summit.lscript` `summit_13_end`) keeps
  the camera where he stood, brings the white up slowly, holds, lifts it on the empty snow, waits a beat and pans back to the
  player before the line and the journal. **How it was found:** the queued test win (`0x0203F9B0`) does not run his death at all
  (he stands through the scene): to see an ending as a player gets it, set the boss's HP to 1 (`s13` + 4 is his entity, HP at
  +0x188) and land a real hit (`build/ssjh/kr3.txt`: 16's Rocket Punch).
- **The video set's F2: the Super 13 summit as Android 16** (`dropins_showcase.py --video`): test command 11 puts him in slot 7,
  then player 1 is that slot. The scene plays with him ("We have to stop this!" is his, speaker 250). A showcase: 16 is gone by the
  post-game. Standing still he lasts about 25 s; Super 13 has `S13_SOLO_HP_PCT` of 14,000 alone.

- **Super Saiyan Hercule's power-up is longer and has a drawn aura (Ryan: "fill in the gap with pixellab and wire it up").** It was
  four code-drawn frames (his victory pose, an outline, two rings). Now twelve, played over the same 160 frames: he braces and
  shakes, yells, a white burst, the afro turns gold in it, fists up in flames that grow, then stands in the aura. The bodies are
  his own stock frames (72: group 2 frame 2, group 4 frames 2 / 3, the victory pose, the idle); the flames and the burst are from two
  sheets his PixelLab account drew from his sprite (`roms/ssjh/aura.png`, `burst.png`: ignored by git, never commit them; without
  them the four old frames play by the stock rule). `tools/ssjpowerup.py` halves a 64 x 64 cell to the 32 x 32 box, maps it onto the
  OBJ palette and keeps only the bright yellow (and the burst's white) behind the stock body; `ssjhercule.powerup` returns the frames
  and `herc_powerup_seq` (the frame at each 4-frame tick), and `ssj_transform_update` (`ssj.c`, vtable `0x08025D9C` slot 1 over the
  stock `0x080155E5`) plays it while the state runs on `herc_record`. Everyone else's transform is the stock's. **Why not PixelLab's
  bodies:** drawn at twice the size and halved they are four pixels shorter and softer than the game's Hercule (tried, both sheets;
  the second, from a reference enlarged x2, kept his proportions). **PixelLab:** Ryan's account is the free trial: the image tool
  with reference images works (a 64 x 64 output is a 4 x 4 grid of 16 for 10 generations; 5 free a day, 20 stored), the animate
  tools are paid. Checked: `ssj_hercule.txt` 57 of 57, the transform filmed in the engine (`build/ssjh/film.txt`), the full regression.
  `python -I tools/ssjpowerup.py roms/log2.gba OUT.gif` shows it as played.
- **Super Saiyan Hercule has his own portrait, 174 (Ryan, after his first play of the key: "when i won the fight i was still super
  sayain but my portrait was normal").** It is his own pick digitized: a still of Super Saiyan Hercule from the anime
  (`roms/stills/ssjherc.png`, ignored by git) through `tools/portraitstills.py` (`CROP` / `SAT` `ssjherc`), as the other three. Without
  the file `ppportraits.py` `ssjherc` recolours his portrait 67: all the hair gold, the eyebrows brown, on Super Saiyan Goku's purple.
  That recolour took three tries and Ryan's patience ("ALL of his hair should be golden except his mustache", "theres still black hair
  in the sideburns"): I had placed the hair by counting columns in a printed map and miscounted; the fix was to print every run of
  black with its coordinates and assign each (the function's comment), and to let a program check that only the eyes and the
  moustache are black. **Lesson: measure fixed art with code, do not count characters by eye.**
  Row 22's byte 2 is 174 (`spriteclone.py`), so the switch screen and speaker 1 / 250 show it while he is transformed, and the
  tournament's talk and champion screen ask `tny_live_portrait` (`tny_talk.c`: a story fighter a player is playing shows his
  current row's portrait, `ssj_slot_portrait`), which also gives the stock Super Saiyans their gold portraits there. Not done: the
  bracket's small face (drawn from the base sprite) and his status-screen portrait. Filmed: `build/ssjh/win.txt`.
- **Super Saiyan Hercule's sprite: gold moustache and sideburns, blue eyes (Ryan, from that still: "his mustache and sideburns all
  turn golden, and his eyes turn blue").** `spriteclone.py` `face_gold`, run by `recolour` on every frame of 157 and on the
  power-up's and the turn-back's gold frames: the sideburns were already gold with the afro (the same piece of black); the small
  pieces of black inside the head are told apart by what is beside them (a pixel beside the eye's white is the pupil: blue 76; a
  piece over the grey lids is a brow: stays; the rest is the moustache: the light gold). The moustache's arms run on into the gi's
  lapel lines and stay black with them. Also fixed there: **he lay down and tumbled black-haired** (the afro's search stopped
  half-way down the frame): with no afro found, the biggest solid piece of black in the frame is it.
  Two rounds of Ryan's eye on it after that: two poses kept a black moustache (the fists-up pose and a punch: the head sits lower
  than the afro's search reaches, so the afro's black is followed down and the face may hang seven rows under it), and the dead
  pose's halo had a black circle (the afro's top, cut off by the ring: gold now).
- **A Super Saiyan Hercule who is knocked out turns back as he falls (Ryan: "his hair should slowly return black and his eyes turn
  back to normal immediately as he falls down to the fainted position. NOT flying position"; "He cant be super sayain AND knocked
  out").** The death state shows group 3 (`0x0800E130`: record + 0x7C), frame = counter / 16 for 64 frames. `ssj_record`'s group 3
  is drawn as that fade (`spriteclone.py` `FALL_FADE`): gold, dark gold, brown, black, the eyes his own in all four; the form itself
  already turned back at the death state's enter (`ssj_death_enter`). The tumble (group 20, the flying one) stays gold. Filmed:
  `build/ssjh/death.txt` (down by test command 10, the fade, lying black-haired, up again as Hercule).
- **Cell Jr.'s portrait (170) is Ryan's picture of him (his question: "it looks more like regular cell thats been repainted. was
  there not a cell jr portrait in the game before?").** There was none: the stock game's 119 portraits have the three Cells (38, 39,
  40) and no Cell Jr., who never speaks in it; ours was Perfect Cell's 40 recoloured blue (the perfecting pass, `docs/tournament.md`
  24.2), made without asking him, which he would rather I had. He pasted a picture (a cut-out, `roms/stills/celljr.png`) and it goes
  through `tools/portraitstills.py` as the others: a new `BACK` table gives a cut-out or a white-backed picture a background colour
  (the stock Cells' red). The recipe and the rule (ask before repainting a stock portrait for someone) are in `docs/howto.md` "Add a
  dialogue or status portrait".
- **A freeze in the ring: a Super Saiyan whose ki runs out as he wins (Ryan: "after i defeated cell jr as a super sayain hercule the
  game froze").** Not the new portrait. At a fight's end the bodies' states stop running (the end's poses, the lines), but the Super
  Saiyans' class update still drains ki: at 0 it starts the turn back's animation, which then never ends, and the tournament waits
  for player 1 to be free for ever. It was there for every Super Saiyan since the tournament was built; Hercule's 45 s of ki made it
  likely. Found by trying ways the fight can end (the punch, the Gun, the Ki Blast, mid power-up: all fine) until 1 EP at the last
  punch reproduced it. Fix (`ssj.c`): in the ring outside a fight the form ends at once instead of by the animation
  (`ssj_class_update`), and `ssj_settle` takes a player out of a transformation's animation as the result is known and before the
  poses (`tny_engine.c`). Test: `tools/headless/ssj_ring.txt` (in `regfull.sh`): he transforms in the ring, wins on his last EP,
  is Hercule again, round 2 starts.
- **The video drop-in: Super Saiyan Hercule against Cell Jr. in the ring (`dropins_showcase.py --video`, F1).** Hercule alone, a
  Champion 1 v 1 whose first opponent is Cell Jr. (test commands 24, 21 with `0x7E000016`, 25), saved as the ring loads; ability 18
  in his third slot and selected, flags 0x78; no "How many players?" (it would come up in the fight). Filmed on the play ROM
  (`build/ssjh/vfilm.txt`): the bracket, "Play with me!", the fight, a transformation that completes (row 22). Facts found:
  **(1) Super Saiyan Hercule is locked off in the game** (`ssj.c` `SSJ_HERCULE_UNLOCK 0`, the no-reveal rule waiting for the Buu
  phase, which is dropped): nobody can get it in a real save; where he gets it is Ryan's to decide. **(2) A hit interrupts a
  power-up** (the stock rule; Ryan: "Keep it interruptible"). Against Cell Jr. (stat 26's stock AI shoots whatever the kit does;
  test command 27 op 3 stops only the kit's specials) an idle Hercule is hit every 1 to 3 s: in 100 s only two gaps of 160 frames.
  After a punch combo's knock-back the next hit came after 55, 45, over 300, 80, 280 and over 300 frames: one try in two. B during
  a punch is ignored. **(3) The Flash does not daze a kit fighter.** **(4) Hercule has no Kamehameha as a player** (the pose is the
  Cell Games scene's): his moves are the Flash, the Ki Blast, the Gun and, in a tournament, Megaton Punch. **(5)** A tournament
  finished from a forced pool still writes the global record (only the story notices are held back): said in the key's notes.
  Combo damage on Cell Jr. (3040 HP): about 250 as Hercule, 350 gold.
- **The Buu campaign is dropped (Ryan: "it would take too much time and we have another project to do").** The game ends with the
  Cell saga and its post-game; the no-reveal rule stays as it is (his answer: "Leave as is"). Still to adjust: Dende's question about
  starting Buu's Fury after the finale (`tools/gen_postgame.py`), the README's "later phase". `docs/making-of.md` is the outline for
  his video and the audit of 2026-11-24.

## 2026-11-24

- **The three portraits are digitized from stills Ryan picked (he judged the drawn ones not close enough: "pick portraits from the anime
  and digitize them").** `tools/portraitstills.py`: `roms/stills/a13.png`, `s13.png`, `paragus.png` (his files, ignored by git like the
  ROMs: never commit them) cropped on the face, shrunk to 58 x 58 inside the stock frame, mapped onto the OBJ palette (a coloured pixel
  never onto a grey; no smoothing: a median filter erased the eyes). `drawnportraits.py` `a13` / `s13` / `paragus` return the still's
  portrait when the file is there and the drawing (`*_drawn`) when not, so a checkout without the stills still builds.

## 2026-11-13

- **A tournament crash found by the regression after the recolours, an old bug of ours: a kit ended a beam the game had already
  freed** (`tny_n32`'s real fights: `CRASH`, a jump to 0x1CF51CF0). The stock beam ends itself (off the entity list, freed) while
  `TKit.beam` still pointed at it; `kit_update -> finish -> beam_end -> Beam_End` then removed and destroyed freed memory. Until this
  build the block still held the dead beam (a silent double free); the recoloured frames compress to other sizes, the arena laid out
  differently, and pixels lay there. `tny_moves.c`: `beam_live` (the beam is on the entity list with a beam vtable) before `Beam_End`,
  and each `kit_update` drops a pointer the game no longer has. Found with `breakpc` at EntityList_Remove's destroy call (0x08006934)
  and the stack at the hit (`docs/testing.md` "Finding a hang or a memory stomp headless").

- **Super 13's and Paragus' bodies match their drawn faces (Ryan: Super 13 "could have a bit more orange"; Paragus "wears a white cape in the
  anime").** `super13sprites.py`: the skin ramp is the movie's royal blue (77 / 72 / 215, forearms too), the hair orange (32 / 33 / 34: the
  yellow strands, their skin-ramp shading and, in `hair_rest`, the flecks and silver strands the rules missed), a small warm patch wholly
  inside the skin is an eye (blank yellow), a swing's arc stays white (`ARC_WHITE`). `brolysprites.py`: Paragus is no longer Vegeta made
  old: black hair, a black moustache (no goatee), and `dress`: the white chest plate stands for the cape, three rows under its gold are the
  green armour's skirt (upright frames), the rest of the blue suit bare tan limbs, purple boots. A draped cape is not drawn (he did not
  ask for it). **A trap found on the way:** stopping a background `xargs` regression (TaskStop) kills the shell, not `xargs.exe`: it kept
  launching tests against a ROM being rebuilt, and WSL kept the old image mapped, so a state made on the debug ROM crashed on the play ROM
  ("Jumped to invalid address"). After stopping a regression: `taskkill //F //IM xargs.exe`, `pkill -f st_headless` in WSL, then the cache
  drop (`docs/testing.md` "Full regression").

## 2026-11-12

- **Three portraits drawn, not repainted (Ryan: "complaints about andriod 13's portrait being teins recycled, and same for super andriod 13 ...
  we would also need one for paragus", "in akira toriyama's style ... anime accurate").** `tools/drawnportraits.py`: Android 13 (169), Super
  Android 13 (122) and Paragus (120) drawn shape by shape from the way the movies draw them (13 three-quarter under the cap, dark mesh back, the
  black patch reading 13, the long bill; Super 13 close on the face, royal blue, the split brow, blank yellow eyes, gritted teeth; Paragus
  three-quarter, black hair, the moustache, his left eye scarred shut, the white scarf), in the stock manner (black line, flat colour, one
  shade, the stock gradient and frame). `ppportraits.py` `a13`, `brolysprites.py` and `super13sprites.py` `build_portrait` now return them
  (the repaints are gone). Not changed: the bodies (Super 13's sprite is pale blue with white hair, Paragus' has grey hair and a goatee).

## 2026-11-08

- **Ryan's notes on the second set (`data/story/ch3_duels`, `ch5_lookout`, `a16_island`, `gen_cell_games.py`).** Space: the clone's lines after it turns gold use Super Saiyan Vegeta's portrait (107); Vegeta knocks it down out of its form, "FINAL FLASH!", a white, gone; he stays gold through his last line. Gingertown's end cut by lines and pages (none reworded); Piccolo's power-ups are his real form (row 7, sprite 104), kept until a fade or a blow (`flag 8`). The island: after "I cannot let that happen" the players fight Cell (stat 125, a copy of 60, to half, `BOSS_NO_TWIN`), alone as 16 with Piccolo down, two players as Piccolo and 16 (`a16_fight_join` / `a16_fight_leave`, CoopCall 11, 1 and 12, 2; test `island_cell.txt`), then 16's blows; 17 is held in Cell's tail with a pulse before the white. "I give up": alone Hercule says "You got this kid!" and runs. `SetEntityAnimation 33` on a fresh actor never returns: lie an actor with Cine's op 10.
- **A second set of showcase keys (Ryan: keep the last two fixed, the other keys for the other scenes).** `dropins_showcase.py --story`: F1-F7 are
  space (3.2), Gingertown's end (5.8), the island (6.8), "I give up", the bomb, the beam struggle, Broly's end; F8 and F9 the same. Every key
  filmed (`--film`), no bad vtable. In `build/play`, the first set in `build/play/first-set/`.

## 2026-11-06

- **The Cells no longer vanish after fight 7 (Ryan, playing alone from F8: "his character model and his twins would be invisible, or
  just one"; branch `nb-vis`).** Cause: OBJ VRAM. With Cell back beside his second (two 64 x 64 bodies, 0x1000 each) and nine fighters
  on the field, a text box with a portrait (0x3800 bytes in one piece) did not fit: alone 15104 bytes were free but in pieces (largest
  11008), with two players 14080 in all (and from F8, whose preset lacked flags 192 and 194, Gohan's actor 56 and 16's actor 8 stood
  on the cliff out of view as well). The eviction's round 15 then took the on-screen body whose block made the longest free run,
  always a Cell, often both, for every Cell line. The second Cell is the story's (sprite 162, both modes): no co-op twin is involved.
  Fix (`src/coop/objroom.c`, `docs/engine.md` "OBJ VRAM and the text box"): before an on-screen body goes, the map's decorations go
  when none is in the view, then the bodies are packed again (each gives its block back and takes a new one through its own class's
  slots 7 and 8, as the stock does to every set-aside body when a box closes; the box's room held first so best fit packs around it;
  the upload done in the VBlank, after a frame-by-frame film showed a band of wrong tiles for one frame when it was done mid-screen).
  F8's preset fixed (`dropins_showcase.py`, `docs/testing.md`). Tests: `cell_staging.txt` checks both Cells on the list and drawn,
  nothing set aside and OBJ VRAM's blocks against their users at 30 presses of Cell's return in every Games lineup (fails on the build
  before with two players); new runner commands `bodies`, `vramcheck`, `drawn`, `asidewatch` (`docs/testing.md`). The other scenes, audited
  with `asidewatch` through the whole `cell_staging.txt` (every Games lineup) and `staging_arctic.txt` on both builds: before, the two Cells
  went for most lines of fight 7's end and, with two players, two Cell Juniors in view for a line of their scene; after, nothing in view is
  ever set aside (only the cliff's watchers while the camera is down on the field). The summit sets nothing aside in either build.
  Full regression clean on `nb-vis` (101 blocks, `ST_HEADLESS=` a runner built from this branch's `st_headless.c`, private play ROM).
- **Ryan's Super Saiyan notes on the cutscene pass (branch `nb-ssjfix`; one commit a scene).** (1) The transformations play the body's
  own stock power-up again at its own pace, with the cutscene pass's effects alongside instead of in place of it: Cine's held charge has
  a mode beside the body's animation (`CoopCall 37, 7, 0, level + 4`: rings, smoke, flickers, a growing rumble, no pose, no hold, no
  sound of its own, a silent burst); 3.4 Goku (`SetEntityAnimation 60, 9`), 1.7 Trunks (128, 9), 3.2 the clone (137, 9) and Vegeta
  (animation 35), 7.2 Vegeta (35); the stock sounds kept. (F8) Gohan's Super Saiyan 2 is the stock's own steps and timing again (the
  pass had rebuilt it; the scream back after the white), with lightning flickers, the ground breaking in pulses, dust rings and Cell
  pushed back laid on its 60 frames and a half-second crackle after. (2) 3.5: Vegeta's debut is his own transformation
  (`SetEntityAnimation 0, 35`, the Transformation ability's state), so he starts the fight against 19 a Super Saiyan under the form's
  rules (drain, turn back at 0 EP, B); the scene makes Vegeta player 1 in every lineup. (3) A fighter knocked down out of his form falls
  in base form: Cine's strike flag 8 (`ssj.c` `ssj_turn_back`: a transformed player's own turn-back, an actor of a gold sprite on the
  base sprite's record) at the road's end (F4: 18's second kick) and under Perfect Cell's blow (F6, 7.4); no other knock-down in the
  pass's scenes is of a Super Saiyan the next cut shows in base form (the list in the batch notes). The player death and downed code is
  unchanged. And 7.4's Cell no longer jumps after the fade into the clearing (he walks on from the map's own spot). Tests: `cine.txt` (647
  checks: the mode, flag 8 on a player and an actor), `staging_ch3` (the debut's row and meter in four lineups), `ch4_staging` (the fall
  in seven lineups, one with player 2's Vegeta gold), `cell_staging` (Vegeta's row after 7.4). Films beside the build before the pass
  for F8. Full regression clean on the branch (`regfull.sh`, 98 blocks, a private play ROM).

- **No world map during the Super 13 fight (branch `nb-hgun`, Ryan's play: "the world map shouldnt be accessible during the
  fight here ... i accidentally used the world map").** `super13.c` `flight_hold` empties the map's world-map flight boxes
  from his spawn to the end of his explosion (A at the summit's sign is a swing now), then restores them. Every other
  boss fight was checked: the two stock bosses beside a flight spot (Gero on 7/19, Cell against Trunks on 12/6) are kept
  apart from it by the stock conditions; ours have none. `docs/maps.md` 9; test `summit_flight.txt` (in `regfull.sh`).
- **Hercule's shooting poses (branch `nb-hgun`, Ryan's play: "when he shoots his gun, he just shoots up the peace sign, and same with
  his ki blasts").** Both moves run the ki blast's state, which shows group 5: on 72 / 157 the peace sign (the Flash's pose). Now
  `hercule.c` `shoot_pose` shows group 22 for the Gun (Buu's Fury's Hercule aiming and firing his pistol: Buu's Fury reused LoG2's
  Hercule drawing, every facing, LoG2's shadow added) and 23 for the Ki Blast (a push: the arm thrust out from the side, the beam
  pose's two-handed push from the front and back), base and gold-haired; old Hercule (158) fires the Gun in his own drawing. Built
  from the ROMs at build time (`herculesprites.py` / `spriteclone.py --buu`, `buu2log2.py --map 158 22:...`). `docs/sprites.md`
  "Hercule's shooting poses"; test `hercule_shoot.txt` (153 checks, in `regfull.sh`).
- **Ryan's "error FFFFFFFE" with Super Saiyan 2 Gohan (branch `nb-crash`; `docs/party-8-slots.md` "The map-visit bank").** Not
  Broly, the heap cap, `cine.c` or the art pass: the stock map-visit bits (one per map, written at every map load at
  `party + 0xE7 + id / 8`) were never moved when the party grew to nine slots, so every map load ORed a bit into slot 7's
  tail, Super Saiyan 2 Gohan's entry (slot 8) or story flags 0-32. A byte of 64 in his ability list (the Lookout, 9/1) put
  his fourth ability past the ability table: selecting it with L jumped to 0xFFFFFFFE (reproduced headless: the summit's
  lineup S, three L presses, `CRASH ... r15=fffffffe`, r6 = the table entry of ability 64). Fixed in `src/coop/mapvisit.c`:
  the bits have their own bank (`g_map_visits`, `cineram`) and EEPROM record per save slot (0x1D00); the set / test
  functions are C, the pause map reads the bank through a shadow table (`tools/patch_rom.py`); a save made before loads
  repaired (`party_repair`: slot 8 zeroed until the Cell Games' end, then his row, flags and kit as the join left them;
  ability ids past the table, index, row, the top bits of EXP / HP / EP for everyone; story flags untouched). Android 16
  (slot 7 after his chapter) had the same exposure from zone 2-3 maps. Test `map_visits.txt` (in `regfull.sh`; 20 of its 25
  checks fail on the build before). The showcase's F9 state now pokes his abilities too (`dropins_showcase.py`); the
  staging generators' Super Saiyan 2 Gohan pokes (`staging_ch9_gen.py`, `postgame_staging_gen.py`) still leave his list
  0 0 0 0 (they never press B). Flags 0-32 that late maps could set, and what that does: `docs/party-8-slots.md`.
  Full regression clean (99 blocks, `PLAY=` a private play ROM; `chamber_save` on Ryan's save: every slot loads, slot 8's
  bank bytes zeroed in all three files, none of which had him joined).
- **Cutscenes, the leftovers of batches 1 and 2 (branch `nb-cs4`; each scene's "Built" note in `docs/cutscenes/batch1_ch1-4.md`
  and `batch2_ch5-9.md`; one commit a scene).** Batch 2, the beats that waited for the cinematic helpers: Cooler powers up before his
  fight (W.3), Vegeta's first blow on Semi-Perfect Cell (7.2), Trunks' two misses before Cell's lesson (7.6), player 2 at Kame House
  (6.5: Hercule cowers, Krillin is at Piccolo's side), the island's arrival and 16's blows (6.8 a, b: player 2 on the field, the tremor,
  Piccolo's volley and fall, Cell behind 17 in a blink, Goku takes player 2 too); then Gingertown's meeting (5.7: player 2 at Piccolo's
  side, Cell's back turned, his pacing, the power-up before the blast, one Cell becoming two). Batch 1: Goku's opening exchange and
  his knee (3.5 beats 1-2), and the touch-ups 1.1 (the lesson shown, old Hercule backing off), 1.2 (the chop's weight), 1.5 (the rumble
  before Krillin), 1.6 (silence before the spirit; player 2 in the clearing), 1.8 (Vegeta walks into view; the landing), 2.2 (the mansion deal in view),
  2.3 (King Triceratops' stamp), 4.1 (Gero's palm, 13's punch, the HUD hidden), 4.7 (the aftermath's beats). Two old "not understood"
  defects found: 7.2's camera drift is the follow camera (the scene never pans), 7.6's second lying Vegeta is the map's own decoration
  1 under Cell's spot. Two json edits of stock entries moved into restated entries (a json edit stops applying once the entry is ours:
  Gingertown's player-1 hand-over had silently gone, found by the staging test as a crash with Hercule as player 1). Not built: the rises
  in 4.7, 1.8's last two beats, the end beats of 1.6 and 2.3 (each note says why). No line added, changed or moved. Tests extended:
  `staging_ch1` (training, knock-out, spirit, visit), `staging_ch2` (deal, jungle), `staging_ch3` (battle), `staging_ch5`
  (gingertown), `staging_ch6` (kame, island half), `staging_ch8` (Cooler), `cell_staging`, `ch4_staging` (the aftermath);
  `staging_lib.cine_last` checks a Cine move played. Flags, party and player 2's slot after each changed scene equal the build before. Full regression clean on the branch's
  head (`regfull.sh`, 98 blocks, a private play ROM, about 40 minutes).
- **Cutscenes, batch 3: the Cell Games, the post-game, the summit (branch `nb-cs3`; `docs/cutscenes/batch3_games-postgame.md`, each scene's "Built"
  note; one commit a scene).** The defects first: the talk show's guest is Hercule whoever player 1 was; the finale on the Lookout stands whoever
  plays (no doubles, a Gohan for his lines); Gohan is clear of his own boxes before Super Saiyan 2; fight 2's end places Goku and Cell; Android 18 is
  thrown clear and lies there; Hercule's flurry no longer flashes Cell; the players stand in the summit's view. Then the scenes: 16's head and Super
  Saiyan 2 (Cell crushes the head in an afterimage dash, two tremors, Cell gives ground, a silence, the white; the scream before the white is its own
  commit), the beam struggle (the clash moves, Goku's spirit at Gohan's shoulder for Ryan to review, Vegeta's blast seen, one wave into white), the
  summit (a flurry, the absorptions, the snow blown out, proof on Tien and Yamcha, a short form on a retry), "I give up" and Hercule called out, the
  bomb and Goku's goodbye, Cell's return and Vegeta's charge, the ring and its breaking, the wishes, Hercule's stomach, the explosion. C: `cellgames.c`
  CoopCall 16 on 3-6 (the clash's place, a spirit body, the summit seen this session); the cinematic helpers (CoopCall 37) carry the summit's fight, the
  head's dash and Vegeta's charge. New facts for scene writers: `docs/scripts.md` 5b. Tests: `staging_postgame.txt` (new), `cell_staging.txt`,
  `staging_arctic.txt` extended. No new line of dialogue anywhere; the Senzu Bean, a Vegeta variant of the finale's opening line and any change to
  Dende's Dragon Ball hand-in were decided against and are not built. For Ryan's review, each one commit whose revert drops it alone (switches in
  `tools/gen_cell_games.py`): `GOKU_SPIRIT` (Goku's spirit in the struggle), `SCREAM_FIRST` (the scream before the white). Found on the way: a text
  box's eviction destroys held beams (a one-player crash at the struggle's end, fixed: `docs/scripts.md` 5b). Full regression clean on the branch's
  head (`regfull.sh`, 98 blocks, a private play ROM; run alone: three overlapping runs share one `reg.log`).
- **The cutscene pass, chapters 1-4 (branch `nb-cs1`; `docs/cutscenes/batch1_ch1-4.md` has what was built under each scene):** six scenes re-staged with the cinematic helpers, one commit a scene (two where a decision of Ryan's may be dropped): Trunks against Frieza and King Cold (1.7), the road's end after "Who's next?" (4.6: the fight the stock hid in a black fade, 13 seconds, silent, six lineups), Goku falls and Vegeta arrives (3.5: the kick out of nowhere; the debut as its own commit, shown by an actor so that no state changes), 19's end (3.6: the big blast; "Silly robot..." moved, its own commit), space (3.2), Gohan's death (1.3: the androids seen), the lab door's weight (4.4), Amenbo Island's volley and Goku's flare (3.1, in part), Goku's power in the zone 7 cutaway (3.4), and three small ones (13's landings at the generators, the crushed controller, Vegeta's landing on the road). Scene lengths against the build before, A every 100 frames: the landing +14 s, Gohan's death +5 s, the battlefield +7 s, 19's end +3.5 s, the road's end +9 s, the lab door +2 s, space 3.5 s shorter; no OBJ cut and no lagged frame in the rain or the road's montage (`perf`). No line added or changed; flags and the party block after each scene compared equal with the build before. Facts: text boxes hide 64 px (none bottom, `!` top, `@` middle), `GlideToPosition` is the script's slide, `FindCharacterEntity n` / `FindEntityByType n` show / remove a map's lying body n, the stock road ending spawned a second 17 beside the co-op twin (`docs/scripts.md` 2.1, 5).
- **Cutscenes, batch 2 (chapters 5 to 9, the wait, Broly; branch `nb-cs2`; `docs/cutscenes/batch2_ch5-9.md` marks each scene):**
  one commit a scene. Showcases: the fusion (5.5 / 5.6), Perfect Cell (7.4, with the Final Flash as its own commit), Broly's
  entrance, rage and end (B.3 with Vegeta's knee as its own commit, B.4, B.5), Tien's Tri-Beam and Goku's rescue (6.8 c),
  Gingertown's end (5.8, with Cell's escape as a white as its own commit), the Time Chamber duel (6.4: alone the spar is played).
  Repairs: the island's break (6.7), Cooler (W.3), Kame House (6.5, and no second Krillin at the flight pad), Trunks' knee and
  Cell's turns (7.6 in part), Vegeta's charge (7.2 in part). Not built: 5.1, 5.7, 6.1, 6.6, 6.8 a / b, 7.1, 7.3, 7.5, W.2, W.4,
  W.5, 9.x, B.1, B.6. Three variant beats wait for Ryan's word (each one commit). No line added or changed (two box prefixes
  changed: the fusion's three lines and Vegeta's "So this is your new body?" to the bottom box; Broly's three lines from
  captions to bottom boxes). Facts: `docs/scripts.md` 2.1 (PlayAudioBlocking is a shake, GlideToPosition's speed, batches as
  timelines). Cine findings told to the coordinator: a held charge on Broly's defeated boss body hangs the next blocking step;
  a dash of player 1 after a charge and a transformation lets the camera drift; a lying-Vegeta picture over Trunks in zone 12.
- **The cinematic helpers (`src/coop/cine.c`, `CoopCall 37`; branch `nb-cine`; `docs/cutscenes.md` section 5 "Cine"):** the moves a
  cutscene fight needs, each one call from lscript: the afterimage dash, a light or heavy strike (the knock-back in an arc, the
  landing, lying or on a knee), a melee exchange (beats, clashes, both vanishing and meeting again), a charge (blocking, or held
  through dialogue), blasts (one, a volley, a held beam, a big blast; blocked or thrown), a beam struggle with a winner, rise /
  kneel / fall, the looks of howto rule 7 in one call, a camera that follows the cast, a pan to any body. Played inside the
  game's command modal with the game's own effect objects, poses only from groups a body has, quiet without a body, Start
  skips. A demo scene on New Planet Vegeta behind test command 50 (`data/story/cine_demo.lscript`), `tools/headless/cine.txt`
  (632 checks, in `regfull.sh`), `tools/cineposes.py` (what each sprite lacks). New RAM region `cineram` 0x0203E900 (the heap
  cap moved down 0x100). Facts found on the way: `EntitySetVelocity` / `EntityStopMovement` / `SpawnDustCloud` are one dust
  effect and move nobody, `LockEntityPose` is the draw priority (`docs/scripts.md` 2.1), the effect object and its six frame
  sets, the palette blend, the command pop (`docs/engine.md` "Cine").
- **The art pass (`docs/art-audit.md`, branch `nb-art2`):** every sprite and portrait we made, audited group by group with the scenes in mind, and the top of the list fixed, one commit a sprite. **Android 13's portrait (169) is his own face** (Ryan: "looks too much like 16 ... have it say '13' on it"): Tien's three-quarter head under a yellow trucker cap with a black 13 and the Red Ribbon dot, long white hair, a yellow vest, the androids' red background; neither ROM has a 13 or Super 13 face (both portrait tables drawn and checked). His sprite (165, 240) wears a drawn cap on every frame. Hercule flies sideways as a flying body, not a face (72 group 12); Super Saiyan Hercule (157) has the Kamehameha pose and that flight; Android 16's borrowed kicks match his own frames and lost their specks (160, 175); Mr. Popo strikes with a palm in the side views (163); Super 13 lost Broly's red at the hip (180); the Chamber's EXIT sign has a rim line and light. The table of which body has which cutscene pose: `docs/art-audit.md` 1. Tools: `tools/artsheet.py`, `tools/headless/art_poses.py` (every frame of a record in the running game).
  Full regression on the final build: 96 blocks, clean (`perf_budget` run by itself with the perf runner: 94 checks; `pickup.txt`'s
  hard-coded heap address moved with the heap cap, 02026fac -> 02026eac).
- **The lab door's scene keeps 13 through its cut back into the lab (Ryan: his model vanished at the third view):** the scene reloads map 8/60 at entry 16 after the cut outside, which drops actors; `ch4_lab_door` entry 79 spawns him again beside Gero.
- **F1-F9 for Ryan's one-player tests (`tools/headless/dropins_test.py`, `docs/testing.md`):** Gero's stage, the door generator, the lab, the eggs, the Chamber's door (a fresh run), the tournament's waiting room, Broly's ship with five lights out, the portal, Frieza's ship.
- **One death for Gero (Ryan):** the first lab cutaway is back to the stock beat (Gero wakes 17 and 18, the controller) with 13 beside him; 13's revenge moved into the stock 16 scene at the lab door, after 17's blast ("scrap heap"): `ch4_lab_door`, run by area 46's item 0 (`tools/mapedit.py` gained `"items": {"N": {"script": REF}}`). `ch4_staging.txt` door blocks, one player and two.

- **The Time Chamber, Ryan's second round (`docs/time-chamber.md` 13.6; branch `nb-chamber2`):** mid-run the door home asks twice
  ("Leave the Time Chamber?", then his "Are you sure? You will lose all progress."; the six and Popo are one run); Broly's ship's
  top doorway leads to a lounge (15/31); Frieza's ship is entered into his throne room (the fight), the crystal room is the second
  room and a control room lies north of it (15/29, 15/30); a find in each. Flags 534-535, areas 30-31.

## 2026-11-05

- **The mother dinosaur speaks in a speaker box (branch `nb-dino-portrait`; Ryan: "she needs a real player text-box like you do for our players ... recycle the Tricertop King's image"):** portrait 173, King Triceratops' stock dialogue portrait (96) with the hide pink over the frill and orange on the face, the colours of her sprite (`tools/ppportraits.py` recipe `dino`, from the ROM at build time); her ten lines in `ch4_eggs.lscript` are `text 173 "@MOTHER DINOSAUR: ..."` boxes, the words unchanged. The caption "One baby stays behind just long enough to kick dirt at you." is gone (Ryan: "that isnt funny"); the walk-off is as it was, the second baby looking back for a 60-frame wait where the box stood, then running after them. `ch4_eggs.txt` now shoots every page of her lines and the walk-off (28 checks); full regression clean.
- **Only who is played is in a scene (Ryan, 2026-11-05, after playing alone as Piccolo; branch `nb-presence`; `docs/howto.md` "Stage a scene" rule 2, `docs/story.md` 0 "Only who is played"):** a party member nobody plays is not in the scene: no actor walks in for a line. Every chapter the staging pass touched branches its party members' lines on CoopCall 22 op 4 (1 = played): Gero's chapter (no Piccolo or Hercule actor; the doors' lines by who plays, 13's answer without "Negotiate?" when Hercule is not there; the lab with 13 beside Gero from the first line, in view, turning as they talk), chapters 1, 2, 3, 5, 6, Gero's computer, Broly, the summit and the Cell Games. Kept for the plot and named: the road's stock ending, Kami's boost for Hercule, Trunks at Goku's waking, Krillin in zone 12, 16's birds, Vegeta at Broly's rim, Hercule's Games beats. Op 3 names whoever speaker 1 shows. Found, not fixed (older than this branch): outside the lab after Gero's bunker (zone 8 area 48) the actor and the two birds leave the entity list while each text box is open (the box needs a contiguous run of OBJ VRAM on that full map, `objroom.c`; `docs/scripts.md` 2.1). New line variants are drafts, listed in `docs/story.md`. Tests: every staging generator checks the absent actors by lineup.
- **The Time Chamber after Ryan's first play (`docs/time-chamber.md` 13; branch `nb-chamber2`):** the door home is a dark doorway
  with an EXIT sign and asks before leaving ("Are you sure you want to leave? You'll lose all progress.", yes / no; yes resets the
  run: the six lights on, flag 510; first wins, finds and Popo's rounds kept); no save pad inside. The plaques start ON and are
  switched OFF. The lever's cut-away opens on the room's entrance and travels the red carpet to the gate; the sixth lights the
  portal and Popo says where to go. Every reward (a room's, Popo's, a find's) has its own stock-worded box; Gohan's Super Saiyan has
  its own box and comes only with Gohan in the party. A red carpet joins the quarters to the six doors and the gate; the gate stands
  in a wall across the map with a portal (dark, then lit and turning) into Popo's room, which has the portal too. A run opens with
  a scene (Popo's voice: the six entrances, each room's boss and lit plaque, the gate; Start or B skips). After Popo the void is
  empty, "Training complete!" and the way home shown, the exit asks nothing. Side rooms to explore: the Saiyan ship's bedroom and
  store room, Frieza's throne room (Buu's Fury's 6/8, 6/7, 8/27; a find each). New: zone 15 areas 27-29, flags 510 and 531-533,
  CoopCall 35 ops 23-53, `tools/chamberpath.py`, mapbuild's drawn object parts, `chamber_run.txt` in regfull. All lines DRAFT.
- **Faces that fit, a win celebration for every body, 2 v 2 talk (`docs/tournament.md` 28; branch `nb-tny-wins`; Ryan after a solo play: Super Buu / Evil Buu "MASSIVELY" on the bracket, Android 16 "didnt celebrate, he just looked left and right", "does it work WELL for 2v2"):** the bracket halves 32 x 64 bodies too (Super Buu, Evil Buu, Pui Pui), same probe stalls as main; a held pose only ever shows its group's first frame (the body's state recomputes the frame from its timer), so a pose table by group (`tny_wins`) with built one-frame groups where needed (`tools/tnywins.py`: Android 16's raised fist drawn from his idle, Gohan's and Krillin's cheer) and Super Buu's shout starting on his flex; the same finding fixed the lying table (Hercule, Gohan, Trunks, SSJ2 Gohan and two Cells stood in their recoil after a loss); 40 frames into the end's pause the winners strike the pose and hop twice, then hold it (no new wait, nothing on fight frames; alternating pose and idle was tried and crashed tny_n32's real 2 v 2: dropped); in 2 v 2 every member speaks (partners around a rival exchange, both members otherwise); 74 new DRAFT lines (32 rivals, 2 meeting yourself, 29 teams, 11 team-vs-team). `tny_scenes.txt` 193 checks (73 bodies posed).
- **The tournament's scenes staged (`docs/tournament.md` 27; branch `nb-tny-polish`; Ryan: "characters look at whoever is talking ... you dont have to go too deep, just make a few simple rules"):** every line on the ring is staged as it opens, at no cost in frames: the others turn to the speaker, he turns to whom he addresses and holds his taunt (the shout's last frame, a group his body has), his box moves to the bottom when the top one would hide him; the announcer raises his microphone and turns to whom he names (the winner, the champions, the challenger's entrance); the champions hop twice as the trophy line opens. A fight's talk reaches each line through one ROM entry (CoopCall 24, which pushes the line's slot): no new slot, no new frame. Papaya Island's welcome: the announcer moved into view beside the flight sign, the players turn to him, his microphone (CoopCall 30 ops 7 / 8). No line changed. Test `tny_scenes` (every lineup, in regfull); full regression clean (93 blocks), `perf_budget` as before.
- **The Time Chamber, phases 4 and 5 (`docs/time-chamber.md` 12.6; branch `nb-chamber-rooms`):** the five rooms beyond the dojo,
  each complete as the dojo is. The pirate airship (Buu's Fury's deck): three Warlord's Henchmen first (twins with two players,
  the stronger ones from three lights out), then General Tao steps up (`RF_CREW`). Frieza's ship (Buu's crystal room): Frieza
  alone turns Mecha at 40 %, Frieza and King Cold together. The Namek ship (Capsule Ship 3 in green): Buu-saga Piccolo, with
  the Namekian. The lab (Gero's computer room): 18, with 17. The Saiyan ship (the Broly chapter's room): Broly with his rage,
  with Paragus, whose fall first enrages Broly (`RF_RAGE`, `tny_moves_rage`). Lines by who meets whom (DRAFT), a fallback
  row and map for each Buu-dependent room on a `BUU=0` build (mapbuild `"unless"`, per record / exit / trigger `requires` /
  `unless`), the gate's beam turned upright for a side door (`"turn"`). The six entrances drawn by code
  (`tools/chamberart.py`: 42-56 slots each, the open map at 602 of 896). Fixed on the way: the lever's stop words (a second
  press of a plaque threw it unchecked) and page breaks that ate a letter (`\x0bD`). Tests `chamber_rooms` (356 checks, in
  regfull), `chamber_rooms_plain` (a `BUU=0` build).
- **The Time Chamber's Mr. Popo and the loop (`docs/time-chamber.md` 12.7; branch `nb-chamber-popo`; Ryan: "he teleports to keep distance from you and shoots blasts, and he has decent dodge"):**
  the way between the gate's pillars, open once all six lights are out, leads into a white room (15/25) with four big jars
  (30 % food and 30 % energy, both players' bars). A scene by lineup: a shake, a low hum, the players walk in and look round,
  the camera finds a small figure with his back turned, player 1's character speaks and player 2's answers (a line each per
  character), Popo walks down in his third person, a flash and he is behind them. His fight runs on the tournament's kit
  library with a kit of his own (`tny_moves.c`: no stock AI, far hops 96-176 px from both players, a dodge one hit in three,
  blasts, angrier at half HP); rating 500 (5200 HP, 180 % with two players). At 0 HP he does not fall: arms out, a flash, he
  stands at the far end, a reward (the first time a Senzu and a capsule of each, later a Senzu) and the offer to start again:
  yes (asked only when a player walks up to him afterwards and presses A, after a beat, never at the fight's end) puts the six lights back on and makes every boss 50 rating stronger (times round in flags 520-521); a room's first win
  pays a +3 capsule, later rounds a Senzu. His body is Buu's Fury r.183 with the hit-stun, knock-down and lying drawn by code
  (sprite 163; LoG2's 93 with `BUU=0`). `chamber_popo.txt` (159 checks) in `regfull.sh`; an autopilot's balance runs. All lines
  are Claude's drafts.
- **A tournament of 32 (`docs/tournament.md` 2b, 26, `tny_n32.txt`; Ryan: "we can use lower-tier fighters, but we must fill the tournament FIRST with the fighters from that division selected"):** a 2 v 2 of 16 teams. Only Legend can fill it (30 to 34 opponents with the lower tiers; Champion reaches 26 at most): offered there once the count is 30 after up to two pickable fighters are set aside, in practice Super 13 beaten and Cooler beaten or the Broly chapter done; locked with a footer otherwise. The division's all in, then the strongest from below, never a repeat, never a mirror. 8 and 16 draw as before (60 draws compared). The screen: blocks A to D, each like an 8-team half, and the "Final four" page, never more than 8 faces on a page. `TBracket.seat` is 32; 4 rounds were enough (a unit is a team).
- **The Time Chamber, phases 1-3 (`docs/time-chamber.md` 12; branch `nb-chamber`):** the Lookout's door opens on a white void of
  2048 x 2048 (the most the collision takes; 372 of 896 tile slots, 588 left for six entrances of 98) with the living
  quarters, a save pad, sixteen jars that read both players' bars, six placeholder entrances, and the stock gate of zone 8
  area 16 with six lights (flags 504-509, one per room) and three beams. Enemies by lights out (seven tiers from section 4,
  spot records through `enemy_spawn_hook`, an EXP ladder of about 35-45 kills a level), refilled round the players as they
  walk: 7 records with two players (14 bodies), 10 alone, chosen from measures of OBJ VRAM and frame time. Roshi's dojo end to
  end as a table-driven room (`chamber.c` `rooms[]`): actors by lineup, a staged intro with a line per character, the
  tournament's kits outside the ring, the fall watched, the plaque's cut-away to the gate, the door, the next tier;
  Gohan's Super Saiyan at the first lever. The ten rounds retired (tests keep them). 504-535 cleared at a new game
  (`party_new_game`); Ryan's save proved to load unchanged. Tests `chamber_gate`, `chamber_tiers`, `chamber_room`,
  `gohan_ssj1`, `chamber_save`.
- **Cutscenes staged (Ryan's rule: `docs/howto.md` "Stage a scene"):** Gero's three stages, the lab, the road and the mother dinosaur (`docs/scripts.md`, `ch4_staging.txt`). Whoever nobody plays has a body and moves; nobody pops. Found: walking Piccolo's NPC sprite 73 (one group) overwrites the heap; 103 walks.
- **Android 13's motive (Ryan):** 17 and 18 kill Gero, 13 swears revenge for his father, blasts them and flies north, tucked away until the post-game's Super 13 (`docs/story.md`). The lab's old lines "You built 'em too well" and "Goku is mine" went with it; all his new lines are drafts for Ryan.
- **The bracket, one half at a time (`docs/tournament.md` 26, `tny_bracket.txt`; Ryan's note, our calls):** a 16-seat bracket (16 fighters, 8 teams) is a left half, a right half and a final page, slid between; every name on its own row, the faces zigzag beside them, the player's road in his colour to the final; a first look at each half; the round's other matches in one sweep; the screen no longer stands still for 4-9 frames (`bm_fill` by DMA, the page's names and faces drawn during the slide). No 32-fighter bracket: the reasons in the section.
- **Scene staging, chapters 1, 2, 3, 5, 6, Cooler, Gero's computer, Broly, the summit (`docs/story.md` 0 "Staging pass", `staging_*.txt`; Ryan):** every speaker has a body for every lineup, nobody pops in or vanishes on screen, frozen actors walk; no new lines. Bug found on the way: the birds of Gero's chapter were flown on sprites with no pose group 12 (heap risk), they walk now.
- **The Cell saga's scenes staged for every lineup (`docs/story.md` 4f and 4h "Staging", `cell_staging.txt`; Ryan: "characters shouldnt be stagnant", "account for 1p mode or 2p mode"):** no new story beats. Zone 12: Vegeta walks up to Cell, a second Cell walks out of the first in co-op, Trunks flies in in both modes, Vegeta's body lies on the field from the kick, Krillin flies in and rushes Cell in one-player games too (one new line). The Games: Hercule's actor stands in every scene (player 2 has no entity in any of them), stands where player 2 respawns before a team fight, and alone has a line and clears off (three new lines); each Junior fighter flies down; a line and an exit for Hercule in the aftermath. All new lines are Claude's drafts.

## 2026-11-04

- **The generator's eggs are a mini boss (`docs/scripts.md` `ch4_eggs`, `ch4_eggs.txt`; Ryan):** in zone 8 area 50 no more carrying eggs to the brontosaurus: the first egg smashes, the mother (King Triceratops recoloured pink, orange and green) turns on the players, at half her health the other two hatch and her babies fight beside her; when she falls the tubes break as before.
- **Tournament sizes and the co-op Rumble (`docs/tournament.md` 2b, `tny_sizes.txt`):** "How many fighters?" after the division in every division, 8 or 16; a 2 v 2 of 8 teams; the Rumble with two players is 2 v 2 v 2 every round, a new screen between rounds. Rumble frame time: summons off, overlays every 8th frame.
- **The Eggbots (sprites 44-47) have no twin with two players** (`enemies.c` `no_twin`; Ryan). The wrecked robot of zone 7 area 2 is an Eggbot on open ground: it was a tiger bandit (sprite 18) inside solid terrain at (40, 216), never to be seen or reached.

## 2026-11-03

- **Story bosses lighter with two players (a pair's bodies x 0.7, 19 + 13 x 0.5, a lone boss x 1.4; not the Cell Games), tournament EXP doubled** (`docs/perfect-pass.md` 9).
- **More tournament EXP, a level for winning a tournament:** 1/4 of a level a won match, a level for a tournament's first win, half on later ones; paid in the waiting room. A tournament-only fighter's share goes to his partner on a story character, else nobody (`docs/tournament.md` "EXP", `tny_xp.txt`).
- **The waiting room's crowd is the highest open tier's pool, unlocked fighters included** (it left them out: one Yamu after a beaten tier).
- **Every tournament fighter has his own strength; a tier is who is drawn** (`tny_engine.c` `opp_tab` ratings, `opp_curve`; Ryan, 2026-11-03, one player: Rookie at 700, 8 / 8 / 6 was too easy; a Rookie regular now 900, 11 / 11 / 8).
- **Each tournament tier has its own pool (`docs/tournament.md` 4d, `tny_pools.txt`):** Legend draws Super Buu, Super 13 and Super Perfect Cell every bracket, no more Yamcha or Chi-Chi there.
- **A crash at player 2's level-up fixed (`docs/perfect-pass.md` 9, `p2_levelup.txt`):** player 1's body was given player 2's pose by the box's script; Hercule has no such pose. From the 2026-11-02 change to the box.

## 2026-11-02

- **Balance, Ryan's two-player note (`docs/perfect-pass.md` 9, `balance.txt`):** bosses' and tournament opponents' hits in co-op x 0.8 on Normal (x 1.25 before; Easy 0.6, Hard unchanged), Android 13 lighter in both fights, Hercule's endurance growth back up, every tournament tier's numbers down (Rookie 700 HP, 8 / 8 / 6).
- **Chapters 3 and 4 played through in co-op (`docs/perfect-pass.md` 9, `p2_scenes.txt`):** player 2 is brought beside player 1 when a scene leaves him out of reach or inside something solid (the end of chapter 3 was a softlock); one Android 20; bullets go through the ki drinkers; Hercule 70 HP; small lines, an easter egg.
- **Player 2's Start opens the pause menu** (his pad, his character; `agency.c`), and **a Super Saiyan going down turns back only his own form** (`ssj.c` `ssj_death_enter`; it was the active slot's, whoever fell). `p2_cases.txt` blocks 7 and 8.
- **Hercule's kit and player 2's levels, Ryan's session notes (`docs/perfect-pass.md` 9, `docs/hercule.md` 3):** the Flash (freeze 320 -> 120 frames, a real
  hit ends it) and a Gun (ability 25, 3/4 of a ki blast) from the start, the Ki Blast at the three-year skip, nothing else selectable; punch, power and
  endurance growth lowered, older saves brought down once at the load (`hercule_lock`); the level-up box names whoever levelled, with their level. Test `hercule_kit.txt`.
- **Hercule's moves really selectable (`docs/perfect-pass.md` 9):** flags 0x78, old saves lifted at the load, L goes through all four on
  either pad; the Taunt no longer wears the Transformation icon. Ryan's "stuck with super saiyan" was the Taunt on that icon.
- **The tournament's screens, Ryan's notes (`docs/tournament.md` 12):** the director's list always shows every tier, the closed
  ones locked (`tny_ui_choose_locked`); the bracket's faces no longer overlap (tighter rows, a bar at the bottom the two fighters
  walk down to); the champion gets a screen of their own (`tny_ui_champion`); slower animations, the winner walks and hops, the bar
  says who advances. Scripts that pass the director by pad press once more (`tny_coop_gen.py`).
- **Section 12's loose ends (`docs/perfect-pass.md` 13, `tools/headless/p2_cases.txt`):** the untested player 2 cases tested; the aura hum
  no longer sticks (one for two players, `ssj.c`); player 1's pad switch leaves player 2's form; zone 4 area 50's line for everyone but Piccolo;
  flight signs on the arctic landing and the summit (`mapbuild.py` joins two sheets). The stock ki top-up stays gone (Ryan).
- **Regeneration (Ryan's second session; `docs/perfect-pass.md` 11.1, 11.2):** player 1 healed to full only through Super
  Saiyan 2 Gohan's stock class, which heals the *active* slot whoever plays him; the doubled stock trickle filled player 2
  and player 1's ki. Now: the trickle and the party meter run once a frame (the co-op Super Saiyan cool-down is the same as
  alone), the trickle goes only to characters nobody plays, to full; played characters heal by resting to 2/3 as before,
  Super Saiyan 2 Gohan included; ki comes back by a new rule (30 s without a ki move, then 40 s from empty to 1/3; hits do not
  matter), for both players and alone, none in a duel or the ring. The other forms' classes (rows 7, 10, 14) run on the
  entity's own slot. `regen.c`, `ssj.c`, test command 44, `regen.txt`.
- **Co-op's lag and West City's vanishing, measured and fixed; the plaza's flight sign** (`pp2-perf`, `docs/perfect-pass.md`
  11.4, 11.6). A frame-time and OAM probe in the runner (`perf`, `perflog`, `oam`, `vram all`, `ptrace`; `perf_probe.py`;
  `docs/testing.md` "Frame time and OAM probe"). The lag was one function: `actors_tick`, the duplicate-NPC check, tested
  all 29 display rows per NPC per player every frame: half the frame in a town, twice over with player 2. West City, the
  street and the waiting room in co-op ran at 150 % of a frame, 30 fps; now 33-45 %, 60 fps. The vanishing was not the
  sprite limit (22 OBJs of 128 at most): a text box wants 0x3800 bytes of OBJ VRAM in one piece, player 2's body cut the free
  run in two, and the stock's eviction then takes everything on screen for that line (`docs/engine.md` "OBJ VRAM and
  the text box"). His body and panel now sit at the run's low end; `objroom.c` replaces the eviction's last round with one
  body at a time, the players last. The plaza has the stock sign on its cloud (decoration 0 of zone 7 area 1, its post
  solid). Test: `tools/headless/perf_budget.py` (self-checking, in `regfull.sh`).
- **The tournament in co-op (branch `pp2-tny`, `docs/perfect-pass.md` 11.5):** "it just dropped back to the waiting room" was
  player 2's back-out: an Xbox pad's labelled A is the GBA's B under `p2_keys.py`'s default, and any back-out ended the whole
  tournament. Player 2's select now picks on A and B, player 1's B steps back, the menus go back one step at a time. Every
  division played to the end with player 2 in (`tny_coop.txt`, 15 tournaments by pad presses) found: both players down was a
  stock game over (`tny_ko_check` read the nearer player as the partner), a body down under a line hung the game
  (`revive_fight_over`; also every two-player game over with player 1 down first, on "You have died!"), and the 2 v 2's
  bracket screen read teams as seats (`docs/tournament.md` 13b). Test command 40, `.tny.cp`.
- **Player 2 is no co-pilot (`docs/perfect-pass.md` 11.3, branch `pp2-agency`, `src/coop/agency.c`):** his A and B advance scenes; he
  opens a save pad (Save saves, Switch Characters changes his character, never onto player 1's); he takes off from a fly pad and steers
  the world map; he walks through doors and off edges and takes player 1 along; walk-in scenes fire for him with player 1 put on his spot;
  both fly off a pad, Hercule runs; a character barrier opens to the character of whoever punched, the refusal shows for whoever is
  wrong. Facts: `docs/engine.md` "Trigger boxes"; test: `p2_agency.txt`.
- **Super Saiyan Hercule locked off** (Ryan: not an option yet, much later): `ssj.c` `SSJ_HERCULE_UNLOCK` 0, CoopCall 4
  a no-op, saves holding the ability get Megaton Punch back at the load (`hercule_lock`, `ssj_lock.txt`).
- **No triceratops in the corn maze with two players** (Ryan, in it with his brother: the twins blocked the one-enemy-wide
  paths, then "just remove those triceratops"): sprite 125 on zone 4 areas 56 / 57 / 59 is built and parked at
  (-256, -256) with no collision box, as the loader lists whatever the spawn hook returns (`enemies.c`
  `corn_maze_single`, `corn_maze.txt`).
- **West City's arrival dragged both players to Piccolo (Ryan's two-player session):** the scene ends with the view panned up to Piccolo, and while
  it glided back the leash snapped both players into it, past the parade float. The leash now moves nobody more than
  8 px a frame and stands down in a sequence; player 2's pad is held to A while one runs (`wc_arrival.txt`).
- **Revive countdown 60 s on every difficulty** (Ryan; `difficulty.h`, was 20 / 10 / 6; `revive.txt` adjusted). **Drop-ins
  start at full HP and EP** (`dropins.py` `fill`): Ryan took F1's carried-over health (Krillin 40 / 70, Gohan 64 / 96)
  for the resting cap.

## 2026-11-01

- **Drop-ins ask "How many players?" on load:** F1, F2 and F8 were saved answered "1 Player" and kept a second pad out;
  `dropins.py` now arms the question (the `players` magic, mode 0) in every state. The ki-blast report from the two-player
  session stayed unreproduced (`docs/perfect-pass.md` 9: both players blast on the chapter-1 route and after a pad save;
  the island's grounds are towns, where the stock rule switches abilities off).
- **Ryan's first two-player session (over Parsec; `p2_keys.py` reads his brother's pad):** player 2 could not take
  dropped food: the stock touch-box scan only tests player 1 (`docs/engine.md` "Dropped items and touch boxes");
  `src/coop/pickup.c` fires an item box for player 2 with the active slot swapped (`pickup.txt`). Resting heals built
  as he asked (`src/coop/regen.c`: 5 s quiet, no enemy within 128 px, 1 % every 20 frames to 2/3; `regen.txt`). "It
  quit allowing us to ki blast after we saved": a save does not touch the gate or EP headless; EP most likely ran out
  (`docs/perfect-pass.md` 9). The timers sit in `comboram` (`.combo.rg`): `ewram` was full.
- **"How many players?" after a load (Ryan's two-player session):** the question started while the loaded map was still
  black and held its fade-in, so the screen stayed black and the first A answered "1 player". It now waits until the
  background palette has colour plus 40 frames (`src/coop/players.c`). Checked on his own save (the box shows, B gives
  two players), `softreset` 12/12, `ssj_hercule` 56/56, drop-ins remade and swapped into `build/play`.
- **Player 2 on a controller (for Parsec):** `tools/p2_keys.py` also reads one XInput pad, the first to press a button
  after it starts (`--pad N`, `--pad none`, `--swap-ab`), so a Parsec guest's pad (a virtual Xbox 360 pad on the host)
  plays player 2 while the host's own pad, chosen in mGBA, plays player 1. README "Two players over Parsec".
- **Perfecting pass, story piece (branch `pp-story`, `docs/perfect-pass.md` 3):** Krillin and Android 16 as actors
  in Gero's computer (whichever nobody plays walks into the generator, rubble and bunker scenes, watches the 19s'
  fight from the wall, stands for the birds); Gohan's Super Saiyan from the Time Chamber's first "Training
  completed!" (flag 468, row 2, "Gohan can now transform into a Super Saiyan!"); the six Cell Juniors checked in
  co-op (all six in the scene, 1 + 1 + 2 + 2 in the fights, no twin on top; the test win now records the enemies
  standing, `.party.pp`). Tests `ch9_actors.txt`, `gohan_ssj1.txt`, `cell_juniors.txt` (in `regfull.sh`).
- **Ryan's opening notes (story piece, `docs/perfect-pass.md` 8.1-8.6, 8.8):** Hercule's protest at the knock-out
  (Ryan's lines), old Hercule walking into the knock-out and Gohan's death as an actor (new CoopCall 31 hands player
  2's entity to an actor on his spot), Krillin's actor at the landing and the Goku-arrival site when nobody plays
  him, old Hercule's talk ("Oh, don't worry, kid, you'll find out!"), facing the talk, Ryan's "runnin' into guys
  like that" line, Goku's West City call without "Gohan". Test `ch1_notes.txt`.
- **The story's lead in every scene (story piece, perfect-pass 3.1):** every chapter's scenes audited (the table in
  `docs/story.md` 0): Gohan's actor in the forest spirit, Trunks' in the lab basement (and Krillin no longer doubled
  there alone), Krillin handing over to Trunks when Krillin stays home; the scenes whose lead's body carries the
  staging make him player 1 behind a short fade (the Lookout's first visit, Kame House and the island, Gingertown:
  Piccolo; Semi-Perfect Cell: Vegeta). Test `lead_scenes.txt`.
- **Player 1's own lines (story piece, notes 8.9-8.11):** speaker 1 shows the lead only while he is in the scene
  (player 2 or an actor), else player 1's own character; speaker 250 (new pseudo portrait id) is always player 1's;
  17 stock lines that named or spoke as Gohan now carry player 1's name or drop "Gohan"
  (`data/story/player_lines.json`): zone 2 area 1 (door, woods), 2/4 (the chest, the armor), 2/6 and 4/91 (the
  animals), 3/1 (the robots), 3/4 54 57 (Chiaotzu), 4/3 ("Sure!", Piccolo twice, "Who are you?"), 4/43 (Eyes of the
  Lion, twice), 4/85 4/87 4/97 4/99 (the missing children). Test `player_lines.txt`.
- **The soft reset no longer crashes a loaded save** (branch `pp-reset`, `docs/perfect-pass.md` 9): A+B+Select+Start
  kept EWRAM, so after a game with player 2 in, `coop.p2` still pointed at his old entity; on the next load
  `p2_sync_combat` re-ran the class init through it and overwrote a queued event's action pointer (the jump to
  garbage from `0x080109AC`). `input.c` now zeroes all our RAM (`coop.ld` `__coop_ram_start`..`__coop_ram_end`,
  0x0203EA00-0x02040000) before the stock reset, as a power cycle leaves it. Test `tools/headless/softreset.txt`
  (two-player and one-player loads, a new game, after a soft reset; fails on the old build with the reported
  registers) in `regfull.sh`; `ssj_hercule.txt` reloads through the soft reset again (`docs/testing.md` "Soft reset",
  `docs/coop-design.md` "Session logic").
- **Perfecting pass, tny piece** (branch `pp-tny`, `docs/tournament.md` 24.1 / 24.4 / 24.5 / 24.7): the Rumble
  announcer's calls (a fall, the flurry, a co-op player down, Super Buu's forms) as a caption at the bottom that never
  pauses the fight (`src/coop/tny_caption.c`, `.tny.cap`, test command 37); the announcer walks off after "Begin!" while
  the fight runs and back on in the end's pause (a Rumble's pack waits for him); the co-op 1 v 1's turn change reloads
  the ring in 21 frames of black instead of 90 (a readiness check); walking and dash speed per tournament row (giants
  85 %, Goten, Kid Trunks, Chiaotzu and Videl 110 %). Tests `tny_caption.txt`, `tny_annwalk.txt`, `tny_turn.txt`,
  `tny_walk.txt` (test command 38), all in `regfull.sh`.
- **The combos' leftovers** (branch `pp-combo`, `docs/tournament.md` 25.5): Cell Jr.'s copies face the target from
  their own side (his pose in the copy's facing from the record, decoded into their own VRAM when it is not his blob);
  Android 16 and Super 13 hold still as bystanders while a combo plays (their kits swallow message 10); the kits' own
  moves in their colours outside the combos (Frieza's and Mecha Frieza's Death Beam pink, King Cold's red, Cooler's
  purple and his Supernova gold, Mystic Gohan's Masenko yellow, Broly's orbs green), their table in
  `docs/tournament-combos.md` section 4 beside the combos' colours, the painting shared in `src/coop/tny_colours.c`.
  Combo damage unchanged; test `tools/headless/tny_pp_combo.txt`.
- **Super Saiyan Hercule: the Super Saiyans' rules** (branch `pp-ssj`, `docs/perfect-pass.md` 4, `docs/hercule.md`
  3b): the stock transformation decompiled into `docs/engine.md` "Super Saiyan transformation" (ability 12: ready at
  10 EP, no cost, a 160-frame power-up with its hum and sound, the Super Saiyan class's +10 combat bytes, faster legs,
  1 EP every 20 frames, back at 0 EP or by the ability, `Party_DetransformOthers`). Ability 18 is now that ability on
  Hercule's rows: row 22 has the class, `herc_record` a power-up group (his victory pose, the afro turning gold in a
  yellow aura), `ssj_record` a turn-back group (it had none: the turn back read past its table), ability 18 its own
  icon pair (the Transformation icon in his colours, `tools/ssjhercule.py`). The three stock routines that served only
  player 1 (the form change, the drain, the revert) are replaced for the entity's own slot, so player 2 transforms
  too (Goku, Gohan... as well); a Super Saiyan gets no regeneration from the partner's class; a slot player 2 leaves
  turns back. When he gets it is unchanged (`hercule_awaken`). Test `tools/headless/ssj_hercule.txt` through the new
  `st_expect.py` (56 checks), in `regfull.sh`.
- **Krillin stronger at level 1, the Disc hits alone** (Ryan's one-player notes, `docs/perfect-pass.md` 8.7): 70 HP, str 2.5,
  pow 3.5, end 2.0 (was 60, 1.5 / 2.5 / 1.5: a punch took 1 HP off a snake), older saves lifted once on load (flag 462).
  The Destructo Disc and 16's Rocket Punch only hit co-op-wrapped enemies, so in a one-player game they hit nothing:
  now `is_any_enemy`; the Disc's box also reaches down to the thrower's feet. Test `tools/headless/krillin_disc.txt`.
- **Papaya Island's world-map landmark** (perfecting pass 24.6, branch `pp-map`; `docs/maps.md` 9e,
  `docs/tournament.md` 24.6): the 3D towns over the world map's sites are its decorations (`FindCharacterEntity N`
  shows decoration N; decoded); Papaya Island gets decoration 14, a frame of its own (`tools/wmlandmark.py`: the
  ring on a sandy island, the hall's red roof, a palm), the arctic decoration 13 (the stock snowy mountain, flag
  381). `tools/mapedit.py` `add_decorations`; test `tools/headless/wm_landmark.txt` (in `regfull.sh`, which takes
  `PLAY=` for a private play ROM).
- **Tournament art: four dialogue portraits and Yakon's lying pose** (branch `pp-art`, `docs/tournament.md` 24.2 /
  24.3): Android 13, Cell Jr., the Namekian Warrior and Evil Buu speak with a face now (portraits 169-172,
  `tools/ppportraits.py`): each the stock portrait of the body his sprite was made from, repainted as the sprite was
  (16's with a trucker cap and white hair, Perfect Cell's blue, Piccolo's teal with a maroon gi, Buu's Fury's Super
  Buu grey; Buu's Fury has no Evil Buu portrait). The plan's sprite-face-at-2x recipe was built and compared and
  looked like blocks beside the stock faces. Yakon, beaten, lies flat on his back (his front frame squashed to 45 %,
  `lying.sprawl`), chosen over a frame painted from shapes. Tests `tny_talk.txt` t8 / t9, `tny_polish.txt` 12.
- **The perfecting pass planned** (`docs/perfect-pass.md`): Ryan wants the LoG2 half finished before the Buu campaign.
  Decisions: no loser's line in the tournament; Super Saiyan Hercule gets the Super Saiyans' rules; all the offered
  story polish is wanted. First the two-player playtest (its list is section 1); the combos' notes wait for it.
- **The Buu campaign decided as chapters inside our ROM** (Ryan; no second ROM, no save conversion), its stock facts
  researched into `docs/story-buu-rom.md` (the twelve chapters, levels to 200, the systems, Hercule's role). Not
  planned: Ryan wants the LoG2 half perfected first.

## 2026-10-31

- **Docs pass:** the engine facts found for the combos (hits, the command modal, projectiles, the beam's frame
  sets, the Big Bang, the Special Beam Cannon, recolouring, the camera) collected in `docs/engine.md`; `docs/howto.md`
  "Change a team combo"; the stale status of `docs/story.md` 0 and `docs/plan-legacy-of-hercule.md` brought up to
  date; `docs/INDEX.md`'s duplicate rows removed; finished open items marked.
- **Team combos: the colour pass** (`docs/tournament.md` 25.4): each fighter's ki and beams in his own colour (a
  yellow Masenko, pink and purple Death Beams, a golden Supernova, a green Eraser Cannon, King Cold's red), Vegeta's
  Big Bang drawn with the game's own art, white sparks at teleports and punches, every spot kept on screen, a phantom
  second disc fixed (VRAM too small); the Makefile now tracks every header (`-MMD`).
- **Team combos built and merged** (`docs/tournament.md` 25): the meter (Select fires it), the frozen-fight runner,
  all ten combos tuned and filmed (`build/combos/`), the draw pairing known partners; full regression clean.
- **Team combos: the eight tuned** (branch `tny-combo-tune`, `docs/tournament.md` 25.3): Ryan's pairs now play as he described them: Krillin's disc pins the target for Gohan's Masenko; Piccolo's real Special Beam Cannon (the game's own object, decompiled) holds him while Hercule's Dynamite Kick lands with it and Hercule takes the credit (0 damage); Goku grabs him from behind and the drill goes through both; the father-son Kamehameha side by side (Hercule's pose, no beam); Death Beam volleys and Cooler's Supernova held overhead; Paragus's control device freezes the target for Broly's Eraser Cannon; Mecha Frieza & King Cold's crossed Death Beams; three Juniors swarm him (copies of Cell Jr.'s body drawn from his own tiles) before Cell's Kamehameha. Runner verbs `sbc`, `copy`, held / pinned shots; fighters step round frozen bystanders. Every combo within 4 % of the others' damage at equal stats (`docs/tournament-combos.md` section 2). Test `tools/headless/tny_combo_tune.txt`.
- **Team combos: the runner** (branch `tny-combo-run`, `docs/tournament.md` 25.2): a combo plays inside the game's own command modal (one director command; nothing's update runs), every body held still, every shot and beam in flight frozen by a vtable copy, then the fight goes on with everyone where the animation left him (kept on the ring's floor). Damage runs the game's formula with the attackers' own combat bytes (each partner six blows plus a finisher of six; 4111 in 264 frames for Goku & Vegeta against 947 for both players mashing; 1359 / 7286 at two strengths), only on the target, then the knock-down and the get-up; at HP 0 he falls as usual. Hercule only poses (his weight goes to his partner). The step tables are Ryan's doc `docs/tournament-combos.md` (`tools/tnycombo.py` at build time): the generic barrage and Goku & Vegeta tuned and filmed, eight first drafts. Test `tools/headless/tny_combo_run.txt` (test command 33), also end to end with the meter's Select.
- **Team combos: the meter** (branch `tny-combo-meter`, `docs/tournament.md` 25.1): a shared bar under both HP panels for a listed pair in a co-op fight, full at every fight's start, fired by **Select** on either pad (player 1's R opens the stock area map), a 90 s cooldown, then refilled by 11 shared hits on one opponent and drained when the players split or stop; listed opponent pairs fill an undrawn bar from 10 hits on either player and fire by themselves within 80 px of a player; `tny_caption` (a line at the bottom in a black box, 90 frames, three queued, never over a scene). Hooks: `kit_message` and both players' take-damage. Test `tools/headless/tny_combo_meter.txt` (test command 32).
- **Team combos started (lead):** the contract `src/coop/tny_combo.h`, the pair table (`tny_combo.c`, Ryan's picks),
  `comboram` (0x0203EA00, 0x200 bytes; the heap cap lowered to 0xF87E words), test commands 32 / 33 for the meter
  and the runner, and the draw: known pairs share a 2 v 2 team, a Rumble pack, and the headliner brings his partner
  (Broly with Paragus) (`tools/headless/tny_combo_draw.txt`).
- **Team combos decided** (`docs/tournament.md` 24.10): a meter under the HP panels (full at the start, 90 s
  cooldown, one button fires it), damage as a multiplier of the attackers' moves, listed pairs only (six hero pairs,
  six villain entries), the AI combos back with a looser trigger, Rumble on, known opponent pairs drawn together.
  No tell before an AI combo. Nothing open; it is the next build. Ryan is play-testing the 2026-10-25 build meanwhile.

## 2026-10-25

- **Team combos in scope** (Ryan): two players hitting one opponent fast trigger a frozen-frame combo move by that
  pair; the plan and Ryan's open questions are `docs/tournament.md` 24.10, to detail with him when he resumes.
- **Plan for the open points** (`docs/tournament.md` 24): the Rumble's non-pausing captions, four portraits, Yakon's
  lying pose, the announcer walking off and on, the co-op turn's black, Papaya's landmark, walking speeds, Ryan's three
  dialogue decisions. Ryan play-tests this build first; the next session starts with his notes.
- **Docs wrap-up:** CLAUDE.md's current phase, `docs/tournament.md` status and its open points (24), the full
  regression in the repo (`tools/headless/regfull.sh`, `docs/testing.md` "Full regression"), INDEX entries for
  `tny_hpbars.c`, `regfull.sh`, `ch1_room_forest.txt`.
- **The fighters' dialogue is in (Ryan's approved plan, `docs/tournament-dialogue.md`):** before every 1 v 1 / 2 v 2 /
  challenge / co-op final the other side opens and your fighters answer (rivals, meeting yourself, teams, defaults);
  the winner speaks after the result; Start skips. The Rumble's announcer has the plan's round, headliner, cleared and
  result calls (the calls during a round wait: a dialogue box stops the fight). `tny_talk_hook` in `tny_talk.c`.
- **Tournament dialogue planned (for Ryan's review, not built):** `docs/tournament-dialogue.md`: Budokai-style lines in 1 v 1
  and 2 v 2 (every fighter's own, rival exchanges, meeting yourself, team lines), the announcer only in the Rumble.
- **Polish pass 2: the tournament as scenes (branch `tny-polish2`):** every scene change in the ring happens behind
  a curtain (fade to black, change, fade in): the trip from the waiting room (its menus chain through black, no
  scrambled frame of the map load), the bracket back to a staged ring (players on their side, the opponent walking in
  from off screen; no snap, no pop), the end (bars slide away, the fallen keep lying through the line and the pop-ups,
  they leave in the dark), the co-op turn reloads, the trophy (the winner centred, facing the crowd), the challenger,
  the way out. The Rumble's pack walks in, the fallen blink out; the duel final faces the two players off before it
  starts; the announcer stands where the camera shows him; A no longer punches between fights; overhead HP bars only
  in a fight; the bracket screen's one blank frame is gone; Yamu's scrambled body (4bpp attributes on 8bpp frames,
  Kid Buu's victory pose too) is fixed in `buu2log2.py`. The dialogue seat `tny_talk_hook` (before the call, after
  the result line) is in place, doing nothing yet. Films: `tools/headless/tny_flow.py`. `docs/tournament.md` 23.
- **Sprite leftovers (polish2-art):** Yakon, Broly and Janemba lie on their side (Broly / Janemba turn another
  recoil frame, Yakon, drawn only from the front, a turned frame with the limbs drawn in: `lying.tuck_limbs`); King
  Cold's and Cooler's knock-down (groups 3 / 20) is their recoil then that lying frame, not Cooler's feet-first death;
  so is every import whose anim 17 is no fall (Broly, Janemba, Kid Buu) and Yakon's, Pui Pui's, Evil Buu's; Videl's
  hair column is back; Roshi's floating fists by the head are gone; the Buus' victory pose has no steam cloud; Yamu
  (293 is the only Yamu in Buu's Fury) gets his black hair tuft. `docs/sprites.md` "Sprite leftovers".
- **No mirror matches with a tournament pick (Ryan: picked Yamcha, met Yamcha in round one):** the engine's pool
  (`pool_of`) and the Rumble's headliner skip the players' picks; last tournament's picks are cleared first
  (`tools/headless/tny_nomirror.txt`: three seeds, Yamcha only in player 1's seat).
- **Second pass on Ryan's playtest:** a fighter knocked out mid-fight now lies in the same pose as at the line
  (`tny_lie_pose()` in tny_engine.c, used by tny_moves.c `fallen()`: the lying table first; before, bodies without a
  lying group 12 stood in their old group-12 / knock-down frame, "the flying animation", once the line ended). Krillin's
  dash: the pasted head never sits above that frame's own shoulders (`krillinsprites.py`; the back-view dash had no
  face to find and floated a row above a dipping body); `headcheck.py` on 161: 0 floating frames.
- **Overhead HP bars in the ring (Ryan: "should we display the hp of the other fighters during the royal
  rumble?"):** a small bar over each Rumble fighter's head (and a 2 v 2 partner's), green / yellow / red as it drains;
  1 v 1 keeps the big boss bar (`src/coop/tny_hpbars.c`, `docs/tournament.md` 19).
- **Art fixes from Ryan's playtest (branch `tny-artfix`):** Chi-Chi's head sits over her body, whole, in every facing
  (anchored by the body, frames widened where it stuck out; her tabard in side views and the victory pose); Roshi's head
  anchor and back-view kicks fixed the same way. Every tournament body lies down for real at a match's end (Buu lie-down
  frames, turned hit-stuns via `tools/lying.py`, the generated table `tny_lie`; the loser lies in a side facing).
  Spopovich's animation remapped (full walk, side-view crouch and grab, flex); every Buu import's hit-stun is its hurt
  anim, not its run. Sheets `tools/tnysheet.py`, films `tools/headless/tny_film.py`. `docs/tournament.md` 20.
- **Tournament fight fixes (Ryan's playtest, branch `tny-fightfix`):** tournament opponents get knocked back by
  player combos (the stock set-21 reaction slid them 7-12 px on the first punch and then held them in place: Yamcha
  stayed at 288 px through five more punches; now three punches move him ~90 px, the finisher 40); a fighter at HP 0
  falls, lies still and is out of the fight (he kept fighting at HP 0: Rumble zombies; a Rumble is now finished by real
  hits round by round); Spopovich and Yamu steal ki only from half HP down and turn it into HP (25 ki = 10 % of max HP);
  as players both have Energy Steal (new ability 24: a dash and a grab, 20 % ki back, Spopovich at half HP 8 % HP) and
  new numbers; a tournament playable is built on the party's best numbers (it was player 1's own slot; player 2's pick
  was built on player 1's pick); a thin beam outliving its fighter no longer jumps through his freed kit. Seen, not fixed: Yamu as player 1 in a co-op 1 v 1 draws scrambled (also on main).
  `docs/tournament.md` 21, `tny_fightfix.txt`.
- **Heads stay on (Ryan: Krillin's head popped off in his dash):** `krillinsprites.py` measures the chin per frame (the
  lowest face skin under Goku's hair) instead of reusing the idle frame's, so leaning and crouched frames no longer
  float the head. `tools/headcheck.py` flags detached heads; a dash film of every playable row (22-66) checked by eye.
  The Buu imports' dash group (13) now plays their run (was an arms-up frame). F8 / F9 drop-ins come powered up
  (`dropins.py`: max HP x3, ki and stats x2).
- **Easter eggs:** Yamcha knocked out in the infirmary's last bed; a crack behind the courtyard's flowerbed into a
  hidden arena (Buu's Other World Stadium) where Pikkon gives a hint and a Senzu bean. The waiting room holds seven
  (eight hung the Champion Rumble test). `tny_eggs.txt`, `docs/tournament.md` 17.
- **Crowds and the patient (Ryan):** the waiting room shows up to seven of today's competition (not unlocked, no Roshi),
  the courtyard the unlocked fighters; General Tao named for his cyborg body; an injured man in the infirmary's first
  bed with player 1's line. `tny_crowd.txt`.
- **The grounds' people (Ryan's first look):** Roshi with advice beside the food stall, vendors behind the stalls, the
  reporter in a suit with a cameraman and the ZZTV van (`tools/vanart.py`), a woman fan relabelled, a woman nurse; the
  waiting room shows unlocked challengers and the newest tier first. `docs/tournament.md` 16, `tny_npcs.txt`.
- **The tournament runs as scenes (Ryan):** no free movement or moves in the ring between fights (only A for the
  lines; Start / Select blocked as before); the players stay in the ring from the first match to the trophy.
- **Tournament polish (branch `tny-polish`):** the ring presentation (the announcer, sprite 230 with his portrait,
  at the ring's edge between fights; both sides walk in from the platform's edges through the stock script commands;
  his call; at the end the loser lies down and the winner poses while he calls it, poses held through the line; the
  Rumble's pack enters after he leaves), the hidden fight's alternatives (one rule: the challenger, else the
  tournament's alternative while locked: Champion Rumble -> Majin Vegeta, Legend 1 v 1 -> Goku (Buu saga), Legend
  2 v 2 -> both, Legend Rumble -> Super Buu's final form until beaten once), Android 16 and Super 13 as opponents on
  their own paths with the tier's numbers (Super 13 kneels in the ring, no explosion), the giants' faces (cropped
  heads on the select grid and the unlock board, half size on the bracket and the Rumble board). Test
  `tools/headless/tny_polish.txt`; every `tny_*.txt` and ch9_gero, cell_games_1p, duel_end, a16_moves pass on the
  debug ROM. `docs/tournament.md` 14.
- **Tournament engine (branch `tny-engine`):** `src/coop/tny_engine.c`: the pool (tiers on flags 85 / 136 / 191 / 382,
  confirmed in the scripts; no mirror matches), the director's flow from CoopCall 23 (tier, division, Quick / Full,
  select), random brackets with off-screen simulation, matches in the ring spawned from RAM records on stats
  160 + fighter id (tier-scaled, never twinned), full heal and the 1 HP rule, co-op 1 v 1 turns with a duel final,
  2 v 2 as four teams, the Royal Rumble's rounds and headliners, prizes (+3 capsules, Senzu), an EXP trickle, the
  global record on the save chip (EEPROM 0x1E00), beat-to-unlock, the hidden challengers (Uub / Vegito conditions),
  pop-ups and the story watch (after the first visit). Player 1 changes body only through a ring reload. Test
  `tools/headless/tny_engine.txt`; regression (ch9_gero, cell_games_1p, duel_end, a16_moves) unchanged.
  `docs/tournament.md` 13.
- **Tournament screens (branch `tny-ui`):** `src/coop/tny_ui*.c`: a full-screen modal framework on the save pad's
  switch-screen recipe (stock fades, our `Modal_Run` object, the map's entities and OBJ VRAM allocator set aside
  and restored, a bitmap BG for panels and text, stock Portrait faces, 64 x 64 dialogue portraits as OBJ), the list
  box, the character select (four tabs, pages, black "?" silhouettes, portrait and name; player 2 on the second
  pad), the bracket (Quick / Full with pages; results animated: loser greys, winner slides, quick slides for the
  rest, "GOHAN vs FRIEZA", the champion), the Rumble board, the unlock board (CoopCall 28, 1), the pop-up (a
  narration line in the dialogue box). Test `tools/headless/tny_ui.txt` (every screen, no OBJ VRAM leaked, display
  registers restored); regression identical to main. `docs/tournament.md` 12.
- **Tournament grounds built (branch `tny-grounds`):** Papaya Island as zone 15 areas 11-16, Buu's Fury's zone 7
  imported whole (plaza, street, courtyard, infirmary, waiting room, ring; `data/maps/papaya_*.json`), a world-map
  landing open from the start in the island sea at (1260, 1820) (the plan's spot is desert on our map), both
  save pads on Buu's Capsule Corp pads, the first-visit welcome (flag 441), a crowd of stock townspeople, the
  announcer (art-buu's sprite 230 or a stand-in), the director (CoopCall 23 with a fallback line), the unlock
  board (our art, CoopCall 28, 1), the waiting room's fighters (CoopCall 30, 0; test command 30 forces the Rookie
  pool), the ring sealed for the engine (`src/coop/tny_ring.h`). `mapbuild.py` gained npc records, script
  payloads, trigger activations and an on-load script; `spriteclone.py` emits `sprite_index_count`.
  `docs/tournament.md` 9b, test `tools/headless/tny_grounds.txt`.
- **Tournament playables (branch `tny-playables`):** every `TR_BEAT` / `TR_CHALLENGER` fighter (38) has a display row
  (29-66; limit 80) and a kit: `tny_play_row` / `tny_play_entry` (`src/coop/tny_play.c`: the lead's level, per-fighter
  HP / EP / STR / POW / END percentages, 0x7B, four abilities from 0-23). Player-layout bodies 235-244 for the LoG2
  enemy sets (Yamcha, Tien, Frieza, Mecha Frieza, Tao, Android 13 / 17 / 18, Perfect Cell, Cooler) by
  `tools/tnyplayables.py` (the a16p recipe, arrays padded to Goku's frame counts, `TNY_ART`); Yamcha, Cell and
  Cooler fire the Kamehameha (a group 18). Missing art degrades to Hercule's 72. `p2_bind` rebuilds player 2 when
  the new body has another OBJ VRAM size (a 64 x 64 one overran the old slot's buffer and crashed).
  `tools/headless/tny_play.txt`: all 38 as player 2 and as player 1, walk, punch, four abilities each, no crash;
  regression (ch9_gero, cell_games_1p, duel_end, a16_moves) output identical to main. `docs/tournament.md` 10.
- **Tournament moves (branch `tny-moves`)**: `src/coop/tny_moves.c` gives every opponent and challenger his kit
  (`tny_kits[]`, one row per fighter) from a move library written once (beam, ball, homing, volley, wave, nova, rush,
  teleport, stun, heal, drain, regen, transform, summon) and adds Rumble mode (fighters hurt fighters of other sides,
  70 / 30 target weights, no EXP for NPC kills). Transforms and spawns check the body against the AI set's pose
  groups (Mecha Frieza's sprite 49 crashes under set 21). Every AI set of the roster ran in Rumble packs without a
  crash; tests `tny_moves.txt`, `tny_rumble.txt`; `docs/tournament.md` 10.
- **Tournament art: Buu's Fury imports (branch `tny-art-buu`):** 28 fighters (sprites 195-222: Spopovich to the Buu-saga
  Piccolo, the three forms of Super Buu, Gotenks and Goku) and the announcer (230) converted by `buu2log2.py --spec
  data/tny_buu.txt --fit` into the second ROM blob (about 950 KB), with 29 dialogue portraits (140-168,
  `tools/tnyportraits.py`) in the roster's portrait column. Records checked by eye: Kibito 148, Pikkon 214, Evil Buu 32,
  Goten 114, Kid Trunks 260, Gotenks 116, Vegito 92, Super Buu (Gotenks) 41, the announcer 8 replace the plan's
  guesses. Partial sets mapped by hand; LoG2-sized hurt boxes (Buu's own let 20 of 28 dodge punches); Yakon recentred.
  Test command 8 accepts an EWRAM record. `tools/headless/tny_artbuu.txt` spawns, fights and hit-tests every one;
  regression unchanged (`docs/tournament.md` 4e, `docs/testing.md` "Tournament art").
- **Tournament art-new (branch `tny-art-new`):** King Cold 185, Master Roshi 186, Chi-Chi 187, Videl 188, Chiaotzu 189
  built from existing bodies by `tools/tnysprites.py` (Cooler's set with Cold's head and a cape; Krillin's body with
  Roshi's head, beard and shell; Android 18's set with Chi-Chi's / Videl's heads and outfits; kid Gohan's set with
  Chiaotzu's head), one player-layout record each that also runs on AI set 21, all in the second ROM blob (about
  185 KB); portraits stock (70, 80, 43, 42) plus Videl's 127 from Buu's Fury. Tested headless
  (`tools/headless/tny_artnew.txt`): each fights 10 s on set 21 and falls, the four normal bodies play as player 1.
  Older sprite notes corrected (Roshi is 88, Chiaotzu 32, Chi-Chi 33; Buu 55 Chiaotzu, 56 Chi-Chi, 276 Videl; a
  player record's group 2 is the hit-stun). `docs/sprites.md` "Tournament fighters (art-new)", `docs/tournament.md` 9b.
- **Tournament build started** (Ryan: "deploy a team"): the contract on main (`src/coop/tourney.h`, `tourney_data.c`,
  `tourney_hooks.c`), a 0x400-byte `tourneyram` region (the heap cap now ends at 0x0203EC00: `patch_rom.py` 0xF8FE),
  a second ROM blob for art (`rom2` at 0x08E00000, `patch_rom.py --art`), allocations in `docs/ids.md`; seven
  sessions build the pieces (`docs/tournament.md` 9a). Full regression unchanged on the foundation.
- **Tournament plan closed** (Ryan): no mirror matches; Rookie's pool of 13 (King Cold, Master Roshi, Chi-Chi,
  Videl, Chiaotzu to build; Tao, Spopovich, Yamu as regulars); the unlock board (silhouettes with conditions);
  a global unlock record; Quick (8) / Full (16) at the director; no ring-outs; full heal every round; capsules,
  Senzu and a small EXP trickle; the Rumble's rounds and headliners per tier; the hidden challengers re-dealt.
  `docs/tournament.md` is the plan; nothing built yet.

## 2026-10-24

- **Buu's Fury's map table read (branch `buu-maps`):** its MapEntry table (0x0808E2E0, 452 rows, LoG2's layout) and
  UTF-16 name table (0x0806BCE8) are decoded; `maplib` picks the game from the ROM header (`Game` profiles) and
  `python tools/mapexport.py --buu --list` names every Buu map with its variations' addresses and sizes
  (`build/maps/buu_maps.txt`); `--map Z/A ... --sheet` renders several maps into a labelled contact sheet. The World
  Tournament grounds (zone 7: plaza with or without Bulma's plane, street, courtyard, infirmary, waiting room with
  the save pad, the ring, the ring with the smashed wall) and the Other World Stadium (1/20) are rendered in
  `build/maps/buu/tournament/` with their exits (one chain, 7/5 the hub); Broly's crater is 8/71 "Giant Crater" v2
  and the ship's room 6/6 "Hyperbolic Time Chamber". `docs/maps.md` section 10.
- **Tournament mode planned** (Ryan): `docs/tournament.md` holds the decisions (Papaya Island from Buu's
  Fury, a landing south-west of West City, 1v1 / 2v2 (co-op only) / Royal Rumble as survival rounds, a
  progression track beside the story, tiers, three unlock kinds, the select and bracket screens) and the
  engine facts (hit types, targeting, the OBJ VRAM cap, the save chip's free space). Buu's Fury's map table
  (0x0808E2E0) and name table (0x0806BCE8) were found; a side session builds the lister and renders.

## 2026-10-21

- **The big Saiyan ship with a door (Ryan):** the ship is 256 x 160 map art drawn by code (`tools/shipart.py`), not
  sprites (twice the old 128 x 64 would take all of OBJ VRAM; sprites 171 / 172 freed): the backyard's variation while
  it is parked (zone 15 area 10, `data/maps/yard_ship.json`; `map_variation_hook` on `FUN_0800EB4C`,
  `src/coop/shipyard.c`) and painted into New Planet Vegeta's landing zone (Goku's pod crater scenery removed for the
  tile slots). Its open door and ramp are walkable: Paragus steps out of it, the players walk in to board and walk out
  on arrival and at home (flag 379). The door now works right after Paragus' scene (its trigger had a flag-377
  condition, tested only when the map loads, so it stayed off until the backyard was entered again); his scene no
  longer replays. Paragus and the others ride in the room both ways and get off first; on New Planet Vegeta they wait
  at the ramp's foot for the welcome, then walk ahead to the basin. Krillin, Yamcha and Puar (the wait's backyard
  NPCs) moved off the ship's spot. `mapbuild.py`: `png` `"draw"`, `art_footprint`. `broly_ride.txt` rewritten.
- **Android 16 as a player (Ryan):** he was stuck on Ki Blast. The L cycle (0x08004284) moves to the next
  ability whose "learned" bit (flags bits 3-6, one per ability_list index) is set, and his flags were 0x43
  (only Ki Blast's). Now 0x7B: Rocket Punch, Afterimage Rush, Big Bang and Ki Blast all cycle and fire for
  either player. A little weaker as a player (the boss is untouched): HP 160 -> 140 %, strength and endurance
  150 -> 130 %, power 110 -> 100 % of Krillin's, growth row 7 lowered (360-560 / 280-480 / 360-560). Saves
  from before get both once (`a16_frame`). Slot 7's status page now has a technique icon pair (a rocket
  fist, the ki ball): a slot with technique bits and no pair crashes the stats page. `a16_moves.txt`.
- **Drop-ins** are saved 300 frames after their warp (F3-F5 and F7 were saved mid-load; F7 stayed on the
  Map Test spot in mGBA).

## 2026-10-20

- **Duel endings (Ryan):** a duel's end refills both players' HP and ki and shows "Player N wins the duel!" before
  the duel's own ending (the dojo's sparring match keeps its "X wins the sparring match!", `DUEL_OWN_WINNER`). The
  final blow already never ended the game. `duel_end.txt`.
- **The Broly ship ride (Ryan):** the ship doubled (128 x 64 as two 64 x 64 halves, sprites 171 / 172; 8bpp attr bit
  set, the stock collision box kept so the walks into it still finish); the players board through its door, the
  flight shakes a new interior (zone 15 area 9, Buu's Fury's round room without its Capsule Corp pad) and lands,
  its door leads out to New Planet Vegeta; the ride home after Broly; the ship stays parked. `broly_ride.txt`.
- **Ryan's F4 batch:** tougher Cells and Juniors (`hp_pct` / `speed_pct` boss rules), six Juniors with two each for
  Vegeta and Trunks, fight 8 drawn to 0, the beam struggle restaged (helpers behind, beams capped at the clash,
  the second Cell explodes, Hercule stays), Super Saiyan 2 Gohan on the Super Saiyan 2 class, Roshi's dojo tougher
  by map with "a special treat", and the drop-ins with the earlier story's flags plus an F7 for the Broly chapter.
- **Android 16 selectable (Ryan's F3 test):** after the workshop scene 16 stays in the party and selectable on the
  save pads (the players trade Krillin and 16) through the rest of the wait; `CoopCall 12, 1` takes him out at the
  Cell Games' start. Alone, player 1 is 16 after the scene, Krillin an actor by the table. `ch9_gero.txt` checks
  slot 7 after the chapter.
- **Super 13 (Ryan):** 14000 HP (9800 alone, was 5500) and a five-beat transformation (surges, his line, the
  shaking mountain, the white-out reveal with his music, a new boast). **Kill EXP to the last hit:** the damage
  calculation notes the player behind each hit (a ki blast's owner too); kills by ki blasts no longer go to the
  player the enemy targeted. `exp_credit.txt`.
- **Keep Goku restored** (Ryan's F6 test: no haloed Goku to pick): the Cell Games' restated end script (entry 53)
  ran the stock `ClearCharacterInPartyFlag 4`, bypassing the old byte patch at 0x3EC738, so Goku left the party
  after the Games. The generator now keeps him (`SetCharacterInPartyFlag 4`); he shows with his halo on the save
  pad's Switch Characters screen. Both Cell Games tests check his flags (0x0203F090 = 7f).
- **The summit (Ryan's F5 test):** four breakable rocks (`mapbuild.py` `rocks`: stock decoration + item, the large
  rock's drop) and, after Super 13, the fade back to Dende's Lookout where the finale plays by itself. The drop-ins'
  F5 / F6 now come from the Cell Games played through (Goku's halo, Super Saiyan 2 Gohan).
- **Ryan's drop-in play-test fixes:** old Hercule travels with Trunks through Goku's landing (behind him, with
  the group, hanging back at the crater's rim for his "Psst!", back with everyone); the workshop shows 16 on
  Briefs' table until he wakes, then a fade to an empty table with 16 standing beside it (the stock on-load
  shows the body decorations only before flag 420; no standing double); the Cell Games ring lets only Goku
  through, at any level; the camera follows Hercule out and pans to Cell; Gohan flies into the ring and can go
  Super Saiyan 1 (teen row 2 from the Games' start).
- **Gohan walks and flies in for his scenes** (Ryan: he appeared out of thin air): the pop-in stand-in is gone.
  When nobody plays Gohan, `ch1_opening` stages him as an actor (sprite 55) guarded by the new CoopCall 22: he
  walks up with the Z fighters at Frieza's landing, stands with them on the return, flies in with the group to
  meet Trunks, walks up to Trunks for "how do you know my dad?" and kneels for Goku's landing; "Hey dad!" names
  the lead. With a player on Gohan (alone or as player 2) there is no actor. `scene_actor.txt`; the runner's
  `entrec`.
- **Cutscenes cleaned up** (Ryan: the swap made scenes jumpy; the lead should only walk in for cutscenes): no
  more swapping and no follower in free play. Speaker-1 lines show the story's lead's portrait when someone
  else plays (the portrait getter re-implemented); alone, the lead first popped in as player 2 for the scenes
  that give him lines (replaced the same day by the scene actor above). The summit's per-character lines got their own speaker ids.
- **Older saves:** no lead noted yet reads Gohan (Ryan's save from before the lead was noted showed no Gohan and
  Krillin's portrait on Gohan's line); a downed player 1 whose player 2 leaves for a companion is a game over.
- **Scenes alone as someone else** (Ryan: Gohan missing from Frieza's landing while playing Krillin, and Krillin
  saying "how does he know my father?"): a scene now runs with the story's lead as player 1 and your character
  beside him, then puts you back (`companion.c`, the sequence start / end re-implemented). With two players the same:
  a player 2 on the lead trades for the scene, another player 2 stays. `scene_swap.txt`, `scene_swap_2p.txt`.
- **Ryan's test, round 3:** alone, the story's lead follows as a companion when you play someone else (Gohan with a
  player who switched to Krillin; the lead is noted by wrapping the VM's SetActiveCharacter steps, flags
  464-467); the companion never counts as a player for the rules. Frieza's landing (`ch1_frieza_landing`) has
  old Hercule with Future Trunks: he arrives with him, King Cold and Krillin do not know him ("who's that old guy
  with the afro?"), he knocks out one of Frieza's soldiers himself, catches up at the landing site ("I can't
  fly, remember?") and leaves with Trunks.
- **Ryan's test, round 2:** the sprint bumped on open ground (our 4-way walk port passed no box to the collision
  check; the sprint is the only user of that state); old Hercule now walks with Trunks in the prologue alone
  (`companion.c`: player 2 with a follower pad, HUD hidden) and talks with Buu's Fury's Hercule portrait (126) in
  the prologue, at Future Trunks' visit and in the epilogue. Our notes' state table had the sprint and the walk
  states mixed up; corrected.
- **Scene-ending sweep** (Ryan: find more like the chair lock): every scene we edited compared with the stock steps
  it cut (a reviewer expanded every `stock` / `stockseq` line). Fixed: the forest spirit fight kept the camera
  panned to the clearing's top (now `SetActiveEntity 0` after the fight starts); the wishes left Gohan as player
  1 (stock entry 0's `SetActiveCharacter 0`): the party and players are kept with CoopCall 10 and restored after
  the scene. Everything else read clean; two play testers run the edited scenes headless.
- **1 Player / 2 Players at every game start** (Ryan): after Select Game, the first moment player 1 can move,
  "How many players?" (A one, B two); one player keeps player 2 out even with a second controller connected.
  `src/coop/players.c`, CoopCall 21; the runner gained `stepnz`. Tested on the play ROM both ways.
- **Ryan's first test (alone), chapter 1:** after Krillin's visit Gohan was stuck in his chair (the stock "sits down"
  step puts him inside the desk's collision, and the stock dream used to warp him out); now he gets up and walks out
  with Krillin. After the forest spirit the two stay in the clearing: behind the white fade the scene moves to the
  real clearing (zone 2 area 3, the same layout as the fight's area 8, which has no way out) instead of the cave
  mouth. Test: `tools/headless/ch1_room_forest.txt`.
- **Final pass before the first playthrough** (Ryan: "clean it up with the team"): four reviewers (balance,
  bugs in the new mechanics, softlocks / save traps, docs) and the fixes: the Broly arena's save pad removed
  (Ryan; the boarding question is gone again); balance alone and together (`docs/coop-design.md` "One player":
  pairs 50 % alone, Android 16 45 % alone, lone bosses 180 % in co-op, difficulty numbers alone, halving the
  players' damage rejected); seven revive / drop-out fixes; the Time Chamber door's rect; Broly's lines about the
  pad; docs cleaned (INDEX, ids CoopCall table, story status, ch8_arctic moved to `data/archive/`), the p2 input
  script's fallback address, `coop_state.gdb`, README; `PLAYING.md`, a guide for the players.
- **Polish pass** (Ryan: "a full pass and polish"): two read-only audits (every line of our dialogue; every
  story flag, gate, star and journal condition). Fixed: the Broly arena's save pad is gone (Ryan: the arena has
  no way out until Broly falls, so a save there could trap a weak party); the world map's arena star / marker and the journal's "Enter the Cell Games" wait for
  the Gero chapter (421) like the landing; the Lookout's star is off during the Arctic quest; a journal line
  points to Dr. Briefs' workshop at the wait's start (50 journal quests); dialogue: 18 was never dead (the
  summit), 13's "Remember me?" to Piccolo, Krillin had not seen 13, the second Cell's "Twice the perfection!"
  is his and not a double taunt, US spellings, punctuation and names; pages over 90 characters split (a box
  holds four lines, about 100 characters); the docs on the flags a new game clears (400-503). Ryan's own
  dictated lines are unchanged. Tests: the whole suite in both modes.
- **One player and drop-in / drop-out** (Ryan: everything must work alone and together; story pairs stay alone):
  the Cell Games' player-2 fights play on player 1's pad alone with "<character> fights!" cards; player 2's
  entity leaves when its controller goes away and returns with it; story pairs at 70 % HP and two bars alone;
  the summit's partner line, the dojo mat, the gym's team lines and the skipped duels read right for one
  player; CoopCall 14 op 2 no longer reads past the name table. `docs/coop-design.md` "One player".
- **Revive and difficulty** (Ryan): a player at 0 HP goes down instead of dying; the partner holds A beside them
  for 3 s (a yellow bar, the body glowing) to get them up with 30 % HP; a red countdown with the seconds runs
  10 s on Normal, and running out (or both down) is a game over (`src/coop/revive.c`, `docs/coop-design.md`
  "Revive"). Easy / Normal / Hard is asked at a new game's first scene (flags 460 / 461) and changes enemy HP,
  damage, speed, twins, boss HP, the revive time and drop rolls (`src/coop/difficulty.c`, "Difficulty").
  Tested headless (`revive.txt`, `difficulty.txt`, and the story tests). Test command 10 `DOWN`.
- **Pre-play check fixes** (Ryan): the journal gets our chapters (`tools/gen_journal.py`, `docs/scripts.md` 2.6:
  Gero's computer, Broly's ship and trip, the Arctic, back to Dende, Dende's question; "Talk to Dende" ends with the
  wishes); Super 13's fight plays a boss track (music 30, Broly's) and the summit's own music after; Broly's
  lines that assumed the Games were ahead (Vegeta's "little tournament", Trunks' "only days away", "Cell won't be
  any easier", Piccolo's "days we have left") now fit before or after them. No refills between the Cell Games
  fights (Ryan: harder is better): the arena's rubble already drops HP / EP pickups (`083EE6A8`, items on maps
  324-326). The coop ELF relinks when the Makefile changes.

## 2026-10-19

- **The twin-Cell "stall" fixed** (`twin-cell-stall`): it was a crash, and it happened in real play. Player 2 holding A at
  the end of a punch read player 1's special melee page, so Hercule (no pose group 16) played a null frame whose
  garbage size DMA'd over both players and the HUD, and the next draw jumped through a zeroed vtable. `wrap.c` now
  reimplements the attack end (`0x080085AD`) with each player's own slot and only for sprites with group 16
  (`docs/coop-design.md` "The twin-Cell stall"). The Makefile's lost `ssj2_sprites_data.o` recipe is back (a clean build
  failed to link). New: `tools/headless/p2_special.txt`, and the runner's `watch` / `breakpc` / `trace`. The twin Cells
  die in 37-49 s in 6 of 6 autopilot runs; `cell_games.txt` passes.
- **Super 13 merged and in the summit** (`super13-boss`): the summit scene swaps 13 for Super 13 (sprite 180) after the
  absorptions, his line uses portrait 122, and the fight is record 11 with stat 145. The win-stat test hook now also
  matches Android 16 and Super 13 (their own vtables), and the Makefile regenerates the portrait table when the
  extra-portrait list changes (`$(BUILD)/gen/portraits.stamp`; a stale table showed garbage for portrait 122).
  `arctic_summit.txt`, `cell_games.txt` and `postgame.txt` pass headless.
- **The post-game on the Lookout built** (`data/story/postgame`, generated by `tools/gen_postgame.py`; `docs/story.md` 4i):
  Yamcha's wish, Hercule's tease, the explosion and 18 leaving (the Arctic opens), Dende's reminder, the finale, the
  Buu's Fury question (CoopCall 18, a yes / no question in a text box), the talk show, credits and the new epilogue with
  old Hercule. Merged on the way: `arctic-route` (the arctic climb, ridge pad, summit, world-map landing) and
  `ssj2-gohan` (Super Saiyan 2 Gohan, party slot 8, `PARTY_SLOTS=9`), who joins at the end of the Cell Games.
  Tested headless (`tools/headless/postgame.txt`). The Arctic summit is built (`data/story/arctic_summit`,
  `tools/headless/arctic_summit.txt`).
- **The Cell Games built** (`data/story/cell_games`, generated by `tools/gen_cell_games.py`; `docs/story.md` 4h):
  solo fights with title cards (`src/coop/cellgames.c`, CoopCall 15), Goku as player 1 then on player 2's pad,
  Hercule subbed in, Gohan + Hercule, four Cell Juniors fought by Krillin / Piccolo / Vegeta / Trunks
  alternating pads, Hercule's retreat and return, 16's bird line, two Perfect Cells (stat 140, sprite 162, a
  record copy of 30), the two-on-two beam struggle with held beams (CoopCall 16), the ending without Hercule's
  join and with Goku's halo, the ring barrier for anyone at level 30 (Goku only, any level, since 2026-10-20), the arena gated on Gero's computer.
  Fixed on the way: the co-op leash kept players 20 px under a map's top edge, so top-edge doors (the ring,
  Gero's lab area 47) could not be reached in co-op. Tested end to end headless (`tools/headless/cell_games.txt`,
  new runner command `stepz`, test command `COOP_CMD_WIN_STAT`).
- **The arctic route** (branch `arctic-route`, worktree `F:\MeltyCreations\log2-arctic`; `docs/story.md` 4i,
  maps and access only): the arctic landing (zone 15 area 1) lost its Vegeta barrier and the old
  Android 13 encounter's sources; its cave is now a door up the mountain and its flight spot sits on a
  grass patch (Snowy Highlands' landing art). New maps from Snowy Highlands pieces: two climbs (15 / 5,
  15 / 6; wolves, lions, birds, bandits, tiger bandits copied from the stock records with their item drop),
  the ridge with the save pad (15 / 7), and the summit (15 / 8), a 720 x 592 clearing for Super 13's battle
  with sideline room (spots in `docs/maps.md` 9a). The world map has a new landing on the snowy island in
  the far north (`data/story/arctic_route.*`), there only while flag 381 is set, with the minimap star while
  382 is clear (both flags are the post-game chapter's to set: the explosion, Super 13 beaten). Every arctic
  map is named "The Arctic": `ui_strings` gained a place-name block (id 356, `tools/krillinsprites.py`
  `PLACE_NAMES`), which the save menu now reads too (`party_save.c`). Tools: `mapbuild.py` fills with
  `"anchor": "map"`, stamps with `"recolor": false`, enemies with `"action": "like"`; the headless runner's
  `reset`; `tools/headless/arctic_route.txt` and `objfree.py`. Verified headless (`docs/testing.md` "Arctic
  route"): no landing without 381; star and plain marker; landing, every exit both ways, twins on both
  climbs, OBJ VRAM >= 15.6 KB free, a save on the ridge pad and a Continue back to it, both flight spots.
  Not verified: the world-map name label (not seen for stock sites either), the wide view (the WIDE=1
  build builds, not run), real play and the balance of the climbs.

- **Super Saiyan 2 Gohan as his own party member** (branch `ssj2-gohan`, worktree
  `F:\MeltyCreations\log2-ssj2`; `docs/hercule.md` 5d, `docs/party-8-slots.md`): `PARTY_SLOTS=9` is the
  default, slot 8 empty until `ssj2_join()` (CoopCall 20, proposed for the Cell Games chapter's end, then
  the message line) writes him at Gohan's level with Gohan's HP / EP x1.5 and stats x1.7, growth row 8 about
  twice Gohan's, abilities Kamehameha / Masenko / **Super Saiyan 2 Burst (23)** / Ki Blast. Display row 28
  (Gohan's row 3 with sprite 58 and the stock portraits 61 / 12), sprite 58 repointed to `ssj2_record` (hurt,
  lying, tumble from 59), status title "SSJ2 GOHAN" with Gohan's technique pages. Slot 7 stays the duel
  clone's (`DUEL_SLOT` fixed). Eight-slot saves migrate to the nine-slot layout on the first Select Game.
  The story-flag bank moved to 0x0203F108 (headless `FLAGS` variable; `ch9_gero.txt` and `peek.gdb`
  updated). Fixed on the way, all also on main: the pause menu's tab strip read past its image tables
  with 7+ members (garbage beside Gohan's title; with 8, Android 16's chapter included, a crash stepping
  onto Gohan): `status_tabs_hook`; player 2's beam abilities followed player 1's B (Kamehameha never
  fired, Masenko charged forever) and a Select switch in that state crashed: `wrap.c` hooks and a guard in
  `p2_cycle`. Verified headless (join through a script, both players, switch and status screens with 8
  members, save / reload, old-save migration, a clone duel, Gero's computer, haloed Goku, old Hercule)
  and in fork slot 9 (both players' walk, combo and abilities).
- **Super Android 13, the post-game boss** (branch `super13-boss`, worktree `F:\MeltyCreations\log2-s13`;
  `docs/story.md` 4i; ready for the post-game chapter to place): sprite **180** (`tools/super13sprites.py`:
  Buu's Fury's 64 px Legendary Super Saiyan Broly recoloured per body part, per frame: blue skin, white hair,
  red-brown trousers, bare chest and forearms, black boots; his special poses as groups 21-25, the death in
  12; one wide hurt box), red-pink ki orbs (16 / 32 / 64 px), dialogue portrait **122** (Android 16's made
  Super 13); stat **145** and `src/coop/super13.c`: ki volley (alternating players), ki fan, deadly bomber
  (a giant orb over his head, slow and homing), ki wave (a slow beam head with a ki trail), ki nova (a shell
  blast when crowded), a once-only rage roar, combinations, partly homing orbs, poise, 55 % walking speed,
  and an explosion on defeat (96 frames, then gone; `CoopCall 17, 1` -> 3). Test commands **17** (spawn) and
  **18** (force a special, set his HP, toggle the autopilot); CoopCall **17** (tune, state, spawn). Measured
  headless (`tools/headless/bossfight.py`, `super13.txt`) against the twin Perfect Cells with a Cell Games-level
  autopilot pair: the pair stun-locks the stock Cells (22-31 s, at full HP) but narrowly loses to him (KO with
  him at 4-35 % in 8 runs; with HP refills it kills him in 58-88 s): 10000 HP, 48 / 64 / 56. No lag; OBJ VRAM
  never ran short. Seen in the wide fork (slot 7) against both players. Found: twin-Cell autopilot runs stall
  (entities stop, the frame counter runs) on main too (`docs/coop-design.md` "Super Android 13").
- **Sprite frame counts fixed for every generator** (branch `sprite-frame-counts`): `tools/sprites.py`
  `Sprites.frame_counts` now counts the run of valid descriptors (OBJ size, ROM blob of kind 0-2) up to
  the next array start of any stock record, replacing the gap guess that cut each record's
  highest-addressed array to 1 frame (100 stock arrays; `sprites.py --frame-diff` lists them);
  `halosprites.py` uses it instead of its own copy. Regenerated records: Super Saiyan Hercule 157
  (group 20 facing right 1 -> 4), Paragus 170 (group 20 facing right 1 -> 4), Android 13 165 (group 12
  facing right 1 -> 4), the Namekian 166 (group 22 facing right 1 -> 2); every other generator's output is
  byte-identical. Seen headless (`tools/headless/ssj_tumble.txt`, `docs/testing.md` "Frame counts"): on
  main, Paragus' tumble facing right overwrote the party block and jumped to an invalid address (SSJ
  Hercule's overflow happened to land on his facing-left array: wrong frames, no crash); with the fix all
  four records play every frame with the party block and entity list intact.
- **Haloed Goku** (branch `hercule-beam`), for after the Cell Games (art and rows only; the swap belongs
  to the chapter): `tools/halosprites.py` builds Goku (176) and Super Saiyan Goku (177) with the dead
  pose's halo on every frame (white on gold hair), display rows 26 / 27 linked like 19 / 20 (row limit
  now 28), `SetCharacterTransformation 4, 176` makes him dead. Buu's Fury has no haloed Goku (halos only
  on Bubbles and Gregory). Found and fixed on the way: `sprites.frame_counts` truncates some arrays
  (Super Saiyan Goku's group 21, the detransform, is 4 frames, not 1); the copy crashed the game on
  detransform until frames were counted by descriptor runs. The same truncation sits in the last
  array of SSJ Hercule, Paragus, the Namekian and Android 13 (follow-up). Seen headless: walk, attack,
  hit-stun, transform and back (`tools/headless/halo_goku.txt`).
- **Hercule's Kamehameha pose** (branch `hercule-beam`, worktree `F:\MeltyCreations\log2-beam`), for the
  Cell Games beam struggle (art only; the chapter is not built): `tools/herculesprites.py` builds
  `herc_record`, Hercule's record 72 with group 18 (the pose `NPCFireKamehameha` plays: charge, thrust,
  hold, 4 facings, Goku's 7-frame layout) from his own punch stance and idle frames with Goku's beam
  arms in his sleeve and skin colours; id 72 is repointed in the relocated sprite index, so every user
  of sprite 72 has the pose (no new id). Decompiled the opcode (state 30, the beam's per-facing
  offsets). Seen headless: the stock struggle with Hercule as player 1 (clash and Kamehameha, beam
  from his palms) beside Gohan's run, right / down / up facings, player 2 in the pose in all four
  facings, walking / punching / a sprite-72 actor unchanged. Found on the way: player 2 Hercule's
  second A press on Map Test 323 crashes with the stock record too (`docs/testing.md`). Details:
  `docs/sprites.md` "Hercule's beam pose".
- **Docs pass for faster agents:** new `docs/ids.md` (every allocated flag, stat, sprite, row, portrait,
  ability, CoopCall, test command, zone-15 area and RAM region, with the free ranges) and `docs/howto.md`
  (recipes: chapter, CoopCall, boss, sprite, portrait, playable character, map, test, parallel sessions);
  `CLAUDE.md` reorganised around a task-routing table; stale statements fixed across the docs;
  `docs/story.md` split into the current plan, `docs/story-rom.md` (stock ROM facts) and
  `docs/story-archive.md` (superseded options).
- **The ten-day wait merged into main** (8ef947c lookout-training, 8ae34a6 broly-chapter, 10f7e98
  gero-computer, e45c765): each branch's tests re-run on the merged build and passed. Merge fixes: the
  Broly calls to `coop_run_sequence` use the waves branch's two-argument form; Paragus' dialogue portrait
  and Android 16's status portrait both took id 120, so 16's moved to 121 and `krillinsprites.py` now
  asserts portrait ids are unique. The three entries below describe the branches as built.
- **Ten-day wait: Time Chamber training waves and Roshi's dojo sparring** (branch `lookout-training`,
  worktree `F:\MeltyCreations\log2-lookout`): `src/coop/waves.c` (ten fixed rounds of stock enemies,
  spawned on a ring around the players, the next round when none stands, state in `.party.wv` (0x0203F880 after the merge),
  no coop2 bytes) behind `CoopCall 13` / `14`; `data/story/wait_chamber` (the Lookout's chamber door opens
  from flag 157, Mr. Popo beside it with his line, "Round N" captions, "Training completed!"; the
  chamber's door now returns to the chamber room) and `data/story/wait_spar` (Roshi's offer after flag
  214, flag 440, the mat starts a players-only duel, winner by name, healed, back to the atrium).
  Measured: OBJ VRAM >= 6.9 KB free in every round (two Destroyer pairs had left 2.2 KB, so they went),
  at most 16 lag frames in 300. Tested headless end to end, round 3 in the fork. Per-round table and
  reward ideas: `docs/story.md` 4g; recipe: `docs/testing.md` "Time Chamber waves".
- **Broly side chapter of the ten-day wait** (branch `broly-chapter`, worktree `F:\MeltyCreations\log2-broly`,
  `data/story/broly`): Bulma walks in after Cell's broadcast with the news of a Saiyan ship (flag 400);
  in Capsule Corp's backyard, with Vegeta as a player, Paragus steps out of the ship and offers New
  Planet Vegeta, the trip's five board, the ship lifts off (flag 401; the party is kept in flags
  404-419); New Planet Vegeta = zone 15 area 3 with a new landing zone (the ship, a save pad, any of the
  five selectable); crossing the basin's rim brings everyone on screen, Paragus' betrayal, Broly
  (sprite 159) attacks; players 1 and 2 fight Broly (stat 115) + Paragus (stat 116, sprite 170) as a
  `BOSS_PAIR`; Paragus falling first makes Broly rage once (new `BOSS_RAGE`: full HP, +10 attack, +6
  defence, chase x1.3, a rage dialogue); both down: the planet explodes, a Capsule Corp debrief, fade,
  the party as before (flag 402). New art from `tools/brolysprites.py`: Paragus (Vegeta's 21-group set
  with grey hair and goatee), his dialogue portrait (id 120), the ship (Buu's Fury record 1, sprite
  171). Fixes on the way: `buu2log2` records now carry their real frame size (Broly's 64x64 frames had
  the template's 0x400 VRAM slot), a new game clears story flags 400-479. Tested headless (every beat,
  co-op and single-player, the rage numbers, a natural autopilot win) and the fight in fork slot 6.
  Details: `docs/story.md` 4g, `docs/scripts.md` sections 2.2b / 2.5 / 5, `docs/sprites.md` "Paragus and
  the Saiyan ship", `docs/maps.md` section 9, `docs/testing.md` "Broly chapter".
- **"Gero's computer" side chapter (branch `gero-computer`, worktree `F:\MeltyCreations\log2-gero`)**:
  Android 16 playable in the last party slot for the chapter (sprite 175 from sprite 8 and the boss
  record's groups, row 25, status portrait 121 (moved from 120 at the merge: Paragus took 120), Rocket Punch ability 22, `src/coop/a16player.c`, CoopCall
  11 / 12); `data/story/ch9_gero`: the workshop scene (16 repaired, the computer's signal, Krillin goes
  along, party Krillin + 16), the world-map star (actions 101 / 102 are the plain / star markers; opcode
  0x05 is OR), the generators under the waterfalls, the rubble 16 punches through, the basement door to
  the computer room, two Android 19s in the bunker (stats 120 / 121, `BOSS_PAIR`), the Android 13 file,
  the birds, home as Krillin + Hercule. Stock fix: area 47's top exit never fired. Headless end to end
  (`tools/headless/ch9_gero.txt`), bunker fight and Rocket Punch in the fork. IDs: flags 420-437,
  CoopCall 11-12, COOP_CMD 11, stats 120-121, sprite 175, row 25, ability 22, portrait 120 (121 after the merge); no CoopExtra
  bytes. Details: `docs/story.md` 4g, `docs/scripts.md`, `docs/maps.md` 9b, `docs/sprites.md`,
  `docs/coop-design.md` "Gero's bunker", `docs/testing.md` "Gero's computer".

## 2026-10-18

- **Boss models** (branch `boss-models`, worktree `F:\MeltyCreations\log2-bm`): Android 13 base form
  (sprite 165) and Cooler's Namekian servant (166) from `tools/bossmodels.py`; stats 110 (13 beside
  19), 112 (13 beside Gero), 113 (Namekian; 111 is main's forest-spirit Cooler); rules give them to the co-op twins of 19, Gero and Cooler.
  Tested in the fork with both players (spawn, autopilot fights, both-down in both orders, defeat
  scripts). Fixed: player 2 froze while player 1 was in the hurt state; under both-down the survivor
  keeps its model (Gero's script had despawned the wrong Gero). King Cold's sprite crashes as Cooler's
  twin because record 74 lacks the attack groups set 21 plays. Fork: per-slot helper dirs and process
  names, pause waits for the stop (no more gdb disconnects). Details: `docs/coop-design.md` "Android
  13, the Namekian servant and the boss-pair tests", `docs/sprites.md`, `docs/testing.md` "Boss pairs".
- **Chapter 8, Android 13 in the arctic (story-scripts)**: `data/story/ch8_arctic` through
  `data/maps/arctic.json`: `tools/mapbuild.py` now takes story content for built maps (`"sources"`,
  dialogue triggers, actor / enemy records with seq:NAME actions; `docs/maps.md`), since mapedit runs on
  the stock table before zone 15 exists. 13 meets Vegeta at the cave mouth behind the barrier, a
  half-health fight (new stat 114 and rule in `bosses.c`, no twin until Ryan picks his partner), he
  flies off, flag 376 for the post-Cell variant. Tested headless to the end of the fight.
- **Chapter 8, Cooler (story-scripts)**: `data/story/ch8_cooler`: in co-op Cooler introduces his Namekian
  servant before the fight (one co-op check after the three stock openings); both Piccolo gates stay
  and are reachable in the wait (flag 60 from chapter 2, Piccolo selectable after chapter 7). Tested
  headless: the Piccolo opening, the servant's lines, Cooler + Namekian with two bars.
- **Chapter 8, Roshi's gym (story-scripts)**: `data/story/ch8_gym`: the duos Yamcha + Tien and Krillin +
  Hercule (`BOSS_PAIR` rules on the sparring stats 106 / 98 / 64, only used in that room), the "come
  back with a different team" refusal when a player is Hercule or Krillin (new `CoopCall 8`, P2Slot),
  and the animal-ninja finale in three rounds (eleven kinds at once ran out of OBJ tiles; flags
  363-375). The bestiary table at 0x086F8E40 ({name, description, sprite, portrait, stat}, 128
  entries) gives every enemy's sprite and stat. Tested headless: both duos (refusal with player 2 as
  Hercule, the fight with Gohan; Hercule's model as Krillin's twin does not crash), the finale to the
  capsule and flag 214.
- **Chapter 7 (story-scripts)**: `data/story/ch7_cell`: Vegeta + Trunks out of the chamber, Semi-Perfect Cell's
  Multi-Form duplicate in co-op and its reabsorption, Krillin flies in after Perfect Cell's kick and
  takes the pad that played Vegeta (new `CoopCall 7`, PadSwap: the pads trade players, so the Trunks
  player is player 1 from here), Krillin's one-hit KO before Cell's tournament speech, then Trunks +
  Krillin with Vegeta, Piccolo and Hercule selectable. Tested headless in co-op from the Semi-Perfect
  scene to the journal (flag 151) and the single-player Semi-Perfect path. Test note: a Map Test
  Trunks is base form 128, which has no transformation pose 35, so the stock "transform unless
  transformed" step hangs; the real flow has him at 129 from the chamber exit.
- **Chapter 6 before the chamber (story-scripts)**: `data/story/ch6_basement`: Gingertown's end locks
  Trunks + Krillin (player 2 Krillin); the lab basement scenes skip Krillin's NPC when player 2 is
  there (single-player keeps the stock walk); the lab exit no longer makes Piccolo selectable (a scene
  actor at Kame House); Krillin stays home when Goku leaves; the chamber's end makes Piccolo, Hercule
  and Krillin selectable for the island. Tested headless in co-op: basement entry, larva, computer,
  lab exit, Kame House to the beach (flag 143, no player 2), Gingertown's end (player 2 Krillin).
- **Chapter 5 (story-scripts)**: `data/story/ch5_lookout`: Hercule stays at the Lookout when Kami defers,
  Gohan is player 2 in Trunks' chapter, Kami draws out Hercule's potential before the fusion (+3
  levels and a refill; the amount is ours, Ryan's note said "level + EXP"), Piccolo and Hercule go to
  Gingertown, Cell's Multi-Form lines and the reabsorption of the fallen body. Engine fixes found
  there: after a warp without entities player 2's entity is gone until player 1 is free, so
  `CoopCall 5` (P2Present) now also counts the pad, `CoopCall 6` (P2Bind) without an entity sets the
  slot the respawn takes, and the boss-bar hook picks the co-op bars by the pad too (Gingertown's bar
  had been the single-player one, under player 2's HUD, with no twin bar). Tested headless in co-op
  (both fall orders at Gingertown) through to each chapter end.
- **Chapter 4, Piccolo's chapter (story-scripts)**: `data/story/ch4_piccolo`: 13 backs Gero up in all three
  stages and flies off after each; Hercule's "negotiate" at the lab door; 13 watches 17 and 18 turn
  on Gero in the lab and walks out promising to fulfil his destiny; the road: Vegeta arrives and is
  player 2 for 18 + 17 in co-op, Hercule again for the stock ending. Engine fix (`enemies.c`): a
  co-op boss bar whose boss went down first now slides out once no boss stands (the twin's empty bar
  stayed on screen after every pair fight). Tested headless: Gero's stage 1, both generators in both
  orders, the lab, the road in co-op (through to the world map, flag 127, Piccolo / Hercule) and
  single-player.
- **CoopCall moved to game action 59 (story-scripts)**: action 130 (`sub_0800AFD4`) was not unused: nine
  stock on-load scripts (zones 2, 7, 8, 10, 12, 13) call it to add a scene object, and the repoint
  had them pop an empty stack. 59 is `Deprecated_CharacterSpecialAttack` (an assert, no stock caller;
  the unused list is in `docs/scripts.md` 2.2b). Space duel retested headless.
- **Chapter 3, zone 7 (story-scripts)**: `data/story/ch3_zone7`: Android 13 (sprite 165) in the zone 7
  cutaway with 19 and 20 and two lines, beside 19 in the fight (stat 5 and Gero's stat 7 are now
  `BOSS_PAIR`, so 13 is there in single-player too), the defeat (19 explodes, 13 swears revenge, "not
  even we know what the old man's true plan is", flies off), stock scene after; the three-year skip
  raises Hercule and Krillin one level with a refill. Tested headless in co-op (both fall orders) and
  single-player, through to area 16 with Piccolo / Hercule.
- **Script -> C bridge and the duels (story-scripts)**: game action 130 is `CoopCall` (`vmcall.c`: duel
  start / clear / winner, Hercule's awakening, player 2 present / bind); lscript arguments `seq:NAME`;
  dialogue sequences read across all their segments (script entries return next indexes; round trip
  3068 entries + 328 stops, 0 failures). `data/story/ch3_duels`: the space clone duel and Hercule at the
  landing, the Time Chamber duel with the winner's line and Piccolo / Hercule after.
- **Story scripts (branch `story-scripts`, worktree `F:\MeltyCreations\log2-story`)**:
  `tools/script_asm.py` (lscript text form of scripts and dialogue, assembler, round trip over every
  stock script: 563 scripts, 367 sequences, 2317 entries, 0 failures) and `tools/mapedit.py` (story
  specs `data/story/*.json`: triggers, records, map scripts, line edits, grown arrays), formats in
  `docs/scripts.md`. Chapters: the Android 16 island fight (Kame House deal, 16 over both stages, ends at
  half health standing, Cell arrives), chapter 1 (old Hercule as player 2 in the prologue, Krillin's
  visit, the forest spirit Frieza + Cooler, no Krillin NPC at the landing site, old Hercule leaves with
  Trunks) and chapter 2 (the West City mansion deal, Triceratops Jungle with Piccolo and Hercule).
  Fixes: boss-bar upper percent (r3 clobbered by the entry jump), Camera_Shake self-link crash.
  Testing moved to a headless libmgba runner (`tools/headless/`) after the fork's GDB link and window
  proved unreliable for long scenes.

- **Production resumed (Ryan, after the model switch): "get as much progress with the game as you
  can", story planning paused where it stopped** (`docs/story.md` section 0, "Next to decide").
- **Merged**: `android16-boss` (sprite 160, rockets, AI, stat 109; island scripts still name 17).
- **Engine (main)**: boss rules and extra stats (`bosses.c`: Android 13 = stat 110, end-at-percent,
  partner model/stat, no-twin, Perfect Cell alone to half health) and the both-down rule (first boss
  down lies in its knock-down pose until the pair is beaten); player 2's combat stats and speeds from
  its own slot with form bonuses; safe camera shake; duplicate town NPCs removed (`actors.c`);
  world-map rule confirmed (player 2 has no entity there); player-vs-player duel (`duel.c`: opponent
  hits, final blow to 1 HP, winner, pad swap, shadow clone in party slot 7); Hercule starts without
  Super Hercule (`hercule_awaken()` grants it later); debug warp/duel commands; several fork
  instances in parallel (slots 0-4). All verified in the fork (`docs/coop-design.md`).
- **Side sessions started** (own worktrees and fork slots): story-scripts (slot 1: script assembler,
  map patcher, island 16 fight, opening chapters), krillin-playable (slot 2: Krillin's row,
  portrait, names, Destructo Disc; old Hercule row), boss-models (slot 3: Android 13 sprite 165,
  Cooler's Namekian 166), map-tools (slot 4: map format, new arctic / Time Chamber / Broly maps).
- **New maps (branch `new-maps`, worktree `F:\MeltyCreations\log2-maps`)**: the map format is decoded
  end to end (`docs/maps.md`: MapEntry, variation, tiled and effect layers, the one global BG
  palette, tileset slot table + shared tile banks, animated tiles, walk / projectile collision
  bitmaps, triggers, exits, flight spots, level gates and barriers), with `tools/maplib.py`,
  `tools/mapexport.py` (render any map) and `tools/mapbuild.py` (build maps from
  `data/maps/*.json`). `patch_rom.py --maps` places them after the data patches and relocates the
  MapEntry table (331 entries). Zone 15: area 1 arctic (Northern Mountains re-dressed in snow and ice,
  falling snow, the stock Vegeta barrier at a cave), area 2 Hyperbolic Time Chamber (white void,
  living quarters), area 3 Broly's arena (wasteland basin and pod crater), area 4 a crater imported
  from Buu's Fury (built when `roms/buu.gba` is there). All four tested in the WSL fork with both
  players (collision, wide view, door exit, flight spot). Found on the way: zone 13 is a stock "Snowy
  Highlands" zone; Buu's Fury uses the same map format (401 maps render; its map table is not found,
  so Broly's own map is not identified). Fork tip: `runfork.ps1 -Mute` (audio sync stalls a fork).

- **Krillin is a real party member; old Hercule row** (branch `krillin-party`, worktree
  `F:\MeltyCreations\log2-krillin`, not merged): slot 6 on display row 23 with sprite 161 (sprite 76
  plus Goku's fight groups re-headed, `tools/krillinsprites.py`), dialogue portrait 73 and a status
  portrait (id 119, 73 in the menu BG palette), his name on the status / pause screens and in "%s"
  dialogue (relocated UI string table with per-slot blocks), status technique pages, stats / growth
  weaker than the Z fighters, abilities 21 Destructo Disc (piercing, cooldown, 12 EP), 19 Afterimage
  Rush, 20 Shockwave Punch and the stock Ki Blast recoloured blue. Old Hercule = slot 5 on row 24
  (sprite 158) via opcode 73 `(5, 158)`, back with `(5, 72)`, combat bytes / 3, no Super Hercule.
  All tested in fork slot 2 (`docs/hercule.md` 5b / 5c, screenshots `build/kr/shots/`).
- **Level-up crash fixed** (same branch): every level-up in a PARTY_SLOTS build crashed when its
  dialogue closed (`Party_AddExp` read module words below the moved literal 0x3EA0;
  `docs/party-8-slots.md` "Level-ups"). `party_add_exp_hook` re-implements it.
- **Story planning walked from the player's side through the Cell Games wait** (Ryan + Claude,
  all in `docs/story.md`, section 0 is the summary): the two duels, Android 13 and 16 as new
  bosses, Multi-Form Cell, 2v2 gym, Cooler's Namekian, the half-health and both-down rules, casting
  per chapter. Next: Android 13's partner, then the Cell Games. No story code written.
- **No-reveal rule**: Hercule is not revealed as the hero until much later; the prologue caption
  rewrites were removed (`data/hercule-text.json` is empty).
- **Merged to main**: `party-slots` (eight slots, scrolling switch screen, new save layout; plain
  `make` is now the 8-slot game, old saves read as empty, Krillin is a placeholder row) and the
  Buu's Fury sprite decode/converter (ids 158 Buu-saga Hercule, 159 LSSJ Broly; Android 13 is not
  in that ROM). Both built together after a doc-conflict merge (2f4ca5d).
- **Side sessions**: party-slots, buu-sprites and hercule-hero are done and idle; an Android 16
  boss session (art, rockets, AI, own worktree) was started from a card and then stopped; its
  branch, if any, is not merged. Ryan is closing sessions and switching models next.
- **Android 16 boss** (branch `android16-boss`, worktree `F:\MeltyCreations\log2-a16`, not merged):
  sprite 160 (`tools/a16sprites.py`: 16's stock sprite 8 groups + 17's fight frames re-headed + a
  rocket-punch group), missile / fist / fire-explosion frames, the AI `src/coop/android16.c`
  (heat-seeking rocket on the nearer player with a 3 s fuse, barrage, area bombs, rocket punch,
  poise), enemy stat 109 (4000 HP), `A16_TEST` spawn + autopilot. The autopilot pair at level 30
  wins 3 of 5 fights. Android 16 is sprite 8 in the stock game (15 is Dr. Gero). Placement for the
  island scripts, engine facts and tuning: `docs/coop-design.md` "Android 16 boss".

## 2026-10-17

- **Story decision (Ryan): "Canon plus Hercule"**: the DBZ story stays, Hercule is in every scene as
  player 2, the twist is saved for the end (surprise Super Saiyan Hercule beats Buu; Goku fuses with
  Hercule, not Vegeta, against Buu; Vegito stays for Janemba). Beat sheet in `docs/story.md`.
- **Opening redesigned by Ryan (late evening)**: future prologue keeps Trunks with old Hercule as
  comic-relief player 2; present day opens with Krillin visiting Gohan (player 2 = Krillin), a
  Frieza + Cooler "spirit of the forest" fight replaces the dream, Hercule joins in West City via a
  mansion deal with Piccolo. Checked against the dumped scripts (`build/scripts/`); the one engine
  blocker is the six-slot party (`docs/story.md` section 5 then; now `docs/story-archive.md` M). No code yet, by Ryan's request.
- **Eight party slots decided** (Ryan): `docs/party-8-slots.md` inventories every six-slot
  assumption in the ROM (27 pointer words, ~15 tail offsets, 8 count constants, the default table,
  the save path, two screens) from a whole-ROM decompile (`build/decomp_all/`) and plans the work
  in five testable steps, about three days. Not started.
- **Super Saiyan Hercule works in game** (d7093cd): sprite 157 / display row 22 generated from
  Hercule's record by `tools/spriteclone.py`, display rows and sprite index relocated into the blob
  (`patch_rom.py` LITERAL_RELOCATIONS, row-limit byte), `src/coop/ssj.c` ability pair wired into
  Hercule's third ability slot by the hercule-hero session (d8abb54). Two bugs found with the fork's
  GDB stub: co-op code read the stock display table (no row 22) and the clone stopped at 9 of 21 pose
  groups. See `docs/sprites.md` for the record facts and `docs/testing.md` for the GDB recipe.
- **Hercule hero pass** (0bf5214, d8abb54, other session): `data/hercule.json` data patch flow
  (`tools/romdata.py`), growth curve, four-ability moveset, Keep-Goku byte, dialogue dumper and the
  first text swap. `docs/hercule.md`.
- **Story and plan docs**: `docs/plan-legacy-of-hercule.md` (build plan), `docs/story.md` (ROM
  chapters, rewrite options, questions for Ryan), `docs/sprites.md` (atlas, roster: Krillin 76 and
  Tien 121 are playable-grade; 136 squirrel-like). Ryan's direction: shape the story first; only
  Super Saiyan Hercule proceeds among new-character work; Krillin/Tien deferred.
- **Dynamic wide view** (WIDE=1 + WSL fork): 240x160 when close, up to 720x480 as the players
  separate, verified both ways with player 2 on the TCP pad. `docs/widescreen.md`.
- **Co-op difficulty**: scaled enemies, twins, twin bosses with a second bar (other session).
  `docs/coop-design.md`.
- **EXP to the killing player, save-pad switching with no duplicate characters, Hercule as player
  2's default, post-cutscene stale-pointer fix, two-player dash crash fix.** `docs/coop-design.md`.
- **Netplay** (212d8e7): frame-lockstep over TCP with a relay; one-PC test only so far.

- **Buu's Fury sprite decode + converter**: index `0x086B6BDC` (297 records), palette `0x0805652C`,
  record/animation/descriptor layout, per-record colour remap tables, multi-part frames
  (`docs/sprites.md` "Buu's Fury"). `tools/buu_sprites.py` atlas + sheets + report;
  `tools/buu2log2.py` converts records to LoG2 format with the palette remapped and an LZ encoder for
  the game's decompressor; `make` links them as sprite ids 158 (Buu-saga Hercule, record 128) and
  159 (LSSJ Broly, record 28) when `roms/buu.gba` is present. Hercule verified in game as player 2.
  **Android 13 is not in Buu's Fury** (all 297 records checked); the story needs it drawn.
- **PARTY_SLOTS** (branch `party-slots`, 2026-10-17): the party block relocated to EWRAM and grown to
  N entries (default 8; Krillin placeholder at slot 6, slot 7 empty), every six-slot site patched or
  re-implemented (`src/coop/party.c`), a new EEPROM save layout and save-menu slot store
  (`party_save.c`), a scrolling Switch Characters screen with edge indicators (`switch.c`). Verified
  in the WSL fork: save, Select Game, load, switch to Krillin. `docs/party-8-slots.md`. Found on the
  way: the arena's usable end is cap words + 8 bytes (old cap overlapped `coop2` by 8 bytes).

## Open items

- Boss tuning: re-tune Android 13 (stats 110 / 112) once the story fixes the levels for the 19 and
  Gero fights (13 mostly fights player 2, Hercule); re-run the Namekian's final 74/70/68 numbers in
  the fork; King Cold needs a fight set (pose groups 2 and 5-8) before he can partner anyone in the story (the
  tournament's King Cold, sprite 185, fights on AI set 21: `docs/tournament.md` 9b art-new).
- ~~Old Hercule needs his own dialogue portrait~~ (done: portrait 126, from Buu's Fury's Hercule).
- Party: the save menu's six-wide portrait rows, the status screen's paging key; the journal with
  seen bits set was not exercised in the fork.

- Human test of the save-pad switch with player 2 present; a real two-PC netplay run.
- Unexplained crash on the stock ROM reported by Ryan ("jumped to invalid address 27994586"),
  parked until it recurs (`docs/testing.md` has the GDB recipe to catch it).
- Lua frame callbacks never fire in the SDL fork (helpers are Windows-mGBA only).
- ~~Super Saiyan Hercule: icon for the ability, aura/flash on transform, EP drain and revert rules,
  Hercule-specific SSJ moveset~~ (built: his own icon pair, the stock Super Saiyans' drain and revert for both players
  (2026-11-01), the drawn power-up and aura (2026-12-05), unlocked at the wish scene (2026-12-07); his moves stay his
  own: `docs/hercule.md` 3b). Still true: the game's own transformed-state handling only runs for the active
  player (opcode 73 refreshes player 1's entity only; `p2_refresh_sprite` covers player 2).
- ~~Story: the Cell Games and the ending are built; the Buu phase is next~~ (the Buu campaign was dropped
  2026-12-06; the game ends with the Cell saga and its post-game. Dende's question still names Buu's Fury:
  `tools/gen_postgame.py`).
- Removed from the wait (2026-10-18): the arctic Android 13 encounter (`ch8_arctic`), held for after Cell;
  stat 114 and flag 376 are unused.
- ~~Training waves: rewards beyond EXP are Ryan's call~~ (the waves were retired 2026-11-05 for the Time Chamber
  mode, whose rooms, jars and Mr. Popo pay rewards: `docs/time-chamber.md` 12).
