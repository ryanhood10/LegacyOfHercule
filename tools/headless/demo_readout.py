r"""One headless test with its output in plain words, for the making-of's screen recording (B-roll request 13, 2026-12-11):
the game runs with no window, the test presses buttons, reads the game's memory once a second (where player 1 is, the boss's
HP, whether a scene runs) and saves a screenshot each time. Nothing private is printed (no paths beyond the out folder's name).

usage: python -I tools/headless/demo_readout.py DEBUG_ROM MENU_SS OUTDIR
  DEBUG_ROM  a DEBUG_MENU=1 build, MENU_SS its debug-menu state (mkmenu.txt); OUTDIR gets shot_NN.png, one per reading
The fight: Trunks and Krillin in the Mushroom Cavern (zone 4 area 62) against the dragon and its twin. Player 1 walks down to
them; player 2 is on the FILM_BOT=1 autopilot when the ROM has it (src/coop/filmbot.c), player 1 stands and punches.
"""
import os, re, subprocess, sys, time

here = os.path.dirname(os.path.abspath(__file__))
rom, menu, out = (os.path.abspath(a) for a in sys.argv[1:4])
os.makedirs(out, exist_ok=True)
CMD, ARG, ARG2 = "0x0203FD08", "0x0203FD0C", "0x0203FD54"
READS = 16
t = ("p2 0\nmaptest 13\nframes 200\npoke8 0x0203F000 3\npoke8 0x0203FF84 6\n"
     f"poke32 {ARG} {4 | 62 << 8:#x}\npoke32 {ARG2} {184 | 168 << 16:#x}\npoke32 {CMD} 5\nframes 120\n")
for i in range(READS):
    t += (f"echo READ {i}\nmap\npeek 0x03001FDC 1\nfindent B 0x0203FB04\npeek B+0x188 4\nshot shot_{i:02d}\n"
          + "key 1 6\nframes 54\n")
script = os.path.join(out, "demo.txt")
open(script, "w", newline="\n").write(t)

print("Running the game with no window: Trunks and Krillin against the cave dragon and its twin.\n")
proc = subprocess.Popen([sys.executable, os.path.join(here, "st_test.py"), script, rom, menu, "--out", out, "--cols", "7"],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
cur = {}
for line in proc.stdout:
    line = line.rstrip()
    if line.startswith("READ "):
        cur = {"n": int(line.split()[1])}
    elif line.startswith("STEP "):
        print("  >> " + line[5:])
    elif line.startswith("map zone") and cur:
        m = re.match(r"map zone (\d+) area (\d+) var \d+ player (\d+),(\d+) \(frame (\d+)\)", line)
        if m:
            z, a, x, y, f = m.groups()
            cur.update(map=f"{z}/{a}", pos=f"({x}, {y})", frame=int(f))
    elif line.startswith("03001fdc:"):
        if cur is not None: cur["scene"] = "running" if int(line.split()[1], 16) & 0xFF else "none"
    elif line.startswith("findent B =") and cur is not None:
        cur["none"] = line.split()[-1] == "00000000"      # no enemy left on the map
    elif cur is not None and "scene" in cur and re.match(r"^[0-9a-f]{8}:( [0-9a-f]{8})+$", line):
        hp = 0 if cur.get("none") else int(line.split()[1], 16)
        hp = hp - (1 << 32) if hp >> 31 else hp
        print(f"second {cur['n']:2d}   frame {cur['frame']:5d}   map {cur['map']:6s} player 1 at {cur['pos']:11s} "
              f"dragon HP {max(hp, 0):5d}   scene: {cur['scene']:7s}   saved shot_{cur['n']:02d}.png", flush=True)
        cur = None
    elif "CRASH" in line or "FAILED" in line:
        print(line)
proc.wait()
print(f"\nDone: {READS} readings, {READS} screenshots in {os.path.basename(out)}{os.sep}")
