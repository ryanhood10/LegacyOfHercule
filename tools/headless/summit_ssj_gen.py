r"""Generate tools/headless/summit_ssj.txt: Super 13's summit fight won by a Super Saiyan whose ki runs out in the end scene
(docs/testing.md "Super Saiyan ki out in a scene"; the "screen stuck after the win" report, docs/log.md 2026-12-07).

For each Super Saiyan as player 1 (Gohan 0, Vegeta 2, Trunks 3, Goku 4, Hercule 5 with flag 480), alone and with player 2
(Hercule transformed too, or Piccolo when player 1 is Hercule): transform on the summit before the fight's scene, walk into
the scene, the fight starts, EP := N, the boss win queued; the end scene runs out the ki at some point of it (N EP = 20 N
frames). Then: the scene over, player 1 untransformed, his state back to idle, and he walks (Right for 40 frames: x grows).
    python -I tools/headless/summit_ssj_gen.py         (from the repo root; rewrites tools/headless/summit_ssj.txt)
    python tools/headless/st_expect.py tools/headless/summit_ssj.txt build/<dir>/log2-coop.gba build/<dir>/hl/menu.ss --out build/<dir>/hl --cols 6"""

ENTRY = lambda s: 0x0203F00C + 0x1C * s
NAMES = {0: "Gohan", 2: "Vegeta", 3: "Trunks", 4: "Goku", 5: "Hercule"}
BASE_ROW = {0: 0x02, 2: 0x08, 3: 0x0C, 4: 0x13, 5: 0x15}   # base rows: the Map Test party's, Gohan on the teen row 2 (his Super Saiyan row 5, as after the Time Chamber)
EPS = (1, 6, 7, 8, 9, 10, 11, 12)   # 20 frames an EP outside scenes (none drain in one): the scene starts 160-200 frames after the win

out = [l for l in __doc__.splitlines() if l.strip()]
out = ["# " + l for l in out]

def transform(slot, who):
    e = ENTRY(slot)
    lines = []
    if slot == 5:
        lines.append(f"poke8 0x{e + 0x1A:08X} 18")
    lines += [f"poke8 0x{e + 9:08X} 2", f"poke16 0x{e + 4:08X} 200", "poke32 PARTY+8 0", "poke32 0x0300208C 1"]
    if who == 1:
        lines += ["key 2 4"]
    else:
        lines += ["p2 2", "frames 4", "p2 0"]
    lines += ["frames 220"]
    return lines

for slot in (0, 2, 3, 4, 5):
    for two in (False, True):
        for ep in EPS:
            e = ENTRY(slot)
            tag = f"{NAMES[slot]} {'with player 2' if two else 'alone'}, {ep} EP at the win"
            out.append(f"echo === {tag}")
            out += ["load menu.ss", "p2 0" if two else "p2 off", "preset +195 +191 +480 +381", "maptest 261", "frames 200",
                    f"poke8 PARTY {slot}"] + ([f"poke8 0x{e + 8:08X} 2"] if slot == 0 else []) + ["frames 10",
                    "poke32 0x0203FD0C 0x080F", "poke32 0x0203FD54 0x01D00150", "poke32 0x0203FD08 5", "frames 240"]
            out += transform(slot, 1)
            if two and slot != 5:
                out += transform(5, 2)
            out += [f"echo EXPECT 0{e + 8:07x}: (?!{BASE_ROW[slot]:02x})", f"peek8 0x{e + 8:08X}"]
            out += ["poke32 0x0203FD0C 0x080F", "poke32 0x0203FD54 0x01AE0150", "poke32 0x0203FD08 5", "frames 200",
                    "mash 4 100", "frames 60", "stepz 0x03001FDC 120", "frames 30",
                    f"poke16 0x{e + 4:08X} {ep}"]
            if two and slot != 5:
                out.append(f"poke16 0x{ENTRY(5) + 4:08X} {ep}")
            out += ["poke32 0x0203F9B0 0xCE11CA3E", "poke8 0x0203F9B5 146", "poke8 0x0203F9B6 0", "stepz 0x0203F9B5 60",
                    "frames 200", "stepz 0x03001FDC 150", "frames 120",
                    "echo --- the scene over, player 1 turned back, his state idle (0x03001F64)",
                    "echo EXPECT 03001fdc: 00", "peek8 0x03001FDC",
                    f"echo EXPECT 0{e + 8:07x}: {BASE_ROW[slot]:02x}", f"peek8 0x{e + 8:08X}",
                    "findent PL 0x08025604",
                    "echo EXPECT \\w+: 03001f64", "peek PL+0x18"]
            if two:
                out += ["deref P2 0x0203FF08", "echo EXPECT \\w+: (?!00000000)", "peek 0x0203FF08",
                        "echo EXPECT \\w+: 03001f64", "peek P2+0x18"]
                if slot != 5:
                    out += [f"echo EXPECT 0{ENTRY(5) + 8:07x}: 15", f"peek8 0x{ENTRY(5) + 8:08X}"]
            # player 1 walks: stood at x 280 (0x11800), Right for 40 frames: at least x 288 (1.25 px a frame: about 330)
            out += ["poke32 PL+0x158 0x11800", "poke32 PL+0x15C 0x1B800", "frames 10", "keys 0x10", "frames 40", "keys 0",
                    "frames 10", "map", "echo EXPECT \\w+: 0001[2-9a-f][0-9a-f]{3}", "peek PL+0x158",
                    f"shot ss_{slot}{'b' if two else 'a'}_{ep}"]
open("tools/headless/summit_ssj.txt", "w", newline="\n").write("\n".join(out) + "\n")
print(len(out), "lines")
