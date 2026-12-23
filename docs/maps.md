# Maps: format, tools, and adding new maps

Everything a Legacy of Goku II map needs, decoded from the ROM (Ghidra corpus `build/decomp_all/`,
checked against savestates and by rendering every map), and the tools that read and write it:
`tools/maplib.py` (format library, both games), `tools/mapexport.py` (render any map from either ROM),
`tools/mapbuild.py` (build new maps from `data/maps/*.json`), `tools/patch_rom.py --maps` (place
them and relocate the map table). The new maps (zone 15) are in section 9 (the arctic route 9a);
world-map markers in 9b, the arctic landing on the world map in 9c, Papaya Island's in 9d, the world map's 3D
landmarks (its decorations) in 9e; Buu's Fury's maps (its table, names,
the World Tournament grounds) in 10.

Addresses are GBA addresses (file offset + 0x08000000). "Resource" means the loader format of
`Resource_LoadOrDecompress` 0x0801F394: `{u32 mode, u32 size}` then data; mode 0 = stored, 1/2 =
compressed with the IWRAM decompressor (`tools/mapchunks.py` decodes, `tools/buu2log2.py compress`
encodes; the stream sets its own literal width). The Arefu/Legacy notes (facts only) agreed with
everything below that they cover; where they differ, the ROM wins and the difference is noted.

## 1. Loading a map

`Map_LoadInternal` 0x0800C390 (state, zone, area, spawn*, variation, flag), in order:

1. `Map_FindEntry` 0x0800EB7C: linear scan of the MapEntry table (`Map_GetCount` 0x0800E0AC returns
   the constant 327) for `(zone, area)`; not found = fatal error screen.
2. Variation: the warp's variation, or (0) the entry's variation script (+0x28) result, or 1.
   `FUN_0800EB4C` returns `variations[v - 1]` (12 bytes; every variation lookup goes through it: this
   loader, the exits 0x0800C312, the debug Map Test, the new-game map). Hooked by `map_variation_hook`
   (`src/coop/shipyard.c`, 2026-10-21): the Capsule Corp backyard (6/21) gets zone 15 area 10's variation
   (the parked Saiyan ship) while flag 400 is set and the trip is not under way (not 401, or 402); the
   backyard keeps its own MapEntry (records, triggers, on-load).
3. `FUN_080040EE`: marks (zone, area) visited in the area-visit table (unknown maps are skipped).
4. `Map_InitRenderer` 0x08006152 with the variation (section 3).
5. Level gates (+0x20, count +7), items (+0x18, count +5), objects/chests (+0x1C, count +6), each
   gated by its condition word; triggers (+0x10, count +3) and the variation's exits (`FUN_0800C2F8`,
   `FUN_08006264`); music (+0x24); map scripts (+0x14, count +4: NPCs, actors, enemies).
6. The previous map's on-leave script (+0x34), then this map's on-load script (+0x30).

The camera starts at spawn - (112, 76) (`FUN_0800C584`). Warps: script opcodes 38/39
(`WarpToMapWithEntities` / `NoEntities`) pop `y, x, variation, area, zone`; exits call the loader
directly. `docs/coop-design.md` has the co-op test warp (`coop2.cmd = 5`).

**Condition word** (`FUN_08003F06`, used by triggers, items, objects, gates' neighbours, map
scripts): 0 = always; `0x1nnnn` = story flag n set; `0x2nnnn` = flag n clear; `0x3nnnn` = flag n
set, and clear it (once); anything else = pointer to a bytecode script whose result decides.

## 2. MapEntry (0x08409368, 327 x 0x38)

| off | field |
|---|---|
| +0x00 | u8 zone, +1 u8 area, +2 u8 variation count |
| +0x03 | u8 trigger count, +4 map-script count, +5 item count, +6 object (chest) count, +7 level-gate count |
| +0x08 | u32 flags (1 on field maps, 0 in towns) |
| +0x0C | map name id (< 0x10000: index into the name table 0x080E2840; 0xDD = no banner) or a script returning it |
| +0x10 | triggers: array of `{u32 condition, trigger data*}` |
| +0x14 | map scripts: array of record pointers (handler 0x0800B711 NPC, 0x0800D6DF actor, 0x0800E77F enemy; `tools/script_dump.py`) |
| +0x18 | items*, +0x1C objects (chests: condition, item id, x, y, ...)*, +0x20 level gates* (8 bytes each) |
| +0x24 | music id, or a script returning it |
| +0x28 | variation script (picks the variation when a warp passes 0) |
| +0x2C | variations: array of `Map_VariationEntry*`, index variation - 1 |
| +0x30 | on-load script, +0x34 on-leave script |

Maps with the same (zone, area) exist only as variations. The table address is held by four code
literals (0x08005ADC debug menu, 0x08005D5C debug Map Test, 0x0800EBD8 `Map_FindEntry`, and
0x0800195C = `&table[3]`, the new-game map); a whole-ROM scan found no other pointer into it. The
count is `movs r0,#0xFF; adds r0,#0x48` at 0x0800E0AC (max 510 with that encoding). Zones 1-14 are
used; **zone 13 is "Snowy Highlands"** (10 maps of snow, falling-snow overlay), which `docs/story.md`
had missed.

## 3. Map_VariationEntry (0x50 bytes): the map itself

| off | field |
|---|---|
| +0x00 | u32 blend: BLDCNT \| EVA << 16 \| EVB << 24 |
| +0x04 | u8[4] BG0..BG3 priority (added to the BGnCNT base values) |
| +0x08 | u16 width, +0x0A u16 height: the camera's scroll range; the map is (w + 239) x (h + 159) px |
| +0x0C | animated tile sequence count, +0x10 array of sequence pointers (section 5) |
| +0x14..+0x20 | BG0..BG3 layer descriptors (section 4) |
| +0x24 | decoration count, +0x28 decorations (0x18 each), +0x2C decoration sprite sheet (resource) |
| +0x30 | s16 x, y: default spawn |
| +0x34 | walk collision bitmap (resource, 8 KB), +0x38 projectile mask (resource, 8 KB) |
| +0x3C | affine flag: 1 only on the world map (zone 6 area 99, BG2 rotate/scale; its layers are other classes) |
| +0x40 | exit count, +0x44 array of exit trigger-data pointers (section 7) |
| +0x48 | tileset slot table (resource), +0x4C tile bank table (0x084DF574 for every stock map) |

`Map_InitRenderer` 0x08006152 loads the two bitmaps into 8 KB buffers (renderer +0x6C walk, +0x70
projectile, +0x74 a working copy of walk), sets the camera range, creates decorations (`FUN_08005FBA`),
then `FUN_08005F1A`: animation list, the four layer objects (each descriptor's first word is its
create function), the static tileset upload, BGnCNT = table[affine] + priority, BLDCNT/BLDALPHA.

## 4. Layers

