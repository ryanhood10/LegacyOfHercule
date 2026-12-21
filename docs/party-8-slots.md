# PARTY_SLOTS: a party of N entries (built 2026-10-17; default 9 since 2026-10-19)

Ryan's decision: Krillin (and later others) are real party members with their own stats and saves,
so the party grows. This page records what the build does, every ROM site that assumed six (found
by decompiling every function, `build/decomp_all/`, and grepping), how each is patched, what was
verified in mGBA and what is still placeholder. `make PARTY_SLOTS=N` (default 9: slot 8 is Super Saiyan
2 Gohan, below; code written for 6..16, see "Limits") builds it; `tools/patch_rom.py --party-slots N` applies the patches and asserts
every patched byte's stock value.

## The party block

Stock: `g_PartyState` at `0x03000E90`, 0x164 bytes of IWRAM BSS followed by other globals, so it
cannot grow in place. The build pins `g_party_block` (`src/coop/party.c`, section `.party`) at
`0x0203F000` and repoints the 27 ROM words that hold the stock address (`PARTY_PTR_WORDS` in
`patch_rom.py`; the static initialiser's literal at file 0x22EE8 plus the per-module pointer tables).
The arena cap drops to 0xF9FE words: the arena hands out `0x02000808 + 4 * cap`, so the stock 0xFDFE
ended exactly at 0x02040000 and the earlier 0xFCC0 let the first allocation (the 8 KiB EEPROM mirror,
`0x08021454`) run 8 bytes past 0x0203FB00 into `coop2`. Layout (`PartyState` in `src/coop/rom.h`;
offsets for N = 6, everything after the entries moves by `(N - 6) * 0x1C`):

```
+0x00  u8   active slot              +0x01 u8 flags: bit0 saved once, bit1 meter shown, bit2 debug party
+0x02  u8   zone, area, variation    (save position's map, SaveGame)
+0x08  s32  meter (24.8)
+0x0C  CharacterEntry[N] x 0x1C      hp/ep/row/stats/exp/flags/abilities
+0xB4  u8[0x66] event flags          Flag_Test/Set/Clear 0x08003E42/5E/74, condition word 0x08003F06
+0x11A u8[0x10] seen bits            journal / bestiary (0x0800B00C, 0x08018A38, 0x08019204)
+0x12B u8[0x32] item counters        0x08004348, 0x080095E4, 0x080096CA, 0x080096E8, 0x0800F3F0
+0x160 s16 x, +0x162 s16 y           save position (pixels)
```

`Party_Init` fills the entries from the default table and zeroes 50 bytes at +0xB4 and at +0x12A.
The region `partyram` (`coop.ld`, 0x0203F000..0x0203FB00) also holds, in link order: the save menu's
slot store (`party_save.c`) and the switch screen's view party (`switch.c`) in `.party`; then
`.party.kr` (`a16p` from `a16player.c`, `kr_state` from `krillin.c`); then `.party.wv` (`waves`, the
Time Chamber state from `waves.c`: `0x0203F880` with 8 slots, `0x0203F914` with 9). `coop2` keeps 0x0203FB00.
**Everything after the entries moves with `PARTY_SLOTS`**: the story-flag bank is at `0x0203F00C + N * 0x1C`
(`0x0203F0EC` with 8 slots, **`0x0203F108` with 9**), the seen bits and counters after it; the headless
runner's `FLAGS` variable follows the ROM (`docs/testing.md`), tests should never hardcode the bank.
Addresses after the party block move with `PARTY_SLOTS` and with code changes; read the build's
`coop.map`. (The three sites `0x0800831C/8330/833E`
listed by the earlier inventory touch an Entity's resistance bytes, not the party.)

## Every site that assumed six, and its patch

**Pointer words (27)** -> `LITERAL_RELOCATIONS` to `g_party_block`.

**Tail offsets, re-implemented in C** (entry jumps, `PARTY_ENTRY_JUMPS`; all generic in
`PARTY_SLOTS`): `Party_Init` 0x08003C24, `Flag_Test/Set/Clear` 0x08003E42/5E/74, the script condition
word 0x08003F06 (`src/coop/party.c`); VM counter opcodes 0x080095E4/96CA/96E8, item use 0x0800F3F0,
bestiary "seen" opcode 0x0800B00C. (0x08003E8A is an unreferenced flag toggle.)

**Tail offsets in large constructors -> shadow tables** (`PARTY_SHADOWS`): 0x08004348 (status item
list, counters), 0x08018A38 (journal page, seen bit), 0x08019204 (bestiary list, seen bits) load the
party through a private pool word -> pointer table -> party word. The pool word is repointed to a
0x200-byte copy of the table at file 0xA01000+ whose party word is `g_party_block + shift`, so their
unchanged `adds #0xFF; adds #0x11; ldrb [r, #10]` instructions land on the moved banks for any N.
The same trick gives the switch screen its view party (below).

**Count constants** (`PARTY_COUNT_PATCHES`, imm8): 0x08003E00 / 0x08003E1E / 0x08003ED4 loops,
the status list builder 0x08003480 (loop and object size 0x170 + 4 per slot, also allocated by
0x08004CAC), the VM character-id range `(id - 2) <= 5` in 0x0800B1E2 (scripts name characters as
slot + 2: Krillin = 8), the debug party loop 0x08005C0A (fills only the *defined* slots: entries
with a max HP after the data patch). The switch screen's own `< 6` (0x08010C90) stays: its view
never holds more than six.

**Default party and growth rows**: rebuilt with N entries at file 0xA00000 (`romdata.PARTY_TABLE_AT`:
stock rows 0-5, zero rows above, growth rows after the entries) and the literal at 0x3EA0 repointed
to `table + N * 0x1C - 0xA8` so the level-up code 0x08003CA0 still reads growth at literal + 0xA8.
`tools/romdata.py build --party-slots N` writes `data/hercule.json`'s party/growth records into that
table (the Makefile passes it); `romdata.py party build/<dir>/log2-coop.gba` prints the built one.

**Save path** (`src/coop/party_save.c`, entry jumps): `SaveGame` 0x08004030, `LoadSlot` 0x08003F9C,
`WriteSlot` 0x08003FEC and the save menu's 0x08001960 (read slots), 0x080019D4/19F6 (saved),
0x08001A0C (location name), 0x08001A26 (portrait count), 0x08001A44/1A66 (member in party /
selectable), 0x08001A8A (active position), 0x08001AB8 (member sprite), 0x08001AE2 (start as member),
0x08001B0E (erase), 0x0800180C (start game, returns 0 like the original or the menu falls through to
the intro video). EEPROM layout: header 0x10 unchanged, slots of `SAVE_STRIDE = (sizeof PartyState +
4 + 7) & ~7` bytes (0x1A0 for N = 8, 0x1C0 for N = 9) at `0x10 + slot * stride`, block then u32 checksum
(`0x0802153E`), written through the ROM's own mirror + EEPROM routines (`0x080214C4`, 8-byte
blocks). Three slots use 0x4F0 of the 8 KiB (0x550 for N = 9, 0x790 for N = 16). Old six-slot saves fail
the checksum and read as empty. **Eight-slot saves migrate** (N > 8, `party_save.c` `migrate_old`): a slot
that fails the checksum at the N-slot layout is read at the eight-slot one (block 0x19C, stride 0x1A0); if
that checksum holds, the tail moves up by `(N - 8) * 0x1C` and slots 8+ take their default entries (empty:
Super Saiyan 2 Gohan has not joined). The save menu's read (`save_menu_load_hook`) then writes all three
slots in the new layout at once, since a new-layout slot overlaps the next old one. The menu's screen object keeps its stock size: the three 0x164-byte buffers inside
it are unused, the slots live in a private store (`SaveStore` in `.party`), and its six-wide portrait
rows show a window of at most six members around the slot's active character (start-as-member picks
among those). The menu has no slot-copy feature (start / erase only).

