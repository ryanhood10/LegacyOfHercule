# Sprite inventory (tools/sprites.py; Buu's Fury: tools/buu_sprites.py, tools/buu2log2.py, last section)

**The audit of everything below, and which body has which cutscene pose: `docs/art-audit.md` (2026-11-06).** Sheets of a
built ROM's records (stock and generated alike): `tools/artsheet.py`; every frame in the running game:
`tools/headless/art_poses.py`.

`python tools\sprites.py roms\log2.gba build\sprites` writes `build/sprites/atlas.png` (every sprite
id, first frame facing down/up/left/right), `build/sprites/<id>.png` (every pose group x 4
directions) and `build/sprites/report.md` (groups, frames, sizes). Sprites are 8-bit OBJ tiles,
frames compressed with the game's decompressor, one shared 256-colour OBJ palette at
`0x081DA6C8`; sprite ids 3..156 index `g_CharacterSpriteIndex` at `0x083B4E74`.

## Record format (verified in game, 2026-10-17)

```
+0x00  u8  ?            (0 for every sprite)
+0x01  u8  ?            (4)
+0x02  u8  group count  number of 16-byte pose groups that follow the header (Hercule 21, Gohan 21,
                        Piccolo 103 23, enemies 3-8, NPCs 1-2); `sprite[2] < 0xF` means "no fidget"
+0x03  u8  ?            (0x10)
+0x04  u32 (8)          then 0, then four {s32 x, y, w, h} collision boxes (-2, -26, 18, 10 for Hercule)
+0x4C  groups[count][4] descriptor-array pointer per facing (down, up, left, right); a group may be
                        all zero and must stay in place: the game addresses groups by fixed index
                        (idle 0, walk 1, ..., fidget 14, beam groups 18/19), checking for 0.
```

Each group's four descriptor arrays usually sit back to back with the frame blobs after them, but the
record does not store a frame count: `Sprites.frame_counts` counts the run of valid descriptors (a GBA
OBJ size and a ROM blob whose header kind is 0-2) up to the next array start of any stock record (see
"Frame counts" below; the gap to the next array or blob is wrong for 100 stock arrays). Frames are
`{s8 xoff, s8 yoff, u8 w, u8 h, u32 attr, u32 blob}`; blob = `{u32 kind, u32 size, stream}` decoded
by the IWRAM decompressor with r3 = kind (1 or 2; 0 = plain copy). A literal-only stream (kind 1,
starts with the literal-width op, 9 bits per byte) is accepted by the game, so re-encoding recoloured
frames needs no compressor. Loaded frames go through `FUN_0801F394` into the staging buffer
`0x03006B8C` and then to the entity's OBJ VRAM slot. A cloned record must copy *all* groups
(the first clone stopped at the first empty group and the transformed player could not walk).

## What the pose-group count means

A record holds one 16-byte group (4 direction pointers) per pose set. Town NPCs have 1-2 groups
(idle, walk), enemies 3 (walk, attack, hurt), playables 9-10 (walk, run, attacks, charge, fly,
hurt, ...). A character can be made playable cheaply only if its sprite already has the attack and
hurt groups a player row expects; otherwise its missing poses must be drawn (or borrowed from a
similar body and recoloured).

## Candidates (identities from the atlas, to be confirmed in play; ids are sprite ids)

| id | groups | looks like | playable-grade? |
|---|---|---|---|
| 53-56 | 9-10 | Gohan (base, SSJ, variants) | yes (stock) |
| 57-59 | 18-22 | teen Gohan (57, row 3, his party row), Super Saiyan 2 Gohan (58, row 4, purple gi), Super Saiyan teen Gohan (59, row 5); checked against the display rows 2026-10-19 (Trunks is 135, row 18) | yes (stock; 58 lacks hurt / lying / tumble, see "Super Saiyan 2 Gohan") |
| 60-62 | 9-10 | Goku (base, SSJ) | yes (stock) |
| 66-71 | 3 | Vegeta forms as NPC/enemy-grade sets | partly; 137-140 look like the playable Vegeta/Goku sets (9-10) |
| 72 | 9 | Hercule | yes (stock) |
| 73, 103, 104 | 1 / 10 / 9 | Piccolo (NPC, playable with cape, variant); 73 has one group: never walk it (`docs/howto.md` "Stage a scene") | yes (103) |
| 76 | 13 (7 used) | **Krillin** NPC set: idle, walk, run, knock-down, shout, ki pose, punch combo, lying (12) | playable as **sprite 161** (below) |
| 121 | 7 | **Tien** (bald, green pants, attack and hurt poses) | yes, needs abilities + a row |
| 75 | 1 | a white-robed figure (an earlier note said Master Roshi: wrong; **Roshi is 88**, bald, red sunglasses, white beard, orange shirt; checked 2026-10-25) | no (idle only) |
| 94 | 2 | Android 18 (blonde) | no (NPC poses) |
| 8 | 7 | **Android 16** (orange mohawk, green armour): idle, walk, hit-stun (2-4), one punch (6), knock-down (12) | the island scenes' actor; the boss uses id 160 (below) |
| 9, 10, 11 | 13 / 2 / 13 | Android 17 fight set (the island boss), 17 NPC, Android 18 fight set | enemy-grade, full |
| 15 | 3 | Dr. Gero (white hair under a glass dome): idle, walk, knock-down | NPC (not Android 16: an earlier note said so) |
| 16-19 | 1-9 | a man in a suit, the tiger bandits | NPC / enemy-grade |
| 29, 30, 28 | 4 | Imperfect Cell, Perfect Cell, Cell Jr. | enemy-grade |
| 34, 48, 49, 50, 74 | 2-3 | Frieza final form, Mecha Frieza (small), King Cold (large cape) | enemy-grade; a playable Mecha Frieza needs run/charge poses drawn |
| 37-39, 44-47 | 3 | large and small robots | enemy-grade |
| 23, 24, 95, 102 | 2 | Bulma, Dende, Oolong (102: an earlier note said Chiaotzu; **Chiaotzu is 32**, white face, cap with a red ball; **Chi-Chi is 33**, bun, orange tabard; checked 2026-10-25) | NPC |
| 63-65, 105-106, 108-110, 112-119, 122-127, 136, 144-149 | 2-3 | birds, dragons, dinos, scorpions, snakes, wolves, a squirrel-like animal (136), boars | enemy-grade; 136 is the animal-quest candidate |
| 128-135, 141-143, 150-156 | 2-10 | more human sets (kid Goku/Gohan, purple-haired, red-haired) | check sheets |

## Super Saiyan Hercule (done, 2026-10-17)