**Tiled layer** (create fn 0x080056A1; Buu's Fury 0x08008087 with the identical format):

| off | field |
|---|---|
| +0x04 / +0x08 | s32 scale x / y in 1/1024 (1024 = scrolls with the camera; 512 = half-speed parallax, e.g. the Lookout's clouds) |
| +0x0C / +0x10 | s32 offset x / y in 1/1024 px (layer pixel = world pixel * scale + offset) |
| +0x14 / +0x15 | u8 chunk columns / rows |
| +0x18 | chunk pointer grid, rows x columns; 0 = empty chunk |

A chunk is a resource that unpacks to 32 x 32 GBA text-BG entries (2 KB, 256 x 256 px): bits 0-9 the
VRAM tile slot, bit 10 h-flip, bit 11 v-flip (all BGs are 256-colour, charBase 0, so there are no
palette bits). The renderer keeps a 2 x 2 window of chunks decompressed per layer and DMAs the
256 x 256 window to VRAM (`docs/widescreen.md` "Map streaming"). Slot 0 is blank in every map; empty
cells are entry 0.

**Effect layer** (create fn 0x08004FCD, 49 layers, mostly BG0): an overlay that wraps: +0x04/+0x08
scale, +0x0C/+0x10 offset, +0x14/+0x18 s32 velocity per frame (1/1024 px), +0x1C one 32 x 32 entry
map (resource) DMA'd once to the BG's screen block (`FUN_08004F32`; scroll each frame in
`FUN_08004F76`). Zone 13's BG0 is falling snow drawn with slots 880-895 (an animated sequence of 16
tiles); others are rain and fog. Three other layer classes exist only on the world map.

## 5. Tiles and palettes

- **Palette:** one 256-colour BG palette for every map, 0x081DA4C8 (checked: palette RAM in
  savestates of different maps equals it); OBJ palette 0x081DA6C8. A map cannot have its own BG
  colours, so a recolour means new tiles whose pixel indices point at other entries of the same
  palette (the palette is a broad 256-colour spread: whites, ice blues, greys, every hue).
- **Tile banks:** the bank table (variation +0x4C, 0x084DF574, 168 banks) points at resources of up
  to 256 8bpp tiles (64 bytes each).
- **Slot table** (+0x48, `MapRenderer_UploadStaticTileset` 0x080050C8): u16 deltas, atlas[0] = d[0],
  atlas[i] = atlas[i - 1] + d[i] + 1 (16-bit). Slot i (VRAM 0x06000000 + 64 i) gets atlas tile
  atlas[i]: bank = high byte, tile = low byte. At most 896 slots (VRAM below the screen blocks at
  0x0600E000; the loader's stack buffer is 896 entries). Verified: a decoded table equals VRAM tile
  for tile in a savestate (363 of 363).
- **Animated tiles** (+0x0C/+0x10): sequence = u8 frame count, u8 tiles per frame, u16 first slot,
  then a pointer per frame; a frame is a u32 (packed size) followed by a compressed stream, uploaded
  over its slots every few frames (`FUN_0800501E`). Animated slots may lie beyond the static table.
- **Decorations** (+0x24/+0x28/+0x2C): 0x18-byte records `{s32 x1, y1, x2, y2, u16 0x2000, u16
  0x8000, u16 frame offset, u8 0x28, u8 1}`, OBJ graphics from the variation's sprite sheet (+0x2C,
  a resource of 4bpp frames on field maps; the world map's are 8bpp 32 x 64, section 9e). The barriers ("only Vegeta may pass") are decorations.

## 6. Collision

Both bitmaps are 256 x 256 tiles (2048 x 2048 px), one bit per 8 x 8 tile, eight u32 per tile row:
`word[8 * ty + (tx >> 5)] & (1 << (tx & 31))`; **set = passable**. `Collision_CheckRect` 0x08005D6C
tests a box against a bitmap and fails at the first clear bit, or when the box leaves 0..2048.

- Players test the walk bitmap (+0x34, renderer +0x6C: `FUN_08006366` / `FUN_0800638C`, called from
  the movement and dash states with the entity's box at +0x154).
- Enemies and actors test the working copy (+0x74, `FUN_080063B6` / `FUN_0800E438`).
- Projectiles (ki blasts, rockets) test the projectile mask (+0x38 -> +0x70, e.g. `FUN_08013FDA`
  destroys a blast at the first clear bit). Many maps point +0x38 at one shared all-open bitmap
  (0x084F4444).
- Scripts edit them at run time: opcode 71 `SetCollisionRect` / 72 `ClearCollisionRect` set / clear
  a rect in walk and the enemy copy; 117 `RemoveRectFromMask2` / 118 `AddRectToMask2` edit the
  projectile mask. That is how barriers and opened doors change collision.
- There is no height map: elevation (cliffs, plateaus) is drawn art plus blocked tiles.

## 7. Triggers, exits, gates

**Trigger data** (pointed to by the MapEntry trigger list and by the variation's exit list): +0
create function, +4 activation object getter (returns a static object in IWRAM that decides how the
trigger fires), +8 s16 rect x1, y1, x2, y2 (px), +0x10 payload. Create functions seen:

| create | count | what | payload |
|---|---|---|---|
| 0x0800D7E1 | 153 | dialogue | sequence pointer |
| 0x0800C2C3 | 179 | bytecode script | script pointer |
| 0x0800C233 | 51 (+ exits) | door exit: fires while the player presses the direction | see below |
| 0x0800D9C3 | 18 (+ exits) | walk-off exit at a map edge | see below |
| 0x08010AC7 | 30 | save / switch-characters pad | (unused) |
| 0x0801A6B3 | 14 | world-map landing name banner (world map only) | name id |

Activation objects: 0x0800D8AF exits (the held direction), 0x0800D839 "press A inside the rect"
(flight spots, save pads; verified: standing on the arctic's flight spot does nothing until A),
0x0800D765 dialogue on entering, 0x0800D87F dialogue at a barrier, 0x0801087B/0x0801087F other
script triggers.

**Exit payload** (+0x10, 8 bytes; trigger data is 0x18 bytes): u8 direction (low nibble 0 down,
1 up, 2 left, 3 right: the key that must be held, from the table 0x083ED1B4; high nibble = facing on
arrival + 1, 0 keeps it), u8 zone, u8 area, u8 variation, s16 x, s16 y (spawn in the target map).
Most exits live in the variation's exit list (+0x40/+0x44, always active); some are in the trigger
list behind a condition (story-dependent exits).

**Flight spot to the world map:** a script trigger (create 0x0800C2C3, activation 0x0800D839) whose
script is `PushByte 43; PlayMusic; PushMultiVarint [6, 99, 1, x, y]; WarpToMapWithEntities` (x, y =
where the flyer appears on the world map, e.g. (1632, 1592) at Gohan's house). The board you walk up
to is a **decoration** (`{x, y, x + 32, y + 32, 0x2000, 0x8000, frame, 0x28, 1}`, 8bpp, 32 x 32), not part of the trigger: the
rect sits round it at (x - 13, y - 7), 47 x 55 (West City's (342, 1216), rect (329, 1209)-(376, 1264)), its post is 16 x 8
blocked in the walk bitmap at (x + 10, y + 24), and a light-blue cloud is usually painted under it. The cheapest
sheet holding only the sign is zone 7 area 1's (1 KB, frame 0); a map spec adds it with `"decorations"` (`tools/mapbuild.py`,
`data/maps/papaya_plaza.json`, `arctic.json`; on `arctic_summit.json` joined to the rocks' sheet, no stock sheet holds both). The world map (zone 6 area 99, affine) has a
pair of triggers per landing site: a script trigger warping to the town and a 0x0801A6B3 banner.

**Level gates** (+0x20, 8 bytes): u16 x, u16 y (where the number is drawn), u8 barrier (the
decoration it labels, found by message 6), u8 colour, u8 level, u8 character (party slot; 255 = any).
Colour and character pairs in the stock maps: 6 Gohan (0), 4 Piccolo (1), 3 Vegeta (2), 7 Trunks (3),
39 Goku (4), 5 Hercule (5), 2 anyone (255).

A story spec changes a stock barrier with mapedit's `items` (`condition`), `triggers` (the refusal's `condition`, `payload`)
and `gates` (the label) fields; a label with slot 255 or colour 2 draws a "?" instead of its number, and colour 8 (no character's) draws it in yellow; the Snowy Highlands one (zone 13 area 5) is the example (`data/story/dragon_balls.json`).

**A working barrier** (zone 8 area 28, the "Only Vegeta" cave) is five pieces: the decoration (the
force field, id 0, its rect blocked in the walk collision); the gate (the number); an **item**
(MapEntry +0x18, count +5) `{u32 condition, u8 decoration id, u8 1, u8 3, u8 0, handler 0x0800F9A3,
script}` whose condition (a script: active character == 2 and level of character 2 >= 50) is tested
**when the map loads**, and whose script runs when that player presses A at the decoration (play
sound 47, `SetCollisionRect` + `RemoveRectFromMask2` over the rect, `SetStoryFlag 280`, and the
decoration disappears); a dialogue trigger "Only Vegeta is allowed to pass through this barrier."
whose condition is "active character != 2 and flag 280 clear"; and an on-load script that, once
flag 280 is set, hides decoration 0 and opens the rect again. So the right character must be the
active one when entering the map. `mapbuild`'s `barrier` block generates the item, the conditions
and the on-load script for any character, level and flag. Items in general: `FUN_0800F034` attaches
the record to the decoration found by id (message 6); decorations answer message 4 (show / hide,
argument id << 1 | visible) and 6 (find by id).

## 8. Tools

```
python tools/mapexport.py --list                         every map: index, zone, area, variations, name id + name, each variation's address, size, non-tiled layers
python tools/mapexport.py 8 28 [--var V] [--grid]        build/maps/z8a28v1*.png: per layer, composite, walk / projectile overlays, .txt summary
python tools/mapexport.py --map 8/28 --map 9/1 --sheet build/maps/sheet.png   several maps + a labelled contact sheet (50 %) and sheet_half.png (25 %)
python tools/mapexport.py --buu --list / --buu 7 6       Buu's Fury (roms/buu.gba): the same for its maps (section 10)
python tools/mapexport.py --all --out build/maps/all     all 335 variations (about 25 minutes)
python tools/mapexport.py --tileset 8 28                 the VRAM tile slots of a map, numbered
python tools/mapexport.py 15 1 --rom build/maps/log2-wide.gba --table <table_offset> --count <rows>   a built ROM's new maps (both from build/maps.patch.json)
python tools/mapbuild.py build data/maps/*.json OUT.json [--free 0xD00000] [--preview DIR]
python tools/mapbuild.py preview data/maps/arctic.json --out build/maps/preview
```

`mapbuild.py` spec reference (the module docstring has the full list; coordinates are 8-px tiles
for layout and collision, pixels for objects):

- `base` [zone, area]: header defaults (priorities, blend, decoration sheet) and, with `"layout":
  "base"`, the starting layers, collision and the objects listed in `keep` (decorations, gates,
  triggers, exits), which follow every insert/crop.
- `tileset`: `"base"` keeps the base map's slot table (copies stay valid, animations keep working);
  `"fresh"` starts empty and adds only the tiles the layers use, from any map (slots are translated
  through the stock atlas, so tiles of different maps mix freely up to 896).
- `ops`, in order: `insert_cols` / `insert_rows` (repeat a band of the whole map: layers, collision,
  objects), `crop`, `stamp` (copy a rect of another map's layers and collision; `layers` /
  `to_layers` route BGs, `flip` "h"/"v"), per-layer `fill` (tile a source block over a rect),
  `copy`, `clear`, `solid` / `texture` (generated tiles in palette colours: our art, no ROM data;
  a `fill` with `"anchor": "map"` phases its block to the map origin, so separate fills and stamps
  shifted by a multiple of the block join without seams),
  `png` (an image cut into tiles, matched against the tileset with flips, new tiles otherwise; `"draw":
  NAME` instead of a `"file"` takes the picture from `tools/NAME.py`'s `draw()`, our own art drawn by code,
  e.g. `shipart`), and
  collision `walk` / `block` (rects), `walk_ellipse` / `block_ellipse`, `border`, `from_layer`;
  `"mask": "proj"` or `"both"` picks the bitmap; `art_footprint` (`"draw": NAME, "at": [col, row]`) applies
  the collision `tools/NAME.py`'s `footprint()` gives for that picture.
- `recolor`: rules by hue range, saturation and luminance mapping each palette colour onto a colour
  ramp, quantised to the nearest palette entry; every tile (and animated frame) becomes a new tile in
  new banks appended to a copy of the bank table. A stamp with `"recolor": false` keeps its tiles out
  (the arctic landing's grass flight spot).
- `effect` {from: [zone, area]}: that map's BG0 overlay, its animated tiles and blend; the base
  map's own animations move out of the way when their slots collide.
- `triggers` (flight / warp / script (`"payload": "script:NAME"` or raw `"bytes"`) / dialogue / savepad: the stock save and switch-characters pad,
  16 bytes, stamp its art from a map that has one), `exits` (edge / door; **use door exits at a
  bordered edge**: an edge exit's rect must be reached, and a 1-tile `border` stops the player about
  20 px short, the same trap as area 47's top exit in 9b), `gates`, `onleave` (`"script:NAME"`), `onload` (the barrier pattern with a
  flag), `records` (an enemy with `"action": "like"` keeps the stock record's defeat action, e.g. the
  random item drop), `spawn`, `name_id` (an id from 356 up is one of ours, `docs/ids.md` "UI strings"),
  `music`, `flags`, `priorities`, `objects` (decorations from parts of stock sheets, below). An enemy record may name its
behaviours inline (`"behaviours": ["0x083EE430"]`, what the engine reads at +0x1C) instead of `"like"`; a `png` op's `"arg"`
goes to `draw(arg)`. Script and dialogue triggers take `"activation"`: `"press"` (A inside the rect),
  `"enter"`, `"facing"` (defaults: script press, dialogue enter). `records` also take `"kind": "npc"` (a talkable
  town NPC, `"talk": "seq:NAME"`), and `"onload": "script:NAME"` runs a script from the spec's sources (2026-10-25,
  the tournament grounds).
- **Fallbacks without a ROM (2026-11-05):** a spec with `"unless": "buu"` is built only when that ROM is absent (a
  fallback of the same zone / area, the Time Chamber's `chamber_*_plain.json`); a record, an exit or a trigger with
  `"requires"` / `"unless"` is kept only with / without it (a sprite the Buu ROM brings; a door whose arrival differs on the
  fallback). An `objects` part with `"turn": {"shape": "64x32", "rect": [x, y, w, h]}` is that piece of its frame turned a
  quarter clockwise into one 16x32 frame (the gate's beam standing across a door in a side wall).
- **Objects drawn by code (2026-11-05, the Time Chamber's portal):** an `objects` part `{"draw": NAME, "arg": ARG}` is `tools/NAME.py`'s
  `obj(ARG)` frame (RGBA, converted to 8bpp in the OBJ palette 0x081DA6C8, 1D tiles); a `"32x64"` shape; a list entry's `"flip"`
  (`"h"`, `"v"`, `"hv"`) sets OAM attribute 1's flips (one frame shown turned).
- Foreign maps: a `src.map` of `{"rom": "buu", "variation": "0x0822229C"}` reads a Buu's Fury
  variation record (`--buu-rom`, default `roms/buu.gba`); its tiles are converted to LoG2's palette
  (nearest colour) as new tiles. A spec with `"requires": "buu"` is skipped when that ROM is absent
  (the Makefile passes it when `BUU=1`), so builds without `roms/buu.gba` still work.

Output: one JSON with `records` (file offset + bytes, all in free ROM from `--free`), `rows` (one
MapEntry per map), `table_offset` (room for 327 + n rows). `patch_rom.py --maps` writes the records
(refusing anything that is not 0xFF padding), then copies the 327 stock rows **as patched so far**
(after `--data-patch`, so map-record edits at the original offsets, e.g. the story session's
`tools/mapedit.py`, are kept) to the new table with the new rows appended, repoints the four
literals and sets the count. The old table stays in place. `make` runs it by default (`MAPS=1`,
`MAP_FREE=0xD00000`; free-ROM use: 0x800000 code, 0x900000 Hercule data, 0xA00000 party tables,
0xB00000 story scripts, 0xD00000 maps). Previews land in `$(BUILD)/maps/`.

## 9. The new maps (zone 15)

| zone / area | spec | what | size | spawn |
|---|---|---|---|---|
| 15 / 1 | `data/maps/arctic.json` | The arctic landing (post-game only, 9c): zone 8 area 28 widened and deepened into a snowfield, recoloured to snow and blue-grey ice, Snowy Highlands' falling snow; ice cliff wall with the cave mouth (a door up the mountain since the Vegeta barrier was removed, 2026-10-19), a frozen pond, two outcrops, the flight spot on a grass patch (Snowy Highlands' landing art, not recoloured) | 432 x 368 | (136, 264) |
| 15 / 2 | `data/maps/time_chamber.json` | Hyperbolic Time Chamber: white void floor (generated tiles), the living quarters at the top edge (the Lookout palace facade, dome and entrance canopy), a door exit under the canopy back to the Lookout's chamber room (zone 9 area 3 at (96, 168), in front of the chamber door; until 2026-10-19 it led outside to zone 9 area 1) | 640 x 480 | (312, 280) |
| 15 / 3 | `data/maps/broly_arena.json` | Broly's arena, New Planet Vegeta in the Broly chapter: the walled basin of zone 3 area 6 (Northern Wastelands) as the arena floor; a 224 px landing zone south of the basin (walkable up to the rim) with the Saiyan ship (2026-10-21: `tools/shipart.py`'s 256 x 160 art on BG2 at x 192-447, y 504-663, blocking but for its doorway and ramp; Goku's pod crater, scenery on the plain above that took 660 of the 896 tile slots, was removed to fit it: 410 slots now; no save pad since 2026-10-20) and Broly actors, the rim trigger and Broly's boss record (`data/story/broly.lscript`); no flight spot (the players leave by the story) | 640 x 768 | (320, 680) |
| 15 / 4 | `data/maps/broly_crater.json` | Optional (built when `roms/buu.gba` is present): Buu's Fury's walled wasteland crater (variation 0x0822229C there) imported whole, tiles converted to LoG2's palette, its own collision | 480 x 400 | (240, 340) |
| 15 / 5 | `data/maps/arctic_climb1.json` | The arctic route's first climb: a trail between walls of snowy trees (Snowy Highlands area 1), two cliff tiers (area 3's cliff band) with the pass at alternate ends, pines and round trees; 7 enemies | 480 x 720 | (240, 672) |
| 15 / 6 | `data/maps/arctic_climb2.json` | The second climb: the same trail higher up, ending under area 5's upper cliffs with the cave on to the ridge; 6 enemies | 480 x 672 | (240, 630) |
| 15 / 7 | `data/maps/arctic_ridge.json` | The ridge: Snowy Highlands area 9 (plateau under a cliff arc with a cave), a path up from below (area 10's dip), area 7's save pad; no enemies | 288 x 400 | (160, 276) |
| 15 / 8 | `data/maps/arctic_summit.json` | The summit: Snowy Highlands area 10's clearing stretched to 720 x 592 (crown of cliffs and snowy trees at the back, rock rims on the sides, the path up at the bottom), a flight spot on a grass patch, four breakable rocks (Ryan, 2026-10-20: zone 13 area 2's large rock, 3 hits, the stock large-rock drop) | 720 x 592 | (336, 464) |
| 15 / 9 | `data/maps/saiyan_ship.json` | Inside the Saiyan ship (the Broly chapter): Buu's Fury's round room (variation 0x082546A0) imported whole, its Capsule Corp pad (BG2) cleared, the side and bottom openings closed, the top doorway opened; its two door triggers (a trigger's condition is tested when the map loads: the trip under way, then the ride home landed and not out yet) lead out of the ship's door onto New Planet Vegeta and, after the ride home, into the backyard; their rect reaches 20 px below the doorway (the co-op leash stops player 1 at y 80 when player 2 is at the far side) | 240 x 240 | (96, 192) |
| 15 / 10 | `data/maps/yard_ship.json` | The Capsule Corp backyard (6/21) with the Saiyan ship parked (2026-10-21): the stock map with `tools/shipart.py`'s ship on BG2 (under the players) at x 216-471, y 280-439, blocking but for its doorway (x 328-359, y 392-419) and ramp; 643 of 896 slots. Never warped to: `map_variation_hook` (section 1) hands its variation out for 6/21 while the ship is parked | 600 x 600 | (168, 272) |
| 15 / 18 | `data/maps/chamber_open.json` | **The Time Chamber's open area** (`docs/time-chamber.md` 12.2): a white void 2048 x 2048 (the collision bitmap's whole size), the living quarters (the old chamber's facade, moved), the gate (zone 8 area 16's pillars, its six lights and three beams as decorations 0-8), six entrances drawn by `tools/chamberart.py` (2026-11-05, phase 5: Roshi's dojo front, the pirate airship's hull, Frieza's saucer, the Namekian dome, Gero's bunker door, Paragus' round ship; 96 x 80, left-right mirrored, 42-56 slots each), each door into its room (15/19-24), sixteen jars (14/2's stone pot) with `ch_jar_drop`, seven spot records (stat 155, condition `noflag:530`); since 2026-11-05's `nb-chamber2` (`docs/time-chamber.md` 13): no save pad, a red carpet from the quarters to every door and the gate (`tools/chamberpath.py` `carpet`, BG2), a white stone wall across the map at y 296-400 with the gate's pillars in it (BG2, rows 0-49 blocked), the portal between the pillars (its sealed ring on BG2; decorations 25 / 26 the lit swirl, 32 x 64, drawn by code, one frame and its half-turned copy), the door home's dark doorway (BG1) and an EXIT sign (BG2); the portal's trigger (script `ch_portal`, enter) in place of the old door exit, and no exit on the quarters' door (chamber.c asks first); 602 of 896 slots | 2048 x 2048 | (1016, 1304) |
| 15 / 19 | `data/maps/chamber_dojo.json` | **The Time Chamber: Roshi's dojo**, the pattern for a room (`docs/time-chamber.md` 12.4): zone 6 area 70 whole, BG1 at priority 2, a plaque (8/37's) on the back wall, decorations 0 the plaque's ON, 1 the gate's beam across the door, Roshi's and Chiaotzu's actors, the intro and lever triggers | 280 x 296 | (140, 252) |
| 15 / 20 | `data/maps/chamber_pirate.json` | **The Time Chamber: the pirate airship** (2026-11-05, needs `roms/buu.gba`): Buu's Fury's deck (12/1, variation 0x081FEF3C) imported whole (BG0 chains, BG1 deck; its non-chunk sky layers do not import, so BG3 is a generated sky), its Capsule Corp pad covered by planks copied from four slats left (`copy`), a yellow plaque (8/37's) on the back rail on BG2, the gate's beam turned upright (`"turn"`) across the gangway on the right; Tao and three Warlord's Henchmen; priorities 2, 3, 2, 3. Without the Buu ROM `chamber_pirate_plain.json` (Capsule Ship 3 in brown, `"unless": "buu"`) stands here | 400 x 320 | (364, 128) |
| 15 / 21 | `data/maps/chamber_frieza.json` | **The Time Chamber: Frieza's ship, his throne room** (needs `roms/buu.gba`; `docs/time-chamber.md` 13.6): Buu's Fury's 8/27 inside Babidi's ship (pillars, the round pad, the dome at the back as his hover pod) whole, its bottom wall cleared and 8/19's corridor stamped there (the door), 8/19's top doorway stamped right of the pod (the way on to 15/29, blocked until the lever), a purple plaque on BG1 left of the pod; Frieza and King Cold. Fallback `chamber_frieza_plain.json` (Capsule Ship 3 in purple) | 400 x 400 | (200, 320) |
| 15 / 22 | `data/maps/chamber_namek.json` | **The Time Chamber: the Namek ship**: LoG2's Capsule Ship 3 (6/58) whole, its red floor recoloured green (`recolor`; the stamped plaque keeps its colours), its BG0 seats neither drawn nor solid there, a green plaque on BG1 right of the energy column (priorities 1, 2, 3, 3), the stairs at the bottom the door; Buu-saga Piccolo (a record with `"requires": "buu"`) and the Namekian, the Namekian alone without the Buu ROM (`"unless"`) | 320 x 320 | (160, 286) |
| 15 / 23 | `data/maps/chamber_lab.json` | **The Time Chamber: the lab**: Dr. Gero's computer room (8/63) whole, a blue plaque on BG2 (the computer's layer, empty there) at the top of the left bay; 18 and 17 | 368 x 368 | (216, 326) |
| 15 / 24 | `data/maps/chamber_saiyan.json` | **The Time Chamber: the Saiyan ship** (needs `roms/buu.gba`): the Broly chapter's round room again (Buu's 6/6, as `saiyan_ship.json`), its pad cleared, the side openings and the top doorway closed, the bottom opening the door (16 px taller than the stamp: the way out below it), a black plaque on BG1 right of the doorway; Broly and Paragus. Fallback `chamber_saiyan_plain.json` (Capsule Ship 3 in grey, Paragus alone). Since `nb-chamber2` the side openings are doors to 15/27 (left) and 15/28 (right) and the top doorway to 15/31, blocked until the lever is thrown (chamber.c `ways`) | 240 x 256 | (120, 212) |
| 15 / 25 | `data/maps/chamber_popo.json` | **The Time Chamber: Mr. Popo's room** (`docs/time-chamber.md` 12.7, 13): a white floor tinged violet, the gate's pillars at the bottom with the lit portal between them (`chamberpath.py` `portal_open`, BG2), the way back; four big jars; his actor | 480 x 400 | (244, 340) |
| 15 / 27 | `data/maps/chamber_saiyan_bed.json` | **The Time Chamber: the Saiyan ship's bedroom** (needs `roms/buu.gba`; `docs/time-chamber.md` 13): Buu's Fury's 6/8 (variation 0x08253924) but its BG0 effect, its right opening the door back to 15/24; two stone jars; beside the bed (A, `"press"`) the find, `ch_find` (a +3 Endurance Capsule once, flag 531) | 240 x 160 | (196, 108) |
| 15 / 28 | `data/maps/chamber_saiyan_store.json` | **The Time Chamber: the Saiyan ship's store room** (needs `roms/buu.gba`): Buu's Fury's 6/7 (variation 0x08253DE4) layers 1-3 (its decorations not imported), the left opening back to 15/24; two stone jars; facing the cold box the find (a Senzu Bean once, flag 532) | 240 x 160 | (36, 108) |
| 15 / 29 | `data/maps/chamber_frieza_crystal.json` | **The Time Chamber: Frieza's crystal room** (needs `roms/buu.gba`; `docs/time-chamber.md` 13.6): Buu's Fury's 8/19 whole (the fight room until 13.6), its right opening shut; the bottom corridor down to 15/21's way on, the top doorway up to 15/30; two stone jars; facing the crystal's dais the find (a +3 Power Capsule once, flag 533) | 400 x 400 | (200, 330) |
| 15 / 30 | `data/maps/chamber_frieza_control.json` | **The Time Chamber: Frieza's control room** (needs `roms/buu.gba`): Buu's Fury's 8/34 (variation 0x0822A798), its right opening shut by 8/20's right wall, 8/20's console in the middle, no other door than the corridor down to 15/29; two jars; facing the console the find (a Senzu Bean once, flag 534) | 240 x 240 | (112, 196) |
| 15 / 31 | `data/maps/chamber_saiyan_lounge.json` | **The Time Chamber: the Saiyan ship's lounge** (needs `roms/buu.gba`): Buu's Fury's 6/7 walls and floor (BG1, BG3; not its cold box), its left opening shut by its right rim mirrored, the round room's (6/6) bottom doorway stamped into the bottom rim (down to 15/24's top doorway, blocked there until the lever), 6/6's table in the middle; two jars; facing the table the find (a +3 Strength Capsule once, flag 535) | 240 x 176 | (120, 150) |
| 15 / 32 | `data/maps/krillin_cliff.json` | **Krillin's barrier** (`docs/time-chamber.md` 14): Northern Mountains 8/28 whole (cliff wall, cave mouth, the stock barrier decoration 0 and its gate: character 6, level 50, colour 39), flag 384; the kept "Only Vegeta" trigger says "Only Krillin" (`barrier`'s `"message"`); the cave mouth up into 15/33, the bottom edge back to Master Roshi's island's east shore (11/1 at (872, 370); a door exit since 2026-12-20: as an edge exit it never fired, the player stops at y 264); a fly pad at (120, 196) (1/5's, `decorations` joined to the barrier's sheet, priority 56: under the characters) back to the island's (`kr_fly_back`); reached from the island's fly pad (11/1 decoration 7 at (856, 336), `data/story/krillin_route.json`, `kr_fly`) | 304 x 272 | (136, 214) |
| 15 / 33 | `data/maps/krillin_cave.json` | **Krillin's cave**: the Mushroom Cavern's last room (4/62) whole, six enemy records (the chamber's top-tier stats and bodies, 8/28 record 0's wander and drop through `"like"`), his stone statue on the back ledge (decoration 0, `tools/statueart.py`), its trigger (`kr_trophy`, noflag 383); the left door back out | 368 x 336 | (24, 280) |
| 15 / 34 | `data/maps/trophy_hall.json` | **The Time Chamber's trophy hall**: a fresh white room, the carpet and six pedestals drawn by `tools/statueart.py` (BG2, blocked), decorations 0-5 the statues (6/3's stock figures, the stock Super Saiyan for Goku, our Krillin; Hercule's and 16's removed 2026-12-19), hidden at load (`th_onload`: trophy.c shows the found), six statue triggers (A facing, 48 x 60 in front of each pedestal); one screen so every statue is in view; the door back to Kami's Lookout's Time Chamber room (9/3, (96, 152)); in by that door's question (B, `lk_tc_door`) | 240 x 160 | (120, 140) |
| 15 / 11-16 | `data/maps/papaya_*.json` | **Papaya Island, the tournament grounds** (2026-10-25, needs `roms/buu.gba`): Buu's Fury's zone 7 imported whole, map by map: plaza (7/1 v2, the landing's beach and flight spot, save pad), street (7/2), courtyard (7/3, the unlock board drawn by `tools/boardart.py`), infirmary (7/4), waiting room (7/5, save pad, the director), ring (7/6); exits, people and the ring's numbers in `docs/tournament.md` 9b; the world-map landing in 9d | 480 x 560 ... 720 x 720 | plaza (232, 392) |

Reaching them from story scripts: `PushMultiVarint [15, AREA, 1, x, y]` then `Step 38
WarpToMapWithEntities` (or 39 without entities), from a trigger script, a dialogue entry or an
exit record `{dir, 15, AREA, 1, x, y}`; the debug Map Test lists zone 15 too. (Until 2026-10-19 the
arctic's cave sat behind a working copy of the stock Vegeta barrier with story flag 380; the
`barrier` block in `mapbuild.py` still builds one for any character, level and flag.)

### 9a. The arctic route (zone 15 areas 1, 5-8; `docs/story.md` 4i, built 2026-10-19)

The Android 13 post-game's way up the mountain, reachable only once flag 381 is set (9c):

| from | exit (door: hold the direction inside the rect) | to (arrives at) |
|---|---|---|
| world map (6 / 99), rect (1043, 739)-(1156, 860), flag 381 | press A | landing 15 / 1 (136, 264), on the flight spot |
| landing 15 / 1 | cave mouth (336, 8)-(368, 56), Up | first climb 15 / 5 (240, 672) |
| first climb 15 / 5 | bottom (200, 680)-(280, 720), Down / top (200, 0)-(280, 40), Up | landing (352, 80) / second climb (240, 630) |
| second climb 15 / 6 | bottom (200, 632)-(280, 672), Down / cave (288, 64)-(328, 104), Up | first climb (240, 56) / ridge (160, 276) |
| ridge 15 / 7 | path down (144, 360)-(176, 400), Down / cave (128, 64)-(160, 104), Up | second climb (308, 120) / summit (336, 464) |
| summit 15 / 8 | path down (320, 552)-(352, 592), Down | ridge (144, 112) |
| landing, summit | flight spots (89, 217)-(168, 296) and (201, 401)-(268, 476) round their signs, press A | world map (1100, 800), the arctic landing |

- **No flight while Super 13 fights** (Ryan's play, 2026-11-06: "the world map shouldnt be accessible during the fight
  here ... i accidentally used the world map": the summit's sign stands at the fight's edge, and A is the punch).
  `super13.c` `flight_hold`: from his spawn (the scene's end) to the end of his explosion, every world-map flight box of
  the map (a script box, 0x08023BC0, whose script starts `PushByte 43; PlayMusic`: every stock flight spot and
  `mapbuild`'s "flight") has its x edges mirrored below 0 (x -> -x - 1, an empty rect; mirrored back after, no RAM), so
  neither player's A fires it and a swing there is a swing. The path down (a walk-off to the ridge) stays open: it
  leads to the climbs, not the world map, and a return is the scene's short retry. Test `tools/headless/summit_flight.txt`.
- **The other boss fights, checked for the same hole (2026-11-06):** the maps with a world-map flight spot (3/1, 4/3,
  6/1, 7/1, 7/19, 8/1, 8/48, 9/1, 10/1, 11/1, 12/1, 12/6, 13/1, 14/1, 15/1, 15/8, 15/11) against every boss record and
  scripted boss: only two stock maps hold a boss beside a flight spot, and the stock game already keeps them apart by
  the box's condition, tested at the map's load: Gero on 7/19 (the flight needs flag 86, his fight's trigger needs it
  clear; 86 is set by his defeat) and Cell against Trunks on 12/6 (the flight needs 151, set by that fight's defeat
  dialogue). Our fights (16, 19 + 13, the eggs, the road, Cooler, Broly, the Cell Games, the Chamber, the tournament)
  are on maps without one. Only the summit had the hole.

- **Save pad:** the ridge, rect (184, 176)-(233, 217) (Save / Switch Characters; a save there loads back on
  the ridge and the Select Game screen names it "The Arctic").
- **Enemies** (stock Snowy Highlands records copied with `"like"`: behaviours and item drop; co-op
  adds a twin to each, HP x1.5): first climb 3 wolves (stat 104, sprite 149), 2 lions (55, 109), 2 birds
  (67, 79); second climb 3 bandits (70, 91), 2 tiger bandits (10, 19), a lion. With every twin standing the
  largest free OBJ VRAM block was 15.6-15.9 KB (first climb) and 18.2 KB (second).
- **Name:** every arctic map is "The Arctic" (`ui_strings` 356), shown in the map banner and the save menu.
- **Summit spots for the post-game chapter** (open ground x 64-632, y 192-472): the players arrive at
  (336, 464) facing up; the struggle and the fight in the middle, Super 13 around (348, 300) (a towering
  sprite has 100 px of open ground above that and 170 px below); 17 and 18 beside him, e.g. (300, 320) and
  (400, 320); the sideline watchers along the rims, x 96-160 (left) and 560-600 (right), y 260-440
  (e.g. four a side at y 280, 330, 380, 430), clear of the fight. The crown of trees at the back (y < 192)
  and the rims are blocked. No records or triggers are placed there yet: the scene, the absorption and
  the fight are the post-game chapter's (`docs/story.md` 4i).
- **How they are built:** `data/maps/arctic_*.json` were written by a one-off generator (not kept); edit
  the JSON directly. The climbs are fresh layouts (Snowy Highlands' waves as ground, `"anchor": "map"`
  fills, stamps shifted by multiples of 8 tiles so the waves stay in phase); the ridge and the summit
  are stock layouts (areas 9 and 10), the summit stretched with `insert_rows` / `insert_cols` and its
  trees re-stamped whole; the paths below the ridge and the summit sit on BG3 so they do not hide the
  players (zone 13's BG2 has priority 1, above sprites).

**Verified in the WSL fork** (slot 4, `make BUILD=build/maps3 WIDE=1 DEBUG_MENU=1`, 2026-10-18):
the debug Map Test lists zone 15 and loads area 1; the co-op test warp (the WarpToMap opcode handler)
reaches areas 1 to 4; in each, both players walk and stop at the collision (the arctic's ice cliff,
outcrops and the Vegeta barrier, which shows its blue 50; the Time Chamber's building, canopy and
border; the arena's basin walls, rim and boulders; the imported crater's walls); the wide view
shows each map; with a level-1 test copy of the arctic, Vegeta active and pressing A at the barrier
opens it (it vanishes, flag 380 set, he walks into the cave) and it stays open after re-entering;
the Time Chamber's
door under the canopy leads to Kami's Lookout; the arctic's flight spot (press A) flies to the world
map. Screenshots: `build/maps/shots/` (`zone15_sheet.png`), not committed (ROM graphics).

## 9b. World-map markers and the Gero's lab re-entry (`data/story/ch9_gero`, 2026-10-19)

**World-map icons.** The world map's on-load script (map 176, zone 6 area 99) draws one marker per
landing site with two game actions taking tile coordinates: **101 `sub_800AC5C` (x, y) = the plain
marker** and **102 `sub_800ACAC` (x, y) = the star** (something to do there; the minimap shows it as a
star). Each site's block computes a condition (story flags, item 45), `JumpIfFalse` to the plain marker
when it is false, else the star. Opcode **0x05** (lscript `Not`) is the VM's **binary OR** (decompiled
0x08008FE6: pops two, pushes `a | b != 0`), which is how the stock blocks join their cases. The zone 8
landing (rect 2560,1000) is the icon at **(213, 13)**; the chapter ORs `flag 420 and not 421` into its
condition (an `edits` replace of `JumpIfFalse L21`; the arena's star and marker add 421 the same way in
`cell_games.json`, and the Lookout's star drops out during the Arctic quest in `postgame.json`), and the headless run shows the star on the minimap
only while the chapter runs. West City's star (193, 25: before the Dragon Radar, item 45, once Goku has joined (158)) gets `and (not 420 or 421)`
(an `edits` replace of `JumpIfFalse L9`, 2026-12-22), so it is off while the chapter runs and the lab is the one story star.

**Lab re-entry after the self-destruct (flag 141), as the chapter changes it:**

| area | stock | chapter |
|---|---|---|
| 47 | the top exit (variation exit, rect (160,0)-(185,17), to 48 at 552,660) **never fires**: walk collision stops the player at y 20 (arriving from 48 at y 4 also clamps to 20) | an added door exit (`mapedit` `"kind": "exit"`) with rect (160,0)-(185,28) and the same target; verified headless |
| 48 | on-load with 141: `FindCharacterEntity 2` (the flight-spot sign), `FindCharacterEntity 10` (**the boulders in the cave mouth**), `EnableLayer 1`, `ClearCollisionRect 192,456,208,464`, `ClearCollisionRect 128,272,192,296` (the approach). The cave mouth itself (136..168, 240..272) is blocked in the walk bitmap (the stock "Only Trunks" barrier opened it in the basement chapter) | on-load replaced (`ch9_a48_onload`): once 16 has punched through (flag 422) no boulders, no layer 1, no blocked approach, and `SetCollisionRect 136,240,168,272` opens the mouth; the rubble scene (dialogue trigger, rect (81,265)-(200,312)) does the same at run time |
| 64 | door trigger 1 (flag 140 clear) to the computer room 63, trigger 2 (flag 140 set) to the wrecked room 65 | conditions: 63 while `140 clear or (420 set and 425 clear)`, 65 otherwise |
| 63 | trigger 0 (flag 139 clear): the master computer scene | a new dialogue trigger (420 set, 425 clear): the bunker scene; record 1 = Android 19, stat 120 |

Area 61's doors are unchanged (flag 138 set: to 64). Areas 27 and 40 (the generators of Gero's
stages) had one dialogue trigger each until 2026-12-22 (dropped). Area 1 (the landing) gets a dialogue trigger on
(0,0)-(236,200), the clearing west of the pad where every exit is: 16's line on the way (flag 427). A `WarpToMapNoEntities` into 48
also runs the on-load script (the bunker's ending lands there with the cave open).

## 9c. The arctic landing on the world map (`data/story/arctic_route.*`, 2026-10-19)

The far north of the world map has a snowy island with no stock landing (the minimap's small island at the
top left; snow from about (950, 760) to (1450, 870), mountains south of it). The route adds, through
`mapedit` on map 176: a landing trigger (`like` 21: create 0x0800C2C3, press A) whose script warps to
zone 15 area 1, and a banner trigger (`like` 22: create 0x0801A6B3, payload name id 356), both on rect
(1043, 739)-(1156, 860) with condition flag 381; and an on-load edit that appends the minimap icon at
(178, 8): `sub_800ACAC` (star) while 382 is clear, `sub_800AC5C` (plain) once it is set. The arctic maps'
flight spots land at (1100, 800), the rect's centre.

- **Minimap icon position:** from the stock sites, icon (x, y) is about (153 + wx / 45, wy / 45 - 9) for
  a site centred at world (wx, wy), within 3 px (the minimap is drawn by hand). The headless runs show the
  star on the island while the quest is on and the plain marker after.
- **The banner trigger** sends message 0x16 with the name id (`FUN_0801A6A0`); the receiver reads the
  name through literal 0x0801A688 (one of `ui_strings`' repointed literals). Flying into a stock site in
  the headless runner showed no text label either, so the label's look is unverified for every site.
- **The ground marker** (the 3D landmark every stock site shows): decoded 2026-11-01 (section 9e): the world map's
  decorations, shown by the on-load's `FindCharacterEntity N`. The arctic now has one: decoration 13, the stock
  snowy mountain, shown under flag 381.
- **Test position:** `COOP_CMD_WARP` with zone 6 area 99 (`cmd_arg` 0x6306) puts the flyer anywhere,
  e.g. `cmd_arg2` 0x03200460 = (1120, 800); moving the flyer's entity position does not stick.

## 9d. Papaya Island's landing on the world map (`data/story/papaya_route.*`, 2026-10-25)

The tournament grounds' landing, open from the start: a landing trigger (`like` 21, `tny_wm_land` warps to zone
15 area 11 at (232, 392), the plaza's beach) and a banner (`like` 22, name 357 "Papaya Island") on rect
(1204, 1760)-(1317, 1881) with the condition `tny_grounds_built` (`CoopCall 30, 2`: the maps are in the build; a `BUU=0` build has
neither the maps nor the landing), and an on-load edit that appends the plain marker at (181, 31) (`sub_800AC5C`)
under the same check. The spot is the island sea south-west of West City: the plan's (1100-1200, 2000) is desert on our
map, and at (1260, 1820) the flyer's shadow is on a small island among rocks (headless shots, `docs/testing.md`
"Tournament grounds"). The plaza's flight spot lands back at (1260, 1820).

## 9e. World-map landmarks: the 3D sites (decoded 2026-11-01; Papaya Island and the arctic added)

Every stock landing site shows a landmark on the 3D world map (a house, a dome, the Lookout...) with a purple
cone under it. **They are the world map's decorations**, the same variation list as a field map's barriers and
rocks (section 3): zone 6 area 99's variation 0x085C0814 has 13 at +0x28 (0x085BEB20) on one sheet at +0x2C
(0x085BEC58, compressed, 18432 bytes = nine 8bpp 32 x 64 frames).

| record (0x18 bytes) | meaning (decompiled `FUN_08012C94`, the affine decoration class) |
|---|---|
| +0x00 s32 x1, y1, x2, y2 | world rect; the sprite stands on (x centre, y2): the cone's tip is y2, about 7 px below the site's centre |
| +0x10 u16 0xA000, +0x12 u16 0xC000 | OAM attributes: 8bpp, tall 32 x 64 |
| +0x14 u16 | frame: tile offset into the sheet (32-byte units, 0x40 per frame) |
| +0x16 u8 0x28 | copied to the object's +8 (not decoded further) |
| +0x17 u8 | shown at load (1) or hidden until a script shows it (0) |

`Map_InitRenderer`'s decoration step (`FUN_08005FBA`) builds, for an affine map, one object per record into the
entity list 0x03001120 (vtable 0x08025FB8 for record 0, which also allocates OBJ VRAM for the whole sheet
(`FUN_080067AC`, size = the sheet's) and uploads it; 0x08025E5C for the rest, each at sheet base + its frame), with
**its index in the list as its id** (+0xC). The message handler (`FUN_08012E78` / `FUN_0801306E`) takes message 4
with `id * 2 + show`: script step 29 (`FindCharacterEntity N`, 0x08009741) sends `N * 2 + 1` (show), step 30
(`FindEntityByType N`, 0x0800975F) `N * 2` (hide), to every entity (`FUN_08006E0A`). So the on-load's
`FindCharacterEntity 2-12` lines are "show landmark N" behind each site's flag; 0 and 1 are shown at load. (The same
pair shows and hides decorations on any map: the boulders in Gero's cave mouth, the level barriers.)

| decoration | frame | site (trigger rect's map) | shown |
|---|---|---|---|
| 0 | 0 Goku's house | zone 2 (2888, 1848) | always |
| 1 | 1 rock pillar | zone 3 (1616, 1128) | always |
| 2 | 2 city | West City, zone 4 (1440, 1528) | flag 26 |
| 3 | 2 city | zone 5 (1848, 2568) | flag 68 |
| 4 | 3 Capsule Corp dome | zone 6 (1576, 1528) | flag 30 |
| 5 | 1 rock pillar | zone 7 (1728, 2320) | flag 77 |
| 6 | 4 snowy mountain | zone 8 (2560, 1000) | flag 86 |
| 7 | 5 the Lookout | zone 9 (840, 1416) | flag 127 |
| 8 | 2 city | zone 10 (1544, 1360) | flag 129 |
| 9 | 6 Kame House | zone 11 (3088, 2040) | flag 69 |
| 10 | 7 palm island | zone 12 (2496, 2400) | flag 149 |
| 11 | 4 snowy mountain | zone 13 (3024, 768) | item 45 held |
| 12 | 8 the Cell Games arena | zone 14 (1776, 1024) | flag 191 |
| **13** | 4 snowy mountain | **the arctic** (1043, 739), `arctic_route.json` | flag 381 |
| **14** | **9 Papaya Island** (ours) | **Papaya Island** (1204, 1760), `papaya_route.json` | the grounds in the build (`CoopCall 30, 2`) |

(The last column is read off the on-load's `StackTestStoryFlag N; JumpIfFalse; FindCharacterEntity id` blocks:
`python -I tools/script_asm.py dump script 0x083FB868`; `build/scripts/map_176_z6_a99.txt` stops at 512 bytes.)

**Adding one** (`tools/mapedit.py` `"add_decorations"`): the list is copied to free ROM with the new records
appended (variation +0x24 count and +0x28 pointer rewritten); `"index"` must be the next position (specs apply in
`data/hercule.json`'s order: the arctic's 13, then Papaya's 14); `"frame"` reuses a stock frame, `"art"` names a
drawing in `tools/wmlandmark.py` that is appended to the sheet (decompressed, extended, re-compressed into free
ROM, variation +0x2C repointed); `"like"` copies a stock record's attribute bytes; `"visible": 0` plus a
`FindCharacterEntity N` in the on-load under the site's condition. Papaya's frame (`wmlandmark.py papaya`, drawn
from the stock palm island's leaves and the OBJ palette's stone greys and Kame House's reds: the World Tournament's
ring on a sandy island, the hall's red roof behind it, a palm on the left, the stock cone under it) grows the sheet to
20480 bytes; the world map still has 10944 bytes of OBJ VRAM free (`objfree.py`). Preview:
`python -I tools/wmlandmark.py roms/log2.gba OUT.png`. Test: `tools/headless/wm_landmark.txt`
(`docs/testing.md` "World-map landmarks").

## 10. Buu's Fury maps (table and names decoded 2026-10-24; two imported)

Buu's Fury (USA `BG3E`, `roms/buu.gba`) uses the same map engine: the tiled layer header (create fn
0x08008087), the 0x50-byte variation record (identical field layout: blend, priorities, size,
animations, four layers, decorations, spawn, collision, projectile mask, affine, exits, slot table,
bank table), the same resource / decompressor format and the same 0x38-byte MapEntry row. `maplib`
reads it unchanged: `L.Rom(path)` picks the game from the header code (`ALFE` / `BG3E`) and the
`Game` profile (`L.LOG2` / `L.BUU`: table addresses, name encoding, BG palette, layer classes,
trigger kinds) feeds `L.entries`, `name_text`, `bg_palette`, `Trigger.kind` and `Layer.kind`.

| what | Buu's Fury | notes |
|---|---|---|
| MapEntry table | **0x0808E2E0**, 452 rows x 0x38 | LoG2's layout (section 2): zone +0, area +1, variations +2, triggers +3 / +0x10, flags +8, name id +0xC, music +0x24, variations* +0x2C; code literal 0x08008A58; zones 0-15 and 18-22, no duplicate zone / area |
| map names | **0x0806BCE8**: u32 pointer per name id to a 0-terminated **UTF-16LE** string | ids 0..601 all valid (literals 0x08000674, 0x080008E0, 0x080039D8, 0x080056FC); id 0 is empty (the world map, the zone-0 scenes) |
| BG palette | 0x0805632C | 0x200 below the OBJ palette 0x0805652C; bank table per variation (+0x4C) |
| layer classes | 0x08008087 tiled (1535 layers); 0x08007A41 (254: BG0, sometimes BG1 / BG2, on maps with an overlay: the effect layer by use, LoG2's 0x08004FCD); 0x0800897B (41, mostly BG3 of zone 0 / 6 interiors, not decoded); the world map's BG1 0x08007B63 / BG2 0x080088BD | only tiled layers render; `--list` marks the rest (`[BG0:effect?]`, `[affine BG1:world-map ...]`) |
| world map | zone 0 area 50, 0x082AD8BC, 3584 x 2560, affine | the tiled-only scan missed it |
| trigger create fns | 0x08007675 edge-exit (669 uses: map edges, wall openings), 0x080072CD exit (170: door-sized rects), 0x08007387 script, 0x0800742D dialogue (payload: a sequence in 0x0877xxxx-0x0878xxxx), 0x08007499 savepad, 0x080076C5 world-label (payload = name id); unknown 0x08007543 (1), 0x08024A55 (2) | named by use, not decompiled; the exit pair's roles are inferred from where their rects sit; payloads have LoG2's layout (dir, zone, area, variation, x, y) |

```
python tools/mapexport.py --buu --list > build/maps/buu_maps.txt      all 452 maps: index, zone, area, variations, name id + name, each variation's address and size, non-tiled layers
python tools/mapexport.py --buu 7 6                                   build/maps/z7a6v1*.png + .txt (triggers, exits with their target maps' names)
python tools/mapexport.py --buu --map 7/1 --map 7/2 --map 7/3 --map 7/4 --map 7/5 --map 7/6 --map 7/7 --map 1/20 \
    --out build/maps/buu/tournament --sheet build/maps/buu/tournament/sheet.png     the tournament grounds + a labelled contact sheet (50 %) and sheet_half.png (25 %)
```

Checked against the rows known from the earlier research: zone 7 areas 1-7 (below), 6/6 "Hyperbolic
Time Chamber" = 0x082546A0 (the room imported as the Saiyan ship's interior, `saiyan_ship.json`; its
openings lead to 6/7, 6/8 and 6/9), 8/71 "Giant Crater" v2 = 0x0822229C (Broly's crater,
`broly_crater.json`; v1 0x082237C8 is the same map with an effect layer). The other records named by
address before: 6/16 "Giant Crater" 0x0824F55C (the crater in sand), 6/5 "Kami's Palace" 0x08254DA0
(the second round room), 6/2 and 6/4 "Kami's Palace" 0x08256F34 / 0x08255C9C (the dark rooms).

**The World Tournament grounds (zone 7, Papaya Island) and the Other World Stadium**, from
`build/maps/buu_maps.txt` and the renders in `build/maps/buu/tournament/` (not committed):

| row | zone/area | name id, name | variation | size | what it is | exits (rect -> map, arrival) |
|---|---|---|---|---|---|---|
| 133 | 7/1 | 576 Papaya Island | v1 0x0824C000 | 480 x 560 | the plaza by the sea, Bulma's Capsule Corp plane parked on it | top edge (8,0)-(457,9) -> 7/2 at (224, 772) |
| 133 | 7/1 | 576 Papaya Island | v2 0x0824AE74 | 480 x 560 | the plaza without the plane | the same |
| 134 | 7/2 | 576 Papaya Island | 0x08249F40 | 480 x 800 | the street up to the gate, stalls both sides | bottom edge -> 7/1 at (232, 8), v1 with flag 45 set, v2 with it clear; gate door (216,32)-(249,41) -> 7/3 at (216, 224) |
| 135 | 7/3 | 576 Papaya Island | 0x082480A8 | 480 x 240 | the courtyard inside the gate | bottom door -> 7/2 at (216, 32); top door (216,32)-(249,41) -> 7/4 at (376, 144) |
| 136 | 7/4 | 598 World Tournament Stadium | 0x082478E4 | 480 x 160 | the infirmary corridor (beds), effect layer on BG0 | right door (376,144)-(409,153) -> 7/3 at (216, 32); left door (32,144)-(41,153) -> 7/5 at (352, 16) |
| 137 | 7/5 | 598 World Tournament Stadium | 0x082473A4 | 400 x 400 | the fighters' waiting room (table, screen), save pad at (24,264)-(65,305), effect layer on BG0 | door (96,336)-(129,353) -> 7/6 at (336, 136) |
| 138 | 7/6 | 598 World Tournament Stadium | 0x08246B34 | 720 x 720 | the ring with the stands, music 0x32 | door (336,136)-(369,145) -> 7/5 at (96, 336) |
| 139 | 7/7 | 598 World Tournament Stadium | 0x08244600 | 720 x 720 | the same ring with the left wall smashed (rubble), music 0x2C; shares 7/6's collision 0x082444BC | the same door -> 7/5 |
| 46 | 1/20 | 575 Other World Stadium | 0x0828ECF0 | 688 x 736 | the Other World ring (green field, clouds), no exits or triggers, 18 scripts | none (reached by script) |

So the grounds are one chain: plaza 7/1 -> street 7/2 -> courtyard 7/3 -> infirmary 7/4 -> waiting
room 7/5 -> ring 7/6 (or 7/7 after the wall breaks); 7/5 is the hub with the save pad. The plaza's
other triggers: a script at (209,321)-(256,352), a save pad at (112,304)-(169,345), a dialogue at
(416,456)-(433,473); the street has seven flag-gated dialogues (the stalls); the courtyard two.

Importing any of them stays one `stamp` op by address (section 8, `{"rom": "buu", "variation":
"0x..."}`); what it does not bring: decorations (their sprite sheets live in the Buu ROM), animated
tiles (frame 0 only), effect layers, exits and scripts (the Buu script format is not dumped). Buu's
scripts (`MapEntry` +0x14, counts above) are where its fights are staged.

## Open

- Story flags: maps own 380-399 (381 / 382 the arctic route; 380 free since the barrier went); the full
  allocation is `docs/ids.md` "Story flags".
- **Story content in a built map (story-scripts, 2026-10-18):** `tools/mapedit.py` edits the stock map
  table before the new maps exist, so a zone-15 map carries its story itself: `"sources"` (lscript
  files), `"triggers"` of type `"dialogue"` (`payload` seq:NAME, `condition` 0 / "flag:N" / "noflag:N" /
  "script:NAME"), and `"records"` (actors, and enemies copied from a stock record's behaviours with
  `"like": [zone, area, record]`, `"action"` seq:NAME). mapbuild assembles the referenced blocks into
  the map's free space (`StoryRefs`). Broly's arena uses it; the arctic used it for the removed Android 13 encounter
  (now `data/archive/ch8_arctic.lscript`, no longer named by `arctic.json`).
- The activation objects (0x0300209x) are named by use, not decoded.
- **Breakable rocks (decoded 2026-10-20, used on the summit):** a rock is a decoration (0x18 bytes: x1, y1, x2,
  y2, u16 0x2000 8bpp, u16 0x8000 32x32 / 0xC000 64x64, u16 frame offset in 32-byte units on the variation's sheet,
  u8 0x28, u8 1 visible) plus an item (MapEntry +0x18 pointers, count +5; 16 bytes: u32 condition, u8 decoration
  id, u8 hits, u8 hit mask 3, u8 0, u32 handler 0x0800F9A3, u32 drop script). Solid while it stands (its box is
  cleared from the walk bitmap at load); each hit counts down and shakes it; at 0 it hides with debris, the
  collision reopens and the drop script runs. Stock drops roll `StackRand 100` against player 1's HP / EP bars
  (nothing when both are full): 0x083ED894 small (1 hit: EP 14 or HP 11), 0x083ED6CC medium (2 hits: 14 / 11 / 15
  / 12), 0x083EE6A8 large (3 hits: 14, 11, 15, 12, 16, 13). Rocks come back on every map load. Snowy sheets: zone 13
  area 2 (one large rock, 1 KB), zone 13 area 4 (small / medium / large at frames 0 / 0x20 / 0x40, 3 KB).
  `mapbuild.py`'s `rocks` block writes them. Chest records: not needed yet.
