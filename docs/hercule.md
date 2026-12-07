# Hercule hero pass (Legacy of Hercule, stage 1)

What this pass changed, how it is built, and what was verified in mGBA (2026-10-17). It covers the
work that needs no new sprites: the ROM data tools, Hercule's stats and growth, his moveset, the
Keep-Goku byte and the first dialogue swap. The Super Saiyan form was built later (sprite 157, row 22, ability 18; `docs/sprites.md`).

## 1. Build and tools

- `make` now applies `data/hercule.json` by default (`HERCULE=0` builds the plain co-op ROM).
  `tools/romdata.py build` turns that spec into `build/hercule.patch.json`, a list of generic
  `{offset, bytes | word}` records, and `tools/patch_rom.py --data-patch` applies them after the code
  and hooks. Words may be `"fn:<symbol>"` (address | 1 from `coop.sym`) so data tables can point at
  functions in `src/coop`. Record files written by other tools are pulled in through the spec's
  `include` list (`data/hercule-text.json` holds the dialogue records).
- `tools/romdata.py party|abilities|exp [ROM]` prints the three character tables; on a built ROM it
  follows the relocated ability table through the code literal. `tools/script_dump.py` dumps a map's
  dialogue and scripts (section 5) and writes text records.
- `tools/mgba_run.ps1` restarts mGBA on a *copy* of the build (`build/log2-run.gba`), because mGBA
  locks the ROM it runs and `make` cannot overwrite it; `-NoStates` keeps the copy's own savestates.
  The copy's `log2-run.ss1` is zone 2 area 7 with player 2 bound to Hercule (this build).

Facts used (file offsets, all checked on the ROM and in the emulator; see `tools/romdata.py`):

| what | where | note |
|---|---|---|
| default party | `0x1D9548`, 6 x 28 B | one code literal (`0x3EA0`), also used by the level-up code |
| growth rows | `0x1D95F0`, 6 x 3 x {u16 min, u16 max} | per level-up: stat += rand(max-min+1) + min, one draw for all levels gained, cap 25600 |
| HP / EP growth | code `0x08003CA0` | max HP x (1 + 0x0E14..0x1333 / 65536) per level (5.5..7.5 %), EP + 2..4; shared by every slot |
| level EXP table | `0x1D9834`, 50 words | literal `0x42EC`; level 50 = 22 965 105 |
| ability table | `0x1D9900`, 14 x 16 B | literals `0x8024` and `0x8E8C`; relocated by `romdata.py` into free ROM, now 23 entries (0-22; `docs/ids.md` "Ability table") |
| player combat bytes | code `0x08016FE0` | entity +0x160/161/162 = str/pow/end >> 8; damage taken x (128 - end/256) / 128 |
| Keep Goku | `0x3EC738` | Cell's defeat dialogue, entry 53: `ClearCharacterInPartyFlag(4)` -> `SetCharacterInPartyFlag(4)` |

## 2. Growth design

