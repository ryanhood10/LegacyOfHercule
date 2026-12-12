r"""F1-F9 for Ryan's YouTube Shorts: each state stands just before one of the new cinematic scenes, to play alone and record.
usage: python -I tools/headless/dropins_showcase.py PLAY_ROM DEBUG_ROM MENU_SS OUTDIR [--story | --video] [--film] [--only f1,f4]
  --video    the feature videos' set (VIDEO below): F1 Super Saiyan Hercule against Cell Jr. in the tournament ring, F2 the Super 13
             summit as Android 16, F3 the
             tournament's waiting room with the whole roster unlocked; only its keys are written
  --coop     the two-player set (COOP below): the twin rule's fights and the tournament, saved in two-player mode
  --unlock   Super Saiyan Hercule's unlock (UNLOCK below): F1 the Shenron wish scene below Dende, F2 after it (B transforms)
  --extra    the making-of's last shots (EXTRA below): F3 West City's mansion deal, F4 the waiting room with the whole roster,
             F5 the three-year skip (Hercule learns the Ki Blast), F6 after it (B fires the Ki Blast)
  --broll2   the tournament's B-roll (BROLL2 below), on the FILM_BOT=1 DEBUG_MENU=1 build passed as both ROMs
  --broll    the making-of's B-roll (BROLL below), for the FILM_BOT=1 build: co-op fights in new areas, a doubled boss, Krillin
             alone, the Time Chamber in two-player
  --story    the second set: F1-F7 the other showcases (STORY below); F8 and F9 the same
  --review   the cutscene pass's open review items on F1-F7 (REVIEW below)
  PLAY_ROM   the play ROM (`make`); DEBUG_ROM the same source with DEBUG_MENU=1, MENU_SS its debug-menu state
  OUTDIR     gets legacy-of-hercule.gba (a copy of PLAY_ROM), coop.sym and legacy-of-hercule.ss1-.ss9
  --film     afterwards load each state on the copied ROM, answer the question, do Ryan's action, press A once a second
             and shoot every 60 frames: OUTDIR/film/<key>.png (one row of eight shots per 480 frames), the scene word, the map and
             the `ents` lists at the end (a vtable outside the ROM and EWRAM is a corrupted heap: reported)
  --only     make (and film) only these keys; the others' files are left as they are
Made as dropins_test.py makes its states (docs/testing.md "Test drop-ins"): Map Test and test warps on the debug ROM, re-saved on the
play ROM, every party member full, "How many players?" asked again on load (it waits until no scene runs), Hercule's Ki Blast bit, no
cartridge save inside. One player in each, the lineup the scene was built for alone. Rerun after every rebuild: states break with it.
F1 Trunks against Frieza and King Cold (1.7): walk up        F2 Gohan's death in the future (1.3): plays as it fades in
F3 Goku falls, Vegeta arrives, Super Saiyan against 19 (3.5): plays as it fades in
F4 the road's end, "Who's next?" (4.6): the road's fight is won as it loads   F5 Kami and Piccolo's fusion (5.5, 5.6): walk up
F6 Perfect Cell: 18 absorbed, the change, the kick, the Final Flash (7.4): A from Vegeta's "So be it, Cell"
F7 Broly's entrance (B.3): walk up    F8 16's head and Gohan's Super Saiyan 2 (3.6): plays as it fades in
F9 the Super 13 summit (6.2): walk up
"""
import os, re, shutil, struct, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
film = "--film" in args
if film:
    args.remove("--film")
story = "--story" in args
if story:
    args.remove("--story")
review = "--review" in args
if review:
    args.remove("--review")
video = "--video" in args
if video:
    args.remove("--video")
coop = "--coop" in args
if coop:
    args.remove("--coop")
for a in ("--broll", "--broll2"):
    if a in args:
        args.remove(a)
only = None
if "--only" in args:
    i = args.index("--only")
    only = set(args[i + 1].split(","))
    del args[i:i + 2]
play_src, dbg, menu, out = (os.path.abspath(a) for a in args[:4])
BASE = "legacy-of-hercule"
os.makedirs(out, exist_ok=True)
play = os.path.join(out, BASE + ".gba")
# the states are made and checked on this copy: a rebuild of the source ROM during a run would otherwise be read half-way
if os.path.abspath(play_src) != play:
    shutil.copy(play_src, play)
    shutil.copy(os.path.join(os.path.dirname(play_src), "coop.sym"), os.path.join(out, "coop.sym"))
work = os.path.join(out, "work")
os.makedirs(work, exist_ok=True)