`tools/spriteclone.py` clones record 72 with the afro recoloured (connected black components in the
upper half of each frame: interior -> gold 120, brown highlights -> yellow 46; eyes, moustache and
outlines stay black), re-encodes every frame literal-only, and emits `build/gen/sprites_data.c`:
`ssj_record` (all 21 groups, 144 frames, ~130 KB), `sprite_index[158]` at the time (stock 3..156 plus 157 ->
`ssj_record`; it now runs to id 177, `docs/ids.md`) and `display_rows[23 x 20]` (now 28 rows) (stock rows; row 21 Hercule now links transformed -> 22;
row 22 = Hercule's row with flag bit0, sprite 157, detransformed -> 21). `patch_rom.py` repoints the
18 display-row literals and the one sprite-index literal (`table + 0x1C`, file 0x959C) at the new
tables and raises `CharacterData_FindBySprite`'s row limit (file 0x42D6), first to 23, now 28. `src/coop/ssj.c`
transforms through the game's own opcode-73 handler `{2, slot, 157}` (EP cost 50) and re-binds
player 2's entity when the slot is player 2's; `src/coop/rom.h` `DISPLAY_DATA` is the relocated
table. The hercule-hero session wired it as ability 18 in Hercule's third slot (`docs/hercule.md`).
Verified in the fork: transform, gold afro, walk, attack, HUD intact. (The opcode-73 path and the cost of 50 were
replaced on 2026-11-01 by the stock transformation, below.)

### Super Saiyan Hercule: the transformation (2026-11-01, `tools/ssjhercule.py`)

The stock transformation plays group 9 of the base record (the power-up) and group 21 of the transformed one (the
turn back; `docs/engine.md` "Super Saiyan transformation"). Record 72 has no group 9 and 157 had only 21 groups, so
the turn back read past the group table. `tools/ssjhercule.py` (a library; preview with `python -I
tools/ssjhercule.py roms/log2.gba out.png`, also written as `$(BUILD)/ssj_hercule_transform_preview.png`) builds:

- **`herc_record` group 9** (`herculesprites.py` emits it beside group 18): four 32 x 32 frames at (-8, -24), one
  array for all four facings, as Goku's (60): his victory pose (group 11 frame 1, both fists up), the same with a dim
  orange outline (38, every other pixel), then the gold afro (`spriteclone.recolour`) in a yellow ring (46), and in
  a white / yellow / amber double ring (2, 46, 37): frames 2 and 3 alternate every 16 frames, like teen Gohan's (59).
- **`ssj_record` group 21** (`spriteclone.py`; the record's group count is now 22): his front idle with the afro gold
  (120 / 46) -> dark gold (20 / 120) -> brown (23 / 20) -> black, like Super Saiyan Goku's (61).
- **Row 22** takes the Super Saiyans' behaviour class from row 20 (bytes 16-19 = `0x030021EC`); flags, links,
  sprite and portraits as before.
- **Ability 18's HUD icons** `herc_ssj_icon_0 / _1` (`herculesprites.py` emits them): ability 12's Transformation
  icon pair with the picture (rows 2-8, columns 13-28) remapped by `ICON_READY` / `ICON_COOLING`.

A test build with `SSJ_SPRITE=158` / `159` (row 22 on a Buu's Fury record) has no group 21 there: do not turn back in it.

**His face (2026-11-25, `spriteclone.py` `face_gold`).** As the anime's Super Saiyan Hercule: the moustache and the sideburns gold,
the eyes blue, on every frame of 157 and on the gold frames of the power-up and the turn back. How the pieces are told apart, and
what stays black (the brows, the moustache's arms where they run into the lapel lines), is in the function's comment. Tumbling frames are gold-haired since the same day (they were black: the afro's search covered the frame's upper half only).
Group 3, the fall of a knock-out, is the turn back instead (`FALL_FADE`: gold, dark gold, brown, black over its four frames,
his own eyes): he cannot be a Super Saiyan and knocked out, so he lies black-haired.

**The longer power-up (2026-11-25, `tools/ssjpowerup.py`).** With Ryan's two PixelLab sheets in `roms/ssjh/` (`aura.png`,
`burst.png`; ignored by git) group 9 has twelve frames instead of four: his stock brace (group 2 frame 2, and one pixel lower:
the shake), his yell (group 4 frames 2 / 3), the yell in a white burst, the same with the gold afro, the gold victory pose in three
sizes of flame, the gold idle in two auras. Only the sheets' bright yellow and the burst's white are used, halved to the game's
size, behind the stock bodies. The stock state shows frames 0, 1, then 2 / 3: `ssj_transform_update` (`ssj.c`) sets the frame
from `herc_powerup_seq` (40 entries, one per 4 frames; `herculesprites.py` emits it beside `herc_g9`) while the state runs on
`herc_record`. Without the sheets the table is the stock rule's and the four frames above play. To change the timing or a
pose: `ssjpowerup.py` `powerup` (`play`: frame, ticks; they must add up to 40). `python -I tools/ssjpowerup.py roms/log2.gba
OUT.gif` shows it as played.

**The poses `herc_record` adds, in gold (2026-11-06, `docs/art-audit.md`).** The clone is made from the stock record 72, so
it had neither the Kamehameha pose (group 18: a transformed Hercule sent into a beam scene had no group there, the
heap-damage trap) nor the flight's side view. `spriteclone.py` now takes both from `herculesprites.py` (`build`,
`fly_side`), recolours them with its own `recolour` (the afro gold) and puts them in `ssj_record`: group 12's left /
right arrays and all of group 18 (7 frames a facing, as the base form's). The group count stays 22.

## Buu's Fury (roms/buu.gba, USA BG3E): format, tools, ids (2026-10-17)

Same engine family, different tables. Found by scanning for pointer tables into regions of
compressed blobs (`{u32 kind, u32 size, stream}` headers), then following the pointers back to
frames, animations, records and the index; verified in game through the converter below.

| what | where | notes |
|---|---|---|
| decompressor | ROM `0x087B79E4` -> IWRAM | byte-identical to LoG2's (`0x087FD6BC`); `tools/mapchunks.py` decodes both |
| OBJ palette | `0x0805652C` | 256 x BGR555, index 0 transparent, 1 black, 2 white, 3 red...; code literals at file `0x4F14`, `0x5458`, `0x5DB8`, `0x65B4`, `0x14C4C`, `0x15940`, `0x17C0C`, `0x21BCC` |
| sprite index | `0x086B6BDC` | 297 record pointers, ids 0..296 (no 3-offset); read by code at `0x080003C0` and `0x0801715C` |
| records | `0x086A89D0`..`0x086B6BDC` | packed in id order, so a record ends where the next begins |

Record (`tools/buu_sprites.py` `BuuSprites.record`):

```
+0x00  u8  animation count     +0x01/+0x02 0     +0x03 u8 flags (4 = 32x32 class, 2 = 16x32 NPC,
                               0x10 = 64x64, also 0, 1, 8, 0x18, 0x24)
+0x04  u32 0
+0x08  u32 0x040A0810          219 of 297 records; a few carry 0x0810, 0x1040, 0x2040808, 0xA181020
+0x0C  u32 0
+0x10  four {s32 x, y, w, h}   collision boxes, as in LoG2 (+0x0C there)
+0x50  u32 0                   (4 records hold a ROM pointer here; meaning unknown)
+0x54  u32 anim[count]         0 = no such pose; indices are fixed per pose, as LoG2's groups are
+...   u8 remap[256]           optional, 65 records: per-record colour remap table (palette index ->
                               palette index) applied to every frame; this is how Buu does recolours
```

Animation: `u32 frames`, then `frames x 4` descriptor pointers in the order down, up, left, right
(one animation holds all four facings; LoG2 keeps four separate descriptor arrays per group).

Descriptor: `u32 parts; s8 x, s8 y, u8 w, u8 h` (frame box), then `parts x {s8 xoff, s8 yoff, u8 w,
u8 h, u32 attr0 | attr1 << 16, u32 blob}`: the 12-byte part **is** LoG2's descriptor. 13588 frames
have one part, 64 two, 8 four (a 32x48 frame = 32x32 + 32x16 parts, for example). Blobs are all
kind 1, `size = w * h`, 8-bit 1D-mapped OBJ tiles. Right-facing frames share the left blob with
attr1 bit 12 (h-flip); LoG2 does the same in 2665 of its frames, so attributes pass through.

Pose indices differ between the games (read off the sheets of the playables):

| pose | LoG2 group (frames) | Buu anim (frames) |
|---|---|---|
| idle, walk | 0 (2), 1 (4) | 0 (2), 1 (4) (run: 2) |
| fall / knocked-down sequence | 3 (4) | 17 (4) |
| shout (open mouth) | 4 (4), 13 (4) | 12 (2) |
| charge / raised fist | 5 (3) | 3 (3) |
| attacks | 6, 7, 8 (4 each) | 4, 5, 6 (4 each) |
| hit-stun | 2 (4) | 9 (3) |
| hurt | 11 (2) | 9 (3) |
| dazed sitting (the stock playables; the enemy sets' 12 is a knock-down / death; ours are all lying poses: "Lying poses" below) | 12 (4) | 15 (lie down), else 17's last frame |
| fidget | 14 (5) | 7 (1, flex) |
| halo (dead) | 17 (2) | - (13 = plain stand, 2) |
| beams | 18, 19 (7) | 19, 21 (Broly: 8, 6) |
| tumble | 20 (4) | 17 |
| extra in Buu | - | 8 (11, carrying an item), 18 (1, fist up), 14-16 (3-4, ki poses) |

### Tools

- `python tools\buu_sprites.py roms\buu.gba build\buu_sprites` -> `atlas.png` (every id, first
  frame x 4 facings), `<id>.png` (every animation x 4 facings), `report.md` (anims, frames per
  anim, max frame box, multi-part frames, remap flag). About 20 s.
- `python tools\buu2log2.py roms\log2.gba roms\buu.gba build\gen\buu_sprites_data.c 158=128 159=28
  --preview-dir build --report build\gen\buu_sprites_report.md` -> LoG2-format records as C data
  (`buu_record_158`, `buu_record_159`), `build/buu_preview_<id>.png` (Buu colours left, converted
  frames in LoG2's palette right, every group) and a colour report. Per frame it composites the
  parts, applies the record's remap table, maps each Buu palette index to the nearest LoG2 OBJ
  colour (RGB distance), tiles to the smallest OBJ shape and compresses with its own LZ encoder for
  the game's decompressor (literals, zero/near codes, short and gamma matches, repeat-offset; every
  frame is round-tripped through `mapchunks.decompress`). Hercule: 20 KB for 77 blobs where
  literal-only would be 66 KB; Broly 60 KB against 221 KB. The output copies a LoG2 template
  record's group layout (default 72 = Hercule: 21 groups with Hercule's frame counts, `--template`),
  filling each group from the mapped Buu animation and cycling its frames to the template's count,
  because the game's animation tables index frames per group; `--map <id> g:a,...` overrides the
  table above for one id.
- Build: `BUU=1` (default when `roms/buu.gba` exists) adds `build/gen/buu_sprites_data.c` to the
  link and appends the records to the relocated sprite index (`spriteclone.py --extra`);
  `BUU_SPRITES="158=128 159=28"` picks them; `SSJ_SPRITE=158` makes the Super Saiyan Hercule row
  (22) use a converted sprite instead of 157 (test builds). `BUU=0` builds without the Buu ROM.
  New ids need display rows of their own before a character can use them (rows 22-27 exist:
  `docs/ids.md` "Display rows").

Colour report (`build/gen/buu_sprites_report.md`): Hercule keeps 24574 pixels exact and moves 2429
pixels in 10 colours, all greys and dark browns within distance 13-51 (worst: a near-black brown
`#311000` -> black); Broly keeps 58401 and moves 15861 in 15 colours (hair yellows 17-42, red sash
33, orange 16); nothing visible at 1x in the previews.

**In game (2026-10-17):** `make BUILD=build/buu DEBUG_MENU=1 SSJ_SPRITE=158`, savestate 1, party
rows poked to 22, player 2 cycled with Select: player 2's entity took `buu_record_158`
(`sprite_record` at entity +0x48 = `0x088328A8`) and walked, turned and attacked as the Buu-saga
Hercule (`build/buu/proof_ingame.png`, `build/buu/t13`-`t19`). Broly (159) converts and compiles
but was not spawned in game.

**The tournament's imports (2026-10-25, art-buu):** `--spec data/tny_buu.txt` lists one record per line (`<id>=<Buu
record> [g:a,...] [@<template>]`: a group map and a per-id template, e.g. `230=8 @80` puts the announcer on a town
NPC's 5-group layout); `--section .rodata.art` puts everything in the second ROM blob; `--expect` checks the ids
against the Makefile's `TNY_BUU_IDS`; `--fit` (tournament only; 158 / 159 keep Buu's boxes) moves a body drawn more
than 8 px off its usual place (Yakon) and gives LoG2-sized hurt boxes: normal bodies LoG2's standard (-2, -26, 18, 10),
giants the idle frame's drawn body, at least 20 px either side of its centre. Buu's own boxes are 2-5 px smaller than
LoG2's and 20 of the 28 imports took no punch at arm's length before (`tools/headless/tny_artbuu.txt`'s hit test).
The previews draw the hurt box in red on group 0 and use each record's own group map. Decisions per record:
`docs/tournament.md` 4e.

### Ids in the Buu ROM (from `build/buu_sprites/atlas.png`; identities read off the art)

**Corrections (2026-10-25, each drawn at 3-6x and matched to Buu's own portraits):** 8 is the World Tournament
announcer (blond, sunglasses, suit); 207 is the Ox-King and 216 Pintar (not the announcer and Spopovich); 32 is
Evil Buu (grey, caped, a partial set); 62 / 132 / 179 a small capped soldier; 148 Kibito (NPC set), 149 Supreme Kai;
92 / 93 Super Saiyan Gogeta (identical frames; read as Vegito until 2026-11-26), 274 / 275 Super Saiyan Vegito, 272 Super Saiyan Vegeta (Buu saga); 102 / 104 Gohan in the Saiyaman tunic (base / SSJ), 103 SSJ Gohan in
school clothes, 97 Gohan in school clothes; 113 / 114 Goten (base / SSJ), 259 / 260 Kid Trunks (base / SSJ); 116
Gotenks (full set), 117 / 118 Gotenks NPC sets, 277 a red-haired kid; 41 Super Buu with Gotenks absorbed (the vest),
42 / 43 with Gohan absorbed; 214 / 215 Pikkon (two palettes); 242 Spopovich, 293 Yamu (partial sets), 290 Yakon,
224 Pui Pui. Portrait module ids (0x086F393C, 163 words, 0-7 empty): `docs/ids.md` "Portraits" 140-168.

Full fight set (attack groups 2-6 present; boss or playable grade): 28 **Legendary Super Saiyan
Broly** (64x64, 22 anims, beams), 33 Fat Buu, 37/39 Kid Buu, 40-43 Super Buu forms, 63 Dabura
(cape), 92-93 Super Saiyan Goten/Trunks, 97-120 the party (Goku, Gohan, Goten, Trunks, Vegeta,
Gotenks and their Super Saiyan forms; 110-111, 120 SSJ3), 128 **Hercule** (brown gi, afro,
moustache: idle, walk, run, charge, three attacks, hurt, shout, fall), 144 horned demon in red
(64x64), 212-215 Goten/Trunks variants, 259-260 Gohan/Goten, 263 **Uub** (dark skin, mohawk, red
and white), 269-277 Vegeta and Vegito forms.

NPC / cutscene grade (2-20 anims, no attack set): 0-1 ships, 2 mushroom-cap man, 4 Future Trunks
with sword, 5 armoured Saiyan, 6 Android 18, 7/67/69/70 pirate robot, 9-12 and 229 Dr. Briefs
variants, 18 Baba, 21/272 Yamu with the energy container (244 = Yamu recoloured purple),
29/112/262 Van Zant (sunglasses, "HUGE" tank top, rifle), 113 Smitty, 31 Bulma, 50-54 a crouching
brown creature in five palettes, 55 Chiaotzu (white face, red cheeks; an earlier note said Chi-Chi), 56 Chi-Chi (bun; an
earlier note said Videl), 276 Videl (short hair, white shirt; portraits 152 / 153 with and without pigtails), 64 Dabura cutscene, 81 Roshi,
86-87/210/220 ghost Kamikaze (Gotenks), 88-89 Dabura large, 137-143 Fat Buu large and parts,
149 Supreme Kai, 154 Babidi's ship, 183 Mr. Popo, 184 blonde girl (Erasa), 196-198 Bulma / Launch
types, 199 Oolong, 207/216 tournament announcer and Spopovich, 242 pale giant, 280 Dragon Ball,
290-291 green dragon beast, 294 pale muscle man in purple.

**Android 13 is not in this ROM.** Every first frame of all 297 records and every full-set record
was inspected: no cap, no silver-haired muscle man, no blue-skinned Super 13; the nearest shapes
are Broly 28 (big, full moveset) and Van Zant 29/262 (big, NPC set). The story's base-form Android
13 has to be drawn (a recolour of a big human set such as 28, or of LoG2's Android 16/17 bodies).

## Android 16 boss sprite (id 160, `tools/a16sprites.py`, 2026-10-18)

Android 16 is **sprite 8** in the stock game (the island scenes place him as `actor sprite 8` on
maps 296-298); sprite 15 is Dr. Gero. Sprite 8 has 7 groups: idle 0, walk 1, hit-stun 2-4, one
punch 6 and the knock-down 12, so a fighting 16 needs only the knock-back, the charge pose and two
more attacks. `tools/a16sprites.py` builds **sprite id 160** (`a16_record`, `A16_SPRITE` in the
Makefile) from the ROM at build time into `build/gen/a16_sprites_data.c` (preview
`build/<dir>/a16_preview.png`):

| group | source | frames per facing |
|---|---|---|
| 0 idle, 1 walk, 2 hit-stun, 6 punch, 12 knock-down | sprite 8's own descriptor arrays, referenced by ROM address (nothing copied; sprite 8 is unchanged for the cutscenes) | 2, 4, 4, 4, 4/4/4/1 |
| 3 knock-back, 5 charge, 7 and 8 attacks | sprite 9 (Android 17) frames, recoloured and re-headed (below) | 4, 3, 4, 4 |
| 13 rocket punch (new) | sprite 8's punch: wind-up, then the punch with the fist and half the forearm cut away and a grey socket at the elbow (the swing arc removed) | 3 |
| 4, 9-11 | empty, as in sprite 9 | - |

The record copies sprite 9's header (collision boxes) with the group count raised to 14, so the
boss AI set 21 (17, 18 and Cooler use it; it addresses groups by index) finds every group where
17's record has it. The 17 frames: 17's grey vest and orange scarf become 16's green armour
(indices 42/41/46/54), the blue trousers olive, the green shoes grey boots and the skin 16's skin
ramp; 17's long black hair (the largest black component in the top of the frame) and face are
cleared and 16's head (his idle frame of the same facing, cut above the first row with armour
pixels) is pasted with its chin on 17's chin row and its face centre on 17's. 16's build: his
own stock frames are already broader than 17's at the game's 16x32 / 32x32 sizes, and the four
groups taken from 17 keep 17's silhouette below the head (a wider torso would need hand-drawn
frames). Frames are LZ-compressed with `buu2log2.compress`.

**The art pass (2026-11-06, `docs/art-audit.md`):** the four groups taken from 17 were a step duller than 16's own frames
(his trousers went onto the dark end of the armour ramp: the punch 6 was lime and yellow, the kicks 7 / 8 olive) and
olive specks floated round the head: 17's black hair has grey strands and glints (palette 9-15, the vest's greys) that
are not part of the black component `swap_head` removes, so they were recoloured with the vest. Now the trousers map
`215: 42, 80: 41, 79: 41, 78: 46, 214: 54` (as bright as sprite 8's legs); grey pieces of at most 10 pixels at head
height that touch only what is removed anyway go with the hair (a cuff touches its hand and stays; the vest is bigger);
skin left above the hair's top row (a hand raised over the head, cut from its arm) goes; pieces of at most 5 pixels
(14 when wholly at head height) that touch nothing and are not white go. In back views the head was anchored on the
middle of 17's hair or on a raised hand's skin taken for a face, and in the spin kick it floated beside the body: a
back view (`back=True`, facing up) puts the head over 17's orange scarf (the neck), its chin at most one row under the
scarf's top. Sprites 160 and 175 change; Android 13 (165, 240) shares `swap_head` and loses its brown specks too.

### Rocket, fist, bomb and explosion frames (same generator)

The ROM's projectile class (`0x08013BC0` base, 0x58-byte objects, vtable slots 3 cull / 4 OAM /
5 DMA) draws **raw** 8-bit tiles: a descriptor `{s8 xo, s8 yo, u8 w, u8 h, u32 attr0|attr1<<16,
tiles}` whose `xo, yo` is the anchor (8, 8 for 16x16), uploaded by DMA when the object's frame
pointer (+0x18) changes. There is no missile in the ROM; what exists and is reused:

| ROM frames | what |
|---|---|
| `0x086FFBFC` x3 (16x16) | a black bomb with a burning fuse, thrown by `FUN_0801CCC8` (an arcing bomb whose landing broadcasts a type-2 hit and explodes through `FUN_0801CD32`) - **reused as 16's area explosive** |
| `0x086AF614` x4 (16x16, 32x32 x3) | the dust-cloud explosion (`FUN_0800FA1C`) - **recoloured to fire** for the rocket explosions |
| `0x0840E47C` x16, `0x0840E53C` | the NPC ki blast (4 facings x 4) and its impact |
| `0x086E1590` x4 | white impact ring |
| `0x086FF8DC` 4 velocity pairs | the debris particles `FUN_0800EC08` spawns around an explosion |

`tools/a16sprites.py` adds, as raw tiles in `build/gen/a16_sprites_data.c`: `a16_missile[16]`
(a small grey missile with a red nose, fins and exhaust, drawn procedurally at 8 angles from 0 =
right clockwise, 2 flame frames each), `a16_fist[8]` (the rocket fist drawn by hand pointing left,
rotated to right / down / left / up, 2 flame frames each) and `a16_boom[4]` (the dust explosion
with its colours mapped by brightness onto white / yellow / orange / dark orange / red).

### Android 16 as a player (sprite 175, `a16p_record`, same generator, 2026-10-19)

For the "Gero's computer" chapter (`docs/story.md` 4g) 16 plays as a party member (last party slot,
display row 25, `src/coop/a16player.c`). `tools/a16sprites.py` also emits `a16p_record` (Makefile
`A16P_SPRITE` = 175; preview `build/<dir>/a16_preview_player.png`): Goku's playable header (player
collision boxes, sprite 60) with 21 groups filled the way Hercule's stock set is (9, 10, 14, 15, 16,
18, 19 empty), every group taken from sprite 8 (by ROM address) or from the boss record above (by
name), nothing new drawn:

| player group | source |
|---|---|
| 0 idle, 1 walk, 2 run (= walk), 13 dash (= walk), 17 halo (= idle) | sprite 8 groups 0 / 1 |
| 3 knock-down, 20 tumble | boss group 3 (17's knock-back re-headed) |
| 4 shout | sprite 8 group 4 (looking up) |
| 5 ki pose | boss group 13, **the rocket punch**: every ability animation that plays group 5 shows the forearm launched |
| 6 punch combo, 7, 8 attacks | boss groups 6, 7, 8 |
| 11 hurt | sprite 8 group 2 (hit-stun) |
| 12 lying | sprite 8 group 12 |

Display row 25 (`tools/spriteclone.py`, `--a16-sprite`): Gohan's standard row with sprite 175,
dialogue portrait 26 and **status portrait 121** (120 at first; Paragus' dialogue portrait took 120 in the merge), his dialogue portrait remapped to the menu BG
palette and appended to `portrait_module` by `tools/krillinsprites.py` (which also writes the
slot-7 names "Android 16" / "ANDROID 16"). `CharacterData_FindBySprite`'s row limit is 28 (rows 26 / 27: haloed Goku).
Seen in the fork as player 2 beside Krillin: walking, punching, the rocket punch pose and fist.

## Krillin (sprite 161, `tools/krillinsprites.py`, 2026-10-18)

Krillin's stock record (76) has groups 0-6 and 12 only (byte 2 says 13 groups; 7-11 are empty). A
player row needs the attack combo groups 7 and 8, hurt 11, the flying lean 13, the fidget 14, the
special melee 16 (the debug party unlocks the charged A attack for every slot but Hercule's), the
halo 17, the Kamehameha pose 18 and the tumble 20. **Goku's playable record (60) wears the same turtle
gi in the same palette indices (orange 32-35/39, blue 79/80/195/215) and the same frame boxes**
(16x32 idle, shoulders on row 15 in both), so `tools/krillinsprites.py` builds **sprite id 161**
(`krillin_record`, Makefile `KRILLIN_SPRITE`) at build time into `build/gen/krillin_sprites_data.c`
(preview `build/<dir>/krillin_preview.png`):

| group | source |
|---|---|
| 0-6, 12 | sprite 76's own descriptor arrays, by ROM address (76 stays untouched for the cutscenes) |
| 7, 8, 11, 13, 14, 16, 17, 18 | sprite 60 frames re-headed: Goku's hair (largest black component in the top 45 %) and face are cleared and Krillin's head, cut from his idle frame of the same facing (top row to the row before three gi pixels), is pasted with its chin on Goku's chin row (Goku's idle neck row per facing) and its face centre on Goku's (71 frames, all swapped) |
| 20 (tumble) | sprite 76's group 3 (knock-down): Goku's tumble frames are rotated bodies with no head on top |
| 9, 10, 15, 19 | empty, as in Hercule's set (no transformation, no Spirit Bomb) |

The header is Goku's (collision boxes) with the group count 21. Frames are LZ-compressed with
`buu2log2.compress`. Seen in the fork as player 1 and player 2: walking, the A combo, hurt, ki
pose, the level-up message (`build/kr/shots/`).

### Portraits (all from the ROM; `Portrait_Table` 0x083EC9D4, `Character_GetPortraitResource` 0x0800BDCC)

`Portrait_Table` holds ids 8..114, each a compressed 64x64 *linear* 8bpp image. Ids 8-25 are the
status-screen portraits drawn into a BG canvas with the **menu BG palette (raw at 0x081D4F50)**; the
others (dialogue, switch screen) use the OBJ palette. A display row's +2 picks the dialogue portrait,
+3 the status portrait. Party ids 2-7 = slots 0-5 (`(id - 2) * 0x1C + party`), so slots 6+ only ever
use explicit ids. **Krillin has a dialogue portrait: id 73** (95 is Tien, 67 Hercule); no status
portrait exists, so the generator remaps 73 to the BG palette by nearest colour and appends it as
**id 119** in `portrait_module`, a copy of the portrait module table 0x083EC9D0 (word 0 = the party,
word id + 1 = `Portrait_Table[id]`, word 116 = the entity list; 120 words copied verbatim) that
`patch_rom.py` points the one literal (file 0xBE10) at.

### Projectiles and icons (same generator)

| symbol | what |
|---|---|
| `kr_kiblast[16]` | the player ki blast's 4 facings x 4 frames (`0x0840E47C`, raw 16x16, same attrs) recoloured by brightness onto a white / cyan / blue ramp; `kiblast_spawn_hook` swaps them in for Krillin |
| `kr_disc[4]` | the Destructo Disc: a 32x32 raw frame (attr `0x80002000`), an ellipse rx 13 / ry 5 with a saw-toothed orange rim, gold ring, yellow body, a white-hot centre line and spokes that rotate per frame |
| `kr_disc_icon_0/1` | HUD ability icons (32x16, 8bpp tiles, 0x200 bytes): the Ki Blast pair with the picture area (rows 2-8, columns 13-28) redrawn as a small disc, the cooling one in the stock greys |
| `kr_status_icon_disc / _ki` | the status screen's 18x8 technique icons (linear, menu BG palette, compressed like `0x086FF6D0`) |

The player ki blast (`FUN_0800E8B0`, 0x54-byte object, vtable `0x08024CBC`): frame base +0x50 =
`0x0840E47C + facing * 0x30`, +0x18 the current frame, velocity from `0x0840E554` (0x300 8.8 per
frame), hit message type = owner +0x16C, attack `0x086DB2E4` `{1, 3, 0x400}`, impact frame
`0x0840E53C`; it is spawned by `FUN_0800EAD8(xy, owner)` from the ki blast control state (animation
34, `0x03002194`, vtable `0x08025D48`; holding B repeats it at 2 EP each).

## Android 13 (id 165) and Cooler's Namekian servant (id 166) (`tools/bossmodels.py`, 2026-10-18)

Both are built from the ROM at build time into `build/gen/boss_models_data.c` (records `a13_record`,
`namek_record`; previews `build/<dir>/a13_preview.png`, `namek_preview.png` and `_x3` copies). The
Makefile passes `A13_SPRITE=165` and `NAMEK_SPRITE=166` to the C code and appends both records to the
relocated sprite index; `src/coop/bosses.c` gives them to the co-op twins (`docs/coop-design.md`
"Boss rules and extra stats").

**Android 13, base form** (white hair under a yellow-and-black trucker cap with a red Red Ribbon dot,
pale skin, a dark-yellow sleeveless vest, blue jeans, brown gloves, dark boots). Neither ROM has him
(`docs/sprites.md` "Buu's Fury"), so he is a re-dress of the biggest android body: the same
composition as Android 16's sprite 160 (16's own sprite 8 for idle 0, walk 1, hit-stun 2, punch 6,
knock-down 12; Android 17's fight frames re-headed with 16's head for the fall 3, charge 5 and attacks
7, 8), then every frame is recoloured by body part. Parts are found per frame from geometry, so lying
and attacking frames work too: the "up" axis runs from the body's centroid (armour and trousers) to
the hair's centroid; the face is the skin touching the hair; the torso is a band 3.6 px either side
of the face's line along that axis; the waist sits at 70 % of the body's length from the head.

| part (16-space colours) | Android 13 |
|---|---|
| hair (16's orange mohawk) at or above the forehead line | cleared; the trucker cap is drawn over the skull (below): a yellow dome as wide as the head, black band and outline, red dot in front views, a 3 px yellow peak on a black underside in side views |
| hair below the cap | white hair (sides and back); in front views hair inside the face's span (16's fringe) becomes forehead skin, two columns of white hair stay at each side for five rows |
| face skin | pale skin (one step lighter than 16's) |
| other skin (hands) | brown gloves |
| armour in the torso band, above the waist | dark-yellow vest (16's red chest light stays: the Red Ribbon badge) |
| armour outside the band, above the waist | bare pale arms |
| armour below the waist; 17's blue trousers | blue jeans |
| back views (facing up) | the face pixels become hair: white hair under the cap |

**The cap (2026-11-06, Ryan: "improve his trucker hat"; `docs/art-audit.md`).** It was 16's mohawk cut 3.6 px deep and
painted from the dull end of its ramp: a ragged brown tray narrower than the head, missing on tilted and lying heads.
`dress13` now draws it: in the frame's own axes (up = body centroid to hair centroid, so a tilted or lying head gets it
too) a dome from the forehead line up 4.6 px, as wide as the head at the brow (`hw * (1 - (d / 4.6) ^ 2.2) ^ (1 / 2.2)`),
over transparent and hair pixels only (a fist raised in front of it stays), the band row and the rim black, the inside
the portrait's yellows (LoG2 36 / 38 / 120: `a13_colours` `cap`), the column inside the right rim a shade darker, the
Red Ribbon dot on the row two above the band in front and side views, and in upright side views a peak: three yellow
pixels past the band toward the face with black under them. A "13" does not fit a 12 px head; the portrait (169) has
it beside the same dot. In back views only skin inside the head's width becomes hair (an arm raised beside the head was
painted white with it: the white boxes in the back-view kicks).

The head gets a black outline (transparent pixels next to face or hair), which 16's head lacks.
The record keeps 17's header and group layout (13 groups: 0-3, 5-8 and 12 filled), so Android 19's AI
set 29 and the melee set 21 find every group they play, and group 3 (stand, stagger, fall, lie) is
there for the both-down rule. 82 frames, all LZ-compressed (`buu2log2.compress`).

**Cooler's Namekian servant**: Piccolo's capeless complete set (sprite 104, all 23 groups, 168 unique
frames; 103 is the caped set) recoloured, nothing redrawn: darker teal-green skin (48/49/50 ->
teal ramp), a maroon warrior gi (88/89, outline 211), a gold sash (77/195/72), black boots (34/35),
the arm patches pink instead of red (26 -> 247-like pink, 247 lighter) so they stand out from the gi.
Distinct from Piccolo (player 1 in the Cooler fight) at a glance. Its group 3 is a fall that ends
lying, used by the both-down rule.

## Paragus and the Saiyan ship (id 170, portrait 120; `tools/brolysprites.py`, 2026-10-19)

**Record header +0 (u16) is the record's largest frame in bytes** (checked on every stock record:
0x200 for 16x32 NPCs, 0x400 for 32x32 bodies, 0x1000 for the 64x64 bosses 27, 30, 34, 37, 74, 105, 122);
the entity's OBJ VRAM slot and staging buffer are sized from it. `tools/buu2log2.py` copied its
template's header (Hercule, 0x400), so Broly's 64x64 frames (id 159) would have overrun their slot; it
now writes the real size (and byte 3 = 0x18 for 64x64, as Frieza 34 and Perfect Cell 30 have). Broly
then draws cleanly as a boss in the fork.

**Paragus (sprite 170, `paragus_record`)**: Vegeta's playable set in Saiyan armour (sprite 137, all 21
groups, 213 unique frames) aged per frame. Vegeta's skin shows only on his face (white gloves, blue
suit), so the hair is the black left after removing the eyes (black with face skin on both sides
within 4 px, across or up and down), taken as the 4-connected black components that touch the face
(8-way), or in back views the component holding the topmost black pixel (the ground shadow under the
boots touches no skin). **Since 2026-11-13 he is dressed as the movie's Paragus, not aged:** the hair stays black with
Vegeta's sheen; a black moustache on the face row above the chin's (five wide in front views, its ends a row lower; at
the face's front edge in side views); `dress`: the white chest plate is his cape, three rows under its gold the green
skirt, the rest of the blue suit bare tan limbs, the boots purple. (Before: hair edges black, the inside mid grey, a
grey goatee at the chin's centre in front views, at the chin's front edge in side views (the side the
stored frame faces, h-flip aware), only when the head is upright (hair centroid above the face's).)
Group 9 (the Super Saiyan transform's flames) stays as it is; Paragus never plays it. The header is
137's, so the melee boss AI set 21 finds groups 0-2 and 5-8, and group 3 serves the both-down rule.

**Paragus' dialogue portrait (id 120, `paragus_portrait`)**: Vegeta's (Portrait_Table 106, OBJ
palette) with the hair (black and navy outside the face box, read off the portrait) grey with a black
outline and lighter inner streaks, plus a grey moustache over the upper lip and a pointed chin beard.
Speakers >= 8 read `portrait_module[id + 1]` (`0x0800BDCC`), so `tools/krillinsprites.py` takes
`--extra-portrait 120=paragus_portrait` and appends the word; dialogue `text 120 "PARAGUS: ..."`.

**The Saiyan ship** was sprite 171 (Buu's Fury record 1, a purple ship 64x32, later doubled into two
64 x 64 halves, 171 and 172) until 2026-10-21; Ryan wanted it twice that size again, which would take all
of OBJ VRAM, so it is map art now (`tools/shipart.py`, `docs/maps.md` section 9) and 171 / 172 are free.
Preview: `build/<dir>/paragus_preview.png` (every group, both portraits).

## Hercule's beam pose (group 18 of sprite 72, `tools/herculesprites.py`, 2026-10-19)

For the Cell Games beam struggle (`docs/story.md` 4h: Gohan and Hercule side by side firing at the
twin Perfect Cells) Hercule needs a Kamehameha pose; his stock record 72 (21 groups) leaves group 18
empty.

**How the engine plays a beam (decompiled).** Script step 137 `NPCFireKamehameha (char, frames)`
(`0x0800A3A2`; the struggle runs `NPCFireKamehameha 0, 140` on player 1, map 287 runs it on
Imperfect Cell 28) finds the entity showing sprite `char` (0 = player 1) and appends a 0x14-byte
command object (vtable `0x0802521C`: {vt, 0, beam, frames, frames - 8}) to it:

- start (slot 1, `0x0801D788`): creates the beam object (`0x0801D84C`, 0x50 bytes, the player
  Kamehameha's beam class `0x080143A8`) at the centre of the entity's box, adds it to the entity
  list, and calls the entity's `SetAnimation(30)` (vtable slot 10);
- update (slot 2, `0x0801D7DC`): counts `frames` down; at `frames - 8` (8 frames in) fires the beam
  (`0x08014478`) from the entity's position plus a per-facing offset (table `0x08701DEC + 4`: down
  0, 0; up 0, 0; **left -9, +2; right +10, 0**); at 0 ends it (`0x0801451C`); slot 3 = done when 0.

Animation 30 is the control state `0x03002268` (vtable `0x08025038`): enter (`0x0801CB10`) points
the entity's frame group at record + 0x16C = **group 18** and frame 0; its frame logic (`0x0801CB24`)
shows **frame 0 for 8 frames (the charge), then frames 1 and 2 alternating every 8 frames** for as
long as the state lasts. The beam clash earlier in the same scene plays group 18 too. Goku (60),
Gohan (53, 56, 59) and Goku SSJ (61) all hold 7 frames per facing in group 18 but only three
images: 0 the charge (hands cupped at the back hip), 1 the thrust, 2-6 one repeated hold image (the
hair blown up); 16x32 front / back at (0, -24), 32x32 sides at (-8, -24), right = the left blob
h-flipped (attr `0x90002000`).

**The record (`herc_record`).** Record 72's header and all 21 group pointers (ROM addresses, nothing
copied), with group 18 filled by the generator. The Makefile repoints **id 72** at it in the
relocated sprite index (`EXTRA_SPRITES` `72=herc_record`; `spriteclone.py --extra` now lets an id
below 157 replace a stock record), so everything that shows sprite 72 (Hercule as player 1 or 2 on
display row 21, his actors in cutscenes) gains the pose and is otherwise unchanged (checked: only
group 18 differs from the stock record in the built ROM). No new sprite id was taken (176-179 stay
free). Super Saiyan Hercule (157) and old Hercule (158) do not have the pose.

**The frames** (Goku's frame boxes, offsets and attributes; 9 unique frames, 2.4 KB LZ-compressed with
`buu2log2.compress`), all Hercule's own body and colours:

| facing | charge (0) | thrust (1) / hold (2-6) |
|---|---|---|
| left / right | his punch stance (group 7 frame 0: the same lunge and ground line as Goku's beam stance) with the chambered back arm and the front fist removed; Goku's charge arms pasted at the back hip | the same stance with Goku's beam arms (both straight out, open palms) pasted 3 px nearer the body |
| front | idle (group 0) with the hands at the sides removed; drawn: the far arm across the belly and both hands cupped at the hip on the viewer's left | drawn: elbows out in brown sleeves, both open palms over the belt |
| back | idle with the arms trimmed; Goku's back-view hands at the hip | arms out of sight (as Goku's) |

Pasted arms are recoloured: Goku's skin left of the wrist band becomes Hercule's skin ramp (11-14,
outline 17), the band and everything up to the shoulder his gi sleeve (6F / 70 / 71); edges opened
by the erase get the gi or skin outline. The hold image is the thrust with the afro bristling (a
ragged black fringe on every other column of its top and back edge, as Goku's hair rises). The front
arms are drawn because Goku's front beam arms are foreshortened skin over his chest that reads as a tan
block in Hercule's colours.

Preview: `build/<dir>/hercule_beam_preview.png` (and `_x4`): rows Goku 60, Gohan 59, Hercule's new
group 18, Hercule's base frames; four facings x (charge, thrust, hold). Engine proof
(`docs/testing.md` "Hercule's beam pose"): the stock struggle with Hercule as player 1 (the clash and
the Kamehameha, beam from his palms), the same run as Gohan side by side, right / down / up facings
by holding the facing byte while the beam fires, and player 2 (row 21) in the pose in all four facings.

## Hercule's flight from the side (group 12 of sprite 72, `tools/herculesprites.py` `fly_side`, 2026-11-06)

`FlyToPosition` (script step 54, the flight circles, any scene that flies player 1 or an actor) plays **group 12**
(`docs/engine.md`). The stock record 72 draws Hercule's flight from the front and the back only (head, shoulders and
fists toward the viewer with two glints over the afro; from behind the afro and the soles of his boots glinting: 4
frames, the glints yellow, orange, a dot, gone) and its left / right arrays are the front view again: flying sideways
he slid along as a face looking out of the screen. `herc_record` now keeps the stock front and back arrays (ROM
addresses) and gets a side view built from his own frames, laid out as Goku's (60: 32 x 32 at (-8, -24), the body on
rows 17-23, right = the left blob h-flipped): his lying frame (the knock-down's last, group 3 frame 3: on his front,
fists out ahead) raised 8 rows to Goku's flying height, its head (afro and the face turned into the ground: the black
of rows 14-27 x columns 6-21, the skin under it) replaced by his standing side head (idle, rows 0-13) looking where he
flies, and the stock frames' glints (same colours and phases) trailing over his boots. 4 frames, 1 body blob + glints.
Old Hercule (158, the Buu's Fury import) and the tournament's lying table are untouched (`tny_lie` gives 72 its
knock-down's last frame, not group 12). Checks: `tools/headless/hercule_fly.txt` (a flight circle's real flight with
Hercule as player 1, his facing held left and right for a few frames of it) and `art_poses.py --ids 72 --groups 12`.

## Hercule's shooting poses (groups 22 and 23 of 72, 157, 158; `tools/herculesprites.py`, 2026-11-06)

Ryan: "when he shoots his gun, he just shoots up the peace sign, and same with his ki blasts ... we will need them for all
4 shooting directions". The Gun (ability 25) and the Ki Blast (15) both run the ki blast's control state, animation 34
(onUse `0x080131E1`). Decompiled: its enter (`0x08014DE0` -> `0x0800E248`) sets +0x12 / +0x14 to 0, +8 = 0x28 and
**+0x4C = record + 0x9C, group 5**, then the timer to 8; its update (`0x08014DF4`) counts +0x12, shows frame 1 from 0x10,
fires a ki blast every 16 frames (`0x0800EAD8`, the first at 16) and at 0x20 either ends (animation 0) or, for a held fire
with 3 EP, takes 2 EP, toggles the frame 1 <-> 2 and goes back to 0x10. It never touches +0x4C again. Group 5 on Hercule's
72 (and its gold clone 157) is the peace sign, the same front-view frame in all four facings: the Flash's pose (animation
5), so both shots showed it.

**The fix.** `hercule.c` `shoot_pose`: after the stock onUse, when the entity still shows group 5 and its record has the
move's group in all four facings, +0x4C is pointed at **group 22 (the Gun)** or **23 (the Ki Blast)**. A record without
the group keeps group 5. Frames: 0 the wind-up (8 frames), 1 the shot, 2 the next shot of a held fire.

| group | 72 / 157 (gold afro) | 158 old Hercule |
|---|---|---|
| 22 the Gun | Buu's Fury's Hercule's gun anim (record 128 anim 3: the same drawing as 72; Buu's Fury reused LoG2's Hercule), every facing drawn there (right = left mirrored): 0 aimed (frame 1 of Buu's), 1 fired (frame 2: the gun kicks up, the muzzle flash), 2 the same with the flash one step hotter; LoG2's ground shadow added under the feet (Buu's Fury draws none; 72's frames all have one) | `buu2log2.py --map 158 22:3.1+3.2+3.2` (no shadow, as all of 158) |
| 23 the Ki Blast | a push. Side: 0 his guard (the lunge, group 7 frame 0), 1 / 2 the front arm thrust out, palm open: Goku's ki-blast arm (his group 5 frame 2) in Hercule's colours (`compose`, as the beam pose). Front and back: his beam pose's charge (hands at the hip) and thrust (both palms forward over the belt; from behind the arms out of sight) without the bristling afro: a one-handed thrust at the viewer is a foreshortened arm that reads as a tan block | none: his Ki Blast keeps group 5 (he never has the move: the prologue is before the three years) |

`herc_record` and `ssj_record` now have 24 groups (21 empty in `herc_record`; in `ssj_record` it is the turn back),
`buu_record_158` 23 (21 empty). Without `roms/buu.gba` (`BUU=0`) group 22 is group 5's arrays (the peace sign, as before).
`herculesprites.py --buu` / `spriteclone.py --buu` take the Buu ROM (the Makefile's `HERC_BUU`). Preview:
`build/<dir>/hercule_shoot_preview.png` (+ `_x4`: rows 5, 22, 23, four facings x three frames). Old Hercule's Flash
(animation 5) still shows his group 5, which is Buu's gun anim (reach, aim, fire): untouched here.

Users of the new groups: only `shoot_pose`. Every group helper (`cine.c`, `tny_engine.c`, `tny_moves.c`,
`tny_combo_run.c`, `wrap.c`) checks the count and the four pointers, so 21's empty slot is never played. Checks:
`tools/headless/hercule_shoot.txt` (below, `docs/testing.md`), `art_poses.py --ids 72,157,158`.

## Haloed Goku (ids 176, 177; display rows 26, 27; `tools/halosprites.py`, 2026-10-19)

After the Cell Games Goku stays playable but dead, so he wears a halo (`docs/story.md` 4h "After the
Games"). Every LoG2 player record has the dead pose, group 17 (2 frames, front view in all four
facings): the character standing with a pale yellow ring (palette 0x24 / 0x25 / 0x2C) round the top of
the hair, its top arc one row above the hair, its front and side arcs over it; Goku's (60) ring is
13 x 5 px and identical in both frames (only the hair moves). Super Saiyan Goku (61) has no group 17.

**Buu's Fury has no haloed Goku**: its Goku records (ids 97-120; 105 / 107 base, 109 Super Saiyan,
110 / 111 Super Saiyan 3) wear no halo in any animation, and LoG2's dead pose has no Buu animation
(pose table above). Its only halos (found by scanning every frame of all 297 records for a top edge of
halo-coloured pixels) float clear of the head on NPCs: **30 Bubbles** and **125 Gregory** (King Kai's
monkey and cricket), an 11 x 3 ellipse with a gap above the head. Goku's frames have no room above the
hair (it reaches the frame's top rows), so the generator keeps LoG2's own hugging ring.

**The records.** `halo_goku_record` (id 176) = sprite 60 and `halo_ssj_record` (id 177) = sprite 61,
every group and frame decoded, haloed and LZ-compressed (`buu2log2.compress`), headers, frame boxes,
offsets and attributes unchanged (106 KB for both). Per frame the head is the hair: black, or Super
Saiyan yellow (0x2E / 0x78; Goku's own group 9, the transformation, turns gold half way), taken as the
8-connected hair component holding the topmost hair pixel; the ring goes on at its top row - 1 (row 0
at least) centred on the hair's top four rows, as in the stock dead pose. On yellow hair the ring is
white / 0x2C with a black line under the front arc. Group 17 keeps its stock halo. Preview:
`build/<dir>/halo_goku_preview.png` (`_x3`): every group x 4 facings, stock beside haloed.

**Frame counts** (fixed for every generator 2026-10-19, branch `sprite-frame-counts`). The engine
plays a fixed number of frames per pose (the detransform frames 0-3 of group 21, the tumble 0-3 of
group 20) and reads descriptors past a short array without a check, so a generated array must hold
every frame of its source. `sprites.frame_counts` used to guess an array's length from the gap to the
next array or blob, which has no bound for the record's highest-addressed array and cut it to 1 frame
(Goku's group 20 facing right, Super Saiyan Goku's group 21 facing down: 4 frames each, guessed 1);
the haloed Goku crashed on detransform until frames were counted by descriptor runs.
`Sprites.frame_counts` now counts the run of valid
descriptors (OBJ size 8/16/32/64 each way, blob a ROM pointer to a header of kind 0-2) up to the next
array start of these groups or of any stock record (ids 3..156, cached), at most 32. Checked on the
stock ROM: 100 of 2254 arrays change, every one upward (1 -> 2, 3, 4 or 7) and every one the
highest-addressed array of its record (mostly the last group facing right; group 21 / 22 facing down
where those are stored last), and with the run counter all four facings of each of the 898 non-empty
stock groups have the same count (with the gap guess they differed in 131);
`python tools\sprites.py roms\log2.gba --frame-diff` lists them. Generated records that changed:

| record | array | frames (was) | old build |
|---|---|---|---|
| Super Saiyan Hercule 157 (`spriteclone.py`) | 72 group 20 facing right | 4 (1) | overflow read the facing-left array placed after it by the linker: wrong frames, no crash |
| Paragus 170 (`brolysprites.py`) | 137 group 20 facing right | 4 (1) | overflow read blob bytes: party block overwritten, "Jumped to invalid address 0B026920" (r14 `0x08006C05`) |
| Android 13 165 (`bossmodels.py`) | 8 / 9 group 12 facing right | 4 (1) | read neighbouring descriptors: wrong frames |
| Namekian 166 (`bossmodels.py`) | 104 group 22 facing right | 2 (1) | read a neighbouring descriptor: wrong frame |

Unchanged output: `a16sprites.py`, `krillinsprites.py` and `herculesprites.py` (their copied groups
were not truncated; stock groups are referenced by ROM address), `halosprites.py` (it had its own run
counter, now the shared one) and `buu2log2.py` (template 72's facing-down counts were right; the
template layout takes facing-down counts for all four facings, which now always agree). The a16 and
Krillin previews now show every frame of their stock groups. Test: `docs/testing.md` "Frame counts".

**Rows and the swap.** Row 26 = Goku's row 19 with sprite 176, row 27 = Super Saiyan Goku's row 20
with sprite 177; they link to each other as 19 / 20 do, so Goku's Transformation abilities (11 / 12:
animation 0x25 transform, 0x24 detransform, both following the row's link) keep the halo.
`CharacterData_FindBySprite`'s limit is 28. A script makes Goku (slot 4) dead with
`SetCharacterTransformation 4, 176` (opcode 73 finds the row showing sprite 176) and alive again with
`4, 60`; refresh player 2's entity when he plays slot 4 (`old_hercule_set` in `krillin.c` shows how).
The duplicate-NPC rule (`actors.c`) treats sprites 60 / 61 as Goku's while he is on rows 26 / 27.
Seen headless (`docs/testing.md` "Haloed Goku"): walking in four facings, the punch / kick combo and
hit-stun with the halo, the transformation (halo through the gold-hair frames) to row 27, Super Saiyan
walking and punching, and back to row 26.

## Super Saiyan 2 Gohan (record 58 repointed, display row 28; `tools/ssj2sprites.py`, 2026-10-19)

The stock game shows sprite 58 only as player 1 in the last two Cell Games fights (`SetCharacterTransformation
0, 58` -> row 4). Its record has 19 groups with 9, 10, 11, 12, 14, 15 and 17 empty: no hurt pose (11), no
lying pose (12, the knock-out) and no tumble (20, past the group count). Super Saiyan teen Gohan (59) wears
the same purple gi on the same body and frame boxes, so `ssj2_record` (`build/gen/ssj2_sprites_data.c`) is
record 58 with its own header (collision boxes) and group count 21, groups 0-8, 13, 16, 18 by ROM address,
11, 12 and 20 from record 59 by ROM address (Super Saiyan 1 hair on those frames; they show for a few
frames), and 9, 10, 14, 15, 17, 19 empty as in Super Saiyan Goku's 61 (no transformation, Spirit Bomb,
fidget or halo poses). Nothing is copied or drawn. The Makefile repoints id 58 (`EXTRA_SPRITES`
`58=ssj2_record`), so the stock Cell Games scenes get the filled groups too. Preview
`build/<dir>/ssj2_gohan_preview.png` (first frame of every group per facing, ssj2_record above 59).

Portraits: the stock ones fit. Dialogue / switch-screen portrait **61** and status portrait **12** (both
on the stock row 4) are Super Saiyan 2 Gohan; row 28 uses them (portraits 124-125 were not needed).
Seen in play (headless and fork): walk in four facings, the A combo, the Kamehameha (group 18), Masenko,
the ki pose (Burst, Ki Blast), hurt frames from 59.
## Super Android 13 (id 180, portrait 122; `tools/super13sprites.py`, 2026-10-19)

**Since 2026-12-21 his body is the one Buu's Fury cut** (players' comments: the recoloured Broly below was not good).
The retail Buu's Fury has only his scouter text; its prototypes (released 2024, Hidden Palace) have a full fight set.
The sheet ripped from them (The Spriters Resource asset 225057, ripped by Jenova, sheet by TheRedHeadHenry, 640 x 736,
the game's own colours, 64 x 64 cells from y 32, 10 a row, 94 frames) is `roms/sheets/super13.png` (ignored like the
ROMs; Makefile `S13_SHEET`); without it the build falls back to the Broly body. `SHEET_GROUPS` maps cells to groups
per facing (down, up, left; right = left flipped): idle 0-2 / 12, walk 3-6, 7-11, 12-13, ki thrusts 14-16, 17-20,
21-23 (groups 5, 21), swings 24-36 (6), 9 / 19, 59 / 69, 79 / 89 (7), the spin kick 76-88 (8), the dash punch 90-93
(13), hurt 45 / 56, 48, 52 (2, 3, 11, 20), the lift 45-47, 48-51, 52-54 and throw 56 / 60 / 63 (22), his death 37-44
(his face torn, wires out: 12), the nova a spin through 77 / 83 / 78 (25). Every frame is one 64 x 64 object at
(-16, -48), as Broly's front views were; the hurt box is unchanged. `SHEET_COL` fixes the colours the plain nearest
match merges (two greens, two browns, the dark grey). No portrait exists in either game; 122 stays.

The old body, kept as the fallback:

The post-game boss (`docs/story.md` 4i): royal blue skin and orange hair as the movie's (since 2026-11-13; it was pale blue with white hair), huge muscles, red-brown trousers, much
larger than a normal fighter. Neither ROM has him (`docs/sprites.md` "Buu's Fury": no Super 13; the Buu's Fury prototypes released in 2024 do, a full fight set, sheet at spriters-resource.com asset 225057), so the
body is **Legendary Super Saiyan Broly from Buu's Fury (Buu record 28)**: a 64 px tall muscle giant (a LoG2
fighter is about 32 px; Perfect Cell 30 about 40), frames 32x64 / 64x64, with a full fight set and the
cutscene poses his specials need. `tools/super13sprites.py` converts it with `buu2log2`'s converter
(`S13Converter` overrides only the colour step) into **sprite id 180** (`s13_record`, Makefile
`S13_SPRITE`), preview `build/<dir>/super13_preview.png` (and `_x2`: every group x 4 facings x every frame,
the orbs and both portraits).

**Recolour per frame, by body part from geometry** (Buu indices after Broly's own remap table):

| part | how it is found | Super 13 |
|---|---|---|
| skin | Broly's tan ramp (200-205, 16, 18, 66, 67) | blue ramp (LoG2 184 / 186 / 189 / 187 / 76 / 193 / 192) |
| hair | yellow components (28, 110, 5, 29, 30 with their white / orange shading) whose centroid is above the skin's | white and greys (2, 9-12); the skin-ramp strands inside it (pixels with 9+ hair pixels in their 5x5 window, grown three times) grey, its dark outline 14 |
| trousers | yellow components below the skin's centroid of 30+ pixels: the pixels with no transparent 4-neighbour and their 8-neighbours | red-brown (117 / 110 / 111 / 112); the rest of such a component is a swing arc touching the leg: white |
| necklace, arm cuffs | small yellow components below the skin's centroid; silver and gem pixels above the trousers' centroid | blue skin (bare chest and forearms) |
| sash | the largest red component and any red within 6 rows of it | charcoal belt (14 / 15 / 1) |
| boots | silver and gem pixels below the trousers' centroid; red below them (soles) | black boots |
| light, sparks, fire, mouth | anything else (and in the death frames, yellow patches above the belt: light bursting out) | nearest LoG2 colour; Broly's brown swing arcs (210 / 211) light grey |

**The art pass (2026-11-06, `docs/art-audit.md`):** two leftovers of Broly's colours showed in 43 frames. In the side
views the sash's knot sits at the hip 8 rows above the middle of its tails (the largest red piece, which sets the belt
line), outside the 6 rows the rule allowed: a bright red patch on a body with no red; a red piece up to 12 rows above
the line is the sash too, unless it lies within 8 px of his hair (in a crouch his open mouth is that near the sash) or
the frame is a death frame. And a gold arm cuff of 30 or more pixels on a forearm hanging by the hip was taken for
trousers (red-brown stripes on the walking arm, the punch, the ki pose): the trousers are now the largest warm piece
below the skin's centroid, any piece at least half its size and any no higher than two rows above its middle; a
smaller piece hanging above it is a cuff (blue skin).

**Groups.** Hercule's 21-group template layout (as `buu2log2`'s Broly 159), so the melee boss AI set 21
finds idle 0, walk 1, hit-stun 2, charge 5 and attacks 6-8, plus the poses `src/coop/super13.c` plays itself
(`S13_G_*` in `super13.h`); 27 groups:

| group | Buu animation (frames) | used for |
|---|---|---|
| 0 idle, 1 walk | 0 (2), 1 (4) | AI set 21 |
| 2 hit-stun, 3 knock-back, 11 hurt | 9 (shout with shock lines, recoil, crouch) | the stock hurt states |
| 5 charge, 6-8 attacks, 4 / 13 / 14 / 16 / 17 / 18 / 19 / 20 | `buu2log2.GROUP_MAP`, cycled to the template's frame counts | AI set 21, unused fillers |
| 12 | 17 (8): light bursting out of him | the death (S13_G_DEATH) |
| 21 | 3 (3): wind-up, thrust, thrust | ki volley / fan, the beam's release (S13_G_KI) |
| 22 | 18 frames 0-1 (hunch, arms up), 3 frame 1 (throw) | deadly bomber (S13_G_BOMB) |
| 23 | 20 (6): crouching power-up, fire at his feet | ki wave charge (S13_G_POWER) |
| 24 | 21 (6): the roar with flames | the rage roar (S13_G_ROAR) |
| 25 | 19 (8): spinning into a ki shell and out | ki nova (S13_G_NOVA) |
| 26 | an empty 8x8 frame | after the explosion (S13_G_BLANK) |

Buu animations 17-21 draw one front view for every facing. Header: Hercule's template with the group count
27, the largest frame 0x1000 (64x64) and byte 3 = 0x18 (`docs/sprites.md` "Paragus": the entity's OBJ VRAM
slot is sized from it) and **one hurt box for every facing, (-6, -46, 38, 16)** around his position
(`Entity_GetBox` 0x080079B8 adds the position to `record + 0xC + facing * 0x10`): Broly's side-facing boxes
are only 29 px wide, starting 3 px right of the position, so fists landing on his drawn body missed (1 hit
in 33 landed, counted headless, until the box was widened). 80 frame blobs, about 100 KB LZ-compressed.

**Without `roms/buu.gba` (`BUU=0`)** the record aliases Perfect Cell's stock groups (sprite 30, which has
0-3, 5-8, 12, 18) with Cell's groups standing in for the special poses: the build links and the AI runs,
but he looks like Cell.

**Ki orbs** (raw 8-bit tiles, the ROM projectile class's format as `a16sprites.py`): red-pink orbs drawn
procedurally (white core, pink, red, dark red, a flickering spiky rim): `s13_orb_s` 16x16 x 3 frames,
`s13_orb_m` 32x32 x 2, `s13_orb_l` 64x64 x 2 (the deadly bomber over his head), `s13_trail` 16x16 x 2 (the
ki wave's trail). His explosions reuse `a16_boom` (Android 16's fire, `a16_sprites_data.c`).

**Portrait 122** (`s13_portrait`, through `krillinsprites.py --extra-portrait 122=s13_portrait`, Makefile
`S13_PORTRAIT`): Android 16's dialogue portrait (Portrait_Table 26, the square-jawed android face) with the
skin blue, the orange hair white and grey (its outline dark grey), the green armour bare blue shoulders, the
earring gone and the eyes red. Dialogue: `text 122 "SUPER 13: ..."` (speakers >= 8 read
`portrait_module[id + 1]`). Base Android 13 still has no portrait (123 is allocated for it, unused).

## The tournament's player bodies (ids 235-244, `tools/tnyplayables.py`, 2026-10-25)

Player-layout records for the LoG2 bodies that exist only as enemy sets (`docs/tournament.md` 10): Goku's player
header with 21 groups, filled from the enemy groups by `PLAYER_FROM` (idle 0, walk 1 = run 2 = dash 13, knock-down
3 <- knock-back 3 / death fall 12 / hit-stun 2, shout 4 <- 4 / charge 5, ki pose 5 <- charge 5, attacks 6-8, hurt 11
<- hit-stun 2, lying 12 <- 12 / the knock-back's last frame, halo 17 <- idle, tumble 20 <- 3 / 12 / 2, beam 18 <- 18),
every descriptor array padded with its last frame to the frame count of Goku's own array (the engine plays a fixed
count per state). Descriptors point at the stock frame blobs, so a body is a few hundred bytes (`TNY_ART`). Facts
found on the way: the entity's OBJ VRAM size and per-entity frame buffer come from the record's first half-word at
construction (`0x080075A8`: `+0x0E` = size, `+0x30` = a heap buffer of that size; 0x400 for 32 x 32 bodies, 0x1000
for 64 x 64), and the map box (`+0x154`) from header bytes 3 / 4; so a body of another size needs a new entity
(`player.c` `p2_bind` rebuilds player 2). 64 x 64 bodies play fine as players (Perfect Cell, Cooler, Broly 159, Super
13 180). The Kamehameha (animation 48) plays with a group 18 alone (no 19).

## Mr. Popo (id 163, the Time Chamber's hidden room; `tools/popoart.py`, 2026-11-05)

One record in Hercule's 21-group player layout (sprite 72's groups and frame counts, its header with the hurt box set to
(-2, -21, 18, 10): LoG2's standard body box lowered to his height), so AI set 21's groups (0-2, 5-8) are all there whether or
not his AI plays them (`KF_STAND`: it never ticks), and the same record is his scene actor. Source with `roms/buu.gba`: Buu's
Fury record 183 (anims 0 idle, 2 frames; 1 walk, 4; 12 arms held out, 2: 32 x 32 front and back, 16 x 32 sides, no remap),
nearest colour to LoG2's OBJ palette; without it LoG2's own sprite 93 (idle 2, walk 4, 16 x 32; its idle stands in for the
arms out). Drawn by code: the hit-stun (the first idle frame: the side views sheared back from the way he faces, 3 px at the
head, widened to 32 px; the front and back views two rows shorter at the waist), the knock-down (hit-stun twice, then lying)
and the lying pose (the hit-stun turned, `tools/lying.py`). Groups: 0 idle, 1 walk, 2 / 11 hit-stun, 3 knock-down, 4-8 the
arms out (5, the charge, holds the first frame), 12 lying, 13 / 17 idle, 20 hit-stun then lying; 9, 10, 14-16, 18, 19 empty as
in Hercule's. 39 frame blobs, 11.4 KB compressed (29, 7.5 KB from 93), in the second ROM blob (`.rodata.art`). Preview
`$(BUILD)/popo_preview.png` (every group x 4 facings, the hurt box in red). His portrait is the stock 82.

**The art pass (2026-11-06, `docs/art-audit.md`).** Buu's Fury's arms-out frames are a front view: from the side his three
attacks showed a standing Popo (two pixels of arm moved). The side views of groups 6-8 are now palm strikes drawn on his
idle frame in a 32 x 32 box (`popoart.py` `palm`): stand, strike with the stock attacks' white stroke before the hand,
hold, stand; a bare black arm 8 px straight out from the vest's top, the gold bracelet at the wrist, the open hand
upright (6 at chest height, 7 raised four rows to head height, 8 both hands: a three-row arm and a taller hand). Front
and back views keep the arms-out frames. The hit-stun (2, 11) gets the stock hit-stun's white marks over the head for its
first two frames (`sparks`): seen from the front his flinch is two rows and did not read as a hit. He still has **no
flight pose**: his group 12 is the lying frame the fight's fall uses, so `FlyToPosition` slides him along lying down;
walk him, or let him appear in a flash (he teleports).

## Making a new enemy model (generic)

What an enemy record needs depends on the AI set its stat names, because AI modules and enemy control
states address pose groups by fixed index and read the four direction pointers of a group without
checking the record's group count: a group past the count reads whatever follows the record (descriptor
arrays, compressed frame bytes) as pointers. A group inside the count may be all zero only where the
code checks for 0. Rules of thumb:

- Copy a header (`+0x00..+0x4B`: group count, collision boxes) from a stock enemy of the same size
  class (32x32 bodies: 9, 12, 14; 64x64: 34, 74). Byte 1 is 4 for 32x32 bodies and 0x10 for 64x64.
- Fill at least every group the stock sprites of that AI set have (table below; from the 666 enemy
  records in the ROM: groups present on every sprite the game pairs with the set), keep empty groups
  in place, and set the group count to cover them.
- Add group 3 (stand, stagger, fall, lie) for a boss that can be the first of a co-op pair to fall
  (both-down rule, `enemies.c` `DOWN_GROUP`); without it the downed boss freezes in whatever pose
  the knock-back leaves (Android 19, Cooler).
- Group 2 is the hit-stun; group 12 the knock-down / death pose of the androids and Cell forms.
- Build frames with a generator under `tools/` (never commit ROM-derived data): reference unchanged
  stock descriptor arrays by ROM address (as `a16sprites.py` does) or recolour and re-encode them
  (`bossmodels.py`, `buu2log2.compress`); add the record to `EXTRA_SPRITES` in the Makefile (the
  relocated index takes any id; gaps are 0) and preview every group x 4 facings before testing.

| AI set | stats (stock) | sprites the game uses with it | groups on all of them |
|---|---|---|---|
| 8 | wolves, snakes and other animals (8, 14, 37-40, 53...) | 17, 44-47, 90-92, 112-119 | 0, 1, 2, 6 |
| 21 (boss melee) | 3 (17), 4 (18), 26 (Cell Jr), 29 (Cooler), 41, 106 | 9, 11, 31, 34, 48, 156 | 0, 1, 2, 5, 6, 7, 8 |
| 29 (boss) | 5 (19), 6, 7 (Gero) | 12, 14 | 0, 1, 2, 5, 6, 7, 8, 12 |
| 45 / 52 | 9, 10 / 75, 86 (tiger bandits, ...) | 18, 19 / 96, 98 | 0, 1, 2, 6, 7, 8 |
| 59 / 91 | 11, 16, 99, 101 / 31-33 (robots) | 37, 122-124, 127 / 37-39 | 0, 1, 2, 6 / 0, 1, 2, 6, 7 |
| 80 / 116 | 60 Imperfect Cell / 76 Semi-Perfect Cell | 28 / 29 | 0-3, 5-10, 12, 18, 19 |
| 98 | 64, 98 (tournament Krillin, Tien) | 76, 121 | 0-6, 12 |
| 129 | 44 (the red robot) | 50 | 0, 1, 2, 5, 6 |
| 138 / 148 | 21-25 / 78, 79 (Perfect Cell) | 30 | 0-3, 5-8, 12, 18 |
| 11, 15, 32, 38, 66, 74, 106, 149 | regular enemies | (various) | 0, 1, 2, 6 (106 also 18) |

So a regular enemy needs idle, walk, hit-stun and one attack; a boss on set 21 or 29 needs the charge
pose and three attacks as well. King Cold's sprite 74 (5 groups: 0, 1, 3, 4; group 2 empty) under set
21 crashes the first time the AI charges or attacks: groups 5-8 lie past its count and read compressed
frame bytes as descriptor pointers ("Jumped to invalid address C002E564", reproduced in the fork). It
would need a fight set drawn before it can partner Cooler; the story uses the Namekian servant instead.

## Tournament fighters (art-new: ids 185-189, portrait 127; `tools/tnysprites.py`, 2026-10-25)

Five fighters the tournament needs that neither ROM has as a fight set (`docs/tournament.md` 4a), each **one record**
in the playable player layout (21 groups, Hercule's 72 pattern of filled groups and frame counts: 0 idle 2, 1 walk 4,
2 hit-stun 4, 3 knock-down 4, 4 shout 4, 5 ki pose / charge 3, 6-8 attacks 4, 11 hurt 2, 12 lying 4, 13 flight 4, 17
halo 2, 20 tumble 4; plus 16 special melee and 18 beam pose, 7 frames each, for the playables' kits) whose groups 0, 1,
2 and 5-8 are what the melee boss AI set 21 plays, so the same record is an opponent and a player body. **Group 2 of a
player record is the hit-stun** (Hercule 72, Goku 60, kid Gohan 53 all show the hit sparks there; the "run" in
`a16sprites.py`'s comment is wrong), so the two layouts agree; group 3 is the knock-back / knock-down in both. Every
frame is decoded, edited and LZ-compressed (`buu2log2.compress`); the records, arrays and blobs are `TNY_ART` (second
ROM blob, about 185 KB for all five). Previews: `build/<dir>/tny_preview_<name>.png` (+ `_x3`), every group x 4
facings x every frame, and `tny_preview_videl_portrait.png`.

| id | fighter | body | head and colours |
|---|---|---|---|
| 185 | King Cold | Cooler's 64x64 fight set (34: groups 0-2, 5-8, 12; header and hurt boxes Cooler's, largest frame 0x1000) | Cooler's armour greys -> Cold's white / mint plates, his purples -> Cold's purple skin (74's palette), the gems teal; Cooler's spiked head (found from the forehead gem 77: the head is the 8-connected opaque area from 12 rows above the gem to the mouth row, gem + 6, within 12 px) replaced by Cold's head cut from 74 (horns, teal dome, face; back view: the dome over purple skin), mouth on Cooler's mouth row; a red cape drawn per frame from the shoulders to the knees (vertical folds, a ragged hem; behind the body in front and side views, over the back in back views, arms stay in front). Lying frames (12) get the head too (the face toward the viewer), no cape. Cooler's attack frames kept: Cold has Cooler's build, smaller than his cutscene sprite 74 (about 44 px against 62) |
| 186 | Master Roshi | Krillin's: his NPC set 76 (0 idle, 1 walk, 2 hit, 3 knock-down, 4 shout, 5 ki pose, 6 punch combo, 12 lying, 20 = 3) and Goku's 60 (7, 8 attacks, 11 hurt, 13 flight, 16 special melee, 18 Kamehameha pose); Goku's header | upright frames re-headed with Roshi's head from his NPC sprite 88 (bald, red sunglasses, white eyebrows) and his beard (the greys under the chin, joined to it, with a grey outline), chin on the old chin row (Goku: largest black hair component + chin offset from his idle; Krillin: the top opaque row + offset), raised hands that touch a wristband away from the face kept; the turtle shell (green oval, darker plate lines, black rim) on every back view. The gi stays orange / blue (his fighting gi) |
| 187 | Chi-Chi | Android 18's fight set (11: 0-8, 12; 11 hurt = 18's 3, 3 / 12 / 20 = 18's fall 12, 13 = walk); Hercule's header | upright frames: 18's gold hair (and her group 4's dimmer ramp) and face cleared, Chi-Chi's head from her NPC sprite 33 pasted (bun with the pink ring, black hair; chin on 18's chin row, face centre on 18's corrected to sit over the body as on sprite 33; a frame the head would stick out of widened to 32 x 32: "Lying poses, Chi-Chi's head" below); the rest of 18's hair black. Her LoG2 outfit: the blue vest (its dark ramp too, above the waist) -> orange-yellow tabard, the navy below it blue (the trousers), boots dark, the Red Ribbon logo on the back gone |
| 188 | Videl | Android 18's fight set, as Chi-Chi | Videl's head from Buu's Fury (record 276, her short hair at the 25th Budokai, blue eyes; Buu's tan face onto LoG2's skin ramp), a white shirt (vest and sleeves white, plainer stripes), black shorts / leggings (18's own), white shoes. Without `roms/buu.gba`: Chi-Chi's head without the bun |
| 189 | Chiaotzu | kid Gohan's complete set (53, the smallest playable body; his header) | Chiaotzu's head from his NPC sprite 32 (white face, red cheeks, black cap with the red ball), his outfit there: the shirt (greys above the sash touching it or its outline) light blue, the sash red, the trousers black, the skin white. Lying / tumbling frames: Gohan's hair cut back to a round cap around the face |

**Portraits:** King Cold 70, Roshi 80, Chi-Chi 43 and Chiaotzu 42 are stock dialogue portraits (set in `tourney_data.c`'s
portrait column); Videl has none in LoG2, so **127** is Buu's Fury's short-haired Videl (portrait module id 153) on LoG2's
grey frame (the `oldherculeportrait.py` method), appended to `portrait_module` through `--extra-portrait`.
**169-172** (2026-11-01, `tools/ppportraits.py`, `docs/tournament.md` 24.2): Android 13, Cell Jr., the Namekian Warrior
and Evil Buu, each a stock portrait of the body his sprite came from repainted as the sprite was (16's 26, Perfect
Cell's 40, Piccolo's 94; Buu's Fury's Super Buu 127 for Evil Buu, who has none there). A recolour is an index map
applied inside the 3 px frame, the background found by a flood from the top edge through its colours, so a body colour
that is also a background colour (Piccolo's purple gi) keeps its own map.
**169 again (2026-11-06, Ryan: "even android 13's photo when he speaks is recycled from 16 and looks too much like 16 ...
improve his trucker hat on his head and have it say '13' on it"):** neither ROM has an Android 13 or Super 13 face (all
155 entries of Buu's Fury's module 0x086F393C, ids 8-162, and LoG2's 8-114 were drawn as atlases and looked at: Buu's
Fury has Broly 16 and Bojack's crew 104-109, no 13), so it stays a repaint, on another face: **Tien's portrait 95**, a
bald three-quarter head with a heavy brow and a smirk (13's look in the film; 16's is a calm front face with a mohawk
to hide). `ppportraits.py` `a13`: the skull above the cap's band cleared, a crown (a superellipse cut by the tilted
band) with a foam front panel and a two-tone mesh back past the seam, a button, a black two-pixel **"13"** (8 px high,
legible at 1x in the dialogue box) and the Red Ribbon dot his sprite's cap wears, the peak a flat ellipse down over the
brow with its shadow on the skin; long white hair from under the cap down both sides to points on the shoulders; the
whites' greys pale blue; Tien's green strap and its mirror on the other shoulder a sleeveless yellow vest; the
androids' red background (17's 28, 18's 29). The cap's yellows (36 / 38 / 120 / 21) are the sprite's (`bossmodels.py`).
**173** (2026-11-05, the same tool, recipe `dino`): the mother dinosaur of the generator's eggs (`ch4_eggs.lscript`). LoG2
has King Triceratops' own dialogue portrait, **96** (the bestiary 0x086F8E40 entry 112, Triceratops King, sprite 127,
portrait 96; his stock lines in Triceratops Jungle use 96, and 97 when he gives up, the same face in tears), so it is
recoloured, not drawn from his sprite: the hide's browns (19, 20, 22, 23,
113) onto `tools/dinosprites.py`'s ramps (its `HIDE`, `RAMPS`, `nearest`, so the colours are the sprite's own), pink above
row 21 (the frill, down to just under the horns) and orange below (the face), as her sprite's head is; the sprite's
green is the feet, not in the picture. Horns, eyes and the red background stay. Players' frame and size (64 x 64, the
3 px grey frame).

**Test records:** after each sprite record (record + 0x1A0, behind the 21 groups the engine reads) the generator puts an
enemy record for `COOP_CMD_SPAWN_RECORD` (which takes ROM records only): stat 29 (Cooler, AI set 21) for King Cold, stat
4 (Android 18, AI set 21) for the others. `tools/headless/tny_artnew.txt` (`docs/testing.md` "Tournament fighters
(art-new)") fights each for 10 s and then drives the four normal bodies as player 1.

**Seen headless:** all five fight on AI set 21 (idle, walk, hit-stun, charge, the three attacks; King Cold fires Cooler's
ki), take hits and fall to `COOP_CMD_WAVE_CLEAR`; Roshi, Chi-Chi, Videl and Chiaotzu walk, punch, fire the ki blast and
take hits as player 1's body. King Cold as a player body needs a display row (his 0x1000 OBJ VRAM slot comes from the
bind); that is the playables piece's.


## Lying poses, Chi-Chi's head, Spopovich (Ryan's playtest, 2026-10-25, branch `tny-artfix`)

**Lying poses.** The tournament poses its loser in a lying frame at a match's end (`tny_engine.c` `pose_hold`). Ryan:
"the fainting / laying down at the end, you used their flying sprites instead". Checked on every body the tournament
shows (`python -I tools/tnysheet.py BUILT.gba coop.sym OUT.png --lying`, `docs/testing.md` "Tournament bodies"), the
"lying" group was no lying pose for many: the Buu imports' group 12 was their hurt recoil (arms out, upright), Cooler's
and King Cold's 12 is Cooler's death drawn feet-first from above (it stood on the ground like a flying body), Frieza,
Mecha Frieza, General Tao and Cell Jr. have no lying frame at all (the hit-stun stood in), and the stock playables'
12 is a dazed sit (Hercule, Gohan, Trunks) or a half-risen lean (Gohan, Super Saiyan 2 Gohan, Perfect Cell). Now:

| body | lying pose (group 12 unless said) |
|---|---|
| Buu imports (`buu2log2.py` `GROUP_MAP` 12 = `lie`) | the last frame of the lie-down anim 15, else of the fall 17 when it ends wider than tall (Uub, Majin Vegeta, old Hercule 158, Dabura), else the hurt recoil (anim 9 frame 1; Evil Buu his lean 7) turned to lie (`tools/lying.py`): Broly 159, Pui Pui, Yakon, Evil Buu, Janemba; every frame of the group is that one frame |
| King Cold 185 (`tnysprites.py`) | his hit-stun (head and cape on) turned to lie, face down so the tail curls up |
| player bodies (`tnyplayables.py`) | `PLAYER_FROM` 12 = [12, the knock-back's last frame, `ROT`: the hit-stun turned]; Frieza 237, Mecha 238, Tao 239 turned; Cooler 244 turned (override); Perfect Cell 243 the knock-back's last frame |
| stock records (the generated table `tny_lie`, `tnyplayables.py` `LIE`) | Hercule 72, Gohan 57, Trunks 135, Super Saiyan 2 Gohan 58, Semi-Perfect 29 and Perfect Cell 30: their knock-down's (group 3) last frame; Frieza 48, Mecha Frieza 49, Tao 50, Cooler 34: their player body's group 12; Cell Jr. 31: his hit-stun turned (a lying group of its own) |
| Super 13 180 | kneels in group 23 (unchanged: his 12 is the death light) |

`tools/lying.py` `lie(px, xo, yo, face_left)`: hit sparks dropped (8-connected pieces under a fifth of the largest), the
body turned a quarter (head away from the facing; facing right the mirror), on its back or face down (whichever has more
of the body in its lower half: Cooler's tail curls up, not under him), trimmed to the smallest OBJ shape, one row below
the upright body's feet and centred where it stood; `attr_for` keeps 8bpp and clears the flip. The engine lays the loser
in a side facing (left for down / left, right for up / right): the down / up frames of the stock lying groups are front
views half sitting up. Its order: the `tny_lie` entry, else group 12's last frame, else 3's last, else 2's first.

**Chi-Chi's head** ("cut off and shifted to the right"): her head from her NPC sprite 33 was anchored on Android 18's
face pixels; 18's face sits further forward in her head than Chi-Chi's, so the head landed 1-1.5 px forward (to the right
facing right) and its front fell off the 16 px side frames (135 head pixels cut by frame edges over her record). Now
the anchor is corrected per facing by the idle frames' face-to-body offsets (18's against the NPC's: the head sits over
the body as on her own sprite), and a 16 x 32 frame whose pasted head would stick out is widened to 32 x 32 (same
centre; 11 of Chi-Chi's frames, 18 of Videl's, 3 of Roshi's, 5 of Chiaotzu's). The generator prints the pixels still cut
by a frame edge (0, but Videl's 8: one column of her hair on two 32-wide charge frames). Her outfit follows her NPC
sprite too: 18's vest above the waist, including its dark ramp (her side views and the shout / victory pose, which had
stayed navy), is her orange tabard. Roshi had the same anchor fault on Krillin's side frames (2 px back): corrected the
same way; his head now settles onto the shoulders when Goku's hair reached lower (back-view kick and dash), his shell
centres on the body, a raised arm in back views is kept, and a fist cut off by the hair's removal no longer floats.
King Cold's hit-stun lost a floating piece of Cooler's tail. Videl and Chiaotzu: checked, no fault beyond the above.

**Spopovich** ("he just has a weird animation"): his Buu record (242) is a partial set and its first map drew the
charge / shout / dash from anim 17, a front view in every facing, cut his 6-frame walk to its first 4 frames, and (as
every import) played his run as the hit-stun. Now (`data/tny_buu.txt`): the walk sampled over the whole cycle, hurt 9 as
the hit-stun, the knock-down hurt then lying (a frame list), the grappler's lean (7) as the charge (the bear hug's crouch
and his ki), the grab (18) as an attack and the special melee, his punch for the others, the front flex (19) as the
shout / victory pose, his run as the dash. `buu2log2.py` gained, for every import: group 2 = hurt 9 (LoG2's group 2 is the
hit-stun: Goku, Hercule and the enemy sets show the sparks there), walk / run / dash cycles longer than the template
sampled evenly (`LOOPS`), and spec values `lie` and `a.f+a.f+...` (a frame list). Yamu's dash is his run too, Pui Pui's
his walk (was his idle), Kibito's hit-stun his stand (was his walk).

## Sprite leftovers (polish2-art, 2026-10-25, branch `tny-polish2-art`)

Seven leftovers from the art fixes above, each checked on `tools/tnysheet.py` sheets of the built ROM against the
baseline (`build/polart/before_*.png` / `after_*.png`; frame-by-frame pixel diffs in entity coordinates).

**Lying, Yakon / Broly / Janemba** (`buu2log2.py` `LIE_FRAME`, `lying.py`): the turned hurt recoil 9.1 read as a body
sprawled seen from above (Broly's 9.1 is a crouch: turned, his hair stood up off the ground; Janemba's a twisted
crouch). Their death anim 17 is a glow or an explosion, never a fall, so there is no lie-down frame to take. Now Broly
turns his head-back recoil 9.0 (on his side, knees bent) and Janemba his straight recoil 9.2 (on his back, the tail
curled up). Yakon is drawn only from the front (every anim, every facing), so any turned frame is a spread-eagle:
`lying.tuck_limbs(px, half, k)` keeps the rows within `half` of the turned body's middle (head, face, chest) and pulls
the rows outside it toward that band to `k` of their distance (`(0.2, 0.3)`: arms and legs drawn in along the ground),
so he lies on his side facing the viewer. `lie()` takes `tuck=` and `squash=` (rows scaled; tried, not used). The Buu
giants stand with their feet at +14 / +15 below the position; their lying frames sit there too (Spopovich's lie-down
frame sits higher, at -3: Buu drew it so).

**Knock-down (groups 3 / 20), King Cold and Cooler:** King Cold's plan took both from Cooler's 12 and Cooler's player
body (244) took them from `PLAYER_FROM` 3 = [3, 12, 2]: stock Cooler (34) has no knock-back group 3, so both fell through
Cooler's feet-first death mid-fight. Now `tnysprites.py` plan value `(COOLER, 2, "fall")` and `tnyplayables.py`
`OVERRIDE` 34 `"FALL"`: the hit-stun's first two frames (the recoil, King Cold with his head and cape), then the turned
lying frame of group 12 for the rest (the fall plays group 3 over 18 frames, `tny_moves.c` `fallen()`, then the lying
pose: the same frame). The opponent Cooler is stock 34 (no group 3): he still goes straight to the lying table.
**The same for the imports:** `buu2log2.py` maps a group 3 / 20 that would take anim 17 to `9.0+9.1+lie` when 17 does not
end lying (`falls()`: Broly 159, Janemba 208, Kid Buu 204, whose 17 is a regrowth); `lie` may now be an element of a
frame list (the lying pose's frame), and the spec gives Yakon and Pui Pui `9.0+9.1+lie`, Evil Buu `7.0+lie` (they stood
in their hurt pose).

**Videl's hair** (`tnysprites.py` `upright_dirs`): the two 32-wide charge frames (group 5, and group 18 which reuses
them) cut one column of her hair at the frame edge (the generator's "8 head pixels cut"). A frame other than a 16 x 32
one whose pasted head is cut is now made on 8 px of air either side and, when the body and head fit in the frame's
width, cropped back to the same size moved sideways, the descriptor's x offset moved the other way: the 4 hair pixels
come back, nothing else moves. The generator reports 0 cut pixels for all five fighters.

**Roshi's special melee** (`tnysprites.py` `Roshi.transform`): Goku's back-view group 16 raises both fists over his hair;
with the hair gone they floated beside Roshi's smaller head (two pieces of 26-27 px, over the old 24 px limit), and a
fist by the face floated in the front view. Pieces under 40 px (not the body) lying wholly at head height go, and a
3-4 px wristband stub touching only the top of the head's outline. 25 frames lose 2-47 floating pixels (groups 2, 7, 8,
16, 18); nothing else changes. The black motion streak by his head in the back-view frame 1 is Goku's own (it joins
the body) and stays.

**Victory pose, the Buus** (`data/tny_buu.txt`): group 4 (the shout; its last frame is the winner's pose) took Buu's
anim 12, whose frames 2-6 vent steam from the head into a cloud over him. Fat Buu and Kid Buu now play `12.0+12.1+12.0`
(the roar), the three Super Buus `12.0+12.1+18.0` (the roar, then the fist-up flex as the pose).

**Yamu** (`buu2log2.py` `RETOUCH`, `yamu_tuft`): every Buu's Fury record was drawn and checked; 293 is the only Yamu
(lean, shirtless, black trousers, purple sash and wristbands, the M on his forehead) and Buu's Fury drew him bald, so
beside Spopovich (242: the huge brute in the black singlet) he read as a second Spopovich. The import keeps 293 and his
map (AI set 21 and the playable row unchanged); his upright frames get a black hair tuft (`find_head`: the first skin
blob from the top 8 px wide five rows down holding the face's black pixels; 5 px wide and two rows high seen from the
front or back, a crest along the top of the head from the side; Buu palette 1 / 112, exact in LoG2's). His lying
frames stay bald. (The small bald 74 / 163 / 164 are a plain enemy; 231 / 233 a masked ninja; the old note "21 / 272
Yamu with the energy container" is a cyborg and a Vegeta.)

`tools/tnysheet.py` gives giants 18 px under the ground line (lying Buu giants were cut off at the sheet's edge).

**Yakon, again (2026-11-01, `docs/tournament.md` 24.3):** the tucked turn still read as a crab from above. He now lies
as `lying.sprawl(px, xo, yo, face_left, s=0.45)`: his recoil 9.3 (no sparks), upright, its rows squashed to 45 %
(nearest row): LoG2's camera looks down at an angle, so a body on its back along the view is short and wide, face up,
limbs spread on the floor. A frame painted from shapes (on his side) was tried on the same sheet and dropped: it did
not look like Buu's Fury's Yakon. `tuck_limbs` stays in `lying.py` (unused).

## Win poses (2026-11-05, branch `nb-tny-wins`, `docs/tournament.md` 28)

A held pose shows its group's **first frame** (the body's control state recomputes the frame from its timer: `docs/tournament.md`
28), so a pose is a group. The tournament's winner strikes `tny_engine.c` `win_pose` (the table `tny_wins`); every body was drawn
group by group (frame 0 of every group, groups 4 / 5 / 14 / 6-8 frame by frame; `tools/tnysheet.py --cheer` draws the poses as
the engine shows them):

| body | victory pose |
|---|---|
| Android 16 (175, 160) | built (`tools/tnywins.py`, `tny_win_a16`): sprite 8's idle with the right arm raised in a fist; his group 4 is sprite 8's startled look round, his 5 the rocket punch |
| Gohan 57, Krillin 161 | built (`tny_win_gohan`, `tny_win_krillin`): group 4 frame 3, the cheer's arms up, as a one-frame group (their frame 0 is the arms down) |
| Hercule 72 | group 5: the wave to the crowd (his 4 is a shout) |
| Pui Pui 197, Janemba 208 | group 5, held still (`WF_STILL`: a fist / claw up on one leg; the rest of the group is the attack); their group 4 is their idle |
| Super Buu 205-207 | group 4, whose first frame is now the flex (`data/tny_buu.txt`: `18.0+12.0+12.1+18.0`; was the roar with the steam web) |
| everyone else | the old order, group 4, else 14, else the charge 5, at frame 0: the cheer, arms up (Goku 60, Yamcha, Tien, Goku and Gohan of the Buu saga, Vegito, Pikkon), arms out (King Cold, Yamu), the flexes (Broly, Super 13, Spopovich, the Buus), the power-up stances (the androids, the Cells, Frieza, Cooler, Trunks 135) |

**Lying, the same finding:** the lying table's rows "the knock-down's last frame" (Hercule 72, Gohan 57, Trunks 135, Super Saiyan 2
Gohan 58, Semi-Perfect 29 and Perfect Cell 30) showed the knock-down's first frame, the recoil standing. `tools/tnyplayables.py`
`lie_table` now builds a group per facing for them (`tp_lieown<id>`: that frame 8 times, as every built group). Every other body's group 12 lies at frame 0 too
(checked against its last frame).

`tools/tnywins.py` draws on 16's own 16 x 32 idle in a 32 x 32 frame (x offset -8, his slot 0x400): the hanging arm's columns
cleared, the arm painted from a character map in his armour (0x29 olive, 0x2A dark, 0x2E yellow, 0x36 green, black outline)
and skin ramp (0x72-0x75, outline 0x17), the shoulder pad kept over it. Every built group is its frame 8 times and a zero
descriptor per facing (whatever index a body's state picks finds the frame); 16's is one array for all four. Preview `$(BUILD)/tny_wins_preview.png`.
