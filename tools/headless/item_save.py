"""Old saves whose story flags the capsules damaged (up to v1.0.3: docs/party-8-slots.md "The use step"), loaded for real:
  python tools/headless/item_save.py ROM SAVE.sav --out DIR
From a COPY of SAVE.sav (any 9-slot save past flag 57 and 60, slot 0) it makes two: one with the damage (a zero byte lowered by
one: eight flags set), one whose flags a player could really have, both with capsules in the bag. After Continue the first must be
repaired and the second untouched (src/coop/mapvisit.c repair_item_flags). Prints FAIL on a miss, exit 1."""
import os
import re
import subprocess
import sys
import zlib
from chamber_save import BLOCK, unswap

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS, COUNTERS = 0x108, 0x17F
LO, N = 0x25, 9                        # the flag bytes 296-367


def make(save, path, counts, flags):
    d = bytearray(unswap(open(save, "rb").read()))
    b = d[0x10:0x10 + BLOCK]
    for f in (57, 60):
        if not b[FLAGS + (f >> 3)] >> (f & 7) & 1:
            sys.exit(f"FAIL item_save: flag {f} is not set in {save}: take a later save")
    for i in counts:
        b[COUNTERS + i] = 2
    b[FLAGS + LO:FLAGS + LO + N] = bytes(flags)
    d[0x10:0x10 + BLOCK] = b
    d[0x10 + BLOCK:0x14 + BLOCK] = zlib.adler32(bytes(b)).to_bytes(4, "little")
    open(path, "wb").write(unswap(bytes(d)))


def main():
    a = sys.argv[1:]
    out = os.path.abspath(a[a.index("--out") + 1])
    rom, save = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    #        296-303 304-311 312-319 ... 352-359, 360-367
    cases = {
        "damaged": ((2, 3, 4, 8, 10), [0xFF, 0xFE, 0xFF, 0, 0, 0, 0xFD, 0, 0x02], [0, 0, 0, 0, 0, 0, 0, 0, 0x05]),
        "wrapped_far": ((2,), [0xF9, 0, 0, 0, 0, 0, 0, 0, 0x05], [0, 0, 0, 0, 0, 0, 0, 0, 0x05]),
        "sound": ((2, 3, 10), [0xEB, 0x07, 0, 0, 0, 0, 0, 0, 0xFD], [0xEB, 0x07, 0, 0, 0, 0, 0, 0, 0xFD]),
        "never_used": ((), [0xFF, 0xFF, 0, 0, 0, 0, 0, 0, 0x02], [0xFF, 0xFF, 0, 0, 0, 0, 0, 0, 0x02]),
    }
    bad = 0
    for name, (counts, flags, want) in cases.items():
        p = os.path.join(out, f"item_{name}.sav")
        make(save, p, counts, flags)
        wsl = "/mnt/" + p[0].lower() + p[2:].replace("\\", "/")
        s = os.path.join(out, f"item_{name}.txt")
        open(s, "w", newline="\n").write(f"""p2 off
cart {wsl}
frames 900
key 8 6
frames 120
key 1 6
frames 300
key 1 6
frames 300
key 1 6
frames 300
echo loaded
map
peek8 FLAGS+{LO:#x} {N}
""")
        r = subprocess.run([sys.executable, os.path.join(HERE, "st_test.py"), s, rom, "--out", out], capture_output=True, text=True).stdout
        tail = r[r.rfind("loaded"):]
        m = re.search(r"^[0-9a-f]{8}: ((?:[0-9a-f]{2} ?){%d})\s*$" % N, tail, re.M)
        got = [int(x, 16) for x in m[1].split()] if m else None
        ok = got == want and "zone" in tail
        bad |= not ok
        print(f"{'ok' if ok else 'FAIL'} item_save {name}: {' '.join('%02x' % x for x in got or [])} | wanted {' '.join('%02x' % x for x in want)}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
