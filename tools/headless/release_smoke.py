r"""The release's smoke test (docs/testing.md "Release smoke"; docs/release.md): the BPS patch, then the patched ROM
played as a player gets it, from power-on with no savestate.
usage: python -I tools/headless/release_smoke.py PLAY_ROM BASE_ROM --out DIR
  PLAY_ROM  a release build (`make BUILD=build/<dir>/play`, no DEBUG_MENU, no FILM_BOT); its coop.sym is read
  BASE_ROM  the stock Legacy of Goku II (roms/log2.gba)
1. `tools/bps.py create` BASE -> PLAY into DIR/release.bps, `apply` it to BASE into DIR/patched.gba; the SHA-1 must be
   PLAY's. Everything below runs on the patched ROM.
2. One player: a new game in slot 1 of an empty cartridge (`cartrw DIR/smoke_1p.sav`), the opening's captions, the
   difficulty question answered Hard (B, B: flag 461), "How many players?" answered 1 Player once Trunks can move, a
   test warp onto the town's save pad (zone 2 area 1), the pad's menu saves; power off and on (`reset`), Select Game,
   slot 1, 1 Player: the town, Trunks player 1, Hard kept, one player.
3. Two players (`p2 0`, a second pad): the same with Easy (B, A: flag 460) and 2 Players: player 2's entity on
   g_p2_vtable before the save and again after the power cycle's load.
4. L+R held from power-on for 700 frames, then a new game: the players question comes (no controller mode); L+R+Select
   held: the CPU sits in controller_main (the mode is still there, on its new keys).
Prints "FAIL ..." lines and exits 1 on any failure (regfull.sh greps FAIL). DIR keeps the patch, the patched ROM, the
two .sav files (the game's own saves) and the shots. About 4 minutes."""
import hashlib
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]
out = "build/release_smoke"
if "--out" in args:
    i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
play, base = (os.path.abspath(a) for a in args[:2])
out = os.path.abspath(out)
os.makedirs(out, exist_ok=True)
fails = 0


def fail(msg):
    global fails
    fails += 1
    print("FAIL " + msg)


def wsl(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/" + p[0].lower() + p[2:]


def sha1(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()


# 1. the patch
bps = os.path.join(out, "release.bps")
patched = os.path.join(out, "patched.gba")
for cmd in (["create", base, play, bps], ["apply", base, bps, patched]):
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "bps.py"), *cmd], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode:
        fail(f"bps.py {cmd[0]}: exit {r.returncode} {r.stderr.strip()[-300:]}")
        sys.exit(1)
print(f"== patch {os.path.getsize(bps)} bytes; patched SHA-1 {sha1(patched)}, built {sha1(play)}")
if sha1(patched) != sha1(play):
    fail("the patched ROM is not the built ROM")
shutil.copyfile(os.path.join(os.path.dirname(play), "coop.sym"), os.path.join(out, "coop.sym"))
syms = {}
for ln in open(os.path.join(out, "coop.sym")):
    p = ln.split()
    if len(p) >= 3 and re.fullmatch(r"[0-9a-f]{8}", p[0]):
        syms[p[-1]] = int(p[0], 16)

WARP_PAD = "poke32 0x0203FD0C 0x0102\npoke32 0x0203FD54 0x0100021C\npoke32 0x0203FD08 5\n"
BOOT_NEW = "frames 1500\nkey 8 6\nframes 200\nkey 1 6\nframes 300\nkey 1 6\nframes 600\n"   # power-on, title, Select Game, slot 1
# the opening's caption cards and the training's first lines: 14 A presses 100 frames apart bring the difficulty question
DIFF_Q = "frames 96\nkey 1 4\n" * 14 + "frames 96\nshot {p}_01_difficulty\n"
SAVE_AT_PAD = WARP_PAD + """frames 200
shot {p}_03_pad
mash 6 50
frames 60
key 1 4
frames 80
key 1 4
frames 80
key 1 4
frames 80
key 1 4
frames 300
shot {p}_04_saved
"""
LOAD = """reset
{p2}frames 1500
key 8 6
frames 200
key 1 6
frames 300
shot {p}_05_select
key 1 6
frames 300
stepnz 0x0203FA49 20
frames 60
key {ans} 6
frames 100
key 1 6
frames 300
shot {p}_06_loaded
"""


