r"""The ten-day wait's errands in every order (docs/testing.md "Workshop order", docs/log.md 2026-12-21): Cell's TV broadcast
(zone 6 area 16, flag 157), Bulma's Scouter talk in Dr. Briefs' workshop (zone 6 area 5, flag 156; with 157 seen it runs the stock
"Meanwhile..." scene: Goku joins as player 1, warp to the Lookout) and the Gero chapter's workshop scene (flag 420). Whatever the order,
and with or without a Scouter item in hand, the chapter must start only after Bulma's talk, so Goku never joins in the middle of it.
usage: python -I tools/headless/ws_order.py ROM CHAIN_SAV_07 --out DIR
  CHAIN_SAV_07: the story chain's save after Perfect Cell (chain.py's chain_1p_07_ch7_cell.sav). Self-checking: FAIL lines."""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chain as C   # noqa: E402

F = C.FLAGS
B152, B416 = F + 152 // 8, F + 416 // 8      # 156 bit 4, 157 bit 5, 158 bit 6; 420 bit 4
ITEMS = 0x0203F17F                            # the item counters (PartyState +0x12B, 9 slots)


def flags_are(s, tag, b156, b158, b420, p1):
    s.out(f"echo == {tag}")
    s.flag(156, b156)
    s.flag(158, b158)
    s.flag(420, b420)
    s.p1_is(p1)


def tv(s):
    s.warp(6, 16, 200, 170, 150)
    s.out("keys 0x80", "frames 40", "keys 0")
    s.end_scene()


def shop(s):
    s.warp(6, 5, 200, 250, 150)
    s.out("mash 1 80", "mash 4 90", "mash 8 90", "mash 9 90", "frames 300")
    s.end_scene()


def bulma(s):
    s.warp(6, 5, 384, 168, 150)
    s.out("key 0x40 12", "frames 20", "key 1 6", "frames 30", "key 1 6", "frames 60", "mash 12 90", "frames 200")
    s.end_scene()
    s.out("frames 200")


def case_tv_first(s):                         # the journal's order: the broadcast is listed above Bulma's talk
    tv(s)
    shop(s)
    flags_are(s, "the workshop before Bulma's talk: nothing yet", False, False, False, C.TRUNKS)
    bulma(s)
    flags_are(s, "Bulma's talk: the Scouter, Goku joins", True, True, False, C.GOKU)
    s.on_map(9, 1)
    shop(s)
    flags_are(s, "the workshop: the chapter (alone, 16 is player 1)", True, True, True, C.A16)


def case_bulma_first(s):
    bulma(s)
    flags_are(s, "Bulma's talk first: the Scouter only", True, False, False, C.TRUNKS)
    tv(s)
    flags_are(s, "the broadcast: Goku joins", True, True, False, C.GOKU)
    shop(s)
    flags_are(s, "the workshop: the chapter", True, True, True, C.A16)


CASES = [("tv_first_item", 23, case_tv_first), ("tv_first_none", 0, case_tv_first), ("bulma_first", 23, case_bulma_first)]


def main():
    args = sys.argv[1:]
    out = args[args.index("--out") + 1] if "--out" in args else "build/ws_order"
    rom, base = args[0], args[1]
    os.makedirs(out, exist_ok=True)
    bad = 0
    for name, item, fn in CASES:
        sav = os.path.join(out, f"ws_{name}.sav")
        shutil.copyfile(base, sav)
        s = C.S("1p")
        s.out(f"cartrw {C.wsl(sav)}", "p2 off")
        C.boot_load(s)
        s.out("flags +154 +155 -156 -157 -158 -420")      # the receptionist and the memory scene (stock errands)
        s.out(f"poke8 {ITEMS + 22:#x} 0", f"poke8 {ITEMS + 23:#x} {1 if item == 23 else 0}", f"poke8 {ITEMS + 24:#x} 0")
        fn(s)
        s.out("echo ALIVE")
        path = os.path.join(out, f"ws_{name}.txt")
        open(path, "w", newline="\n").write("\n".join(s.L) + "\n")
        r = subprocess.run([sys.executable, os.path.join(HERE, "st_expect.py"), path, rom, "--out", out, "--cols", "6"],
                           capture_output=True, text=True)
        log = r.stdout + r.stderr
        open(os.path.join(out, f"ws_{name}.log"), "w").write(log)
        fails = [l for l in log.splitlines() if l.startswith("FAIL") or "TIMEOUT" in l or "CRASH" in l]
        summ = next((l for l in log.splitlines() if l.startswith("== expect")), "== expect: no summary")
        print(f"## ws_order {name}: {summ[3:]}")
        for l in fails:
            print("  " + l)
        if r.returncode or fails or "ALIVE" not in log:
            print(f"FAIL ws_order {name}")
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main())
