"""Package a public release (docs/release.md): the BPS patch, the player manual, the two-player helpers, checksums.

    python -I tools/release.py PLAY_ROM VERSION [--base roms/log2.gba] [--out build/release]

PLAY_ROM is a release build (`make BUILD=build/<dir>`: no DEBUG_MENU, FILM_BOT or *_TEST flags). Writes
OUT/legacy-of-hercule-VERSION/ and OUT/legacy-of-hercule-VERSION.zip holding:
    legacy-of-hercule-VERSION.bps   the patch (tools/bps.py; applied back to the base and compared before it is kept)
    README.md, CHANGELOG.md         release/ (the player manual and what is new)
    two-player/p2_input.lua         the mGBA script (Tools > Scripting > File > Load script)
    two-player/p2_keys.py           player 2 on Windows (keyboard or controller)
    two-player/p2_pad.py            player 2 on macOS / Linux / Windows (controllers, pygame)
    two-player/Player2-Windows.bat, Player2-Mac.command
    CHECKSUMS.txt                   the base ROM and the patched ROM: size, CRC32, SHA-1
Never puts a ROM in the folder or the zip (checked at the end).
"""
import argparse
import hashlib
import os
import shutil
import sys
import zipfile
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bps  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_CRC = 0x204142E1          # docs/roms.md: Dragon Ball Z - The Legacy of Goku II (USA)
BASE_NAME = "Dragon Ball Z - The Legacy of Goku II (USA)"

BAT = r"""@echo off
title Player 2 - leave this window open while you play
cd /d "%~dp0"
echo First, in mGBA: Tools ^> Scripting..., File ^> Load script, pick p2_input.lua (this folder).
echo.
echo Player 2 controller: the first controller to press a button becomes player 2's.
echo Player 2 keyboard:   I J K L move, O = A, U = B, [ ] = L R, N = Select, M = Start
echo.
where py >nul 2>nul && (py -3 -u p2_keys.py %*) || (python -u p2_keys.py %*)
pause
"""

COMMAND = """#!/bin/bash
# Player 2 on a Mac. In Terminal: type "bash " (with a space), drag this file onto the window, press Return.
# (macOS usually blocks a double-click on a downloaded script.) Leave the window open while you play.
cd "$(dirname "$0")" || exit 1
echo "First, in mGBA: Tools > Scripting..., File > Load script, pick p2_input.lua (this folder)."
# A half-finished install can still "import pygame", so check the part we use. Homebrew's Python refuses pip
# installs, so the Mac's own Python is the second choice.
works() { "$1" -c "from pygame._sdl2 import controller" >/dev/null 2>&1; }
PY=""
for p in python3 /usr/bin/python3; do
  if works "$p"; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  for p in python3 /usr/bin/python3; do
    echo "Installing pygame (it reads the controller) with $p ..."
    "$p" -m pip install --user --force-reinstall --only-binary :all: pygame
    if works "$p"; then PY="$p"; break; fi
    [ "$p" = python3 ] && echo "That didn't work. Trying the Mac's own Python ..."
  done
fi
if [ -z "$PY" ]; then
  echo "pygame did not install. Read the message above (a full disk? no Python 3?), then run this again."
  exit 1
fi
"$PY" -u p2_pad.py "$@"
"""


def sums(data):
    return "%d bytes, CRC32 %08x, SHA-1 %s" % (len(data), zlib.crc32(data), hashlib.sha1(data).hexdigest())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("version")
    ap.add_argument("--base", default=os.path.join(ROOT, "roms", "log2.gba"))
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "release"))
    a = ap.parse_args()

    base, rom = open(a.base, "rb").read(), open(a.rom, "rb").read()
    if zlib.crc32(base) != BASE_CRC:
        raise SystemExit("the base ROM is not %s (CRC32 %08x)" % (BASE_NAME, BASE_CRC))
    name = "legacy-of-hercule-" + a.version
    folder = os.path.join(a.out, name)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(os.path.join(folder, "two-player"))

    patch = bps.create(base, rom)
    if bps.apply(base, patch) != rom:
        raise SystemExit("the patch does not rebuild the ROM")
    open(os.path.join(folder, name + ".bps"), "wb").write(patch)

    for src, dst in (("release/README.md", "README.md"), ("release/CHANGELOG.md", "CHANGELOG.md"),
                     ("tools/mgba/p2_input.lua", "two-player/p2_input.lua"), ("tools/p2_keys.py", "two-player/p2_keys.py"),
                     ("tools/p2_pad.py", "two-player/p2_pad.py")):
        p = os.path.join(ROOT, src)
        if not os.path.exists(p):
            raise SystemExit("missing " + src)
        shutil.copyfile(p, os.path.join(folder, dst))
    with open(os.path.join(folder, "two-player", "Player2-Windows.bat"), "w", newline="\r\n") as f:
        f.write(BAT)
    with open(os.path.join(folder, "two-player", "Player2-Mac.command"), "w", newline="\n") as f:
        f.write(COMMAND)
    with open(os.path.join(folder, "CHECKSUMS.txt"), "w", newline="\n") as f:
        f.write("The Legacy of Hercule %s\n\n" % a.version)
        f.write("Base ROM (yours, not included): %s\n  %s\n\n" % (BASE_NAME, sums(base)))
        f.write("After patching:\n  %s\n\n" % sums(rom))
        f.write("%s.bps\n  %s\n" % (name, sums(patch)))

    zpath = os.path.join(a.out, name + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, _, files in os.walk(folder):
            for fn in sorted(files):
                full = os.path.join(dp, fn)
                info = zipfile.ZipInfo.from_file(full, os.path.join(name, os.path.relpath(full, folder)))
                info.create_system = 3                            # Unix, or macOS ignores the mode bits below
                info.external_attr = (0o100755 if fn.endswith(".command") else 0o100644) << 16
                with open(full, "rb") as fh:
                    z.writestr(info, fh.read(), zipfile.ZIP_DEFLATED)
    # nothing ROM-like went in
    with zipfile.ZipFile(zpath) as z:
        bad = [n for n in z.namelist() if n.lower().endswith((".gba", ".sav", ".ss1", ".agb", ".bin"))]
        big = [i.filename for i in z.infolist() if i.file_size > 6 * 1024 * 1024]
    if bad or big:
        raise SystemExit("a ROM-like file got into the zip: %s" % (bad + big))
    print("wrote %s (%d bytes); patch %d bytes; patched ROM %s" % (zpath, os.path.getsize(zpath), len(patch), sums(rom)))


if __name__ == "__main__":
    main()