def scenario(name, p2, diff_keys, diff_re, ans, mode):
    """A new game, the questions, a save at the pad, a power cycle and the load."""
    sav = os.path.join(out, f"smoke_{name}.sav")
    if os.path.exists(sav):
        os.remove(sav)
    p2line = "p2 0\n" if p2 else "p2 off\n"
    s = f"cartrw {wsl(sav)}\n" + p2line + BOOT_NEW + DIFF_Q.format(p=name)
    s += "".join(f"key {k} 6\nframes 90\n" for k in diff_keys) + f"shot {name}_02_answered\n"
    s += f"echo == the difficulty (FLAGS+57: 460 Easy bit 4, 461 Hard bit 5)\necho EXPECT 0203f141: {diff_re}\npeek8 FLAGS+57 1\n"
    s += f"stepnz 0x0203FA49 40\nfind PS 0x91A7E250\nframes 60\nkey {ans} 6\nframes 120\nkey 1 6\nframes 120\n"
    s += f"echo == the players question answered: mode {mode}\necho EXPECT \\w+: 91a7e250 00\\w{{2}}000{mode}\npeek PS 2\n"
    s += "echo EXPECT map zone 1 area 1\nmap\n"
    if p2:
        s += "echo == player 2's entity on g_p2_vtable\nderef P2 0x0203FF08\necho EXPECT \\w+: {g_p2_vtable}\npeek P2\n"
    s += SAVE_AT_PAD.format(p=name)
    s += "echo EXPECT map zone 2 area 1\nmap\n"
    s += LOAD.format(p=name, p2=p2line, ans=ans)
    s += "echo == after the power cycle and the load\necho EXPECT map zone 2 area 1\nmap\n"
    s += "echo EXPECT 0203f000: 03\npeek8 PARTY 1\n"
    s += f"echo EXPECT 0203f141: {diff_re}\npeek8 FLAGS+57 1\n"
    s += f"find PS 0x91A7E250\necho EXPECT \\w+: 91a7e250 00\\w{{2}}000{mode}\npeek PS 2\n"
    if p2:
        s += "echo EXPECT 0203ff08: 020\\w{5}\npeek 0x0203FF08 1\n"
        s += "deref P2 0x0203FF08\necho EXPECT \\w+: {g_p2_vtable}\npeek P2\n"
    s += f"frames 600\necho EXPECT map zone 2 area 1\nmap\nshot {name}_07_later\n"
    return s


def run_expect(name, text):
    path = os.path.join(out, name + ".txt")
    open(path, "w", newline="\n").write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, "st_expect.py"), path, patched, "--out", out, "--cols", "4"],
                       capture_output=True, text=True)
    print(f"## {name}")
    for ln in r.stdout.splitlines():
        if not ln.startswith("shot "):
            print(ln)
    if r.returncode:
        fail(f"{name}: st_expect exit {r.returncode}")
    return r.stdout


# 2 and 3: Hard has bit 5 and not bit 4 (high nibble 2, 6, a, e); Easy bit 4 and not bit 5 (1, 5, 9, d)
run_expect("smoke_1p", scenario("1p", False, (2, 2), "[26ae][0-9a-f]", 1, 1))
run_expect("smoke_2p", scenario("2p", True, (2, 1), "[159d][0-9a-f]", 2, 2))
for name in ("1p", "2p"):
    sav = os.path.join(out, f"smoke_{name}.sav")
    if not os.path.exists(sav) or os.path.getsize(sav) != 8192:
        fail(f"smoke_{name}.sav: not an 8 KiB EEPROM file")

# 4. the shoulders at power-on
lr = """p2 off
keys 0x300
frames 700
keys 0
echo == L+R held 700 frames from power-on, then a new game: the players question comes
""" + BOOT_NEW + "echo EXPECT stepnz 0203fa49: set\nstepnz 0x0203FA49 60\nshot lr_01_question\n"
run_expect("smoke_lr", lr)
nxt = min((a for a in syms.values() if a > syms["controller_main"]), default=syms["controller_main"] + 0x400)
path = os.path.join(out, "smoke_lrs.txt")
open(path, "w", newline="\n").write("p2 off\nkeys 0x304\nframes 700\nkeys 0\nframes 300\nregs\nshot lrs_01_controller\n")
r = subprocess.run([sys.executable, os.path.join(HERE, "st_test.py"), path, patched, "--out", out], capture_output=True, text=True)
m = re.search(r"r15=([0-9a-f]{8})", r.stdout)
pc = int(m.group(1), 16) if m else 0
print(f"## smoke_lrs\nL+R+Select at power-on: pc {pc:08x}, controller_main {syms['controller_main']:08x}..{nxt:08x}")
if not syms["controller_main"] <= pc < nxt + 8:
    fail("L+R+Select did not enter controller mode")
else:
    print("ok controller mode on L+R+Select")
print(f"== release_smoke: {fails} failed")
sys.exit(1 if fails else 0)
