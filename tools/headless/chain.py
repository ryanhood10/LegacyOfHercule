r"""The story played forward from a new game, chapter by chapter, on a release-like ROM (docs/testing.md "Story chain").
usage: python -I tools/headless/chain.py 1p|2p ROM --out DIR [--from STAGE] [--to STAGE] [--list]
  1p: the play ROM (`make BUILD=build/<dir>/play`), "How many players?" answered 1 Player, no second pad.
  2p: a FILM_BOT=1 ROM (`make BUILD=build/<dir>f FILM_BOT=1`): player 2 always present and on autopilot, answered 2 Players.
Each stage is one run of the headless runner: the previous stage's .sav copied to DIR/chain_<mode>_<NN>_<stage>.sav and
attached as the cartridge (`cartrw`), power-on, Select Game, slot 1, the players question; the stage plays its chapter
(test warps to the scene's trigger: test commands work on every build; A through the dialogue with stepz; the boss
win test command where a fight blocks), checks its end flags, saves at a pad through the pad's menu. The .sav files
are kept as fixtures (the stage's name says where it stands). Stage 00 is the new game itself (an empty cartridge).
Gaps (the stock errands between our chapters, which the chain does not play) are set with `flags` and listed in
GAPS; each stage's checks are `echo EXPECT` lines (st_expect.py). Stops at the first failing stage: later stages load
its save. --from resumes (the stage before must have its .sav in DIR)."""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = "0x03001FDC"            # a dialogue sequence runs
CMD, ARG, ARG2 = "0x0203FD08", "0x0203FD0C", "0x0203FD54"
FLAGS = 0x0203F108              # 9 party slots
GOHAN, PICCOLO, VEGETA, TRUNKS, GOKU, HERCULE, KRILLIN, A16, SS2 = range(9)