def wsl(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/" + p[0].lower() + p[2:]


def run(name, rom, text, state=None, cols="3"):
    script = os.path.join(work, name + ".txt")
    open(script, "w", newline="\n").write(text)
    cmd = [sys.executable, os.path.join(here, "st_test.py"), script, rom] + ([state] if state else []) + ["--out", work, "--cols", cols]
    res = subprocess.run(cmd, capture_output=True, text=True)
    log = res.stdout + res.stderr
    bad = [l for l in log.splitlines() if "FAILED" in l or "cannot" in l or "CRASH" in l]
    if bad:
        sys.exit(f"{name}: " + "; ".join(bad))
    return log


W = lambda n: wsl(os.path.join(work, n))
SCENE = "0x03001FDC"            # a dialogue sequence runs
CMD, ARG, ARG2 = "0x0203FD08", "0x0203FD0C", "0x0203FD54"


def warp(zone, area, x, y, settle=300):
    return f"poke32 {ARG} {zone | area << 8:#x}\npoke32 {ARG2} {x | y << 16:#x}\npoke32 {CMD} 5\nframes {settle}\n"


def begin(p1, maptest=7, preset="", settle=200):
    return "p2 off\n" + (f"preset {preset}\n" if preset else "") + f"maptest {maptest}\nframes {settle}\npoke8 0x0203F000 {p1}\n"


def fade_in(zone, area, x, y):
    """Warp into a whole-map trigger and save at the scene's first frame: it plays from its start as the map fades in."""
    return warp(zone, area, x, y, 0) + f"waitnz {SCENE} 900\n"


GOHAN, VEGETA, TRUNKS, PICCOLO, HERCULE = 0, 2, 3, 1, 5
CELL_Q = "poke32 0x0203F9B0 0xCE11CA3E\npoke8 0x0203F9B5 {q}\npoke8 0x0203F9B6 0\n"   # cg_state: the queued win (docs/testing.md "Cell saga staging")
SS2 = ("poke16 0x0203F0EC 300\npoke16 0x0203F0EE 300\npoke16 0x0203F0F0 100\npoke16 0x0203F0F2 100\npoke8 0x0203F0F4 28\n"
       "poke8 0x0203F100 0x7F\npoke32 0x0203F104 0x02170403\n")   # slot 8, Super Saiyan 2 Gohan, as ssj2_join leaves him (the
# post-game party), his abilities 3, 4, 23, 2 too: until 2026-11-06 the list was left to the map-visit bits, which made it 0, 0, 0, 64
# and crashed the game on its fourth ability (docs/party-8-slots.md "The map-visit bank")
UP = "keys 0x40\nframes 90\nkeys 0\n"
HEAD = (begin(TRUNKS, 325, "+191 +421 +193 +192 +194") + warp(14, 3, 368, 440) + f"poke32 {ARG} 1\npoke32 {CMD} 15\nframes 30\n"
        + "findent CELL 0x0203fb04\npoke32 CELL+0x188 0\n" + f"poke32 {ARG} 13\npoke32 {CMD} 1\nframes 30\n" + CELL_Q.format(q=142)
        + f"waitnz {SCENE} 900\n")
SCENE_DONE = f"stepz {SCENE} 250\nframes 120\nstepz {SCENE} 150\nframes 120\n"      # twice: a level-up's box clears the word for a moment

# key: (made on the debug ROM, Ryan's one action for the film after the question, what to watch)
STATES = {
    # 1.7 (staging_ch1_gen.py "landing"): the trigger is the clearing above y 144; Gohan alone (one choreography for every lineup)
    "f1": (begin(GOHAN, 52, "+4 +360") + "poke8 FLAGS+0x3A 1\n" + warp(3, 4, 200, 172), UP),
    # 1.3 (staging_ch1_gen.py "death"): the trigger is the whole map; Trunks alone with old Hercule (Hercule's row 24)
    "f2": ("p2 off\nmaptest 1\nframes 30\npoke8 0x0203F000 3\npoke8 0x0203F0A0 24\nflags +466\n" + fade_in(1, 2, 272, 432), ""),
    # 3.5 (staging_ch23_gen.py "battle"): the whole map; Vegeta alone at the area's entry point, the lead poked to him
    "f3": (begin(VEGETA, 7, "+76") + "poke8 FLAGS+0x3A 3\n" + fade_in(7, 15, 468, 556), ""),
    # 4.6 (ch4_staging_gen.py "_end"): the road's intro played through, then the fight won (test command 7 runs at the first frame
    # after the save, so the end plays as the state loads)
    "f4": ("p2 off\nmaptest 13\nframes 300\npoke8 0x0203F000 1\npoke8 FLAGS+11 0\n" + warp(8, 49, 200, 700)
           + f"stepz {SCENE} 80\nframes 60\npoke32 {CMD} 7\n", ""),
    # 5.5 / 5.6 (staging_ch568_gen.py "fusion"): the trigger is the Lookout above y 184 (from area 15's edge one arrives at y 232); Trunks alone
    "f5": (begin(TRUNKS, 7, "+129 +131") + warp(10, 16, 96, 214), UP),
    # 7.4 (cell_staging_gen.py zone12): in by area 15's pad, Semi-Perfect Cell's scene, the fight won, the deal's lines pressed to
    # Vegeta's "So be it, Cell" (25 presses); three more A and Cell flies to 18
    "f6": (begin(VEGETA, 7, "+144", 100) + warp(12, 15, 344, 100) + "key 1 6\nframes 600\n" + f"stepz {SCENE} 150\nframes 120\npoke32 {CMD} 7\nframes 120\n"
           + "key 1 6\nframes 100\n" * 25, ""),
    # B.3 (staging_ch9_gen.py "rim"): the rim's trigger is y 400-472; Vegeta alone on the plain between the ship and the basin
    "f7": (begin(VEGETA, 7, "+400 +401 +378 +377") + warp(15, 3, 320, 492), UP),
    # 3.6 (docs/testing.md "Cell saga staging", the table's row): Trunks player 1 (the scene makes Gohan player 1), alone, record 13,
    # with 192 and 194 as the real Games have set them by then (fights 2 and 3: Gohan's and 16's watchers on the cliff gone; without
    # them both stood off the view and took OBJ VRAM the Cells' scene needs, 2026-11-06),
    # fight 2's Cell kept out of the win, the win queued; saved at the scene's first frame once the win has fired
    "f8": (HEAD, ""),
    # 6.2 (staging_ch9_gen.py "summit", docs/testing.md "Cell saga staging"): Hercule alone at the summit's foot (the map's spawn), the
    # trigger above y 440; the post-game party with Super Saiyan 2 Gohan
    "f9": (begin(HERCULE, 261, "+195 +191 +480 +381") + SS2 + warp(15, 8, 336, 464), UP),
}
# --story (Ryan, 2026-11-08): F8 and F9, the last two fixed, stay; F1-F7 are the researchers' other showcases, in story order. A fight in
# front of a scene is won by the state (test command 7 runs at the first frame after the save, as F4; a queued Games win as F8)
STORY = dict(STATES,
    # 3.2 (staging_ch23_gen.py "space"): the whole map; Vegeta alone, nobody else selectable, as Amenbo's "Meanwhile..." leaves them
    f1=(begin(VEGETA, 7) + "poke8 FLAGS+0x3A 3\n" + "".join(f"poke8 {0x0203F020 + i * 0x1C:#x} 0\n" for i in (0, 1, 3, 4, 5, 6, 8))
        + fade_in(6, 50, 248, 560), ""),
    # 5.8 (staging_ch568_gen.py "gingertown"): Piccolo alone, 5.7 pressed through, the fight won: Cell's Kamehameha, the arm, the escape
    f2=(begin(PICCOLO, 7, "+129 +131 +132") + warp(10, 17, 280, 300, 100) + f"stepz {SCENE} 150\nframes 60\npoke32 {CMD} 7\n", ""),
    # 6.8 (staging_ch568_gen.py "island half"): Piccolo alone, both of 16's stages won: Cell arrives, 17 absorbed, Tien's stand, Goku's rescue
    f3=(begin(PICCOLO, 7, "+136 +140 +141 +142 +143 +144 +145") + warp(11, 4, 352, 224, 100) + f"stepz {SCENE} 150\nframes 30\npoke32 {CMD} 7\nframes 120\n"
        + f"mashmap 11 5 60\nframes 300\nmashmap 11 6 30\nframes 200\npoke32 {CMD} 7\n", ""),
    # Games 3.3 (docs/testing.md "Cell saga staging", the table's row): Goku alone, record 0 stands, fight 2's win queued
    # (the ring's scene is skipped, its work is poked in: Goku the story's lead for speaker 1 (flags 464-467 = slot + 1, 468 Gohan's Super Saiyan given), Gohan on teen row 2: Super Saiyan on B)
    f4=(begin(4, 325, "+191 +421 +193") + "poke8 FLAGS+0x3A 0x15\npoke8 0x0203F014 2\n" + warp(14, 3, 368, 440) + f"poke32 {ARG} 1\npoke32 {CMD} 15\nframes 30\n" + CELL_Q.format(q=23)
        + f"waitnz {SCENE} 900\n", ""),
    # Games 3.7-3.9: through 16's head for the real Super Saiyan 2 body, fight 7's win queued: the bomb, Goku's goodbye, Cell's return, Vegeta's charge
    f5=(HEAD + SCENE_DONE + CELL_Q.format(q=25) + f"waitnz {SCENE} 900\n", ""),
    # Games 3.10-3.12: on through fight 7's end (the Games' longest scene), fight 8's win queued: the beam struggle, the aftermath
    f6=(HEAD + SCENE_DONE + CELL_Q.format(q=25) + f"waitnz {SCENE} 900\n" + SCENE_DONE + CELL_Q.format(q=26) + f"waitnz {SCENE} 900\n", ""),
    # B.5 (staging_ch9_gen.py "rim"): Vegeta alone, the rim pressed through, the fight won: Broly's end, the planet
    f7=(begin(VEGETA, 7, "+400 +401 +378 +377") + warp(15, 3, 312, 460, 150) + f"waitnz {SCENE} 900\nstepz {SCENE} 150\nframes 30\npoke32 {CMD} 7\n", ""),
)
# --video (Ryan, 2026-11-25: one-player feature videos). F1: Hercule alone, a Champion 1 v 1 whose first opponent is Cell Jr. (TF 22;
# test commands 24, 21, 25 as tny_engine.txt), saved as the ring loads: the announcer, then the fight. Super Hercule (ability 18) is in
# his third slot and selected, with every move's bit (flags 0x78): before the game gave it to him, and a
# savestate is not a save, so hercule_lock does not take it back. (Earned in the game since 2026-12-07: --unlock.) B transforms; a hit interrupts it (the stock rule, Ryan: "Keep it
# interruptible"): after a punch combo's knock-back Cell Jr. leaves about 2.7 s free one time in two (measured, six combos).
# No "How many players?" on load (NOASK): it would come up in the fight.
VIDEO = dict(
    f1=("p2 off\nmaptest 13\nframes 300\npoke8 0x0203F000 5\nframes 10\n" + warp(15, 15, 168, 306)
        + f"poke32 {ARG} 0x1F\npoke32 {ARG2} 3\npoke32 {CMD} 24\nframes 10\n"
        + f"poke32 {ARG} 42\npoke32 {ARG2} 0x7E000016\npoke32 {CMD} 21\nframes 10\n"
        + "poke8 0x0203F0B2 18\npoke8 0x0203F0A1 2\npoke8 0x0203F0AC 0x78\npoke32 PARTY+8 0\n"
        + f"poke32 {ARG} 0x300\npoke32 {ARG2} 0xFFFF\npoke32 {CMD} 25\nframes 10\n", ""),
    # F2: the Super 13 summit (as --story's F9) played as Android 16, alone: test command 11 puts him in slot 7 (Rocket Punch, Afterimage
    # Rush, Big Bang, Ki Blast on L), then player 1 is that slot. A showcase, not the story's lineup: 16 is gone by the post-game.
    f2=(begin(HERCULE, 261, "+195 +191 +480 +381") + f"poke32 {CMD} 11\nframes 60\npoke8 0x0203F000 7\n" + SS2 + warp(15, 8, 336, 464), UP),
    # F3: the tournament's waiting room beside the director (as dropins_test.py's F6: every tier open, the grounds visited), with
    # the whole roster for the camera: test command 24 opens the tiers, ignores the fighters' story flags (everyone in the pool)
    # and unlocks every beat-to-unlock fighter and challenger without touching his save's record (TFORCE_UNLOCKED, tny_engine.c)
    # (the force first: while it is on the engine announces no new tiers, so the key opens without four pop-ups)
    f3=("p2 off\nmaptest 263\nframes 300\n" + f"poke32 {ARG} 0x1F\npoke32 {ARG2} 5\npoke32 {CMD} 24\nframes 10\n"
        + "flags +85 +127 +136 +146 +191 +301 +402 +421 +382 +441\n" + warp(15, 15, 168, 306), ""),   # just above the director (168, 328)
)
NOASK = {"f1"} if video else set()
# --review (Ryan, 2026-12-05: "load the game up with f key states for me to check them out"): the cutscene pass's open review items in
# story order (docs/making-of.md 2.4): F1 the clone duel's end (the yell, Big Bang or Final Flash), F2 Gingertown's end (the Solar
# Flare), F3 Perfect Cell (Vegeta's Final Flash), F4 Broly's entrance (Vegeta's knee), F5 16's head (the Super Saiyan 2 scream before
# the white), F6 "I give up" (Gohan's form at the start), F7 the beam struggle (Goku's spirit)
REVIEW = dict(f1=STORY["f1"], f2=STORY["f2"], f3=STATES["f6"], f4=STATES["f7"], f5=STATES["f8"], f6=STORY["f4"], f7=STORY["f6"])
if story:
    STATES = STORY
if review:
    STATES = REVIEW
if video:
    STATES = VIDEO


# --coop (Ryan, 2026-12-06: a friend over, two players on one PC, footage for the making-of video's co-op act): made with player
# 2 present (`p2 0`, Hercule in slot 5), so the twins are spawned in the state or spawn when the fight starts; saved in two-player
# mode (no question on load: player 2 is there while their controller sends input)
def begin2(p1, maptest=7, preset="", settle=200):
    return ("p2 0\n" + (f"preset {preset}\n" if preset else "") + f"maptest {maptest}\nframes {settle}\npoke8 0x0203F000 {p1}\n"
            + "poke8 0x0203FF84 5\n")


LEGEND = "+85 +127 +136 +146 +191 +301 +402 +421 +382"   # every tier open (dropins_test.py)
LEFT = "keys 0x20\nframes 120\nkeys 0\n"
COOP = dict(
    # the twin rule on common enemies: zone 2 area 7 (5 wolves, 3 snakes: 8 pairs), Gohan's forest lines pressed through
    f1=(begin2(GOHAN, 13) + warp(2, 7, 530, 116) + "key 1 6\nframes 60\n" * 12, LEFT),
    # Dr. Gero + Android 13 at the lab door's generator (always a pair; Hercule's "autographed photo" lines): walk left
    f2=("p2 0\nmaptest 13\nframes 300\npoke8 0x0203F000 1\npoke8 0x0203FF84 5\npoke8 FLAGS+11 4\n" + warp(8, 27, 524, 192), LEFT),
    # the mother dinosaur by the generator (the egg carry's replacement, dropins_test.py's F4, ch4_eggs.txt): walk up through the
    # north door into area 50, then to the first egg: her scene and the fight
    f3=("p2 0\nmaptest 13\nframes 300\npoke8 0x0203F000 1\npoke8 0x0203FF84 5\n" + warp(8, 44, 224, 90), UP),
    # 17 and 18 on the road (4.6's map): the road's intro as it fades in (Hercule leaves, player 2 is Vegeta), then the fight
    f4=("p2 0\nmaptest 13\nframes 300\npoke8 0x0203F000 1\npoke8 0x0203FF84 5\npoke8 FLAGS+11 0\n" + warp(8, 49, 200, 700, 0)
        + f"waitnz {SCENE} 900\n", ""),
    # Imperfect Cell in Gingertown (5.7), then the clearing: with two players "Two of you? Then two of me!", he splits
    f5=(begin2(PICCOLO, 7, "+129 +131 +132") + warp(10, 17, 280, 300, 100) + f"waitnz {SCENE} 900\n", ""),
    # Semi-Perfect Cell (7.4's map, in by area 15's pad): "Two Saiyans against me? Then I'll even the odds."
    f6=(begin2(VEGETA, 7, "+144", 100) + warp(12, 15, 344, 100, 0) + f"waitnz {SCENE} 900\n", ""),
    # Broly and Paragus (B.3): walk up into the rim's scene, then the fight
    f7=(begin2(VEGETA, 7, "+400 +401 +378 +377") + warp(15, 3, 320, 492), UP),
    # the tournament's waiting room, every tier open, a fresh record (the challengers still locked): the director for 2 v 2 or the Rumble
    f8=("p2 0\nmaptest 263\nframes 300\n" + f"flags {LEGEND} +441\npoke8 0x0203FF84 5\n" + warp(15, 15, 300, 200)
        + "key 1 6\nframes 150\n" * 8, ""),
)
if coop:
    STATES = COOP
    NOASK = set(COOP)
# --unlock (Ryan, 2026-12-06: "we can turn the unlock on and record it"; 2026-12-07: "hercule was supposed to unlock super sayain
# after the shenron wish scene"): Super Saiyan Hercule is earned at the end of the wish scene after Cell (ssj.c hercule_awaken,
# gen_postgame.py). Hercule alone on the Lookout below Dende, the post-game party, as postgame.txt starts.
# F1 below Dende: up and A, the whole wish scene, Hercule's grumble, "Hercule has learned Super Saiyan!"; F2 after it, back on the
# Lookout with it selected (B transforms).
WISH = begin(HERCULE, 261, "+195 +191") + SS2 + warp(9, 1, 760, 448, 200)
TALK = "key 0x40 12\nframes 30\nkey 1 6\n"
UNLOCK = dict(
    f1=(WISH, TALK),
    f2=(WISH + TALK + f"waitnz {SCENE} 900\n" + SCENE_DONE + f"stepz {SCENE} 150\nframes 120\n" + "poke8 0x0203F0A1 2\n", ""),
)
unlock = "--unlock" in sys.argv
if unlock:
    STATES = UNLOCK
# --extra (Ryan, 2026-12-07: the making-of's last one-player shots), F3 and F4 beside --unlock's F1 and F2: F3 West City, Gohan
# alone below the trigger (staging_ch2.txt "deal G"): walk up, Piccolo's talk, Hercule's mansion offer and the deal; F4 the
# tournament's waiting room above the director with the whole roster (--video's F3): talk to him, pick a mode, Krillin at select
EXTRA = dict(
    f3=(begin(GOHAN, 7, "+34 +43") + warp(4, 3, 280, 984), "key 0x40 4\n"),
    f4=VIDEO["f3"],
    # F5 the three-year skip (Ryan, 2026-12-07: "hercule gets ki blasts (which is new from the original)"): Goku's house (zone 2
    # area 1), as hercule_kit.txt reaches it (flag 66, Hercule's flags 0x4B: no Ki Blast yet), saved at the scene's first frame:
    # the stock skip, Gohan's and Piccolo's new moves, then "Hercule has learned the Ki Blast!"
    f5=(begin(GOHAN, 13) + "poke8 0x0203F0AC 0x4B\npoke8 0x0203F110 0x04\n" + fade_in(2, 1, 300, 500), ""),
    # F6 after it: Hercule alone in the wolf and snake forest (2/7) with the Ki Blast selected (his list's second, index 1): B fires
    f6=(begin(HERCULE, 13, "+66 +68") + warp(2, 7, 530, 116) + "poke8 0x0203F0A1 1\n", ""),
)
NOKI = {"f5"} if "--extra" in sys.argv else set()   # the Ki Blast is learned in the scene: the states' bit below left off
if "--extra" in sys.argv:
    STATES = EXTRA
# --broll (Ryan, 2026-12-11: the making-of editor's B-roll requests, filmed alone on the FILM_BOT=1 build, where player 2 is
# on autopilot (src/coop/filmbot.c); "lets not film as having a player as hercule anymore", "lets use krillin"). Krillin is
# slot 6. Two-player mode, no question on load, except F5 (one player, no question either).
KRILLIN, GOKU = 6, 4


def duo(p1, p2, maptest=13, preset="", settle=200):
    return ("p2 0\n" + (f"preset {preset}\n" if preset else "") + f"maptest {maptest}\nframes {settle}\npoke8 0x0203F000 {p1}\n"
            + f"poke8 0x0203FF84 {p2}\n")


CH_WAIT = "+143 +144 +148 +149 +151 +154 +157"   # the ten-day wait (dropins_test.py's chamber())


def chamber2(p1, p2, lights=0, spot=None):
    t = duo(p1, p2, 263, CH_WAIT) + "frames 30\n"
    if lights:
        t += f"poke8 FLAGS+0x3F {lights:#x}\n"
    t += warp(9, 3, 96, 160, 150) + "keys 0x40\nframes 20\nkeys 0\nkey 1 6\nframes 90\nkey 1 6\nwaitmap 15 18 600\nframes 260\n"
    if spot:
        t += warp(15, 18, *spot)
    return t


BROLL = dict(
    # 30: co-op fights in three new-looking areas (survey 2026-12-11: enemies at the map's spawn with two players)
    f1=(duo(KRILLIN, PICCOLO) + warp(3, 11, 320, 528), ""),       # Northern Wastelands, 14 enemies
    f2=(duo(VEGETA, KRILLIN) + warp(13, 3, 176, 464), ""),        # Snowy Highlands, 18 (the red bandits)
    f3=(duo(KRILLIN, GOKU) + warp(12, 2, 232, 296), ""),          # Tropical Islands, 24
    # 27: a doubled boss somewhere new: the Mushroom Cavern's dragon and its twin
    f4=(duo(TRUNKS, KRILLIN) + warp(4, 62, 184, 168), ""),
    # 31: one player somewhere new: Krillin alone on the Tropical Islands' south shore
    f5=(begin(KRILLIN, 13) + warp(12, 14, 40, 384), ""),
    # 4: the Time Chamber in two-player: F6 the open area at its start (the hub; EXIT for request 7), F7 at Frieza's ship (his
    # lever, the throne room: the boss with a partner), F8 six lights out at the portal (Mr. Popo)
    f6=(chamber2(KRILLIN, GOHAN), ""),
    f7=(chamber2(KRILLIN, VEGETA, 0x40, (1616, 600)), ""),
    f8=(chamber2(KRILLIN, PICCOLO, 0x40 | 0x3F, (1028, 440)), ""),
)
# --broll2 (2026-12-12): the tournament's B-roll, made and played on the FILM_BOT=1 DEBUG_MENU=1 build itself (pass it as both
# ROMs): the ring and its screens cannot be reloaded by a test warp, and one ROM needs no conversion. No Hercule as a player.
# Test commands (docs/ids.md): 24 force the pool (arg tiers, arg2 bits: 0 story flags ignored, 1 Tien's body for the art-less,
# 2 everyone unlocked and the record never written: no challenger after a win), 21 the next draw (arg2 0x7E000000 | fighter:
# the first opponent), 25 start (division | full << 4 | tier << 8; picks 0xFFFF = own characters), 22 op 0 the fight won,
# 23 the record (0 wipe, 1 set fighter arg2's unlock bit). 0x0203ECFC: nonzero while the screens between fights run.
TNY_ROOM = warp(15, 15, 168, 306)


def tcmd(c, a, b=0):
    return f"poke32 {ARG} {a:#x}\npoke32 {ARG2} {b:#x}\npoke32 {CMD} {c}\nframes 10\n"


def solo(p1, settle=300):
    return f"p2 off\nmaptest 13\nframes {settle}\npoke8 0x0203F000 {p1}\nframes 10\n"


TF_VEGITO, TF_MAJIN_VEGETA, TF_YAMCHA = 49, 30, 0
LOCKED = (45, 46, 47, 49)   # Janemba, Kid Buu, Gotenks, Vegito (tourney.h's order)
LEGEND_T, CHAMPION_T, ZF_T, ADEPT_T = 4, 3, 2, 1
WIN_NEXT = f"stepz 0x0203ECFC 80\n" + tcmd(22, 0)
BROLL2 = dict(
    # 9: the waiting room above the director with the whole roster (as --video's F3), one player: 1 v 1, rest the cursor on Vegito
    f1=(VIDEO["f3"][0], ""),
    # 9: a Legend 1 v 1 against Vegito, Krillin alone, saved as the ring loads (the announcer, then the fight)
    f2=(solo(KRILLIN) + TNY_ROOM + tcmd(24, 0x1F, 7) + tcmd(21, 42, 0x7E000000 | TF_VEGITO) + tcmd(25, LEGEND_T << 8, 0xFFFF), ""),
    # 9: the same against Majin Vegeta (he wore Vegito's body before the fix), Goku alone
    f3=(solo(GOKU) + TNY_ROOM + tcmd(24, 0x1F, 7) + tcmd(21, 43, 0x7E000000 | TF_MAJIN_VEGETA) + tcmd(25, LEGEND_T << 8, 0xFFFF), ""),
    # 25: a two-player Royal Rumble (2 v 2 v 2 every round), Z-Fighter: the board of three teams, then six fighters in the ring
    f4=(duo(KRILLIN, VEGETA) + TNY_ROOM + tcmd(24, 0x1F, 7) + tcmd(25, 2 | ZF_T << 8, 0xFFFF), ""),
    # 28: a Champion 2 v 2 (four teams), Krillin and Piccolo: the first round won, saved at the final's start with its win
    # queued, so the final ends as the key loads: the champion's screen
    f5=(duo(KRILLIN, PICCOLO) + TNY_ROOM + tcmd(24, 0x1F, 7) + tcmd(25, 1 | CHAMPION_T << 8, 0xFFFF) + WIN_NEXT
        + "stepz 0x0203ECFC 80\nframes 60\n" + f"poke32 {ARG} 0\npoke32 {CMD} 22\n", ""),
    # 28: a second banner, another team and tier: a Legend 2 v 2, Goku and Vegeta, as F5. (Not a 1 v 1: its other quarterfinals
    # play out on screen too, an NPC Hercule among them, and a key saved through them landed in one of those, 2026-12-12.)
    f6=(duo(GOKU, VEGETA) + TNY_ROOM + tcmd(24, 0x1F, 7) + tcmd(25, 1 | LEGEND_T << 8, 0xFFFF) + WIN_NEXT
        + "stepz 0x0203ECFC 80\nframes 60\n" + f"poke32 {ARG} 0\npoke32 {CMD} 22\n", ""),
    # 26: the unlock board in the courtyard, Gohan alone below it, most of the roster unlocked (Ryan, 2026-12-12: "we should
    # definitely have more fighters unlocked at the fighter menus. that would bring more discussion"): F7 all but Janemba, Kid
    # Buu, Gotenks and Vegito, F8 the same with Vegito unlocked (the count goes up by one); bits of fighters that are not
    # unlockable are set too and ignored by the board's count
    f7=(solo(GOHAN) + warp(15, 13, 64, 196) + tcmd(23, 0) + "".join(tcmd(23, 1, f) for f in range(TF_VEGITO) if f not in LOCKED), ""),
    f8=(solo(GOHAN) + warp(15, 13, 64, 196) + tcmd(23, 0) + "".join(tcmd(23, 1, f) for f in range(TF_VEGITO + 1) if f not in LOCKED[:3]), ""),
)
SOLO = set()
if "--broll2" in sys.argv:
    STATES = BROLL2
    coop = True
    SOLO = {"f1", "f2", "f3", "f7", "f8"}
    NOASK = set(BROLL2)
if "--broll" in sys.argv:
    STATES = BROLL
    coop = True
    SOLO = {"f5"}
    NOASK = set(BROLL)
keys =[k for k in STATES if only is None or k in only]

shutil.copy(menu, os.path.join(work, "menu.ss"))
text = ""
for i, n in enumerate(keys):
    text += ("load menu.ss\n" if i else "") + STATES[n][0] + f"shot dbg_{n}\nmap\npeek {SCENE} 1\nssave {W('d' + n + '.ss')}\n"
log = run("dbg", dbg, text, os.path.join(work, "menu.ss"))
print("\n".join(l for l in log.splitlines() if l.startswith("map ") or l.startswith("03001fdc")))
spots = [tuple(int(v) for v in re.match(r"map zone (\d+) area (\d+) var \d+ player (\d+),(\d+)", l).groups())
         for l in log.splitlines() if l.startswith("map zone")]
run("conv", play, "".join(f"load {W('d' + n + '.ss')}\nframes 1\nssave {W(n + '.ss')}\n" for n in keys))

PARTY_ADDR = 0x0203F000


def fill(name):
    log = run(name + "_read", play, f"load {W(name + '.ss')}\nframes 1\npeek PARTY 0x1F0\n")
    words = next(l for l in log.splitlines() if l.startswith("0203f000:")).split(":", 1)[1].split()
    data = b"".join(struct.pack("<I", int(w, 16)) for w in words)
    pokes = []
    for slot in range(9):
        o = 0xC + slot * 0x1C
        if not struct.unpack_from("<I", data, o + 20)[0] & 1:
            continue
        mhp, mep = struct.unpack_from("<H", data, o + 2)[0], struct.unpack_from("<H", data, o + 6)[0]
        pokes += [f"poke16 0x{PARTY_ADDR + o:08X} {mhp}", f"poke16 0x{PARTY_ADDR + o + 4:08X} {mep}"]
    # no frame run here: a state saved at a scene's first frame keeps it
    run(name + "_fill", play, f"load {W(name + '.ss')}\n" + "\n".join(pokes) + f"\nssave {W(name + '.ss')}\n")


def players_addr():
    for line in open(os.path.join(out, "coop.sym")):
        m = re.match(r"^([0-9a-f]{8}) \w players$", line)
        if m:
            return int(m.group(1), 16)
    sys.exit("no `players` in the play ROM's coop.sym")


PLAYERS = players_addr()
for n in keys:
    fill(n)
    if coop:
        # two-player mode, no question (players.c: magic, then mode 2); --broll's one-player keys mode 1
        mode = 1 if n in SOLO else 2
        run(n + "_two", play, f"load {W(n + '.ss')}\npoke32 0x{PLAYERS:08X} 0x91A7E250\npoke32 0x{PLAYERS + 4:08X} {mode}\nssave {W(n + '.ss')}\n")
    elif n not in NOASK:
        run(n + "_ask", play, f"load {W(n + '.ss')}\npoke32 0x{PLAYERS:08X} 0x91A7E250\npoke32 0x{PLAYERS + 4:08X} 0\nssave {W(n + '.ss')}\n")
if "--broll" in sys.argv:
    # the map loaded again on the play ROM before the save (2026-12-11): a two-player state made on the debug ROM kept objects
    # with the debug ROM's code addresses (player 2's panel and the like), and the first time the autopilot made player 2 act
    # the play ROM jumped to e55ec002 (film of F2, the snow). A test warp to the same spot respawns everything on the play ROM.
    for n, (z, a, x, y) in zip(keys, spots):
        run(n + "_rewarp", play, f"load {W(n + '.ss')}\n" + ("p2 off\n" if n in SOLO else "p2 0\n") + warp(z, a, x, y, 300)
            + f"p2 off\nssave {W(n + '.ss')}\n")
for n in keys:
    path = os.path.join(out, f"{BASE}.ss{n[1:]}")
    shutil.copy(os.path.join(work, n + ".ss"), path)
    # Map Test parties are past the three-year skip, which they did not play: Hercule's Ki Blast (dropins.py)
    data = bytearray(open(path, "rb").read())
    if n not in NOKI:
        data[0x21000 + 0x3F0AC] |= 0x10
    open(path, "wb").write(data)
print(f"wrote {BASE}.ss{'/'.join(k[1:] for k in keys)} in {out}")

if film:
    # as Ryan would: the question answered (A, then A on "One player."), his action, then A once a second; a shot every 60 frames
    fdir = os.path.join(out, "film")
    os.makedirs(fdir, exist_ok=True)
    SHOTS = dict(f1=120, f3=180, f5=300, f6=160) if story else dict(f1=220, f6=150)        # the longest scenes
    for n in keys:
        t = f"load {wsl(os.path.join(out, f'{BASE}.ss{n[1:]}'))}\np2 off\nframes 2\nmap\n"
        act = STATES[n][1]
        if act:
            t += "frames 100\nshot " + n + "_q\nkey 1 6\nframes 80\nkey 1 6\nframes 60\n" + act
        for i in range(SHOTS.get(n, 120)):
            t += f"shot {n}_{i:03d}\n" + ("map\n" if i % 8 == 0 else "") + f"peek {SCENE} 1\nkey 1 6\nframes 50\n"
        t += f"map\npeek {SCENE} 1\nents\n"
        log = run("film_" + n, play, t, cols="8")
        shutil.copy(os.path.join(work, f"film_{n}.png"), os.path.join(fdir, n + ".png"))
        vts = re.findall(r" vt ([0-9a-f]{8}) ", log)
        bad = [v for v in vts if not re.fullmatch(r"080[0-9a-f]{5}|0203[0-9a-f]{4}", v)]
        maps = [l for l in log.splitlines() if l.startswith("map ")]
        scene = [l.split()[-1] for l in log.splitlines() if l.startswith("03001fdc:")]
        open(os.path.join(fdir, n + ".log"), "w").write(log)
        print(f"{n}: {maps[0]} .. {maps[-1]}; scene word {''.join('1' if s != '00000000' else '0' for s in scene)}; "
              f"{len(vts)} entities, {len(bad)} with a bad vtable")
