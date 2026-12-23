# The Legacy of Hercule (v1.0.6)

A free fan mod of *Dragon Ball Z: The Legacy of Goku II* for the Game Boy Advance. It adds a second player,
makes Hercule playable, and adds new chapters, bosses and side modes.

This zip holds a patch, not a game. You need your own copy of the original game (see "What you need").

In the zip:

- `legacy-of-hercule-v1.0.6.bps`: the patch
- `README.md`: this manual; `CHANGELOG.md`: what changed; `CHECKSUMS.txt`: the checksums of the original game, the
  patch and the patched game
- `two-player/`: player 2's files: `p2_input.lua` (the mGBA script), `p2_keys.py` and `Player2-Windows.bat` (Windows),
  `p2_pad.py` and `Player2-Mac.command` (Mac, also Linux and Windows)

## Contents

1. What this is
2. What you need
3. How to patch
4. Playing alone
5. Playing with two players
6. Controls
7. How many players, and the difficulty
8. Co-op rules
9. Where to find the side modes
10. Good to know
11. Known issues
12. Credits and disclaimer

## 1. What this is

- **The story through the Cell saga, and after it.** The original game's story, with new scenes and chapters: a future
  prologue with old Hercule, Vegeta's duel with his clone, Gero's lab, the ten days before the Cell Games, the Cell
  Games themselves, the Dragon Ball wishes, a climb through the Arctic to a last fight with Super Android 13, and an
  ending.
- **Two-player co-op.** A second player on the same screen, with their own character, health bar and EXP. Enemies are
  tougher with two players, most come with a twin, and bosses often come in pairs. A downed partner can be revived.
- **Hercule is playable.** He joins in West City. After the Cell Games he can learn Super Saiyan (section 6).
  Krillin and, for a while, Android 16 are playable too.
- **The World Tournament on Papaya Island.** 1 v 1, 2 v 2 (two players) and a Royal Rumble, in five tiers that open
  as the story goes on. Win to unlock new fighters, including many from *Dragon Ball Z: Buu's Fury*.
- **The Hyperbolic Time Chamber and Mr. Popo.** A huge open training area with six rooms, a boss in each, a gate with
  six lights, and Mr. Popo waiting behind it.
- **The trophy hall and Krillin's cave.** Each trophy you find puts a statue in the hall; press A at a statue and
  that character fights you. Krillin has his own hidden cave.
- **The Broly chapter.** A Saiyan ship lands at Capsule Corp and takes Vegeta and friends to New Planet Vegeta.
- **Gero's computer.** Krillin and Android 16 go back to Dr. Gero's lab.
- **Three difficulties.** Easy, Normal and Hard, chosen once at the start of a new game.

## 2. What you need

- **Your own copy of the original game**, dumped from your own cartridge:
  *Dragon Ball Z - The Legacy of Goku II* (USA). We do not share the game and cannot tell you where to get it.
  The patch only works on this exact file:

  | | |
  |---|---|
  | size | 8 MiB (8,388,608 bytes) |
  | CRC32 | `204142e1` |
  | SHA-1 | `18e0715dec419f3501c301511530d2edcd590f8b` |

  Rom Patcher JS shows these numbers when you load the file. A European or other version will not work.
- **An emulator.** For two players: mGBA 0.10 or newer (made and tested with 0.10.5), from mgba.io.
  For one player, any good GBA emulator.

## 3. How to patch

The patch is a `.bps` file. Pick one of these ways.

**Rom Patcher JS (easiest, works in any browser).** Open Rom Patcher JS by Marc Robledo
(marcrobledo.com/RomPatcher.js). Choose your original ROM as the "ROM file" and the `.bps` from this zip as the
"Patch file", then press "Apply patch". It saves the patched game.

**Flips.** Open Flips, choose "Apply Patch", pick the `.bps`, then your original ROM, then where to save the result.

**Soft-patching (mGBA and RetroArch).** These emulators can apply the patch each time they load the game, without
changing your ROM. Copy your original ROM and give the copy and the patch the same name, side by side in one folder:

```
legacy-of-hercule.gba     (a copy of your original ROM, renamed)
legacy-of-hercule.bps     (the patch from this zip, renamed)
```

Then open `legacy-of-hercule.gba`.

Your browser may save the patched game to Downloads as `... (patched).gba`; rename it.

**Give the patched game its own name** (for example `legacy-of-hercule.gba`), not the original game's name. Your
emulator names the save file after the game, and this mod stores its save differently: **do not load a save from
the original Legacy of Goku II.** Start a new game.

The patched ROM is 16 MiB, twice the original. That is expected.

## 4. Playing alone

Open the patched game in any GBA emulator (mGBA, RetroArch, phone emulators and so on) and play. Nothing else is
needed. When the game asks "How many players?", press A for 1 Player.

