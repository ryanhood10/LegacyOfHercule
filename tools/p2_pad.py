"""Player 2's controller for The Legacy of Hercule, on macOS, Linux or Windows: sends player 2's buttons to the mGBA
script (tools/mgba/p2_input.lua) over TCP, as tools/p2_keys.py does on Windows. Same wire format: 2 bytes little-endian,
bits 0-9 the GBA keys, sent on change and as a 20 Hz heartbeat.

Needs Python 3 and pygame (`python3 -m pip install pygame`). Reads game controllers through SDL (Xbox, PlayStation,
Switch Pro and most USB pads, by their standard layout), also while mGBA has the focus. A remote friend's pad through
Parsec shows up here as a controller too. The first controller to press a button becomes player 2's (--pad N picks one,
--list shows them). Player 1 plays on the keyboard or on the controller chosen in mGBA's own settings: give player 1 a
different controller there (or the keyboard), or both players will move player 1.

Keyboard for player 2 (optional, --keys): needs `pip install pynput`; on macOS, also allow the Terminal in System
Settings > Privacy & Security > Input Monitoring (and Accessibility). I J K L move, O = A, U = B, [ ] = L R, N = Select,
M = Start.

Controller:  d-pad or left stick = move   B / Y (circle / triangle) = A   A / X (cross / square) = B
             LB / LT = L   RB / RT = R   Start = Start   Back / Select / Share = Select   (--swap-ab swaps A and B)

usage: p2_pad.py [--host 127.0.0.1] [--port 7777] [--pad auto|0-7] [--swap-ab] [--keys] [--list]
"""
import argparse
import os
import socket
import struct
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", "1")   # keep reading while mGBA has the focus
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")                   # no window of our own

try:
    import pygame
    from pygame._sdl2 import controller as sdlpad
except ImportError:
    raise SystemExit("pygame is missing: run  python3 -m pip install pygame  and start this again")

A, B, SELECT, START, RIGHT, LEFT, UP, DOWN, R, L = range(10)          # GBA key bits
STICK = 0.45                                                         # stick dead zone (of 1.0)
TRIGGER = 0.4

# SDL's standard controller buttons -> GBA bit (the right face button is the GBA's A, as on p2_keys.py)
BUTTONS = {
    "B": A, "Y": A, "A": B, "X": B,
    "BACK": SELECT, "START": START,
    "DPAD_UP": UP, "DPAD_DOWN": DOWN, "DPAD_LEFT": LEFT, "DPAD_RIGHT": RIGHT,
    "LEFTSHOULDER": L, "RIGHTSHOULDER": R,
}
KEYS = {"o": A, "u": B, "n": SELECT, "m": START, "l": RIGHT, "j": LEFT, "i": UP, "k": DOWN, "]": R, "[": L}


class Pads:
    def __init__(self):
        pygame.init()
        sdlpad.init()
        self.open = {}

    def refresh(self):
        pygame.event.pump()
        for i in range(sdlpad.get_count()):
            if i not in self.open and sdlpad.is_controller(i):
                try:
                    self.open[i] = sdlpad.Controller(i)
                except pygame.error:
                    pass
        for i in [i for i, c in self.open.items() if not c.attached()]:
            del self.open[i]

    def names(self):
        return {i: c.name for i, c in self.open.items()}

    def word(self, i, swap_ab):
        c = self.open.get(i)
        if c is None or not c.attached():
            return 0
        w = 0
        for name, bit in BUTTONS.items():
            if c.get_button(getattr(pygame, "CONTROLLER_BUTTON_" + name)):
                w |= 1 << bit
        if swap_ab and w & 3 in (1, 2):
            w ^= 3
        x = c.get_axis(pygame.CONTROLLER_AXIS_LEFTX) / 32767
        y = c.get_axis(pygame.CONTROLLER_AXIS_LEFTY) / 32767
        if x > STICK: w |= 1 << RIGHT
        if x < -STICK: w |= 1 << LEFT
        if y > STICK: w |= 1 << DOWN
        if y < -STICK: w |= 1 << UP
        if c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) / 32767 > TRIGGER: w |= 1 << L
        if c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) / 32767 > TRIGGER: w |= 1 << R
        return w

    def pressed(self):
        """auto: the first controller with a button held."""
        for i in self.open:
            if self.word(i, False):
                return i
        return None


class Keyboard:
    def __init__(self):
        from pynput import keyboard
        self.held = set()

        def down(k):
            ch = getattr(k, "char", None)
            if ch and ch.lower() in KEYS:
                self.held.add(KEYS[ch.lower()])

        def up(k):
            ch = getattr(k, "char", None)
            if ch and ch.lower() in KEYS:
                self.held.discard(KEYS[ch.lower()])
        keyboard.Listener(on_press=down, on_release=up, daemon=True).start()

    def word(self):
        w = 0
        for bit in self.held:
            w |= 1 << bit
        return w


def main():
    ap = argparse.ArgumentParser(description="Player 2's controller for The Legacy of Hercule (mGBA + p2_input.lua)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7777)
    ap.add_argument("--pad", default="auto", help="auto (the first controller to press a button) or its number")
    ap.add_argument("--swap-ab", action="store_true", help="controller A / X = GBA A, B / Y = GBA B")
    ap.add_argument("--keys", action="store_true", help="also read player 2's keyboard keys (needs pynput)")
    ap.add_argument("--list", action="store_true", help="list the controllers and exit")
    a = ap.parse_args()

    pads = Pads()
    time.sleep(0.5)
    pads.refresh()
    if a.list:
        for i, n in pads.names().items():
            print(f"{i}: {n}")
        if not pads.open:
            print("no controllers found")
        return
    kb = None
    if a.keys:
        try:
            kb = Keyboard()
        except Exception as e:                      # pynput missing, or no permission
            print(f"keyboard off ({e}); controllers only", file=sys.stderr)
    pad = None if a.pad == "auto" else int(a.pad)
    print("controllers: " + (", ".join(f"{i} {n}" for i, n in pads.names().items()) or "none yet (plug one in)"))
    if pad is None:
        print("player 2: press a button on your controller to take it")

    while True:
        try:
            with socket.create_connection((a.host, a.port), timeout=5) as s:
                s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                print(f"connected to mGBA ({a.host}:{a.port})")
                last, ticks = None, 0
                while True:
                    pads.refresh()
                    if pad is None:
                        pad = pads.pressed()
                        if pad is not None:
                            print(f"player 2's controller: {pad} {pads.names().get(pad, '')}")
                    word = pads.word(pad, a.swap_ab) if pad is not None else 0
                    if kb:
                        word |= kb.word()
                    ticks += 1
                    if word != last or ticks % 6 == 0:
                        s.sendall(struct.pack("<H", word))
                        last = word
                    time.sleep(1 / 120)
        except (ConnectionRefusedError, socket.timeout, ConnectionResetError, OSError) as e:
            print(f"waiting for mGBA ({e}): is p2_input.lua running in Tools > Scripting?", file=sys.stderr)
            time.sleep(1)


if __name__ == "__main__":
    main()