Stock Hercule: 50 HP, 20 EP, str 8.0 / pow 1.0 / end 6.0, growth 64..192 on every stat (a quarter
of the others' pace), four copies of his punch. He starts tanky-but-slow and never catches up.

New Hercule (slot 5, `data/hercule.json`): 50 HP, 30 EP, str 2.0 / pow 0.5 / end 1.5, growth
str 360..560, pow 300..500, end 450..650 (Gohan: 318..518 / 302..502 / 256..456 from 3 / 5 / 3).

Why these numbers. HP growth is a shared multiplicative constant, so a 50-HP character keeps about
59 % of Gohan's HP at every level; the per-slot lever is END, which is the defence byte. With END
reaching ~85 by level 40 (Gohan ~55) his damage taken is x43/128 against Gohan's x73/128, so his
effective HP (HP x 128 / (128 - END)) matches around the Cell Games (the debug party's level 40),
while he is clearly the weakest party member for the first ten levels. STR is his specialty (he has
no beams); POW drives his projectile reskins and stays a little under the others.

Expected values (means; the game draws one uniform random per stat):

| level | HP H / G | STR H / G | POW H / G | END H / G | effective HP H / G |
|---|---|---|---|---|---|
| 1 | 50 / 85 | 2.0 / 3.0 | 0.5 / 5.0 | 1.5 / 3.0 | 50 / 87 |
| 10 | 86 / 147 | 18 / 18 | 14 / 19 | 21 / 15 | 103 / 166 |
| 20 | 165 / 281 | 36 / 34 | 30 / 35 | 42 / 29 | 245 / 363 |
| 30 | 309 / 526 | 54 / 50 | 45 / 51 | 63 / 43 | 609 / 792 |
| 40 | 586 / 1000 | 72 / 67 | 61 / 66 | 85 / 55 | 1744 / 1753 |

Verified in mGBA: the Map Test party built from the patched table gives slot 5 abilities 14-17,
HP 487, str 17966 / pow 13088 / end 19395 at level 40 (inside the new ranges). A live level-up
(EXP set to 3 335 400, one wolf kill by Hercule as player 2, +4747 EXP) raised him to 41 with
str +529, pow +482, end +489 and HP +5.5 % (`build/hc6_levelup.png`).

## 3. Moveset (ability table entries 14-18, `src/coop/hercule.c`, `ssj.c`; Krillin 19-21, Android 16 22)

Abilities are {ready icon, cooling icon, isReady, onUse}; onUse spends EP and runs an *animation*,
which is a control state from the table at `0x083B5268` that reads a fixed frame group of the
character's sprite record. Hercule's sprite (72) has the group-5 "ki pose" frames but not the beam
group 19 or the fidget group 14, which decides what he can use (group 18, the Kamehameha pose, was
added for the Cell Games by `tools/herculesprites.py`, `docs/sprites.md` "Hercule's beam pose"; the
table below predates it). Tested on his sprite in mGBA:
animations 5, 34, 44, 45, 46, 47 run; 43 (Energy Punch) crashes ("Jumped to invalid address");
48-51 and 14 are unsafe by the frame-group rule.

| idx | name (HUD icon) | animation | EP | how |
|---|---|---|---|---|
| 14 | Flash (Hercule icon) | 5, his stock move: the pose and a flash; every enemy on screen dazed (attack descriptor 15, power 0: AI set 5) | 4 | stock onUse `0x0801327D`, 2 EP refunded |
| 15 | Ki Blast (Ki Blast icon) | 34, one quick projectile | 2 | stock onUse `0x080131E1` |
| 16 | Megaton Punch (Big Bang icon; tournament fighters only) | 46, Big Bang: the big slow projectile | 12 | stock onUse `0x08013179`, 2 EP extra |
| 17 | Hercule Taunt (tournament fighters only; icon 8; the Transformation icon until 2026-11-02, read as a Super Saiyan move) | 31, the wall-bump recoil, plus SFX 40 | restores 8 | own code |
| 18 | Super Hercule (the Transformation icon in his colours, `herc_ssj_icon_0/1`) | the stock Transformation (ability 12): animation 0x23, then display row 22 (sprite 157); again: animation 0x24, back to row 21 | none (needs 10; drains 3 a second while transformed) | `ssj_ready` / `ssj_use` in `src/coop/ssj.c` (section 3b) |

| 25 | Gun (`herc_gun_icon_0/1`, a pistol) | 34, the ki blast's own object with `herc_bullet`'s frames at twice the speed; damage x 3/4 (`kiblast_spawn_hook`, `hercule_bullet_hit`); the pose is his record's group 22, the pistol (below) | 1 | stock onUse `0x080131E1`, 1 EP refunded |

**The poses (2026-11-06, Ryan: "when he shoots his gun, he just shoots up the peace sign, and same with his ki blasts").**
Animation 34 shows group 5, which on 72 / 157 is the peace sign (the Flash's pose, which stays). `shoot_pose` (`hercule.c`)
points the entity at group 22 for the Gun (Buu's Fury's Hercule aiming his pistol, then firing: the gun kicks up and the
muzzle flashes) and 23 for the Ki Blast (from the side the guard, then the front arm thrust out, palm open; from the
front and the back the two-handed push of his beam pose), in all four facings, gold-haired as Super Saiyan Hercule. Old
Hercule (158) fires the Gun in his own drawing of it. `docs/sprites.md` "Hercule's shooting poses";
`tools/headless/hercule_shoot.txt`.

**His kit (Ryan, 2026-11-02: "true to the original game and the anime"):** the list is **14, 15, 16, 25**. `Ability_Cycle` (`0x08004284`) stops only on index i with flag `8 << i`: flags 0x48 give the Flash (0) and the Gun (3); the stock skip's `SetCharacterFlag_Dynamic 5, 2` (flags `|= 4 << n`: `ch3_zone7.lscript`, with the line "Hercule has learned the Ki Blast!") adds the Ki Blast (1). Bit 5 stays off: the Megaton Punch's index is unreachable, and it is also the charged A attack and the panel's meter. `hercule_lock` (`ssj.c`, at every load) brings an older save to this once: flags, the Taunt's slot to the Gun, index 0, the Ki Blast if flag 68 is set, str and end cut to the new growth for his level, pow set to it.

**The flash** (decompiled 2026-11-02): the message is descriptor 15 (id byte, power 0) to the whole map; every enemy's hit tree matches id 15 (`0x0801A804`) and pushes AI set 5 (bosses 19, 114: the same main class `0x086D1DC0`): the dazed pose, a wait of 256 (data at `0x086D1DA0`), stars, a wait of 64 (`0x086D1DB0`), a pop. `data/hercule.json` makes the waits 80 and 40: two seconds. A hit during it only pushed the knock-back over the set, and the freeze went on when that ended; `flash_thaw` (`enemies.c`, in the damage calculation) pops the set first, so any real hit reacts as usual.

**Against the androids that drink ki** (19, 13 beside him, Gero: AI hit trees with id 9): the Ki Blast only feeds them, as for everyone; the Gun's hit reads the punch's descriptor once its damage is taken (`damage_calc_hook`, `ATTACK_PUNCH`), so a bullet is the one thing Hercule can throw at them. Bosses do not take the flash: their trees have no id 15 match.

**Numbers:** 70 HP (Krillin's; 50 before: 19 and 13 put him down in about 4 s, and he is player 2's only choice there); start str 2.0 / pow 4.0 / end 1.5; growth str 200..340, pow 240..380, end 360..520 per level (Gohan 318..518 / 302..502 / 256..456; end was 240..400 for a day: at level 17 the androids put him down in 6 hits, and Ryan's note was his punches; `hercule_lock` raises a save's at the load). Pow was 0.5: the combat byte is `pow >> 8`, and a shot from a byte of 0 did no damage.

(Before 2026-11-02 the list was 14, 15, 16, 17 and the flags the stock row's 0x40: L could never leave the Taunt.) Super Hercule (18)
is kept out of it by Ryan's no-reveal rule (2026-10-18): the post-game's wish scene calls (section 3b "How he gets it")
`hercule_awaken()` (src/coop/ssj.c), which puts 18 into the third slot in place of the Megaton
Punch. (It was 14, 15, 18, 17 until then.) Verified as player 2 from `log2-run.ss1`: row 21 ->
22, EP 100 -> 50, the entity's sprite record moved to the cloned sprite (`build/hc10_ssj.png`). (Superseded by
section 3b: no cost now, the stock rules.)

The isReady gate copies the stock one (`[[0x086DB284] + 0xC] != 0`, the game's "abilities allowed"
flag) plus the EP check. The stock 14 entries are untouched; the table is a relocated copy with the
four new rows and the two code literals repointed. Verified as player 2 from `log2-run.ss1`: EP
50 -> 46 / 47 / 38 / 58 and the control states 0x08024810 (punch), 0x08025D48 (ki blast),
0x080258B4 (big bang), 0x080258C8 (bump) each returned to idle (`build/hc5_*.png`).

Icons: 18 has its own pair since 2026-11-01 (section 3b); the others still borrow stock pairs.

## 3b. Super Saiyan Hercule: the stock Super Saiyans' rules (2026-11-01, `src/coop/ssj.c`)

**How he gets it (2026-12-07):** in the post-game, at the end of the Shenron wish scene after Cell (flag 480; Ryan: "hercule was
supposed to unlock super sayain after the shenron wish scene": Yamcha's wish, Hercule's grumble). `postgame.lscript`
(`tools/gen_postgame.py`) calls CoopCall 4 after the scene's "Journal Updated!" (`hercule_awaken`: ability 18 in his third
slot, learned bit 0x20) and says "Hercule has learned Super Saiyan!"; a save that already has the flag gets it at the load
(`hercule_lock`). On 2026-12-06 it came at Super 13's fall instead (one day). Locked off from 2026-11-02 until then.

Ryan: "same super saiyan rules". The stock rules are in `docs/engine.md` "Super Saiyan transformation"; Hercule now
runs them, as player 1 or player 2:

- **Ready** when he has 10 EP or more, the game allows abilities and the party meter is empty (a transformation fills
  it and it drains 1 a frame: about 21 s before the next, sooner if the charged attack spends it). Using it costs
  nothing. Old Hercule (row 24) cannot. Ability 18 is the stock Transformation's isReady / onUse (`0x080134F2`,
  `0x0801353C`) behind `ssj_ready` / `ssj_use`.
- **The power-up** (160 frames): the hum starts, he throws both fists up (his victory pose, `herc_record` group 9,
  `tools/ssjhercule.py`) with a dim orange outline, then the afro turns gold inside a flickering yellow aura; the
  transformation's sound, and he stands as Super Saiyan Hercule (row 22, sprite 157) with the hum looping.
- **Transformed**: row 22 has the Super Saiyans' behaviour class (`0x030021EC`): +10 on each combat byte, walk 1.75
  and dash 3.0 px a frame (base 1.25 / 2.5), **1 EP every 20 frames**, no regeneration. His moves stay his own
  (punch, kick, Super Hercule, taunt).
- **Back to Hercule** when the EP reaches 0 (alive) or when the ability is used again: the afro fades gold -> dark
  gold -> brown -> black over 64 frames (`ssj_record` group 21), row 21.
- **Player 2** gets the same: the form change, the drain and the revert read player 2's own slot (`ssj.c` replaces
  the three stock routines that read only the active slot), the hum restarts for a partner still transformed, and
  a Super Saiyan partner gets no regeneration from the other player's base class. As for every Super Saiyan, a save
  keeps player 1's form through a reload (`Party_DetransformOthers` turns back every other slot), and a slot that
  player 2 leaves (Select, dropping out) turns back.
- **Icons**: the HUD shows the stock Transformation icon recoloured, its "Z" in his gold-afro ramp with a brown-gi
  edge (cooling: dark browns). Ryan has not picked a design: to swap, edit `ICON_READY` / `ICON_COOLING` in
  `tools/ssjhercule.py` (palette index -> palette index of the shared OBJ palette) or give ability 18 another pair in
  `data/hercule.json` (`"icons": 12` is the stock Transformation icon, 17's too; two `"sym:"` names for new art).
- **When he gets it:** `hercule_awaken` (CoopCall 4) at the end of the post-game's Shenron wish scene ("How he gets it" above).

- **In a scene** (2026-11-06, `nb-ssjfix`): `ssj_turn_back` (a Cine strike's flag 8) turns any transformed player back the same way, his
  too; nothing in his rules changed.

Test: `tools/headless/ssj_hercule.txt` (`docs/testing.md` "Super Saiyan Hercule"), in `regfull.sh`.

## 4. Keep Goku after Cell

**2026-10-20:** the Cell Games chapter (`tools/gen_cell_games.py`) restates entry 53 as its own script, so the byte
patch no longer runs; the generator writes `SetCharacterInPartyFlag 4` there itself.

Applied as the one-byte record in `data/hercule.json` (`expect 5b -> 4f`). `tools/script_dump.py
--rom build/log2-coop.gba map 14 3` shows Cell's defeat dialogue (record 12, stat 25) with entry 53
now reading `PushByte 4; Step 79 SetCharacterInPartyFlag` where the stock ROM has `Step 91
ClearCharacterInPartyFlag`.

Verified in mGBA (Map Test Z14 A3 with player 2 present): Cell spawned with `spawnrec(12)`, both of
the pair set to 1 HP and beaten with ki blasts; the finale ran (beam struggle, Vegeta, the 500 000
EXP award of entry ~27, then entry 53's warp to Z6 A99 at (1832,1088), where player 1 stood at
(1824,1084) afterwards). Entry 53's party step comes right after that warp, and slot 4's flags stayed
`0x7f` through the whole dialogue (the stock step would have cleared bit 0 to `0x7e`). Screens:
`build/hc8b_dlg60.png`, `build/hc8c_end.png`.

## 5. Dialogue tooling and the first text swap

`tools/script_dump.py` walks a map entry (`0x08409368 + 0x38 i`): the music / map-name scripts, the
on-load script, triggers (dialogue when the condition is `0x0800D7E1`, script when `0x0800C2C3`),
town NPC dialogues (record +0xC), enemy defeat actions (script or dialogue) and prints dialogue
entries by mode (0 script, 1 text, 2 JCALG1 text via `tools/mapchunks.py`, 3/4 formatted text with
the argument script, 5 jump) and scripts with the 30 main opcodes and the 145 Step actions. One
correction to the reference notes: the varint of `PushVarint`/`PushMultiVarint` is 7-bit groups
MSB first with the game's own sign fold (even -> v/2, odd -> -(v/2)), read from
`BytecodeVM_PushVarint` at `0x08008F5B`; the LEB128 reading gave negative map coordinates.

The prologue (zone 1 area 4, map entry 3) is one screen-wide trigger with a five-entry sequence at
`0x083B8340`: text, compressed text, a script that loads Z1A3 at (120,104) with music 23, compressed
text, and a script that sets Trunks (slot 3) to level 6, makes him active and warps to Z1A1 at
(200,664).

Two write paths, both emitted by the tool as records (`text` in place, must fit the old string, NUL
padded; `entry` writes a new plain-text entry in free space that keeps the old entry's next-index and
speaker and repoints the sequence slot). They were proven on the prologue (entries 0 and 3 of the
sequence at `0x083B8340`, shown by a new game in mGBA: `build/hc9_t3.png`, `build/hc9_o5.png`) and
then **removed again** (commit e78e78e): Ryan's rule is that nothing reveals Hercule as the hero until
much later, so `data/hercule-text.json` is empty and the stock opening plays. Dialogue edits from here
follow `docs/story.md`; the tool and the write path stay.

## 5b. Krillin (party slot 6, display row 23, sprite 161; `src/coop/krillin.c`, 2026-10-18)

Krillin is a real party member: his own row, sprite (`docs/sprites.md` "Krillin"), portraits, names,
stats, growth and four abilities. Ids are in `src/coop/krillin.h`.

**Stats** (`data/hercule.json` slot 6; Ryan's rule: weaker than the Z fighters, like Hercule; raised 2026-11-01, Ryan:
"level 1 krillin is SOOO weak he cant even kill an animal", from 60 HP and 1.5 / 2.5 / 1.5: a punch took 1 HP off a
35-HP snake, now 3, Gohan's 5): 70 HP, 40 EP, str 2.5 / pow 3.5 / end 2.0 (combat bytes are the high bytes: 2 / 3
against Gohan's 3 / 5); a save from before is lifted once on load (`krillin_lift`, `party_save.c`, flag 462, set
at every new game); growth unchanged: growth str 280..480, pow 330..530, end 300..500 per level (Gohan
318..518 / 302..502 / 256..456), flags 0x58 (0x40 like every stock row, plus bits 3 and 4 = his two
status-screen technique pages). At the debug party's level 40 he lands near str 60 / pow 70 / end 60
with about 60 % of Gohan's HP. A live level-up 40 -> 41 in the fork gave HP +7 %, EP +4, str +479,
pow +513, end +303 (inside the ranges) and showed "Krillin has achieved Level 41!".

**Abilities** (list `[21, 19, 20, 2]`):

| idx | name (HUD icon) | what | EP |
|---|---|---|---|
| 21 | Destructo Disc (new disc icons; 2026-11-01: it aims at `is_any_enemy`, so it hits in a one-player game too, where enemies keep the stock class and the old `is_coop_enemy` check refused all of them; its hit box reaches from the hand down to his feet line, `DISC_REACH_MAX`, so it no longer flies over a snake; 16's Rocket Punch had the same one-player miss) | animation 5 (the ki pose) and a disc of the ROM's projectile class flying along his facing at 4 px / frame for up to 90 frames or until it leaves the view; every frame it sends a type-1 hit message (attack `{1, 3, 0x800}`, twice the ki blast's base) with a 24x14 box to each enemy it has not hit yet (up to 12): it **pierces** and never hits the same enemy twice; walls do not stop it; players ignore it. Cooldown 150 frames per slot; while thrown, `coop.acting` = the thrower so kill EXP goes to him | 12 |
| 19 | Afterimage Rush (Energy Punch icon) | dashes up to 40 px along his facing (4 px steps, stops at walls), then the A attack plus a melee hit `{0, 3, 0x600}` in front of him | 4 |
| 20 | Shockwave Punch (Hercule punch icon) | animation 5 and a melee burst `{0, 4, 0x500}` 36 px around him, small camera shake | 6 |
| 2 | Ki Blast (stock) | the stock ability; `kiblast_spawn_hook` (entry jump on `0x0800EAD8`) gives every ki blast whose owner plays row 23 the blue frames | 2 |

Verified in the fork (zone 2 areas 6 and 7, as player 1 and as player 2): every ability fired
(`kr_state` counters `discs, disc_hits, kiblasts, rushes` at 0x0203F86C in `build/kn`); one disc cut
through two snakes standing on Hercule and flew on (Hercule untouched), others killed snakes and the
EXP landed on slot 6; screenshots in `build/kr/shots/`.

**Status screen** (pause menu; `docs/party-8-slots.md`): the title is `ui_strings[UI_NAME + slot]`
(vtable slot 13 of both status objects, `0x08023B3C` and the pause menu's `0x080248CC`); page count
(slot 23): 4 for slots 0-4, 1 for Hercule, 3 for Krillin (stats, Destructo Disc, Ki Blast); page
dispatch (slot 24) maps Krillin's pages onto the stock energy-technique page `0x08003520`, which
reads `status_module` (a copy of the module table `0x081D94D0` with per-slot icon pairs and the
string-block bases; literal file 0x377C repointed). Shows KRILLIN, his portrait (status id 119) and
both technique pages with their icons and texts.

**Names**: `ui_strings` is the UI string table (0x080E2840, 260 entries: menu labels, names at
0x30/0x36 + slot, technique names 0x9D.. / 0xA7.. / 0xB1.. + slot, item and place names) copied by
`tools/krillinsprites.py` with six 16-entry per-slot blocks appended (energy 1 / 2 names and
descriptions, mixed-case and capital names; stock rows copied for the stock slots); `patch_rom.py`
repoints all 20 literals. The dialogue opcodes that push the active character's name (`0x080094B0`,
`0x080094CC`, "%s has achieved Level %d!" and every "%s:" line) are re-implemented to read the
blocks. The switch screen shows sprites only (no names); the save menu shows portraits.

## 5c. Old Hercule (slot 5 on display row 24, sprite 158)

For the future prologue (`docs/story.md` section 0): Hercule as comic relief in his Buu-saga look.
Row 24 is Hercule's row 21 with the Buu's Fury Hercule sprite (158; `OLD_HERCULE_SPRITE`, 72 when
`BUU=0`), no transformation links. The story switches with the game's own opcode:

- **on**: `SetCharacterTransformation(5, 158)` (opcode 73: the first display row with sprite 158 is
  row 24 in the default build; a test build with `SSJ_SPRITE=158` would match row 22 first);
- **off**: `SetCharacterTransformation(5, 72)` (row 21, the first row with sprite 72).

Abilities stay slot 5's (14-17: Rolling Hercule Punch, Dynamite Kick, Megaton Punch, Taunt), tuned weak:
while slot 5 shows row 24, `krillin_frame` (every input poll) divides his entity's combat bytes
(+0x160 melee, +0x161 ranged) by `OLD_HERCULE_WEAKNESS` (3) for whichever player plays him, and
`ssj_ready` refuses Super Hercule on row 24. C code can call `old_hercule_set(1 / 0)`. Verified in the
fork as player 2: row 21 -> 24, entity sprite record -> `buu_record_158`, combat bytes 85/73 -> 28/24,
Super Hercule refused (row and EP unchanged), and back to row 21 with the stock record.

## 5d. Super Saiyan 2 Gohan (party slot 8, display row 28, sprite 58; `src/coop/ssj2gohan.c`, 2026-10-19)

Ryan (`docs/story.md` 4h): after the Cell Games Super Saiyan 2 Gohan joins as his own, "super overpowered"
party member; regular Gohan (slot 0) stays selectable. `PARTY_SLOTS=9` (`docs/party-8-slots.md`).

- **Join** `void ssj2_join(void)` (CoopCall 20; `data/story/cell_games.lscript` calls it at the end of
  the Games, then shows `text 0 "@^Super Saiyan 2 Gohan is now an available character!"`): slot 8 gets
  row 28, Gohan's EXP (his level), Gohan's max HP / EP x1.5 (full), str / pow / end x1.7
  (`SSJ2_*_PCT`, `ssj2gohan.h`), flags 0x7F (in party, available, the charged attack and every technique
  page), abilities 3 / 4 / 23 / 2, ability index 0. A second call does nothing (his own growth is kept).
  Until then slot 8 is empty (not in the party, not in Map Test parties).
- **Growth** row 8 (`data/hercule.json`): str 600-800, pow 600-800, end 520-720 per level (/256), about
  twice Gohan's (318-518 / 302-502 / 256-456). At Map Test level 40 he joins with 88 / 117 / 74 against
  Gohan's 52 / 69 / 44 (the status bars are scaled to 100: "117/100"); HP 1314, EP 210.
- **Display row 28**: a copy of Gohan's row 3 with sprite 58, portraits 61 / 12 and the stock Super Saiyan 2
  class `0x030021E4` (since the F4 batch: combat bytes fixed at 100, an aura loop; since 2026-11-02 its update is
  `regen.c`'s rules, not the stock "active slot's HP + 1 % to full", `docs/perfect-pass.md` 11.1); a base form
  linking to itself (flags 0). The stock row 4 itself is not used: as a transformed row (flags 3, links to row 2)
  it would be turned back by `Party_DetransformOthers` whenever he is not player 1.
- **Abilities**: Kamehameha (3), Masenko (4), **Super Saiyan 2 Burst (23)**, Ki Blast (2): Gohan's list
  without Transformation B (sprite 58 has no transformation groups). The Burst (`ssj2_burst_ready /
  _use`, `BURST_*` in the header): 10 EP, the ki pose (animation 5), one melee hit `{0, 4, 0x900}` over
  +-48 x +-40 px around him (Krillin's `melee_burst`), a 16-frame camera shake, explosion and impact
  sounds; HUD icons of the Transformation ability. Seen: 745-877 damage per hit at level 40.
- **Names and pages**: status title "SSJ2 GOHAN" (`ui_strings` slot 8, `tools/krillinsprites.py`; the
  title font draws the 2 small), dialogue `%s` "Gohan" (`krillin.c speaker_slot`), four status pages:
  stats and Gohan's Super Kick, Masenko Ball and Kamehameha pages (drawn as slot 0 with slot 8's flags).
- **Player 2's beams** (fixed with him, any character): the six beam abilities' charge states read B from
  the global block, so player 2's Kamehameha / Special Beam Cannon / Spirit Bomb stopped at once and its
  Masenko / Big Bang / Burning Attack charged until player 1 let go of B; `wrap.c` now runs them with
  player 2's input, and player 2's Select switch waits until player 2 stands or walks (switching in a
  charge crashed). `docs/coop-design.md` "Player 2's beam abilities".
- **The FFFFFFFE crash (fixed 2026-11-06):** until then every map load ORed a map-visit bit into his entry (slot 8 sat
  where the stock map-visit bits are); his fourth ability became 66 after the Lookout and selecting it crashed. Saves
  made before load repaired (`docs/party-8-slots.md` "The map-visit bank").
- **Test build** `SSJ2_TEST=1`: player 2's pad holding L + R: Select = join, Start = he becomes player 1,
  Up = player 2 plays him, Down = his EXP one short of the next level.

## 6. Verification log

| stage | result |
|---|---|
| 1 data tools | tables print from stock and built ROMs; `make` applies 17 records |
| 2 growth | Map Test party and a live level-up match the new ranges (section 2) |
| 3 moveset | four abilities fire as player 2, EP costs right, no crash (section 3) |
| 4 Keep Goku | byte applied; Cell finale played in mGBA, Goku's slot keeps bit 0 (section 4) |
| 5 dialogue | prologue dump verified; both write paths shown by a new game in mGBA, then reverted per the no-reveal rule (section 5) |
| 5b Krillin | status page, technique pages, switch screen, all four abilities as player 1 and 2, disc piercing and kills, level-up (fork, section 5b) |
| 5c old Hercule | row 24 on and off as player 2, weak combat bytes, Super Hercule refused (section 5c) |

Test states on the run copy: `build/log2-run.ss1` (Z2A7, player 2 = Hercule, this build),
`log2-run.ss3` (debug menu). Driving recipe: `tools/mgba_run.ps1 -NoStates`, then
`python tools/mgba_cmd.py 'state(1)' 'p2seq("DOWN:4")' ...` (see `docs/coop-design.md`).