**Switch Characters screen** (`src/coop/switch.c`): the stock screen object (0xD8 bytes) holds six
portrait pairs and reads the party through its module table (0x086D763C word 1). That word is
shadowed to `switch_view`, a compacted party holding the window of up to six members currently shown,
so the stock open routine 0x08010BCE lays the portraits out exactly as before. Replaced: the
constructor 0x08010B08 (allocates 0xD8 + the member list / window, builds the view), prev/next
0x08010B60/0x08010B9A (queries over the whole party), select 0x0801110C, arrow-button state
0x080110BC and the input handler 0x08011172, which rebuilds the portraits (delete + create, same
layout rule) when the selection leaves the window and draws arrow tiles (two 8x8 tiles rendered into
VRAM 0x06004600, placed on the frame's edge columns of the tilemap at 0x0600E800, rows 9-10; the right
one is the horizontal flip) while more characters exist on that side. Confirm writes the real party's
active slot and refreshes player 1 as the original did.

**Status screen** (0x0800379C, the pause menu): its list object is sized for N (above) and shows one
character per page set. In the pause menu **Right / Left step through the characters and Up / Down
through a character's pages** (stats, then techniques); the corner arrows switch Journal / Status /
Items. Per-slot titles, page counts and technique pages: "Krillin (slot 6)" below.