RetroArch, phone emulators and other emulators can only run one player: the second player needs mGBA's scripting.

## 5. Playing with two players

A GBA game only reads one set of buttons, so player 2's buttons reach the game through a small script in mGBA and a
helper program that reads player 2's keyboard or controller. Both run on the computer that runs the game. Player 1
plays in mGBA as usual.

The three files for this are in the zip:

- `p2_input.lua`: the script mGBA loads.
- `p2_keys.py`: player 2's helper for Windows (keyboard and one Xbox-style controller).
- `p2_pad.py`: player 2's helper for macOS, Linux or Windows (controllers; keyboard optional).

Both helpers need Python 3.

### On Windows

1. Install mGBA (0.10 or newer) for Windows from mgba.io.
2. Install Python 3 from python.org. In the installer, tick "Add python.exe to PATH".
3. Open the patched game in mGBA.
4. In mGBA: **Tools > Scripting...**, then in that window **File > Load script**, and pick `p2_input.lua`.
   The window should say `p2_input: listening on 7777`. Load it only once; to load it again, choose **File > Reset**
   in that window first.
5. Double-click `Player2-Windows.bat` (in the `two-player` folder). Or, by hand: open a Command Prompt in that folder
   (in File Explorer, type `cmd` in the address bar and press Enter), then type:

   ```
   python p2_keys.py
   ```

   Leave it open. It says `connected to 127.0.0.1:7777` once it reaches mGBA.
6. Player 2 can now use the keyboard (I J K L and so on, section 6), or press any button on a controller: the first
   controller to press a button becomes player 2's.
7. Back in mGBA, load or start a game and answer **B: 2 Players**.

Player 1 uses mGBA's keyboard keys, or the controller chosen in mGBA's **Tools > Settings > Controllers**. mGBA reads only
that one controller, so the two players' controllers never mix. Player 2's keys work while mGBA has the focus.

Options for `p2_keys.py`: `--swap-ab` swaps the controller's A and B (see section 6), `--pad none` turns
controllers off (keyboard only), `--pad 1` picks controller number 1.

### On a Mac

Two players on a Mac is new. It has been run on an M2 Mac with a simulated controller, but nobody has played through
it with a real one yet. If something here does not work, please
report it (section 11).

1. Install mGBA (0.10 or newer) for macOS from mgba.io. If macOS blocks it the first time: right-click mGBA, then
   Open.
2. Python 3: open Terminal and type `python3 --version`. If it offers to install the developer tools, say yes.
3. Python also needs pygame, which reads the controller. The helper in step 8 installs it for you.

4. Player 2 needs a controller (Xbox, PlayStation or Switch Pro, by USB or Bluetooth). Player 1 plays on the
   keyboard.
5. Open the patched game in mGBA.
6. Player 1 on the keyboard only: in **mGBA > Preferences... > Controllers** (the menu bar at the top of the
   screen), if a gamepad is chosen there, set it to
   none. Otherwise the controller moves player 1 too.
7. **Tools > Scripting...**. Click the Scripting window, then choose **File > Load script...** in the menu bar at the
   top of the screen, and pick `p2_input.lua`. The window should say `p2_input: listening on 7777`. Load it only once;
   to load it again, choose **File > Reset** first.
8. In Terminal, type `bash ` (with a space), drag `Player2-Mac.command` from the `two-player` folder onto the
   window, and press Return. Don't double-click the file: macOS blocks downloaded scripts. The first time it installs
   pygame. Leave it open. It says `connected to mGBA`; press a button on the controller and it says
   `player 2's controller: ...`.

   If pygame won't install, or you use Homebrew's Python, use the Mac's own Python: type `cd ` (with a space), drag
   the `two-player` folder onto the window, press Return, then:

   ```
   /usr/bin/python3 -m pip install --user pygame
   /usr/bin/python3 p2_pad.py
   ```

   `p2_pad.py --list` names the controllers it can see.
9. Back in mGBA, load or start a game and answer **B: 2 Players**.

**Player 2 on the same keyboard instead of a controller (optional).** Install pynput
(`python3 -m pip install --user pynput`), then run `python3 p2_pad.py --keys`. macOS will ask you to allow Terminal
under **System Settings > Privacy & Security > Input Monitoring** (and Accessibility). The keys are the same as on
Windows (section 6).

`p2_pad.py` also works on Linux and Windows the same way (`python` instead of `python3` on Windows).

### A friend far away: Parsec

The game always runs on one computer. A friend in another place joins through **Parsec** (parsec.app, free), which
streams the host's screen to them and sends their controller back.

1. The host sets up two players as above (Windows: `p2_keys.py`).
2. The friend connects to the host in Parsec. In Parsec, the host allows the guest's gamepad (and keyboard) input.
3. In mGBA, the host chooses their own controller as player 1's (Tools > Settings > Controllers), or plays on the keyboard.
4. The friend presses a button on their controller. It reaches the host as an Xbox controller, so the helper takes
   it as player 2's. The friend's I J K L keys work too.