def wsl(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/" + p[0].lower() + p[2:]


class S:
    """One stage's script body."""

    def __init__(self, mode):
        self.mode = mode
        self.two = mode == "2p"
        self.L = []
        self.saved_map = None

    def out(self, *a):
        self.L.extend(a)

    def warp(self, zone, area, x, y, frames=300):
        # the command is taken at the entity list's next update (enemies.c coop_debug_tick), which a story scene or a box holds still
        # (a narration or a notice holds it without the scene word): A is pressed while it waits (none when it was taken), then it
        # is checked taken, so a warp never waits on (one poked under the ending ran on Select Game, 2026-12-20)
        self.out(f"poke32 {ARG} {zone | area << 8:#x}", f"poke32 {ARG2} {x | y << 16:#x}", f"poke32 {CMD} 5", f"frames {frames}",
                 f"stepz {CMD} 12", f"echo EXPECT {CMD[2:].lower()}: 00000000", f"peek {CMD} 1")

    def end_scene(self, mx=150):
        # twice: a scene's sequence can end and the next (a journal line, the map's next trigger) start within a few frames
        self.out(f"stepz {SCENE} {mx}", "frames 60", f"stepz {SCENE} {mx}", "frames 30", f"echo EXPECT {SCENE[2:].lower()}: 00000000", f"peek {SCENE} 1")

    def win(self, frames=240):
        self.out(f"poke32 {CMD} 7", f"frames {frames}")

    def fight_through(self, cycles):
        """dialogue and fights mixed, where the scene word is not set through a stock sequence's boxes: each cycle sends the win
        (it only acts while a fight stands) and presses A twice (on both pads with two players: a solo fight's boxes listen to its
        fighter's pad)"""
        a = ["p2 1", "key 1 6", "p2 0"] if self.two else ["key 1 6"]
        for _ in range(cycles):
            self.out(f"poke32 {CMD} 7", "frames 20", *a, "frames 100", *a, "frames 100")

    def flag(self, n, on=True):
        """flag n set (or clear): a character class on the one hex digit that holds its bit (a short EXPECT)"""
        bit = n & 7
        digits = "".join(f"{v:x}" for v in range(16) if ((v >> (bit & 3)) & 1) == (1 if on else 0))
        rx = rf"\w+: [0-9a-f][{digits}]$" if bit < 4 else rf"\w+: [{digits}][0-9a-f]$"
        self.out(f"echo == flag {n} {'set' if on else 'clear'}", f"echo EXPECT {rx}", f"peek8 {FLAGS + n // 8:#x} 1")

    def on_map(self, zone, area):
        self.out(f"echo EXPECT map zone {zone} area {area}\\b", "map")

    def p1_is(self, slot):
        self.out(f"echo EXPECT 0203f000: 0{slot}", "peek8 0x0203F000 1")

    def shot(self, name):
        self.out(f"shot {name}")

    def gap(self, flags, why):
        """a stock errand the chain does not play: its flags set (GAPS lists them)"""
        GAPS.setdefault(why, flags)
        self.out(f"echo == gap: {why}: flags {flags}")
        if flags:
            self.out(f"flags {flags}")

    def switch_to(self, slot):
        """player 1 becomes `slot`, as the pad's Switch Characters does (the active slot byte, then a map load)"""
        self.out(f"poke8 0x0203F000 {slot}")

    def save_at_pad(self, zone=2, area=1, x=0x21C, y=0x100, tag="pad"):
        """a test warp onto a save pad, then its menu: Save (the town's pad by default)"""
        self.warp(zone, area, x, y, 200)
        self.out("mash 6 50", "frames 60")
        for _ in range(4):
            self.out("key 1 4", "frames 80")
        self.out("frames 300")
        self.shot(f"{tag}_saved")
        self.saved_map = (zone, area)
        self.on_map(zone, area)


def boot_new(s):
    """power-on, the title, Select Game, slot 1 of an empty cartridge"""
    s.out("frames 1500", "key 8 6", "frames 200", "key 1 6", "frames 300", "key 1 6", "frames 600")


def boot_load(s):
    """power-on, Select Game, slot 1's save, the players question"""
    s.out("frames 1500", "key 8 6", "frames 200", "key 1 6", "frames 300", "key 1 6", "frames 300",
          "stepnz 0x0203FA49 20", "frames 60", f"key {2 if s.two else 1} 6", "frames 100", "key 1 6", "frames 300")
    s.out("find PS 0x91A7E250", f"echo EXPECT \\w+: 91a7e250 00\\w{{2}}000{2 if s.two else 1}", "peek PS 2")


# ---- the stages --------------------------------------------------------------------------------------------------------
GAPS = {}


def st00_new_game(s):
    """A new game: the opening's captions, Normal difficulty (A), the players question once Trunks can move, the future
    prologue's training, the knock-out (Future Gohan's talk), Gohan's death, the present (Gohan's room), the Mathbook
    (the stock tutorial: flags 3, 4), Krillin's visit (flag 360, Krillin joins)."""
    boot_new(s)
    s.out("stepnz 0x0203FA49 40", "frames 60", f"key {2 if s.two else 1} 6", "frames 120", "key 1 6", "frames 120")
    s.out("find PS 0x91A7E250", f"echo EXPECT \\w+: 91a7e250 00\\w{{2}}000{2 if s.two else 1}", "peek PS 2")
    s.flag(460, False)
    s.flag(461, False)
    s.on_map(1, 1)
    s.p1_is(TRUNKS)
    # the training's lines, then Future Gohan's talk; the two lessons (flags 0, 1: the stock's melee and flight tutorials) are a gap
    s.out("mash 20 120", "flags +0 +1", "findent PL 0x08025604", "poke32 PL+0x158 0x9000", "poke32 PL+0x15C 0x25000",
          "frames 30", "key 0x40 30", "frames 20", "mash 9 150", "frames 750", "mash 3 120")
    s.end_scene()
    s.shot("s00_knockout")
    s.on_map(1, 5)
    s.out("frames 200")
    s.warp(1, 2, 272, 432, 330)                 # Gohan's death (zone 1 area 2's trigger), on into the present
    s.out("frames 1250", "mash 7 120")
    s.end_scene(200)
    s.shot("s00_present")
    s.on_map(2, 22)
    s.p1_is(GOHAN)
    s.flag(2)
    s.warp(2, 23, 176, 260, 200)                # the Mathbook's room: the tutorial line (flag 3), the book picked up (flag 4)
    s.out("mash 3 100", "key 0x20 8", "frames 20", "key 1 6", "frames 120", "mash 3 100")
    s.end_scene()
    s.flag(3)
    s.flag(4)
    s.warp(2, 22, 136, 170, 150)                # Gohan's room: Krillin's visit
    s.out("stepnz 0x0203F135 60")               # flag 360 (FLAGS+45 bit 0): he has joined
    s.end_scene()
    s.shot("s00_visit")
    s.flag(360)
    s.out("echo EXPECT 0203f0c8: [0-9a-f][37bf]", "peek8 0x0203F0C8 1")   # Krillin's entry flags: in the party, selectable
    if s.two:
        s.out("frames 120", "deref P2 0x0203FF08", "echo EXPECT \\w+: {g_p2_vtable}", "peek P2", "echo EXPECT 0203ff84: 06", "peek8 0x0203FF84 1")
    s.save_at_pad(tag="s00")


def st01_ch1_present(s):
    """Chapter 1 in the present: the forest spirit (Frieza and Cooler in the dream's clearing, flag 9), Frieza's landing (Trunks and
    old Hercule, flag 22), Goku's arrival site (Trunks' warning, back to the town)."""
    s.warp(2, 8, 96, 220, 100)                  # the forest's clearing (zone 2 area 8): the spirit
    s.out("mash 8 110")
    s.end_scene()
    s.shot("s01_spirit")
    s.on_map(2, 8)
    s.win(300)
    s.out("mash 3 90", "waitmap 2 3 900")       # the white fade moves the scene to the real clearing (a warp sent before it crashes)
    s.end_scene()
    s.out("frames 120")
    s.end_scene()
    s.flag(9)
    s.on_map(2, 3)
    # "The two figures melted away into the mist..." and Gohan's "They're gone..." hold the entity list without the scene word:
    # pressed through before the warp (it waited behind them)
    s.out("mash 6 90", "frames 60")
    s.warp(3, 4, 200, 120, 280)                 # Frieza's landing (zone 3 area 4)
    s.out("mash 130 110")
    s.end_scene(200)
    s.shot("s01_landing")
    s.flag(22)
    s.flag(21, False)
    s.on_map(3, 4)
    s.warp(3, 6, 416, 456, 500)                 # the arrival site: walk into the talk
    s.out("keys 0x20", "frames 200", "keys 0", "key 1 4", "frames 300")
    s.end_scene(250)
    s.out("frames 120")
    s.shot("s01_arrival")
    s.on_map(2, 1)
    s.out("peek FLAGS 8")
    s.save_at_pad(tag="s01")


def st02_ch2_west_city(s):
    """Chapter 2, West City: Piccolo's talk and the mansion deal (Piccolo and Hercule join, flag 362); Triceratops Jungle as
    Piccolo (switched to at a pad), King Triceratops won, his end and Hercule's credit (flag 60, back to the farmers)."""
    s.gap("+34 +43", "West City's parade before Piccolo's talk (the Mayor, the key to the city)")
    s.warp(4, 3, 280, 984, 200)
    s.out("key 0x40 4", "frames 10", "mash 9 100")
    s.end_scene()
    s.shot("s02_deal")
    s.flag(362)
    for slot in (PICCOLO, HERCULE):
        s.out(f"echo EXPECT \\w+: [0-9a-f][37bf]", f"peek8 {0x0203F020 + slot * 0x1C:#x} 1")
    s.on_map(4, 3)
    s.switch_to(PICCOLO)
    s.warp(4, 58, 112, 420, 100)                # King Triceratops (zone 4 area 58)
    s.out("frames 230")
    s.end_scene()
    s.shot("s02_triceratops")
    s.win(200)
    s.out("mash 9 90", "frames 100", "waitmap 4 56 900")
    s.end_scene()
    s.out("frames 60")
    s.flag(60)
    s.on_map(4, 56)
    s.save_at_pad(tag="s02")


def st03_ch3_vegeta(s):
    """Chapter 3: Amenbo Island (20's volley, the burning street, Yamcha found), "Meanwhile..." into space (Vegeta and his clone:
    alone the fight is a scene, with two players the duel, won by player 1), the landing (Hercule meets Vegeta: player 2 with two
    players), the cutaway (Goku's heart), 19's battlefield (Vegeta's debut, the fight won, 19's end, 13 flees, flag 76)."""
    s.warp(5, 3, 144, 300, 60)                  # Amenbo Island's trigger
    s.out("mash 23 112", "waitmap 5 4 600")
    s.on_map(5, 4)
    s.out("mash 40 110", "waitmap 6 50 2000", "frames 120")
    s.shot("s03_space")
    s.on_map(6, 50)
    s.p1_is(VEGETA)
    if s.two:                                   # the duel (duel.c): the clone (slot 7, player 2) at 1 HP, player 1's combo
        s.out("stepnz 0x0203FD5C 60", "frames 120", "echo EXPECT 0203fd5c: 01", "peek8 0x0203FD5C 1",
              "poke16 0x0203F0D0 1", "findent PL 0x08025604", "deref PX PL+0x158", "deref PY PL+0x15C", "findent p2e 0x0203FE00")
        s.out("poke32 p2e+0x158 0x0000E400", "poke32 p2e+0x15C 0x00024000", "poke32 PL+0x158 0x0000D000", "poke32 PL+0x15C 0x00024000",
              "key 0x10 4", "frames 4", "key 1 4", "frames 6", "key 1 4", "frames 6", "key 1 4", "frames 60")
        s.out("echo == the duel won by player 1", "echo EXPECT 0203fd5c: 00 01", "peek8 0x0203FD5C 2")
    s.out("mash 40 110", "waitmap 6 22 3000", "frames 100")
    s.shot("s03_space_end")
    s.on_map(6, 22)
    s.out("mash 6 110")                         # the landing: Hercule meets Vegeta (with two players he becomes player 2)
    s.end_scene()
    s.shot("s03_landing")
    s.on_map(6, 22)
    if s.two:
        s.out("frames 120", "echo EXPECT 0203ff84: 05", "peek8 0x0203FF84 1")
    s.warp(7, 1, 200, 310, 200)                 # zone 7: the cutaway (Goku and 20)
    s.out("mash 30 100")
    s.end_scene()
    s.shot("s03_cutaway")
    s.flag(76)
    s.on_map(7, 1)
    s.warp(7, 15, 468, 556, 300)                # 19's battlefield
    s.out("mash 50 110")
    s.end_scene(200)
    s.shot("s03_19fight")
    s.p1_is(VEGETA)
    s.on_map(7, 15)
    s.win(300)
    s.out("frames 300", "mash 8 100")
    s.end_scene()
    s.out("frames 60")
    s.shot("s03_19end")
    s.on_map(7, 16)
    s.p1_is(PICCOLO)                            # control passes to Piccolo
    if s.two:
        s.out("echo EXPECT 0203ff84: 05", "peek8 0x0203FF84 1")
    s.save_at_pad(tag="s03")


def st04_ch4_piccolo(s):
    """Chapter 4, Piccolo's: Gero's three stages (zone 8 areas 13, 27, 40: flags 88-90), the lab cutaway (13 beside Gero, flag 124),
    the lab door (17's blast, 13's revenge, on to area 47), the road (18 won, the stock ending: Piccolo leaves for the Lookout, the
    world map)."""
    for area, x, y, f in ((13, 192, 278, 90), (27, 500, 190, 89), (40, 12, 300, 88)):
        s.warp(8, area, x, y, 300)
        s.end_scene(80)                         # the scene to its fight (stepz stops pressing A when it ends: an idle player dies fast)
        s.shot(f"s04_gero{area}")
        s.on_map(8, area)
        s.win(300)
        s.out("frames 200")
        s.end_scene()
        s.flag(f)
        s.on_map(8, area)
    s.warp(8, 46, 192, 850, 300)                # the lab cutaway (area 46 -> 8/60 -> 46)
    s.out("frames 200", "mash 10 140")
    s.end_scene()
    s.out("waitmap 8 46 600", "frames 60")
    s.flag(124)
    s.on_map(8, 46)
    s.warp(8, 46, 190, 600, 300)                # the lab door: walk up
    s.out(*(["keys 0x40", "frames 40", "keys 0", "frames 20"] * 10))
    s.out("frames 300", "mash 44 90")
    s.end_scene(250)
    s.out("waitmap 8 47 600", "frames 200")
    s.shot("s04_door")
    s.on_map(8, 47)
    s.warp(8, 49, 200, 700, 300)                # the road: 18
    s.end_scene(80)
    s.shot("s04_road")
    s.out("frames 60")
    s.win(400)
    s.out("mash 50 160", "mashmap 6 99 400")   # the stock ending to the world map
    s.end_scene(200)
    s.out("frames 200")
    s.shot("s04_road_end")
    s.on_map(6, 99)
    s.out("peek8 0x0203F000 1", "peek8 0x0203FF84 1", "peek FLAGS 20")
    s.save_at_pad(tag="s04")


def st05_ch5_lookout(s):
    """Chapter 5: the Lookout's first visit (Kami defers; cut to Gohan's house, Trunks player 1), the fusion on the Lookout, Gingertown
    (Imperfect Cell won, his story, the escape; Trunks player 1, Krillin player 2's)."""
    s.warp(9, 6, 112, 224, 300)
    s.out("mash 26 110")
    s.end_scene(200)
    s.out("waitmap 2 20 600", "frames 60")
    s.shot("s05_lookout")
    s.on_map(2, 20)
    s.out("peek FLAGS 20", "peek8 0x0203F000 1")
    s.gap("+129 +131", "Trunks' chapter in zone 10 (the time capsule and Cell's shed skin with Bulma)")
    s.warp(10, 16, 96, 150, 100)                # the fusion
    s.out("mash 72 80")
    s.end_scene(300)
    s.out("waitmap 6 99 600", "frames 60")
    s.shot("s05_fusion")
    s.on_map(6, 99)
    s.out("peek FLAGS 20")
    s.warp(10, 17, 280, 300, 100)               # Gingertown: Cell
    s.out("mash 16 100")
    s.end_scene()
    s.shot("s05_gingertown")
    s.on_map(10, 20)
    s.win(120)
    s.out("mash 130 60")                        # his story is long, and its boxes come in several sequences
    s.end_scene(250)
    s.out("frames 60")
    s.shot("s05_gingertown_end")
    s.p1_is(TRUNKS)
    if s.two:
        s.out("echo EXPECT 0203ff84: 06", "peek8 0x0203FF84 1")
    s.on_map(10, 20)
    s.out("peek FLAGS 20")
    s.save_at_pad(tag="s05")


def st06_ch6_basement(s):
    """Chapter 6: the lab basement as Trunks (the larva, the master computer, the self-destruct), Goku wakes at Kame House, the Time
    Chamber on the Lookout (alone Vegeta spars with Trunks' actor; with two players the duel, won by player 1), the androids at Kame
    House (Piccolo player 1), the island: 16 won to 75 % and to half health, Cell arrives, the fight as 16 and Piccolo, Tien's Tri-Beam,
    Goku's rescue to the Lookout."""
    s.gap("+136", "Piccolo's order after Gingertown: Trunks and Krillin back to Gero's lab (the zone 10 walk)")
    s.out("peek FLAGS 20")
    for tag, area, x, y in (("larva", 62, 128, 240), ("computer", 63, 200, 320)):
        s.warp(8, area, x, y, 150)
        s.out("mash 6 120")
        s.end_scene(150)
        s.shot(f"s06_{tag}")
        s.out("map", "peek FLAGS 20")
    s.out("mash 10 100", "frames 300")
    s.end_scene()
    s.flag(140)
    s.on_map(8, 65)
    s.warp(8, 48, 140, 290, 150)                # out of the lab (area 48's trigger 1): "head back to Master Roshi's Island"
    s.out("mash 6 100")
    s.end_scene()
    s.flag(141)
    s.warp(11, 3, 136, 100, 100)                # Kame House upstairs: Goku wakes
    s.out("mash 45 80", "frames 60")
    s.end_scene()
    s.out("waitmap 11 1 600", "frames 60")
    s.shot("s06_wakes")
    s.on_map(11, 1)
    s.flag(143)
    s.warp(9, 3, 128, 230, 100)                 # the Lookout: the Time Chamber
    s.out("mash 34 60", "frames 400", "mash 5 100", "frames 200")
    s.shot("s06_chamber")
    s.on_map(15, 2)
    if s.two:                                   # the duel: Vegeta (player 1) and Trunks (player 2's): Trunks at 1 HP, player 1's combo
        s.out("echo EXPECT 0203fd5c: 01", "peek8 0x0203FD5C 1", "poke16 0x0203F060 1", "findent PL 0x08025604", "findent p2e 0x0203FE00",
              "poke32 PL+0x158 0x00010000", "poke32 PL+0x15C 0x00014000", "poke32 p2e+0x158 0x00011400", "poke32 p2e+0x15C 0x00014000",
              "key 0x10 4", "frames 4", "key 1 4", "frames 6", "key 1 4", "frames 6", "key 1 4", "frames 60")
        s.out("echo == the duel won by player 1", "echo EXPECT 0203fd5c: 00 01", "peek8 0x0203FD5C 2")
    s.out("mash 20 100", "mashmap 9 3 200")
    s.end_scene()
    s.shot("s06_chamber_end")
    s.on_map(9, 3)
    s.p1_is(PICCOLO)
    s.out("peek FLAGS 20")
    s.warp(11, 1, 640, 432, 100)                # Kame House: the androids land
    s.out("mash 13 100")
    s.end_scene()
    s.shot("s06_kame")
    s.p1_is(PICCOLO)
    s.on_map(11, 1)
    s.warp(11, 1, 384, 564, 120)                # the flight pad to the fight island
    s.out("key 1 6", "frames 330", "mashmap 11 4 40", "frames 60", "waitnz 0x03001FDC 400")
    s.end_scene()                               # the landing's scene walks player 1 into the clearing, 16's fight starts
    s.on_map(11, 4)
    s.flag(145)
    s.win(120)                                  # 16 (an idle player dies fast): to 75 %, the break, area 5, area 6, half health
    s.out("mash 3 110", "mashmap 11 5 60", "frames 300", "mashmap 11 6 30", "frames 200")
    s.win(60)                                   # half health: the scene runs to the fight with Cell (stepz stops at it)
    s.out("stepz 0x03001FDC 250", "frames 60")
    s.shot("s06_cell")
    s.fight_through(40)                         # Cell, as 16 and Piccolo; 16's blows, 17 absorbed, Tien, Goku's rescue
    s.out("mashmap 9 1 100")
    s.end_scene()
    s.out("frames 120")
    s.shot("s06_lookout")
    s.on_map(9, 1)
    s.flag(148)
    s.p1_is(PICCOLO)
    s.save_at_pad(tag="s06")


def st07_ch7_cell(s):
    """Chapter 7: out of the Time Chamber (Vegeta player 1), Semi-Perfect Cell won (zone 12 area 4), Cell absorbs 18, the kick,
    Perfect Cell (Trunks, and Krillin with two players) to half health, Krillin's one-hit KO, the tournament announced (flag 151)."""
    s.warp(9, 3, 100, 200, 200)                 # outside the chamber: Trunks and Vegeta come out
    s.out("mash 30 100")
    s.end_scene()
    s.shot("s07_out")
    s.p1_is(VEGETA)
    s.out("peek FLAGS 20")
    s.warp(12, 4, 208, 420, 200)                # zone 12 area 4: Semi-Perfect Cell (the trigger is the whole map)
    s.out("waitnz 0x03001FDC 300")
    s.end_scene()
    s.shot("s07_semi")
    s.on_map(12, 4)
    s.fight_through(130)                        # Semi-Perfect Cell, 18 absorbed, the kick; Perfect Cell to half health; the announcement
    s.out("frames 200")
    s.shot("s07_announced")
    s.flag(151)
    s.on_map(12, 6)
    s.p1_is(TRUNKS)
    s.save_at_pad(tag="s07")


def st08_gero_computer(s):
    """The ten-day wait, Gero's computer (data/story/ch9_gero): Dr. Briefs' workshop (16 wakes: Krillin player 1, 16 player 2's), the
    two generators (Gero's old stages), area 47's top exit, the rubble at the cave mouth (16 punches through), the basement to the
    bunker, the two 19s won, home (flag 421)."""
    s.gap("+155 +156", "the ten-day wait's opening at Capsule Corp (the receptionist, Roshi in the atrium, Bulma and Dr. Briefs over "
          "16's memory, Bulma's Scouter)")
    # Cell's broadcast is played (zone 6 area 16, trigger 1: data/story/broly.lscript's broly_tv keeps the stock end): with the Scouter
    # (156) it runs on into the stock "Meanwhile..." scene (0x083DBDD4: Dende on the Lookout), which puts Goku in the party, makes him
    # selectable and player 1 at level 35 and sets 158. Setting 157 by hand skipped it, and Goku never joined (2026-12-20)
    s.warp(6, 16, 200, 170, 150)                # above the trigger's rect (169,193)-(232,248): it fires on entering, not on a spawn
    s.out("keys 0x80", "frames 40", "keys 0")    # inside it (docs/testing.md "Broly chapter")
    s.end_scene()
    s.shot("s08_goku_joins")
    s.flag(157)
    s.flag(158)
    s.out("echo == Goku in the party and selectable (bits 0, 1), player 1", "echo EXPECT \\w+: [0-9a-f][37bf]$", "peek8 0x0203F090 1")
    s.p1_is(GOKU)
    s.warp(6, 5, 200, 250, 150)                 # Dr. Briefs' workshop: the scene's trigger covers the room
    s.out("mash 1 80", "mash 4 90", "mash 8 90", "mash 9 90", "frames 300")
    s.end_scene()
    s.shot("s08_workshop")
    s.flag(420)
    s.out("echo EXPECT 0203f000: 0[67]", "peek8 0x0203F000 1")   # Krillin, or 16 alone
    for za, xy, pre in (("0x1B08", "0x00BE01DC", "mash 3 120;frames 120;mash 4 90"), ("0x2808", "0x012C001E", "mash 3 120;frames 120;mash 4 90"),
                        ("0x2F08", "0x003C00AC", "keys 0x40;frames 150;keys 0;frames 200"),
                        ("0x3008", "0x0122008C", "mash 3 200;frames 100;mash 4 90;keys 0x40;frames 150;keys 0;frames 150"),
                        ("0x3D08", "0x00A50050", "keys 0x40;frames 90;keys 0;frames 150"),
                        ("0x4008", "0x00B400F0", "keys 0x40;frames 90;keys 0;frames 200")):
        s.out(f"poke32 {ARG} {za}", f"poke32 {ARG2} {xy}", f"poke32 {CMD} 5", "frames 200", *pre.split(";"), "map")
    s.out("waitnz 0x03001FDC 200", "stepz 0x03001FDC 100", "frames 20")   # the bunker's scene to the fight (an idle 16 dies fast)
    s.shot("s08_bunker")
    s.on_map(8, 63)
    s.fight_through(60)                         # the two 19s, the way home
    s.out("frames 300")
    s.end_scene()
    s.shot("s08_home")
    s.flag(421)
    s.out("map", "peek FLAGS 0x3C", "peek8 0x0203F000 1", "peek8 0x0203FF84 1")
    s.save_at_pad(tag="s08")


def st09_cell_games(s):
    """The Cell Games (data/story/cell_games): the arena, the ring's barrier (Goku only), the nine fights queued by their stats (each won
    by the test win once its enemy stands), the Juniors, 16's head, Super Saiyan 2, the beam struggle, the ending (Goku's halo, Super Saiyan
    2 Gohan joins, flag 195), to the world map."""
    s.gap("+191", "the Dragon Ball hunt for Dende and \"Enter the Cell Games\" (stock quests of the wait)")
    # Goku joined in 08 (Dende's arrival after Cell's broadcast, level 35); the pad's Switch Characters makes him player 1 again
    s.out("echo == Goku still in the party (08)", "echo EXPECT \\w+: [0-9a-f][37bf]$", "peek8 0x0203F090 1")
    s.switch_to(GOKU)
    s.warp(14, 1, 264, 112, 200)
    s.out("stepz 0x03001FDC 60", "key 0x40 20", "key 1 6", "frames 120")
    if s.two:
        s.out("p2 0x40")
    s.out("key 0x40 160")
    if s.two:
        s.out("p2 0")
    s.out("waitmap 14 2 300", "frames 60")
    s.on_map(14, 2)
    for i, stat in enumerate((22, 23, 24, 27, 27, 142, 142, 25, 26)):
        s.out("poke32 CG 0xCE11CA3E", f"poke8 CG+5 {stat}", "poke8 CG+6 0", f"stepz CG+5 {190 if stat == 26 else 140}", "map")
        if i == 0 and not s.two:
            s.out("mash 9 70", "mash 2 70")
        s.out(f"echo EXPECT \\w+: 00", "peek8 CG+5 1")
    s.out("mash 10 100", "mash 10 100", "mash 10 100", "mash 10 100", "mashmap 6 99 200", "frames 120")
    s.shot("s09_after")
    s.on_map(6, 99)
    s.flag(195)
    s.out("echo == Goku's halo (row 26), Super Saiyan 2 Gohan joined (slot 8)", "echo EXPECT 0203f084: 1a", "peek8 0x0203F084 1",
          "echo EXPECT 0203f100: 7f", "peek8 0x0203F100 1", "peek8 0x0203F000 1")
    # "Super Saiyan 2 Gohan is now an available character!" is still up on the world map: it holds the entity list without the
    # scene word, so the save's warp would wait behind it
    s.out("key 1 6", "frames 90", "key 1 6", "frames 90")
    s.end_scene()
    s.save_at_pad(tag="s09")


def a_both(s, n, gap=100):
    """n presses of A, player 2's pad held with player 1's (postgame.txt's rhythm); one pad alone"""
    for _ in range(n):
        s.out(*(["p2 1", "key 1 6", "p2 0"] if s.two else ["key 1 6"]), f"frames {gap}")


def dende(s):
    """from just below Dende on the Lookout (zone 9 area 1, record 4 at (760, 416)), facing him"""
    s.warp(9, 1, 760, 448, 200)
    s.out("key 0x40 12", "frames 30")


def st10_wishes(s):
    """The post-game on the Lookout (data/story/postgame): Dende's wishes (flag 381), Super Saiyan Hercule woken (480; his slot 5
    learns the form, docs/hercule.md)."""
    dende(s)
    a_both(s, 121)
    s.shot("s10_wished")
    s.flag(381)
    s.flag(480)
    s.out("echo == Hercule learned Super Saiyan (slot 5 flags 0x20)", "echo EXPECT 0203f0ac: \\w{6}[2367abef]\\w", "peek 0x0203F0AC 1")
    s.save_at_pad(tag="s10")


def st11_arctic(s):
    """The Arctic summit (data/story/arctic_summit): the scene, Super 13 (stat 145, won by the test win), the explosion (flag 382)."""
    s.warp(15, 8, 0x150, 0x1D0, 240)
    if s.two:
        s.out("p2 0x40")
    s.out("key 0x40 40")
    if s.two:
        s.out("p2 0")
    s.out("frames 30")
    a_both(s, 10)
    s.out("poke32 CG 0xCE11CA3E", "poke8 CG+5 146", "poke8 CG+6 0", "stepz CG+5 60", "echo EXPECT \\w+: 00", "peek8 CG+5 1")
    a_both(s, 10)
    s.shot("s11_summit")
    s.out("frames 200", "map")
    s.flag(382)
    s.out("mash 10 100", "frames 200", "map")
    s.save_at_pad(tag="s11")


def st12_finale(s):
    """The finale on the Lookout: Dende's question (no: still on the Lookout; sure: flag 483), the epilogue in the future city (zone 1
    area 2), the credits, back to the title (the game's own Select Game screen)."""
    dende(s)
    a_both(s, 36)
    s.shot("s12_finale")
    s.flag(483)
    s.out("map")
    dende(s)
    a_both(s, 1)
    s.out("frames 120", "frames 120")
    s.shot("s12_question")
    # B on "Are you sure? This plays the ending.": the 6-frame press is not taken there (the old chain never answered no, its next
    # A said yes), a 20-frame one 270 frames later is; two more close "Come talk to me when you're ready!" (A would talk to him
    # again). A warp poked under that box waited through the whole ending and ran on Select Game (2026-12-20)
    s.out("key 2 6", "frames 150", "frames 120", "key 2 20", "frames 120", "key 2 6", "frames 30", "key 2 6", "frames 120")
    s.out("echo == no: the box closed, still on the Lookout", f"echo EXPECT {SCENE[2:].lower()}: 00000000", f"peek {SCENE} 1")
    s.on_map(9, 1)
    dende(s)
    a_both(s, 1)
    s.out("frames 120", "frames 120", "frames 150")
    s.shot("s12_sure")
    s.out("frames 300", "mashmap 1 2 400")
    s.on_map(1, 2)
    for i in range(14):                         # the epilogue's lines one press at a time, "The End. Thanks for playing!", the intro
        s.out("key 1 6", "frames 150")
        if i % 2:
            s.shot(f"s12_end{i}")
    s.out("frames 300")
    s.shot("s12_title")
    s.out("echo == the title after the ending: Start opens Select Game, which waits (no question, no player entity, no test command)",
          "key 8 6", "frames 300", "find PS 0x91A7E250", "echo EXPECT \\w+: 00", "peek8 PS+5 1",
          "echo EXPECT 03001fa8: 00000000", "peek 0x03001FA8 1", f"echo EXPECT {CMD[2:].lower()}: 00000000", f"peek {CMD} 1")
    s.shot("s12_select")
    s.out("echo == slot 1 (the post-game save), the players question", "key 1 6", "frames 300", "stepnz PS+5 20", "frames 60",
          "key 1 6" if not s.two else "key 2 6", "frames 120")
    s.shot("s12_answered")
    s.out("key 1 6", "frames 300", "map")
    s.shot("s12_playing")
    s.out("echo == a press in front of Dende 160 frames after the box (the old crash at E92D4FF0)")
    dende(s)
    s.out("frames 160", "key 1 6", "frames 300")
    s.end_scene()
    s.on_map(9, 1)
    s.end_done = True                           # no save of its own: the ending does not write the cartridge


# ---- the side modes, each from the post-game save after the Arctic (11_arctic): in and back out, no save of their own ----

def side_papaya(s):
    """The World Tournament's island (Papaya Island, docs/tournament.md "The grounds"): the world map's landing, the welcome (flag
    441), the waiting room and back, the flight spot back to the world map."""
    s.warp(6, 99, 0x4EC, 0x71C, 150)
    s.out("key 1 10", "waitmap 15 11 600", "frames 200")
    s.on_map(15, 11)
    for _ in range(14):
        s.out("key 1 10", "frames 60")
    s.out("frames 200")
    s.shot("x_papaya")
    s.out("echo == the welcome seen: flag 441 (FLAGS+55 bit 1)", "echo EXPECT \\w+: [0-9a-f][2367abef]$", "peek8 FLAGS+55 1")
    s.warp(15, 11, 0xF0, 0x168, 300)            # the flight spot: the sign on the cloud above the beach
    s.out("key 0x80 10", "key 1 10", "waitmap 6 99 600", "frames 120")
    s.shot("x_papaya_back")
    s.on_map(6, 99)
    s.end_done = True


def side_chamber(s):
    """The Time Chamber (docs/time-chamber.md 12-13): its door on Kami's Lookout, the question (A), the open area, the gate with six
    lights out (test command 48 before the door: its op 0 also skips a run's opening), Mr. Popo's hidden room and back out, the
    door home and its question (A). Popo's fight itself: chamber_popo.txt."""
    s.out(f"poke32 {ARG} 0", f"poke32 {ARG2} 0x3f", f"poke32 {CMD} 48", "frames 2")   # the six rooms' levers thrown (flags 504-509)
    s.out(f"poke32 {ARG} 7", f"poke32 {ARG2} 0", f"poke32 {CMD} 48", "frames 2")      # flag 510 clear again: a new run's opening
    s.warp(9, 3, 0x60, 0xA0, 150)
    s.out("keys 0x40", "frames 20", "keys 0", "key 1 6", "frames 90", "key 1 6", "waitmap 15 18 600", "frames 260")
    s.on_map(15, 18)
    s.out("waitnz 0x03001FDC 300", "frames 40", "key 8 6", "frames 200", "stepz 0x03001FDC 60", "frames 100")   # the opening, skipped by Start
    s.shot("x_chamber")
    up, down, stop = (["p2 0x40", "keys 0x40"], ["p2 0x80", "keys 0x80"], ["keys 0", "p2 0"]) if s.two else \
        (["keys 0x40"], ["keys 0x80"], ["keys 0"])
    s.out("deref P1 0x03001FA8", "poke32 P1+0x158 0x40400", "poke32 P1+0x15C 0x15a00", "frames 4")
    if s.two:
        s.out("deref P2 0x0203FF08", "poke32 P2+0x158 0x3f400", "poke32 P2+0x15C 0x15a00", "frames 4")
    s.out(*up, "waitmap 15 25 300", *stop, "frames 200")
    s.shot("x_popo_room")
    s.on_map(15, 25)
    s.out("waitnz 0x03001FDC 200", "stepz 0x03001FDC 80", "frames 20")      # Popo's first scene, to his fight
    s.shot("x_popo")
    s.win(300)                                  # Popo (his fight itself: chamber_popo.txt)
    s.out("waitnz 0x03001FDC 200", "stepz 0x03001FDC 80", "frames 100")
    s.shot("x_popo_won")
    s.out("echo == Popo beaten: flag 513 (FLAGS+64 bit 1)", "echo EXPECT \\w+: [0-9a-f][2367abef]$", "peek8 FLAGS+64 1")
    s.out(*down, "waitmap 15 18 400", *stop, "frames 200")
    s.on_map(15, 18)
    s.out("stepz 0x03001FDC 40", "frames 30")  # the training's end (Popo's line) is up on the way back: closed before the warp
    s.warp(15, 18, 0x3f4, 0x4ee, 150)           # the door home (chamber_run.txt's way out)
    s.out("frames 30", "deref P1 0x03001FA8", "poke32 P1+0x158 0x3f400", "poke32 P1+0x15C 0x4ee00")
    if s.two:
        s.out("deref P2 0x0203FF08", "poke32 P2+0x158 0x3e400", "poke32 P2+0x15C 0x4ee00")
    s.out("stepz 0x03001FDC 40", *up, "frames 60", *stop, "frames 30")   # the training's end (Popo's line), then the door
    s.shot("x_chamber_leave")
    s.out("mashmap 9 3 20", "frames 120")      # out at once after Popo (before him: "Leave the Time Chamber?", "Are you sure?")
    s.shot("x_chamber_home")
    s.on_map(9, 3)
    s.end_done = True


def side_krillin(s):
    """Krillin's cave: Master Roshi's island's east beach pad (A) flies him to his barrier (zone 15 area 32), the cliff's own pad (A)
    flies him back to the island (11/1). Breaking the barrier needs him at level 50 (trophy.txt)."""
    s.switch_to(KRILLIN)
    s.warp(11, 1, 0x362, 0x17C, 300)            # the east beach's flight pad
    s.out("key 0x40 4", "frames 10", "key 1 6", "frames 340")
    s.shot("x_krillin_barrier")
    s.on_map(15, 32)
    s.out("echo == the cliff's bottom exit: Down to the island's east shore (a door exit since 2026-12-20; as an edge exit it never fired)",
          "keys 0x80", "waitmap 11 1 300", "keys 0", "frames 300")
    s.shot("x_krillin_walked")
    s.on_map(11, 1)
    s.warp(11, 1, 0x362, 0x17C, 300)            # the beach pad again
    s.out("key 0x40 4", "frames 10", "key 1 6", "frames 340")
    s.on_map(15, 32)
    for _ in range(3):                          # up onto the cliff's fly pad and A (the first A lands as a punch): back to the shore
        s.out("key 0x40 3", "frames 10", "key 1 6", "frames 60")
    s.out("waitmap 11 1 400", "frames 200")
    s.shot("x_krillin_back")
    s.on_map(11, 1)
    s.end_done = True


def side_trophy(s):
    """The trophy hall (the Time Chamber door's question on Kami's Lookout, B: zone 15 area 34, six statues standing) and its door back
    to the Lookout."""
    s.gap("+302 +303 +305 +306 +383 +510", "the trophies (the stock four and Krillin's, which needs him at level 50; trophy.txt's flags)")
    s.warp(9, 3, 0x60, 0xA0, 150)
    s.out("keys 0x40", "frames 20", "keys 0", "key 1 6", "frames 90")
    s.shot("x_hall_question")
    s.out("key 2 6", "frames 300")
    s.shot("x_hall")
    s.on_map(15, 34)
    s.out("echo == the statues standing (test command 51, 2)", f"poke32 {ARG} 2", f"poke32 {CMD} 51", "frames 2",
          f"echo EXPECT 0203fd0c: 0000003f", f"peek {ARG} 1")
    s.warp(15, 34, 0x78, 0x8c, 150)            # above the door at the bottom
    s.out("keys 0x80", "waitmap 9 3 300", "keys 0", "frames 120")
    s.shot("x_hall_back")
    s.on_map(9, 3)
    s.end_done = True


def side_broly(s):
    """The Broly chapter (docs/story.md 4g, data/story/broly): Capsule Corp's backyard with Vegeta, Paragus' scene (377), the ship to
    New Planet Vegeta (zone 15 area 3) and the fight (test win), the ride home and the debrief (FLAGS+47 = 0e, FLAGS+50 = ff):
    broly_ride.txt's walk from its warp on, from the chain's save in the ten-day wait (after Gero's computer)."""
    s.switch_to(VEGETA)
    s.gap("+400", "the Broly chapter's opening (Paragus' ship in the backyard, from the ten-day wait)")
    lines = [l.strip() for l in open(os.path.join(HERE, "broly_ride.txt"))]
    i = next(k for k, l in enumerate(lines) if l == f"poke32 {CMD} 5")
    s.warp(6, 21, 0xA8, 0x110, 200)
    for l in lines[i + 2:]:
        if l and not l.startswith("#") and not l.startswith("shot") and not l.startswith("echo"):
            s.out(l)
    s.shot("x_broly_home")
    s.out("echo == New Planet Vegeta reached: 378 (FLAGS+47 bit 2)", "echo EXPECT \\w+: [0-9a-f][4-7c-f]$", "peek8 FLAGS+47 1")
    if not s.two:                               # broly_ride.txt's walks are one player's: home and the debrief checked alone
        s.out("echo == home (379) and the chapter done (400-403)", "echo EXPECT \\w+: [0-9a-f][e-f]$", "peek8 FLAGS+47 1",
              "echo EXPECT \\w+: [0-9a-f]f$", "peek8 FLAGS+50 1")
    s.end_done = True


STAGES = [("00_new_game", st00_new_game), ("01_ch1_present", st01_ch1_present),
          ("02_ch2_west_city", st02_ch2_west_city),
          ("03_ch3_vegeta", st03_ch3_vegeta),
          ("04_ch4_piccolo", st04_ch4_piccolo),
          ("05_ch5_lookout", st05_ch5_lookout),
          ("06_ch6_basement", st06_ch6_basement), ("07_ch7_cell", st07_ch7_cell),
          ("08_gero_computer", st08_gero_computer),
          ("09_cell_games", st09_cell_games),
          ("10_wishes", st10_wishes), ("11_arctic", st11_arctic), ("12_finale", st12_finale),
          ("x1_papaya", side_papaya), ("x2_chamber", side_chamber), ("x3_krillin", side_krillin), ("x4_trophy", side_trophy),
          ("x5_broly", side_broly)]
BASE = {n: "11_arctic" for n in ("x1_papaya", "x2_chamber", "x3_krillin", "x4_trophy")}   # the side modes branch off the post-game
BASE["x5_broly"] = "08_gero_computer"           # the Broly chapter belongs to the ten-day wait (its ship is gone after the Games)


def main():
    args = sys.argv[1:]
    out, frm, to = "build/chain", None, None
    for opt in ("--out", "--from", "--to"):
        if opt in args:
            i = args.index(opt)
            v = args[i + 1]
            del args[i:i + 2]
            if opt == "--out":
                out = v
            elif opt == "--from":
                frm = v
            else:
                to = v
    if "--list" in args:
        for n, f in STAGES:
            print(n, "-", (f.__doc__ or "").split("\n")[0])
        return 0
    mode, rom = args[0], os.path.abspath(args[1])
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    names = [n for n, _ in STAGES]
    i0 = next(i for i, n in enumerate(names) if n.startswith(frm)) if frm else 0
    i1 = next(i for i, n in enumerate(names) if n.startswith(to)) if to else len(names) - 1
    bad = 0
    for i in range(i0, i1 + 1):
        name, fn = STAGES[i]
        sav = os.path.join(out, f"chain_{mode}_{name}.sav")
        if i:
            prev = os.path.join(out, f"chain_{mode}_{BASE.get(name, names[i - 1])}.sav")
            if not os.path.exists(prev):
                print(f"FAIL {name}: {prev} is missing (run the stage before)")
                return 1
            shutil.copyfile(prev, sav)
        elif os.path.exists(sav):
            os.remove(sav)
        s = S(mode)
        s.out(f"# GENERATED by tools/headless/chain.py: stage {name} ({mode})", f"cartrw {wsl(sav)}", "p2 0" if s.two else "p2 off")

        if i:
            boot_load(s)
        fn(s)
        s.out("echo ALIVE")
        # CG: cellgames.c's cg_state, from the ROM's coop.sym (the Games' fights are queued in it)
        cg = next((l.split()[0] for l in open(os.path.join(os.path.dirname(rom), "coop.sym")) if l.split()[-1:] == ["cg_state"]), "0")
        s.L = [l if l.startswith("#") else re.sub(r"\bCG(?:\+(\w+))?\b", lambda m: f"{int(cg, 16) + int(m.group(1) or '0', 0):#x}", l)
               for l in s.L]
        path = os.path.join(out, f"chain_{mode}_{name}.txt")
        open(path, "w", newline="\n").write("\n".join(s.L) + "\n")
        r = subprocess.run([sys.executable, os.path.join(HERE, "st_expect.py"), path, rom, "--out", out, "--cols", "6"],
                           capture_output=True, text=True)
        log = r.stdout
        open(os.path.join(out, f"chain_{mode}_{name}.log"), "w").write(log + r.stderr)
        fails = [l for l in log.splitlines() if l.startswith("FAIL") or "TIMEOUT" in l or "CRASH" in l]
        summ = next((l for l in log.splitlines() if l.startswith("== expect")), "== expect: no summary")
        print(f"## chain {mode} {name}: {summ[3:]}")
        for l in log.splitlines():
            if l.startswith("map zone") or l.startswith("FAIL") or "TIMEOUT" in l or "CRASH" in l:
                print("  " + l)
        # the game's own save in the file: slot 0's checksum good, on the pad's map, written by this stage
        sys.path.insert(0, HERE)
        from chamber_save import slots
        n, blk, good = next(slots(sav))
        want = s.saved_map
        print(f"  sav {os.path.basename(sav)}: slot 0 checksum {'good' if good else 'BAD'}, map {blk[2]}/{blk[3]}, "
              f"player 1 slot {blk[0]}, flags set {sum(bin(b).count('1') for b in blk[0x108:0x108 + 0x66])}")
        if not good or (want and (blk[2], blk[3]) != want) or \
                (i and not getattr(s, "end_done", False) and open(sav, 'rb').read() == open(prev, 'rb').read()):
            print(f"FAIL {name}: the save in {sav} is not this stage's (want map {want})")
            fails.append("sav")
        if r.returncode or fails or "ALIVE" not in log:
            print(f"FAIL chain {mode} {name}")
            bad = 1
            if name not in BASE:                  # a main stage's save is the next one's start: stop; a side mode: go on
                break
    return bad


if __name__ == "__main__":
    sys.exit(main())