**The tab strip above a pause-menu page** (0x0800233E, replaced 2026-10-19 by `status_tabs_hook`,
`krillin.c`, entry jump): one 16 px tab per party member on a 192 x 16 canvas, the current one wide with
the title. The stock code took the tab images by distance from two five-entry tables (module
`0x081D8ED4`: `+0xC4` left tabs at distance 1-5, `+0xD8` right tabs 1-5; the next word, `+0xEC`, is
`&g_InputSystem`) and wrote `15 - 2 * index` filler tiles after the highlight. With 7 members (main since
Krillin) Gohan's page decompressed `+0xEC` (two grey "boxes" of garbage beside the title); with 8 (Android
16's chapter, or Super Saiyan 2 Gohan) the garbage grew and stepping Left onto Gohan crashed ("Jumped to
invalid address 696A6870", r14 `0x080027F1`; reproduced on main with `COOP_CMD_A16_PARTY`); an index of 8+
would write filler tiles without end. The replacement draws the same strip with the distances clamped
to 5 and a window of at most 8 tabs around the current member.

**The map-visit bank (missed until 2026-11-06, the cause of "error FFFFFFFE" with Super Saiyan 2 Gohan).** The stock
game keeps a visited bit per map (297 maps, ids 0-296, table `0x086F6D8C`: 68 groups of `{u8 zone, u8 area, u16 id}`
entries) at `party + 0xE7 + id / 8`, the stock flag bank's upper half (flags 408-704). Three sites address it with that
Thumb immediate (`adds rN, #0xE0; ldrb/strb [rN, #7]`): `MapVisited_Set` 0x080040EE (every map load from 0x0800C430; VM
action 128 at 0x0800AFBC), `MapVisited_Test` 0x080041A6 (VM action 23 at 0x08009646; no stock script uses either action)
and the pause menu's area map 0x08017B34 (an area is drawn as visited). None was moved with the tail, so with nine slots
the bits landed on `party + 0xE7 .. + 0x10C`:

| ids | maps | lands on |
|---|---|---|
| 0-7 | zone 2 | slot 7's flags, top byte |
| 8-39 | zones 2-3 | slot 7's ability list |
| 40-263 | zones 3-9 | all of slot 8 (Super Saiyan 2 Gohan): 40-103 HP / EP, 104-111 the row, 112-119 the ability index, 120-167 str / pow / end, 168-199 EXP, 200-231 flags, 232-263 the ability list |
| 264-296 | 9/4, zones 11-14 | story flags 0-32 (flag = id - 264) |

(With eight slots, 2026-10-17 .. 10-19, the same range was slot 7 and story flags 0-263.)