This is how the game was played in testing, with the host on Windows. A Mac as the host has not been tried.

## 6. Controls

**Player 2's keys and buttons**

| GBA button | keyboard | controller |
|---|---|---|
| move | I J K L | d-pad or left stick |
| A | O | B or Y (Xbox), circle or triangle (PlayStation): the right-hand face buttons |
| B | U | A or X (Xbox), cross or square (PlayStation) |
| L | [ | LB or LT |
| R | ] | RB or RT |
| Select | N | Back / View / Share |
| Start | M | Start |

The controller's buttons go by position, as on a GBA (the right-hand button is A). To go by the labels instead,
start the helper with `--swap-ab`.

**Player 1** uses mGBA's keys (by default arrows to move, X = A, Z = B, A = L, S = R, Enter = Start,
Backspace = Select; change them in Tools > Settings > Keyboard, or mGBA > Preferences... > Keyboard on a Mac) or a controller.

**What the buttons do**

| button | does |
|---|---|
| A | punch, talk, confirm. Hold it next to a downed partner to revive them (section 8) |
| B | use the selected ability (ki blast, beam and so on) |
| L | choose the next ability |
| a direction twice | dash |
| Start | pause menu: status, items, journal (L / R change the page) |
| A + B + Select + Start | soft reset |

Player 1's other buttons work as in the original game.

**Player 2's own rules**

- **Select** switches player 2 to the next character who is available, never player 1's. It works while player 1
  is free to move and player 2 is standing or walking.
- **Start** opens the pause menu on player 2's own character.
- Player 2 can talk to people, use doors, save pads and flight spots. Whoever stepped on it uses the menu or the map.

**Save pads** offer Save and Switch Characters. The player who stepped on the pad picks. If player 1 takes player 2's
character, the two swap.

**Super Saiyan Hercule.** Hercule learns it at the end of the Dragon Ball wish scene after the Cell Games ("Hercule
has learned Super Saiyan!"). Press L until it is selected, then B to transform. He needs at least 10 energy (EP), and
the form uses about 3 EP a second. He turns back when his EP runs out, or when you press B again. Both players can
use it.

**Real GBA only:** do not hold L + R + Select in the first ten seconds after switching on. That turns the GBA into a
link-cable controller for player 2 (untested, section 11).

## 7. How many players, and the difficulty

**"How many players?"** Every time a game starts, new or loaded, the game asks this once you can move:
**A: 1 Player, B: 2 Players.**

- 1 Player keeps player 2 out, even if the helper is running.
- 2 Players: player 2 joins whenever their helper is connected, and leaves a few seconds after it stops.

The answer is not saved. It lasts until you next load a save or start a new game (or reset), and then the game asks
again.

**Difficulty.** A new game asks for it in the first scene: "Play on Normal?", and if not, "Easy or Hard?". It cannot
be changed later.

| | Easy | Normal | Hard |
|---|---|---|---|
| regular enemies' health, two players | as the original | 1.5 x | 2 x |
| regular enemies' damage, two players | 0.75 x | 1.25 x | 1.5 x |
| regular enemies' speed, two players | as the original | 1.2 x | 1.3 x |
| bosses' damage, two players | 0.6 x | 0.8 x | 1.5 x |
| twins with two players | bosses only | most enemies and bosses | most enemies and bosses |
| enemies' health, alone | as the original | as the original | 1.3 x |
| enemies' damage, alone (bosses too) | 0.75 x | as the original | 1.2 x |
| bosses' health (always) | 0.8 x | as tuned | 1.25 x |
| item drops | an enemy that drops nothing rolls again | as the original | one roll in three is skipped |
| time to revive a downed partner | 60 s | 60 s | 60 s |

## 8. Co-op rules

- **Twins:** with two players, most enemies come with a twin, and bosses have a partner.
- **Going down:** at 0 HP you collapse instead of dying. A red bar over your body counts down 60 seconds. Your
  partner stands next to you and holds A for 3 seconds; a yellow bar fills. Then you are back up with 30 % of your
  HP. If the partner lets go or gets hit, they start again. If the time runs out, or both of you are down, it is game
  over. Alone, 0 HP is the normal game over.
- **Story pairs:** some fights are always two bosses (the twin Cells, two Android 19s, Broly and Paragus, and
  others). Alone, each of them has half its health.
- **EXP:** the player who lands the last hit gets the EXP for a kill.
- **The world map:** whoever steps on the flight spot flies, and the other rides along.
- **Duels:** some story scenes pit player 1 against player 2. If player 2 wins, the two controllers swap roles from
  then on.
- **The Cell Games:** each fight there is fought by one player; the other watches.

## 9. Where to find the side modes

The journal (Start, then the Journal page) always says where the story goes next, and a star on the world map marks
the place.

- **The World Tournament.** Fly to **Papaya Island** on the world map, south-west of West City. It is open from
  chapter 1, as soon as you can fly. Talk to the director to enter; the notice board outside lists every fighter you
  can unlock and how. Tiers open with the story; the last one, Legend, after Super Android 13. 2 v 2 needs two
  players. Unlocks are shared by all three save files.
- **The Hyperbolic Time Chamber and Mr. Popo.** After Cell announces the Cell Games, go to Kami's Lookout. The Time
  Chamber door asks "Where to?": **A: Time Chamber, B: Trophy Hall.** Inside, beat the boss in each of the six
  buildings and throw the lever there to put out one of the gate's lights. When all six are out, the gate opens.
- **The trophy hall.** The same door, B. A statue stands for each trophy you have found: Gohan's, Piccolo's,
  Vegeta's and Trunks' from the original game's chests, Goku's after the Cell Games, and Krillin's from his cave.
  Press A at a statue to fight that character; the first win against each gives a +3 capsule.
- **Krillin's cave.** On the east beach of Master Roshi's island there is a flight pad. It flies you to a cliff with
  a sealed cave. Only **Krillin at level 50** can open it. Inside: strong enemies and his trophy.
- **The Broly chapter.** After Cell's TV announcement, Bulma at Capsule Corp says a Saiyan ship has landed in the
  backyard. Go there with Vegeta in play. There is no save pad and no way back until Broly falls: go when ready.
- **Gero's computer.** After Cell's TV announcement, enter Dr. Briefs' workshop at Capsule Corp. Krillin and the
  repaired Android 16 go back to Dr. Gero's lab.
- **Also during the ten days:** Master Roshi's gym and sparring at his dojo, and Cooler on New Namek.
- **After the story:** the wishes on Kami's Lookout, the Arctic, Super Android 13, and the ending (Dende asks
  whether you are ready to see how it all ends). After the ending the game goes back to the title screen.

