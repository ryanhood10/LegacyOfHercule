# How The Legacy of Hercule was made: outline and audit (2026-11-24)

For Ryan's video. Part 1 is the story of the build in the order it happened, as video chapters, each with what was
made, the interesting problem, and what to put on screen. Part 2 is the audit: the numbers checked against the repo
today, what is finished, what is half done, and where the docs disagree with the code.

Every number in this page was counted from the repo on 2026-11-24 at commit `46d6e89`, not copied from older notes.

---

## Part 0. The video plan (2026-11-26, revised 2026-12-06 with the footage in hand)

Part 1 below is the whole history in order, 17 chapters: too much for one video. This is the cut for one long video,
about 25 minutes, for gamers and for developers who want to make their own game the easy way (Ryan, 2026-12-09): why an old 2D
console is an easy start and where its limits bite, the fundamentals of a game like this, then what we actually built
on them. Ryan's voice, plain and practical: no hype lines (he struck "I didn't write a single line of code": "thats lame
and not how id talk"). Each segment has what to say, what
is on screen, and the file. Long-form footage is in `F:\DBZYoutube\LongFormVideo` (`LF\` below), finished Shorts in
`F:\DBZYoutube\FirstRun\exports`, raw runs in `F:\DBZYoutube\FirstRun`. "Capture" means it does not exist yet.

Numbers to quote (counted 2026-12-06): 52 days (Oct 16 to Dec 6), about 700 commits, about 25,000 lines of C and
25,000 of Python tools (counted Nov 24), 36 new maps, 105 automatic tests, 9 party slots where the game had 6.

**The two-player session (2026-12-06, Ryan and a friend, one PC, keyboard + controller)** is cut into
`LF\coop\coop01-...` to `coop11-...` (the raw file is `coop-session-raw.mp4`). Times below are inside each clip:

| clip | what | best moments |
|---|---|---|
| `coop01-twin-field` | a forest of wolves and snakes, every one doubled | pairs on screen from 0:02 |
| `coop02-gero-13` | Gero + 13 at the lab door | Hercule "How about an autographed photo? Two photos!" 0:08, fight 0:18-1:13 |
| `coop03-dinosaur` | the fight that replaced the egg carry | her lines 0:10-0:55, fight to 1:10 |
| `coop04-17-18` | the road | 25 s of talk only, no fight (retake F4 if wanted) |
| `coop05-cell-split` | Imperfect Cell vs two players | "Two of you? Then two of me!" and the split about 0:47-0:55, fight to 1:52 |
| `coop06-semi-perfect-split` | Semi-Perfect Cell vs two players | "Two Saiyans against me? Then I'll even the odds." 0:57, split 1:02 |
| `coop07-broly` | Broly + Paragus, the planet's end | "KAKAROOOOOT!" about 1:42, ship escape 1:57 |
| `coop08-papaya-board` | arriving on Papaya Island, the unlock board | board 0:31-0:37 |
| `coop09-tournament-2v2` | Champion 2 v 2 | menus 0:37, character select 0:52, bracket 1:27, Champion banner 3:27, "a challenger appears: GOTENKS!" 3:42, level-up 4:42 |
| `coop10-royal-rumble` | Legend Royal Rumble (2v2v2) | menus 0:02, select 0:16, round 1 card 1:06, "New tournament fighter!" 2:31, final round 3:16, Champion banner 4:06, the hidden challenger 4:31 |
| `coop11-revive` | one player goes down, the other revives | about 1:30-1:45 |

### 0:00 Cold open (45 s)
- **Say (Ryan, 2026-12-09):** "i wanted to test claude's decompiling features so i ended up modifying an old game from my
  childhood, and turn it into co-op. That led to more and more changes and 2 months later, the Legacy of Hercule was almost
  ready. We just had to get the finishing tweaks" (shaped for reading in `docs/voiceover.md`).
  The motivation, both halves (Ryan, 2026-12-11): "to test the decompiling features AND to have a co-op game to play
  with my brother, even if it was an old gba game".
  Final wording (Ryan, 2026-12-11): "...was an old game. so i took the greatest game boy advance game ever made and turned
  it into co-op. And after two month of work, Dragon Ball Z: The Legacy of Hercule was almost ready." Hard cut to the title.
- **Show:** the title screen and one player alone (an early run, `F:\DBZYoutube\FirstRun\run01.mkv`-`run05.mkv`), then the co-op twins (`coop01`) and Cell splitting in two
  (`coop05` 0:47), the twelve-frame power-up (`hercule_super_saiyan_short_FINAL`), Super 13's explosion. Hard cut to the
  title.

### 0:45 What it is now (75 s)
- **Say:** the feature list fast: two-player co-op (bosses double, partners revive), Hercule as a hero with a Super
  Saiyan form, Krillin playable, new bosses (Android 16, 13, Super 13, Broly, Cooler), a World Tournament with dozens of
  fighters, the Time Chamber mode, a post-game. Then the numbers.
- **Show:** a montage, 3-4 seconds each: `coop10` Champion banner, `coop09` bracket, Time Chamber and Mr. Popo
  (`hyperbolic_time_chamber_short_FINAL`, `mr_popo_trial_short_FINAL`), Legendary Super Saiyan, Vegeta vs Android 13,
  Krillin's trophy (`LF\WorkingWithClaude-KrillinCave.mp4`).
- **Say last:** nothing from the original game is shared; it is a patch you put on your own copy.

### 2:00 Act 1: why an old console is the easy way in (1.75 min; Ryan, 2026-12-09: the video is for developers who want to make their own game the easy way)
- **Say:** the GBA (2001) is tiny: a 240 x 160 screen, an ARM CPU at about 16.78 MHz, and 32 KB of sprite memory shared by
  every moving thing on screen. The limits are what make it easy: everything is 2D, a character is a small grid of pixels
  with a few frames per move, a level is a grid of 8 x 8 tiles; no 3D modelling, rigging, lighting, shaders or physics
  engine. The whole game is an 8 MB cartridge, small enough to understand all of it; emulators save at any frame and show
  every byte of memory.
- **The limits that bit (each comes back later):** one 256-colour palette shared by every sprite (new art uses colours
  already there); the 32 KB of sprite memory set how many enemies the Time Chamber can show; about 280,000 CPU cycles a
  frame at 60 frames a second (two players and a screen of doubled enemies is at the edge).
- **The machine (Ryan, 2026-12-11):** all of it ran on his laptop from 2015 with a new SSD, with a Raspberry Pi alongside
  to offload some of the work ("i was able to run all of this on my laptop from 2015 runnig on a new ssd card. i guess
  that alongside my raspberry pi to offload some work to"). What the Pi ran is his to say (not in the repo's notes).
- **Show:** the game at 1x on the desktop; a sprite sheet and a map render zoomed to its tiles
  (`F:\DBZYoutube\FirstRun\making-of\raw\maps`); the Time Chamber full of enemies (`run10.avi` 1:30).

### 3:45 Act 2: how a game like this works, and how we got in (2.75 min)
- **Say:** there is no source code, only the cartridge's machine code. A decompiler (Ghidra) turns it back into
  something readable, and functions get names one at a time: this one reads the buttons, this one is the player's dash.
- **The fundamentals, once you can read it:** a loop 60 times a second (read the buttons, update everything, draw); every
  moving thing is an entity carrying a list of functions (update, get hit, draw); a sprite is frames of tiles plus a
  palette; a map is a tile grid, a walkable layer and a list of placed things (enemies, people, doors, triggers); scenes are
  a tiny scripting language; a save is a block of memory written to the cartridge.
- **How we add to it:** a cartridge holds up to 32 MB and this game uses 8; ours is 16, and the new code (C, compiled for
  the ARM chip), maps and art live in the second half, with the original game's tables and calls pointed at them.
- **Show:** `LF\Ghidra-Screenrecording.mp4`; a card of the loop; a sprite's frames and a map with its records; the
  cartridge card (`F:\DBZYoutube\FirstRun\making-of\stills\01_rom_map.png`).

### 6:30 Act 3: player 2 (3 min; the longest act, the footage is strongest here)
- **Say:** the game assumed one player everywhere, and every assumption was a bug: enemies only chased player 1, the
  camera followed one person, EXP went to one person, player 2 could not pick things up or use doors.
- **Bug story:** the first crash was player 2 dashing. Player 2 is a copy of the player's entity, and its list of
  functions (Act 2) had 48 entries; too few had been copied.
- **The twin rule (Ryan's point):** co-op would be too easy, so most common enemies come in pairs when two people play
  (`coop01`), with more health each. The exception is the Eggbots: doubled they were overwhelming and annoying, so they
  stay single. Bosses double too, and the story says so: Cell splits himself in two against two players (`coop05`,
  `coop06`). Some bosses come as partners instead (Gero + 13 `coop02`, Broly + Paragus `coop07`, where Paragus falling
  first makes Broly rage).
- **Why Android 13 is in the main story (Ryan, 2026-12-06):** with the twin rule, every boss fight would have been two
  copies of the same enemy, and that gets dull. So Gero needed a partner of his own, and Android 13 (a movie character the
  game never had) was written into the main story beside him. Having him there is also what let him come back in the
  post-game as Super 13.
- **Reviving:** a partner who goes down can be brought back (`coop11` 1:30).
- **Say:** your brother plays over Parsec; the things tests could not catch came from those sessions (pickups, resting
  heals, exits).
- **Show:** `coop01`, `coop05` / `coop06` splits, `coop02` (Hercule's photo line), `coop11`; one early run
  (`run01`-`run05`) for "where it started".

### 9:30 Act 4: Hercule becomes a hero (3 min; how the title happened, in Ryan's words, 2026-12-06)
- **It started as a co-op problem:** in two players there must always be a companion beside the player, wherever the
  story goes. The answer was a new first meeting in West City: Hercule offers Piccolo a place to live with him if Piccolo
  trains him. That is why Hercule follows Piccolo everywhere, and why player 2 always has someone to play.
- **Then playtesting found something:** paired with Piccolo, Hercule turned out to be the most overpowered character.
  His stock move, striking a pose, freezes every enemy on screen for a couple of seconds, and with a partner hitting
  the frozen enemies it wins fights. That is why the mod is called *The Legacy of Hercule*.
- **So he was written in more and more:** a gun; ki attacks after the three-year time skip, because he has been
  training with Piccolo; and in the post-game, after Cell, when Yamcha wishes for "someone strong like Goku" and
  Hercule's stomach grumbles, Super Saiyan Hercule ("Hercule has learned Super Saiyan!").
- **Say:** the rule was "canon plus Hercule": the real story stays, Hercule is in it.
- **Show:** the West City meeting (`LF\west-city-mansion-deal.mp4`), the pose freezing a screen of doubled enemies with
  the partner hitting them (the two-player footage), the gun, the three-year skip ending on "Hercule has learned the Ki
  Blast!" (new: in the original he never had one) and his first Ki Blast (`LF\three-year-skip.mp4`, `LF\hercule-ki-blast.mp4`).
- **The art problem, in three steps:** (1) Super Saiyan Hercule's first power-up was four frames drawn by code: a
  recolour and rings. (2) Then twelve frames: his own poses over flames made in PixelLab from his sprite. (3) His own
  portrait from a still you picked, with the gold moustache and blue eyes carried onto the sprite.
- **Also good:** his Kamehameha pose was assembled from his punch stance and Goku's beam arms.
- **Show:** the four-frame version next to the twelve-frame one, the pose sheet, the portrait (the stills folder).

### 12:00 Act 5: new story and new bodies (2.5 min)
- **Say:** scenes in the game are a tiny programming language. A tool turns them into text and back, so story is edited
  like a script. Your dictated lines go in word for word. Scenes change depending on who you play and on one or two
  players.
- **The best story edit (Ryan's point):** the worst part of the original was carrying a dinosaur egg from a generator
  down to another area. Now you fight the mother dinosaur by the generator instead (`coop03`).
- **Krillin playable:** his sprites, moves and portrait wired in; then a whole roster for the tournament the same way.
  His own quest: a level-50 barrier on Kame House island, a fly pad to Krillin's Cave, strong enemies and his trophy
  (`LF\WorkingWithClaude-KrillinCave.mp4`).
- **New bodies:** characters the game never had are borrowed from the sequel, *Buu's Fury*, by decoding its sprite
  format and translating it.
- **Bug story:** the tournament's "Majin Vegeta" was wearing Vegito's body, and "Vegito" was wearing Gogeta's. Two
  fusions that look alike in a 32-pixel sprite.
- **Show:** `coop03`; a `.lscript` file beside its scene; the Buu's Fury sheet; the Krillin's Cave recording.

### 14:30 Act 6: the World Tournament (2 min)
- **Tournament on Papaya Island:** every menu, bracket, character select and champion banner is custom built. Modes:
  1 v 1, and for two players 2 v 2 and the Royal Rumble (2v2v2); a 32-fighter Legend bracket. Winning a tournament
  levels you up (a whole level the first time), so it doubles as level grinding. The first win of each mode brings a
  hidden challenger to fight for an unlock (Gotenks, the Legend Rumble's final challenger), and the board outside the
  building says how to unlock each fighter.
- **Show, in this order:** `coop08` board 0:31, `coop09` menus 0:37 and select 0:52, bracket 1:27, banner 3:27,
  challenger 3:42, level-up 4:42; `coop10` round card 1:06, "New tournament fighter!" 2:31, banner 4:06; character
  select with the whole roster (`LF\run01.mp4`).
- **The trophy hall:** statues of the playable characters, each a fight; Krillin's earned in his cave.

### 16:30 Act 7: the Time Chamber and Mr. Popo (2.5 min; built 2026-11-05 to 06)
- **Where it came from:** in the original the Hyperbolic Time Chamber is one small room of ten training rounds during the
  ten-day wait. Ryan's brief: "this needs to be a super improved game mode. it needs to be almost as cool as our
  tournament feature." A big open area of enemies with rooms in it; beat a room's boss, pull its lever, a light on a gate
  goes out and the enemies outside get harder; six lights, then a hidden room with Mr. Popo.
- **The surprise from the ROM:** everything he remembered was already in the game. The gate with lights and beams is the
  stock gate in front of Dr. Gero's lab, its six lights already six separate objects; the levers are the stock numbered
  switches; the jars and the trophy statues are real. So the new work was the map, the room framework, a little art and
  Popo himself.
- **What it is now:** a white void about 2048 x 2048 pixels (the original room fits in a corner), red carpets from the
  centre to six buildings, each a room with a boss: Roshi's dojo (Roshi, plus Chiaotzu in co-op), the pirate airship
  (a crew, then General Tao), Frieza's ship (Frieza turning into Mecha Frieza; Frieza and King Cold in co-op; three
  rooms, the last a control room), the Namekian ship (Piccolo), the lab (Android 18; 17 and 18 in co-op), Broly's ship.
  Seven tiers of enemies outside, each lever bringing the next. Bosses get stronger the more lights are out, so the
  last room is the hardest in any order.
- **The hard limit:** sprite memory, not code. The Game Boy Advance has 32 KB for every moving body on screen, and an
  enemy holds its piece even off screen. So the void "refills": enemies you walk away from leave out of view and new ones
  walk in ahead, and it always feels full.
- **Mr. Popo (Ryan's spec):** "he teleports to keep distance from you and shoots blasts, and he has decent dodge."
  Nothing in the stock game fights like that; he was built on the tournament's move library: he never walks up, he
  throws fans of ki blasts and orbs that follow you, teleports away if you stay close, dodges one hit in three, rages at
  half health, and at zero he does not fall: "Enough. Popo has seen enough." Then the reward, and he offers to light the
  six lights again, harder.
- **Shaped by Ryan's playtests:** "i love the open area"; he could not find the rooms (the red carpets), the gate "just
  looks like a gate sitting in the middle of the room" (now a wall with a glowing portal), leaving by accident (now two
  questions, "Are you sure? You will lose all progress."): "they have to conquer all 6 bosses AND Popo in one run."
  Frieza's ship grew to three rooms because he asked for a control room.
- **Show:** `F:\DBZYoutube\FirstRun\run10.avi` (7:13, one whole run as Piccolo): Popo's opening tour of the
  buildings 0:00-1:25 ("Each lever puts out one light on Popo's gate", "Follow the red carpet"), the void's enemies
  1:30-2:00, the Namekian ship's fight 2:20-2:40, the portal 4:20, Popo's room 4:30 ("...how strong you are" 4:50), his
  fight 5:00-6:20, "Enough. Popo has seen enough" 6:30, the reward 6:40. `F:\DBZYoutube\FirstRun\run11.mp4` (1:25):
  Frieza's throne room fight 0:08-0:40, then the crystal room's find and the control room 0:52-1:20. Or the two Shorts
  (`hyperbolic_time_chamber_short_FINAL`, `mr_popo_trial_short_FINAL`). The plan's map sketch (`docs/time-chamber.md` 1)
  as a card.

### 19:00 Act 8: play-testing (1.5 min; reframed by Ryan, 2026-12-11)
- **Say:** "you cant make a game without actually play testing it yourself". What the AI can do: run the game headless,
  press buttons, take screenshots, read the game's memory to know what is going on; 105 tests after every change. What it
  misses: whether a fight is fun or too hard, whether a scene looks awkward (Hercule walking up for his line and walking
  away, 2026-11-05), two real people on two controllers (the co-op bugs from the sessions with his brother: pickups,
  resting heals, exits). So he plays it, through F-key save states in mGBA made fresh for each build (they break on every
  rebuild), each played through by the AI first, with `DROP-INS.txt` saying what each key is; that is how every clip in
  the video was filmed.
- **Show:** `LF\run-tests-timelapse.mp4` (or `run-tests-screenrecording.mp4`); a tiled screenshot sheet from one test;
  mGBA with `DROP-INS.txt`, an F key landing right before a scene.

### 20:30 Act 9: cutscenes that move (1.5 min)
- **Say:** your rule: never stagnant, every lineup has bodies, fits the story, smooth not overdone. 95 scenes were
  filmed and compared with how the anime staged them, then a fight toolkit was built (afterimage dashes, hit-stop,
  beam struggles) and about 50 scenes re-staged.
- **Show:** `LF\cutscene-before.mp4` then `LF\cutscene-after.mp4`.

### 22:00 Act 10: what working with an AI was really like (2 min)
- **Voiceover rewritten 2026-12-11** (Ryan: "doesnt sound like me ... not a natural flow"): one story in `docs/voiceover.md`:
  a change from his note to an F key, the notes that carry it between sessions, the misses, what it left him to do.
- **Say:** you decided, one decision at a time, from the player's side; Claude grounded answers in facts dug out of the
  game. Rules were written down and kept (never commit game data, dictated lines stay, never touch your emulator).
  The repo is its own memory: an index, a registry of every number used, a dated log.
- **Be honest about the misses:** portraits took three tries (a smoothing filter erased the eyes); the Vegito / Gogeta
  mix-up; the fly pad (Claude first used the world-map sign, you had to say "the red X sign is NOT the game's fly pad");
  the AI gets confidently wrong, which is why every change is tested. What only you could do: play it, judge the art,
  pick the stills, decide the story.
- **Show:** `LF\WorkingWithClaude-KrillinCave.mp4` (the chat and the result); scroll `CLAUDE.md`, `docs/ids.md`,
  `docs/log.md`.

### 24:00 Outro (45 s)
- **Say:** it ends with the Cell saga and its post-game; the Buu saga was planned and dropped to move on. What is next
  for the channel. Follow.
- **Show:** two players walking off (the end of `coop11`); the Eldrin end card.

### Capture status (2026-12-07)
Done: Ghidra (`LF\Ghidra-Screenrecording.mp4`), character select with the roster (`LF\run01.mp4`), the regression and
its time-lapse, the cutscene before / after, a Claude session (`LF\WorkingWithClaude-KrillinCave.mp4`), the stills
(`F:\DBZYoutube\FirstRun\making-of\stills`: 7 cards and the power-up GIF; map renders in `..\raw\maps`), the
two-player session (`LF\coop\`, table above), Time Chamber and Popo (raw run 10: a whole run with Popo; run 11: Frieza's ship's three rooms).

Still to do:
1. **The voiceover**, recorded last: the read-aloud draft is `docs/voiceover.md` (2026-12-07), every segment above in Ryan's voice with its picture cues.
2. *Optional:* a face cam for the cold open and the outro.
3. *Optional:* a retake of F4 (17 + 18) if the road's fight is wanted; the clip has only the talk.
4. *Optional:* Krillin picked at character select in one player (the tournament with the whole roster). **Filmed 2026-12-07:** `LF\krillin-select.mp4` (`dropins_showcase.py --extra` F4).
5. **Super Saiyan Hercule's unlock: filmed (2026-12-07).** Earned at the end of the Shenron wish scene after Cell. Clips:
   `LF\ssj-hercule-wish.mp4` (the whole wish scene to "Hercule has learned Super Saiyan!") and `LF\ssj-hercule-transform.mp4`
   (B: he turns gold). Keys: `dropins_showcase.py --unlock`.
6. *Capture:* the West City meeting (Hercule's offer to Piccolo: filmed 2026-12-07, `LF\west-city-mansion-deal.mp4`, `--extra` F3) ; Hercule's pose freezing the screen in two players
   is already in the two-player footage (Ryan, 2026-12-07).
8. **Filmed 2026-12-07:** the three-year skip with Hercule's Ki Blast (Ryan, 2026-12-07: "hercule gets ki blasts (which is new from
   the original)"): `--extra` F5 (the skip's scene to "Hercule has learned the Ki Blast!") and F6 (Hercule in the forest, B
   fires it); files `LF\three-year-skip.mp4`, `LF\hercule-ki-blast.mp4`.
9. *Planned by Ryan:* a whole-game playtest from a new game, filmed, to find and show bugs.
10. *Capture:* the 2015 laptop and the Raspberry Pi on the desk (a phone shot or a short pan), for Act 1.

**Video 2 (decided 2026-12-09, Ryan: "just note it for video 2. we will outline it later"):** a chapter-by-chapter
playthrough of the whole game showing every story change (what the original did, what changed), filmed from the
whole-game playtest above (bugs found can be part of it). Not outlined yet. Video 1 keeps its story highlights; its outro
can point to video 2.
7. Shorts from the session are handed to the Shorts session (7 planned: Cell splits, Hercule negotiates, the Gotenks
   challenger, the revive, the dinosaur, Broly in co-op, the Legend Rumble challenger).

---

## Part 1. The outline (video chapters)

### 0. The pitch (30 seconds)

- A Game Boy Advance game from 2003, *Dragon Ball Z: The Legacy of Goku II*, one player only.
- Now: two players at once, Hercule as a playable hero, new bosses, a World Tournament, a Time Chamber mode, a post-game.
- Built in 39 days (2026-10-16 to 2026-11-24), 684 commits, by Ryan directing and Claude writing the code.
- Nothing from the original game is in the repo: only our code, tools and notes. The build needs your own ROM.

**Show:** the stock title screen, then two characters fighting on one screen.

### 1. Day one: reading a game with no source code (Oct 16-17)

- There is no source. The ROM was opened in Ghidra (a decompiler) and the functions were named one by one.
- First finds: where the game reads the pad, and the player's state machine (idle, walk, dash, attack).
- The proof it could work: our own C code compiled and placed in empty space at the end of the ROM (the ROM is padded
  to 16 MiB, our code sits at `0x08800000`), with the game's own jump tables pointed at it.
- The rule that came out of it: decompile before guessing.

**Show:** Ghidra output next to the C in `src/coop/rom.h`; `tools/patch_rom.py`. **Docs:** `docs/rom-map.md`, `docs/engine.md`.

### 2. Player 2 (Oct 17)

- A second player entity with its own input, its own party slot, its own HUD panel.
- The game assumed one player everywhere. Each assumption was a bug: enemies only chased player 1, damage went to the
  wrong body, the camera followed one person, EXP went to one person.
- Fixes: enemies target the nearest player, a midpoint camera with a leash, kill EXP to whoever landed the last hit.
- The first real crash: player 2 dashing. The player's function table had 48 slots and we had copied too few.
- How player 2 connects: a keyboard or controller sent over TCP, a link cable mode, netplay, and later Parsec.

**Show:** `src/coop/player.c`, `input.c`, `camera.c`, `exp.c`; the first two-player footage. **Docs:** `docs/coop-design.md`.

### 3. Making co-op fair (Oct 17-20)

- Two players make the game too easy, so enemies scale, come in twins, and bosses bring a partner with a second bar.
- A downed partner can be revived: a countdown, hold A beside the body.
- Easy / Normal / Hard asked at a new game. One player or two asked at every start; player 2 can drop in and out.

**Show:** twin bosses with two HP bars; a revive. **Files:** `enemies.c`, `bosses.c`, `revive.c`, `difficulty.c`, `players.c`.

### 4. The wide screen detour (Oct 17)

- Two players need more room than 240 pixels. The ROM was taught to describe a wider view, and a fork of the mGBA
  emulator was patched to draw it.
- Windows blocked the unsigned build (Smart App Control), so the fork lives in WSL. That fork later became the test rig.

**Show:** wide view beside the normal view. **Docs:** `docs/widescreen.md`. **Files:** `wide.c`, `tools/mgba-wide/`.

### 5. Hercule becomes a hero (Oct 17 onward)

- The decision: "Canon plus Hercule". The real story stays; Hercule is in it. Nothing reveals him as the true hero yet.
- His stats, growth curve and four moves are a data patch (`data/hercule.json`), not hand edits.
- Super Saiyan Hercule: the game's sprite tables were relocated so new bodies could be added, then his body was
  cloned and recoloured, with a transformation that follows the stock rules (drain, turning back at zero energy).
- His Kamehameha pose was built from his own punch stance and Goku's beam arms.
- The power-up itself: first four code-drawn frames, then (2026-11-25) twelve, his own poses over flames drawn by PixelLab from his sprite.

**Show:** Super Saiyan Hercule transforming; the pose sheet. **Docs:** `docs/hercule.md`, `docs/sprites.md`. **Files:** `ssj.c`, `hercule.c`, `tools/spriteclone.py`, `tools/herculesprites.py`.

### 6. A bigger party (Oct 17-19)

- The game was hard-wired for six characters. The party block was moved to new memory and every place that assumed
  six was patched: saves, the switch screen, the status pages, the pause menu tabs.
- Now nine slots: Krillin, Android 16 (in one chapter), Super Saiyan 2 Gohan, plus a slot for the duel clone.
- Old saves still load on the bigger layout.

**Show:** the switch screen scrolling past six. **Docs:** `docs/party-8-slots.md`. **Files:** `party.c`, `party_save.c`, `switch.c`, `krillin.c`, `a16player.c`, `ssj2gohan.c`.

### 7. Writing new story into an old game (Oct 17-21)

- The game's scenes are bytecode. We wrote a dumper and an assembler (`lscript`) that round-trips every stock script,
  so scenes can be edited as text.
- A bridge from scripts into our C (`CoopCall`, 35 entries in the registry) for anything the script language cannot do.
- 24 chapter scripts, 11,466 lines: the opening, West City, Vegeta's clone duel (player against player), Piccolo's
  chapter, the Lookout, Gingertown, the island, Gero's computer with Android 16 as a player, the ten-day wait, the
  Cell Games, the wishes, the post-game.
- Rules that shaped it: lines Ryan dictated stay word for word; only who is being played appears in a scene; scenes
  change by who plays and whether it is one player or two.

**Show:** an `.lscript` file beside the scene it makes. **Docs:** `docs/scripts.md`, `docs/story.md`, `docs/story-rom.md`.

### 8. New bosses and new bodies (Oct 18-21)

- Android 16 as a boss with rocket punches and missiles; Android 13 beside 19 and Gero; Cooler as the forest spirit and
  his Namekian; Broly and Paragus on New Planet Vegeta; Super Android 13 as the post-game boss with homing orbs, a
  rage and an explosion.
- The art problem: no new art could be drawn by hand at scale, so bodies are built by code from existing ones (16's
  body plus 17's fight frames, recoloured part by part), and others are converted from the sequel, *Buu's Fury*,
  whose sprite format was decoded and translated (palette remap, recompression).
- 33 sprite ids in the registry beyond the stock 157.

**Show:** the sprite sheets, before and after a recolour. **Docs:** `docs/sprites.md`, `docs/art-audit.md`. **Files:** `android16.c`, `super13.c`, `tools/a16sprites.py`, `bossmodels.py`, `super13sprites.py`, `brolysprites.py`, `buu2log2.py`.

### 9. New places (Oct 18-25, Nov 5)

- The map format was decoded (layers, tiles, collision, exits, triggers) and a builder makes new maps from JSON specs.
- 33 map specs: the arctic route and its summit, the Broly arena, Papaya Island (six areas, from Buu's Fury), the Time
  Chamber's open area and its rooms.
- Some scenery is drawn by code: the Saiyan ship, the news van, the notice board, the Chamber's six entrances.
- New landmarks on the world map.

**Show:** `mapexport.py` renders; the ship. **Docs:** `docs/maps.md`. **Files:** `tools/maplib.py`, `mapbuild.py`, `shipart.py`, `chamberart.py`.

### 10. Testing a game without playing it (Oct 18 onward)

- The mGBA fork was turned into a headless runner: a text script presses buttons, checks memory, takes screenshots.
- 117 test scripts; the full regression is 103 of them run six at a time. It passed 103 of 103 on the current build.
- Drop-in savestates on F1-F9 so Ryan can jump straight to a scene.
- Debugging tools when something hangs: break on an address, watch a word, read the stack.
- Good bug stories for the video: savestates break after every rebuild (they hold code addresses); a leftover test
  launcher kept an old ROM mapped and crashed a new one; one animation call on a fresh actor never returns; a kit's
  beam freed while still in use (a jump to `0x1CF51CF0`).

**Show:** a test script, its tiled screenshot sheet, the 103 passes. **Docs:** `docs/testing.md`. **Files:** `tools/headless/`.

### 11. The World Tournament (Oct 24-31)

- Papaya Island from Buu's Fury as a place to land, walk and talk.
- An engine for brackets: 1 v 1, 2 v 2, a Royal Rumble, a 32-fighter Legend bracket, hidden challengers, unlocks, and a
  record kept on the save chip.
- Every opponent has a kit from a shared move library (beam, ball, homing, volley, wave, rush, teleport, heal, transform).
- Full-screen menus built from nothing: character select, the bracket animating, the unlock board.
- Team combos: two fighters fire one joint move, driven by step tables that are generated from a document Ryan edits.
- Fighters talk: rival lines, meeting yourself, team lines, an announcer whose calls never pause the fight.

**Show:** the bracket screen, a team combo, a Rumble. **Docs:** `docs/tournament.md`, `tournament-combos.md`, `tournament-dialogue.md`. **Files:** `src/coop/tny_*.c`.

### 12. The perfecting pass and playing with his brother (Nov 1-5)

- "Perfect what we have FIRST." A list of fixes worked as a team of sessions on separate branches, merged one by one.
- Real two-player sessions over Parsec turned up what tests cannot: player 2 could not pick up items, could not
  trigger exits or save pads, did not heal while resting. Each became a piece of code and a test.
- Performance work: frame time, the sprite memory a text box evicts.

**Show:** footage of the two of them playing. **Docs:** `docs/perfect-pass.md`. **Files:** `pickup.c`, `regen.c`, `agency.c`, `objroom.c`.

### 13. The Time Chamber as a game mode (Nov 5)

- A 2048 x 2048 open area with enemy tiers, six themed rooms with drawn entrances, levers and a gate with six lights,
  Mr. Popo as the hidden boss, and a loop that gets harder each time round.

**Show:** the open area, a room, Popo's fight. **Docs:** `docs/time-chamber.md`. **Files:** `chamber.c`, `popo.c`.

### 14. Cutscenes that move (Nov 6-13)

- Ryan's rule: never stagnant, every lineup has bodies, fits the story, smooth not overdone. Improve, never replace.
- Research first: 95 scenes filmed and rated against how the anime staged the same moment.
- A fight toolkit (`CoopCall 37`, `cine.c`): afterimage dashes, strikes with hit-stop, exchange flurries, power-ups,
  blasts, a beam struggle, kneel and fall, everyone turning to the speaker, a camera that follows.
- About 50 scenes re-staged with it, then rounds of Ryan's notes: the clone's fall and Vegeta's Big Bang, Android 16
  and Piccolo fighting Cell on the island, 17's absorption, Gohan and Hercule at the Cell Games.

**Show:** a scene before and after. **Docs:** `docs/cutscenes.md`, `docs/cutscenes/`, `docs/review-2026-11-06-cutscenes.md`.

### 15. Faces (Nov 12-24)

- Complaint: Android 13 and Super 13 wore recycled portraits. Three tries: repainted stock faces, then portraits drawn
  by code as shapes, then Ryan's own picked stills shrunk to 64 x 64 and mapped onto the game's 256 colours.
- The bodies were recoloured to match (Super 13's blue skin and orange hair, Paragus' cape and moustache).
- A good "it is harder than it looks" segment: a smoothing filter that erased the eyes, colours snapping to grey.

**Show:** the three versions side by side. **Files:** `tools/ppportraits.py`, `drawnportraits.py`, `portraitstills.py`.

### 16. How the two of us worked (the part people will ask about)

- Ryan decides, one decision at a time, from the player's point of view; Claude grounds each answer in facts from the ROM.
- Standing rules written down and kept: commit and keep going, never commit ROM data, never touch his emulator's keys,
  his dictated lines stay word for word.
- The repo is its own memory: an index, a registry of every number taken, a how-to, a dated log (176 entries).
- Many sessions at once on separate branches, each building into its own folder so they do not trip each other.

**Show:** `CLAUDE.md`, `docs/ids.md`, `docs/log.md`.

### 17. What is left

- The Buu saga was researched as chapters inside this ROM, and dropped on 2026-11-25 (Ryan: too much time, another project next). The game ends with the Cell saga and its post-game.
- The open items in Part 2.

---

## Part 2. The audit

### 2.1 Numbers (counted 2026-11-24)

| what | count |
|---|---|
| days, commits | 39 days (2026-10-16 to 2026-11-24), 684 commits (330 in October, 354 in November) |
| our C code | 56 `.c` files, 25,424 lines with headers (`src/coop/`) |
| Python tools | 93 files, 24,890 lines (`tools/`, `tools/headless/`) |
| story scripts | 24 `.lscript` files, 11,466 lines (`data/story/`) |
| new map specs | 33 (`data/maps/`) |
| test scripts | 117 in `tools/headless/`; 103 in the full regression |
| docs | 30 pages plus 3 research batches, 19,090 lines |
| registry (`docs/ids.md`) | 33 new sprite ids, 35 CoopCall entries, 47 test commands, 33 zone-15 areas, about 20 portrait rows |
| tracked files | 478; none is a ROM, save, savestate or image |

### 2.2 State of the build

| item | state |
|---|---|
| latest commit | `46d6e89` (digitized portraits), pushed to `origin/main`, `../log2` fast-forwarded |
| full regression | 103 of 103 pass on `46d6e89` |
| game in the mGBA folder | one build behind (`304e6b1`: hand-drawn portraits). The new ROM is built and waits for mGBA to be closed |
| played by a person | through chapter scenes and the tournament by Ryan alone on drop-ins; two-player sessions on 2026-11-01 and -02. The cutscene pass and everything since has been checked on film and by tests, and seen by Ryan only through the showcase keys |
| sound | never checked by Claude (headless tests have no audio) |

### 2.3 Finished and tested

Co-op core (player 2, camera, EXP, switching, pickups, agency, resting heal), difficulty and revive, one player and
drop-in, the nine-slot party and saves, Hercule and Super Saiyan Hercule, Krillin, Android 16 (boss and player), Super
Saiyan 2 Gohan, every story chapter through the Cell Games, the post-game (wishes, arctic, Super 13, ending), the Broly
side chapter, the tournament (all divisions, combos, dialogue, screens), the Time Chamber mode with Mr. Popo, the
cutscene toolkit and the re-staged scenes, the three portraits.

### 2.4 Built but waiting on Ryan

- His look at F5-F9 of the second showcase set.
- ~~Five review items from the cutscene pass, the clone duel's yell, Gohan's form at "I give up"~~: Ryan watched them on
  `dropins_showcase.py --review` (F1-F7) on 2026-12-06: "theyre good". All kept as built (the Solar Flare, the Final Flash, Vegeta's
  knee, the scream before the white, Goku's spirit; "FINAL FLASH!" stays; Gohan as now).
- The dialogue trim on the remaining cutscenes ("Not yet").
- ~~Android 13's white hair blends into the icy background of his new portrait~~: left as it is (Ryan, 2026-12-06).

### 2.5 Not built

- The Buu campaign: dropped 2026-11-25 (Ryan). The research stays in `docs/story-buu-rom.md`.
- The Time Chamber's trophy hall and panel.
- A real draped cape on Paragus' body (his white chest stands in for it).
- The combos' longer step tables.
- A two-PC netplay run has never been done; the wide view is test-rig only.
- Boss re-tuning for Android 13 once story levels are fixed; King Cold has no story fight set.

### 2.6 Where the docs disagreed with the repo (fixed in this commit unless noted)

- `docs/INDEX.md` listed `buu2log2.py` twice: the shorter row is removed.
- `docs/INDEX.md` called `docs/perfect-pass.md` "planned, nothing built". It is built and merged: reworded.
- `CLAUDE.md` still heads its status "Current phase (2026-11-01)" and stops at 2026-11-06. **Not changed**: it is the
  file every session reads first, so a rewrite should be Ryan's call. The true latest state is `docs/log.md`.
- `docs/log.md` "Open items" still lists Super Saiyan Hercule's icon, drain and revert rules as open. They were built
  in the perfecting pass (`tools/headless/ssj_hercule.txt` tests them). **Not changed**, noted here.

### 2.7 For the video itself

- The repo holds no game data, so anything shown from it is ours. Footage of the game and the three portrait stills
  are the original owners' work: the stills live in `roms/stills/`, outside git.
- Ready-made visuals: pose sheets (`tools/artsheet.py`), map renders (`tools/mapexport.py`), test screenshot sheets
  (`tools/headless/st_test.py`), portrait sheets (`tools/drawnportraits.py`, `tools/portraitstills.py`), the showcase
  keys (`tools/headless/dropins_showcase.py`).
- The dated log (`docs/log.md`) has the exact day and wording for any moment in the outline.