**What the overlap did to story flags 0-32 in play (since 2026-10-19).** Flag n was set by entering map id 264 + n: 0 the
Lookout 9/4; 1-6 zone 11 (Kame House 11/1-6: 3 = 11/1, 1 = 11/2, 2 = 11/3, 4-6 = 11/4-6); 7-19 zone 12 (12/1-4, 6, 10-17:
7-9 = 12/1-3, 18 = 12/4, 19 = 12/6, 10-17 = 12/10-17); 20-29 zone 13 (Snowy Highlands 13/1-10); 30-32 the Cell Games
(14/1-3). They are chapter 1-2 flags (zones 1-4), so on a normal run they were already set when those later maps opened; what
can still go wrong is a flag the story *cleared* coming back, or a still-missed early event being closed:
flag 10 (12/10) re-arms Gohan's house's phone call (z2 a20 triggers 0 / 1, mode 1: "It's the phone - maybe I should see who
it is...", Krillin's call about Frieza): **seen headless on the build before the fix, 12/10 then 2/20 replays the call**;
flag 24 (13/5) re-arms Chi-Chi and Goku's reunion (z2 a20 triggers 4 / 5) and puts back NPCs at z2 a1 and a20 (sprites 33,
62), 25 (13/6) one at z2 a20, 27 (13/8) the triggers of z2 a5 / a6, 21 (13/2) the eight Goku-arrival NPCs at z3 a4 (all
cleared by the story in chapters 1-2); 26 (13/7) and 30 (14/1) switch on triggers at z6 a99 (6/7, 19/20; 30 also hides z4
a3's Goku actor and trigger 1 if not yet seen); 31 (14/2) makes Goku's NPC (z2 a21, z6 a1) give the short line instead of
his Namek story; 0, 4, 8, 9 change which line an NPC says (z1 a1, z2 a1 / a21, z2 a4); 14-16 (12/14-16) keep three
enemies at z3 a1 from spawning; the rest close one-time chapter-1 scenes long done. Our own scripts use 4 (tested in
`ch1_opening`) and 9, 11, 21, 22 (set there). The fix stops new bits; flags an old save already holds are left as they
are. Ryan's save (2026-11-06): files 1 and 3 (15/15 early, 4/56) have flags 20-32 clear; file 2 (8/50, chapter 4, after
Kame House) has 1 and 3-6 set, which Kame House's maps would also set, but they are chapter-1 flags its run has set anyway
(1 is unused, 4 only picks an NPC's line); nothing there re-arms a scene. The overlap also put bits in slot 7: the
duel clone and Android 16 rewrite it whole when they take it, but Android 16 staying selectable after his chapter (row
25) took ability-list bits from every zone 2-3 map, the same crash for him.
 A map load ORs one bit in, so a
Super Saiyan 2 Gohan who joined at the Cell Games' end collected bits from every later map: 9/1 (the Lookout, id 262)
made his fourth ability 2 | 0x40 = 66, past the 26-entry ability table into its 0xFF padding, and the HUD's isReady
for it (called every frame while it is selected, lr 0x08008D25) jumped to 0xFFFFFFFE as soon as L selected it; 7/24
(id 199) made his EXP negative, which `Character_GetLevel` (a signed compare) walks off its table; 7/25 (id 200) puts
an unjoined slot 8 "in the party". **Fixed** (`src/coop/mapvisit.c`): `g_map_visits` (40 bytes in `cineram`,
`.cine.mv`: `partyram` is full) holds the bits; the two functions are entry jumps to `map_visit_set_hook` /
`map_visit_test_hook` (`PARTY_ENTRY_JUMPS`), and the pause map's pool word 0x08017E40 points at a copy of its module
table (0x086F806C, file 0xA02000) with one more word at +0x1C = `g_map_visits - 0xE7`, its `ldr r1, [r3, #0xC]` at
0x08017B2C becoming `ldr r1, [r3, #0x1C]` (`VISIT_MAP_*` in `tools/patch_rom.py`). The bits are saved per save slot in
an EEPROM record of their own (0x1D00 + slot * 0x30: magic "MSVT", checksum, the 40 bytes; written by the save pad,
read when a slot is started, wiped by the menu's erase, cleared at a new game), so the save slots keep their layout; a
save from before the fix starts with no map visited (the pause map shows areas as they are visited again).
**Loading a save made before the fix** (`party_repair`, from `load_slot_hook`, every saved slot): slot 8 without flag
195 (the Cell Games' end, set just before `ssj2_join`) is zeroed (every bit in it was the bank's); with it, his row and
ability list are the join's and his flags keep only the join's bits (28; 3 4 23 2; flags & 0x7F | 1: the bank only added bits, so a "valid" id there is still
foreign and may play an animation his sprite lacks); Android 16 in slot 7 (row 25) gets his kit back and the flags'
top byte cleared; every saved entry: an ability id past the table becomes the slot's default (else Ki Blast), an index
above 3 becomes 0, a row past the rows the slot's default, the top bit of EXP, HP and EP is cleared (no real value has
it) and EXP is capped at level 50's, HP and EP at their maximum. Story flags are not changed. Test:
`tools/headless/map_visits.txt` (`docs/testing.md` "Map visits").

**Co-op code**: `PartyState chars[PARTY_SLOTS]`, `player.c` slot loops and `p2_cycle`, `ssj.c`,
`tools/mgba/peek.lua` / `enemies.lua` read the block through the `g_party_block` symbol.

## Krillin (slot 6), slot 7 and slot 8

Slot 6 is Krillin for real since 2026-10-18 (`docs/hercule.md` 5b, `src/coop/krillin.c`): display row
23 (Gohan's standard row with sprite 161, dialogue portrait 73, status portrait 119), his own stats,
growth and abilities 21 / 19 / 20 / 2. The per-slot tables that had six entries are grown for
PARTY_SLOTS (16 rows in the generated tables, `UI_BLOCK`):

| six-slot site | now |
|---|---|
| status title `slot + 0x30` (`0x08003B7E`, vtable slot 13 of `0x08023B3C` / `0x080248CC`) | `status_title_hook`: `ui_strings[UI_NAME + slot]` |
| status page count (`0x0800350A`: Hercule 1, others 4) | `status_pages_hook`: slots 0-4 four, Hercule one, Krillin three, others one |
| status page dispatch (`0x08003B44`) | `status_draw_hook`: Krillin's pages 1-2 = the stock energy page `0x08003520` (p 0 / 1) |
| technique names / descriptions `X[1..4] + slot`, icons `X[13 + 2 slot + p]` (module table `0x081D94D0`, literal 0x377C) | `status_module`: per-slot icon pairs for PARTY_SLOTS, string bases = the `UI_ENERGY1/2`, `UI_DESC1/2` blocks |
| special melee page `0x9D/0xA2 + slot` (`0x08003684`) | not shown for slots 5+ (page count) |
| dialogue `%s` name `0x30/0x36 + active` (`0x080094B0/CC`) | `vm_push_name_hook` / `vm_push_caps_hook`: the `UI_NAME` / `UI_CAPS` blocks |
| status portrait (row +3 -> `Portrait_Table`, ids 8-25) | appended to `portrait_module` (`tools/krillinsprites.py`): 119 Krillin's status portrait, 120 Paragus' dialogue portrait (`tools/brolysprites.py`), 121 Android 16's status portrait (row 25 +3) |
| level-up victory poses (script `0x083B6524`, slots 0-5 by `PushActiveCharIndex`) | none for slot 6: he keeps standing (harmless) |

Slot 7 is the duel clone's slot (`DUEL_SLOT`, `rom.h`: fixed at 7 since slot 8 exists; it was
`PARTY_SLOTS - 1`; `duel.c` copies player 1's entry into it for a clone duel) and,
during the "Gero's computer" chapter only, **Android 16** (`src/coop/a16player.c`, 2026-10-19): no duel
runs in that chapter, so `CoopCall 11` writes his entry there (row 25, Krillin's EXP, his stats, flags
0x7B since 2026-10-21: all four moves learned, abilities 22 / 19 / 0 / 2) and `CoopCall 12` clears its flags when he leaves (a later clone duel
overwrites the slot as before). Growing `PARTY_SLOTS` was not needed. Growth row 7 (`data/hercule.json`)
is 16's level-up range. The status screen names slot 7 "Android 16" on row 25 and names a clone after
the character whose row it copies (`krillin.c name_slot`).

**Slot 8 is Super Saiyan 2 Gohan** (2026-10-19, `src/coop/ssj2gohan.c/.h`, `docs/hercule.md` 5d): empty
(flags 0, not in the party) until `ssj2_join` (CoopCall 20) writes his entry at the end of the
Cell Games: display row 28 (Gohan's row 3 with sprite 58 and the stock Super Saiyan 2 portraits 61 / 12),
Gohan's EXP, Gohan's HP / EP x1.5 and str / pow / end x1.7, flags 0x7F, abilities 3 / 4 / 23 / 2; growth
row 8 in `data/hercule.json`. His default entry stays zero so the debug party (Map Test) leaves him out.
Per-slot tables for slot 8: `ui_strings` names "SSJ2 Gohan" / "SSJ2 GOHAN" (`tools/krillinsprites.py`);
`status_module` icon pairs for slot 7 (none) and 8 (Gohan's: a slot with technique bits and no pair
decompressed address 0); `status_pages_hook` 4 pages; `status_draw_hook` draws his technique pages as
Gohan's (the stock pages read the slot for strings and icons and its flags for "learned", so they run as
slot 0 with slot 8's flags for the call); dialogue `%s` names him "Gohan" (`speaker_slot`). PartyKeep
(CoopCall 10, the Broly trip) keeps player 2 on slot 8 (four bits) but has no bit for slot 8's
selectability (the trip leaves it as it is) and only three bits for player 1's slot (player 1 on slot 8
comes back as slot 0). `a16_join` writes flag 438 for slot 8 (slot 8 is never in the party then).

## Level-ups (fixed 2026-10-18)

`Party_AddExp` 0x08003D58 (the EXP event's fire) reaches its module words (SFX mixer, entity list,
map state, the dialogue's "no actor" pair) at **negative offsets from the default-table literal
0x3EA0** (`literal - 0x1C .. - 0x8`, the module table `0x081D952C` in the stock ROM). Relocating the
table moved the literal (`table + N * 0x1C - 0xA8`), so in every PARTY_SLOTS build a level-up read
party data as those pointers and its message-0x15 broadcast jumped to `0x526F526E` when the level-up
dialogue closed (seen in the fork with Krillin; any character would crash). `party_add_exp_hook`
(`src/coop/party.c`, entry jump) re-implements it with the words read from the stock table; other
users of the literal (`Party_Init`, replaced; the growth code, `literal + 0xA8`) were checked in the
disassembly. Verified: level 40 -> 41 for Krillin as player 1, dialogue closed, play continued.

## Limits

- `PARTY_SLOTS` 6..16 (static assert). The count patches are imm8; the object-size patches reach
  N = 16; the shadow tables and C code have no limit. `partyram` (region 0xB00) holds the party, the
  save store (3 slots + 8 bytes each), the view, `.party.kr` and `.party.wv`: 0x91C bytes for N = 8
  (merged build, 2026-10-19), **0x9B0 for N = 9** (0x150 free). `data/hercule.json`'s records for slots a
  build lacks are skipped with a note (`romdata.py`), so `PARTY_SLOTS=8` still builds (without slot 8). N = 16 does not fit: a test link on 2026-10-19 needed 0xDB4 bytes and
  failed with "region `partyram' overflowed by 692 bytes". It needs the region start and the heap cap
  lowered by at least 0x2B4 (0x300 keeps alignment: region at 0x0203ED00, cap
  (0x0203ED00 - 0x02000808) / 4 = 0xF93E). (The earlier figures, 0x87C for N = 8 and 0xCC4 for N = 16
  with a 0x200 shortfall, predate `.party.kr` and `.party.wv`.)
- The save menu shows at most six members per slot; the switch screen shows six at a time.
- The debug party (Map Test) fills slots 0..defined-1 with level-40 characters (flags 0x3F for every
  slot but Hercule's, so Krillin shows both technique pages there).

## Verified with 9 slots (headless + fork slot 9, 2026-10-19, `docs/testing.md` "Super Saiyan 2 Gohan")

The join through CoopCall 20 from a script and its message; player 2 and player 1 as Super Saiyan 2
Gohan (walk, the A combo, Kamehameha, Masenko, Super Saiyan 2 Burst, Ki Blast; also in the fork); the
switch screen with 8 members (the window of six scrolls twice to him, A makes him player 1); the status
screen with 8 members (Right / Left through all, his pages, no garbage); save at the pad, soft reset,
Select Game, load (player 1 on slot 8, his entry and the flags intact); an eight-slot save (made on main)
loaded twice in the nine-slot build (migrated, then read in the new layout; EEPROM checksum moved from
0x10 + 0x19C to 0x10 + 0x1B8); a clone duel with him as player 1 (the clone in slot 7, slot 8 untouched);
`tools/headless/ch9_gero.txt` (Android 16 in slot 7, whole chapter), `halo_goku.txt`, `ssj_tumble.txt`,
old Hercule's toggle and Krillin as player 1 (KR_TEST). Not verified: the journal and items pages' tab
strips with 8+ members (same code), a pause during a clone duel with 9 members in the party (the strip
shows a window of 8).

## Verified (WSL fork, `build/party8`, PARTY_SLOTS=8, docs/testing.md "fork helpers")

Boot: 8-entry defaults in the block, the stock block stays zero. Map Test party of seven, zone 2
area 1: the save pad tutorial flag lands in the moved bank (+0xEC), Save writes slot 0 (checksum,
zone/area/position), the Select Game menu shows the slot's six-portrait window and "East District
439", loading restores all eight entries and lands on the pad; a new game runs through the hooks.
Switch Characters: six portraits, right indicator, Right scrolls to Piccolo..Krillin with the left
indicator, A makes Krillin player 1 (active slot 6), the pause menu shows his stats. Erase: the menu's R
mode, Delete Game? Yes, and the slot reads as a new game (active 3, flags 0). Not exercised: the
journal with seen bits set, a save from the real story (the fork's EEPROM starts as a
512-byte device and zero-extends; slots beyond it read as empty until written).

## Follow-ups

- Save-menu portrait row wider than six (the menu object's 3 x 6 entity arrays).
- The 6 x 0x1C bytes still reserved for the party inside the save-menu object and the scroll's
  rebuilt portraits (deleted through the entity list, so no leak was seen) are the only loose ends.

## The use step (2026-12-21, v1.0.4)

`0x0800463A` (r0 the Items page, r2 the index): A opens the "use?" box (`0x08004738`), calls the item record's handler (`0x086ADE24` + id * 0x38,
+0x30; 1 = used up, 2 = close the menu, 0 = no effect) and lowers `party + 0x12B + id` through its own pool word `0x08004728`. It is reached by a
relative vtable only, so no decompile listed it and the move missed it until v1.0.4: with 9 slots it lowered the story-flag byte 0x23 + id
(flags 280 + id * 8 up). Now a `PARTY_SHADOWS` row, sharing the list builder's copy (`0x080045F4`). The handlers (`0x0800F45A` strength,
`0x0800F4C2`, `0x0800F52A`, `0x0800F592` herbs, `0x0800F6E8` Senzu) use the active slot and `g_PlayerObject`; the records point at
`item_menu_handler` (`src/coop/agency.c`, `ITEM_HANDLERS` in `tools/patch_rom.py`), which swaps in player 2's when the menu is his.

Damaged saves (`src/coop/mapvisit.c` `repair_item_flags`, at every load): the count never fell, so a count of 0 means the byte is whole. Otherwise
296-303 are cleared when 298 (nobody's) is set or the byte is 0xF8 or more, 304-311 when one of 307-311 is, 312-359 always; 360 and 362 are set
when flag 57 is, 361 cleared when 60 is. 280-287 (Senzu: opened walls) are left. `tools/headless/item_save.py` checks it with real loads.