## 10. Good to know

- Save often. The Cell Games run fight after fight with no save pad and no healing in between; break the white
  rubble in the arena for health and energy.
- Losing to the Arctic's last boss sends you back to the last save pad.
- Alone, characters who would be player 2 are left out of most scenes.
- mGBA savestates (quick saves) only work with the same version of the patch. After an update, use the game's own
  save from a save pad.
- **When you update,** give the new ROM the same name as the old one, in the same folder. The emulator finds your save by
  that name; if your save seems gone, the names differ.
- Player 2's helper must stay open while you play. If it closes, player 2 leaves after a few seconds; start it again
  and they come back.

## 11. Known issues

- **Two players on one computer only.** Two copies of the game on two computers, linked over a network, is not part
  of this release and not tested; use Parsec instead.
- **Real hardware and the link cable are untested.** The game should run on a flash cart, alone. Player 2 through a
  link cable and a second GBA is in the code but has never been tried.
- **The Mac helper (`p2_pad.py`) is new.** Tested less than the Windows helper.
- **Some balance is first numbers:** the trophy hall's fighters, the Time Chamber's rooms, parts of the tournament
  and the bosses' health and damage on each difficulty. Tell us what feels wrong.
- **The trophy hall with two players** has not been played: a statue sends one fighter whatever the player count.
- **Saves from the original game** do not work with this mod (section 3).

To report a problem, post on the page where you downloaded the patch. Say what you did, where you were, and whether
you played alone or with two players.

## 12. Credits and disclaimer

**The Legacy of Hercule** was made by Eldrin Studios (Ryan) with Claude (Anthropic).

- Art imported from *Dragon Ball Z: Buu's Fury* (Webfoot Technologies / Atari): the tournament's Buu's Fury fighters,
  old Hercule, Broly, the Saiyan ship, Papaya Island's maps and more.
- Super Android 13 is the one cut from *Buu's Fury*, found in its prototype: ripped by Jenova, sheet by TheRedHeadHenry
  (The Spriters Resource).
- Some dialogue portraits are digitized from stills of the anime.
- Some animation frames were drawn with PixelLab.
- Thanks to the tools players use with it: mGBA, Rom Patcher JS (Marc Robledo), Flips, Parsec, pygame and pynput.

**Disclaimer.** This is a free, non-commercial fan project. It is not affiliated with, endorsed by or sponsored by
Bandai Namco, Toei Animation, Funimation, Webfoot Technologies, Atari or Nintendo. Dragon Ball, Dragon Ball Z and all
related names, characters and art belong to their owners (Bird Studio / Shueisha, Toei Animation and their
licensees). This zip contains no game ROM. Do not sell it or bundle it with a ROM.
