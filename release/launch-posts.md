# Launch posts for v1.0

The click-and-paste version of everything below, with step-by-step instructions per site, is `LAUNCH.html` in the upload
kit (`build/release/upload-kit/` in the play checkout).

Drafts for each site. Before posting, replace the placeholders:

- `[ITCH_URL]`: the itch.io page, once made.
- `[GITHUB_URL]`: the public release repo, once made.
- `[VIDEO_URL]`: the making-of video.

Never link a ROM or say where to get one. Every page links only to the patch.

The order that works: the itch.io page first (it hosts the zip), then the GitHub release with the same zip, then the
posts, each pointing to itch.io.

---

## The USA ROM line (Ryan, 2026-12-20: every post must say it)

Near the top of every post, page and video description:

> **You need the USA version of the ROM.** The patch only works on *Dragon Ball Z: The Legacy of Goku II* (USA). European and other versions will not work. Bring your own copy; no ROM is included or linked.

## The how-to-play text (added 2026-12-20)

The live itch.io page and GitHub README carry a full guide (install, 1 player, 2 players, online, controls, tips,
troubleshooting); they are newer than the drafts below. The forum posts in `LAUNCH.html` carry these shorter ones.

GBAtemp and Kanzenshuu (BBCode):

```
[b]Install[/b]
[list=1]
[*]Download the zip and unzip it.
[*]Open Rom Patcher JS (https://www.marcrobledo.com/RomPatcher.js/) in your browser.
[*]Choose your own USA ROM as the ROM file and [i]legacy-of-hercule-v1.0.6.bps[/i] as the patch file, then press Apply patch.
[*]Open the patched game in your emulator and start a new game. Saves from the original don't work with the mod.
[/list]

[b]1 player[/b]
Any GBA emulator works. Press A at "How many players?".

[b]2 players on one Windows PC[/b]
[list=1]
[*]Install mGBA 0.10 or newer and Python 3 (tick "Add python.exe to PATH").
[*]Open the patched game in mGBA, then Tools > Scripting > File > Load script, and pick [i]p2_input.lua[/i] from the two-player folder.
[*]Double-click [i]Player2-Windows.bat[/i] and leave its window open.
[*]Player 2 uses an Xbox-style controller or the keyboard (I J K L to move, O = A, U = B).
[*]Press B at "How many players?".
[/list]
[b]2 players on one Mac[/b]
[list=1]
[*]Install mGBA 0.10 or newer. Load [i]p2_input.lua[/i] the same way.
[*]In Terminal, type bash and a space, drag [i]Player2-Mac.command[/i] onto the window and press Return. It needs Python 3 and installs pygame the first time.
[*]Player 1 uses the keyboard, player 2 uses a controller. Press B at "How many players?".
[/list]
The Mac setup is new and hasn't been played through with a real controller yet, so reports are welcome.

[b]2 players online[/b]
The game runs on the host's computer and the friend joins through Parsec with their own controller.
```

Reddit and Romhack Plaza (Markdown):

```
**How to play**

1. Patch your own USA ROM with the .bps from the zip, using Rom Patcher JS in your browser. Start a new game.
2. **1 player:** any GBA emulator. Press A at "How many players?".
3. **2 players on Windows:** load the included script in mGBA, double-click the player 2 helper (needs Python 3), and press B at "How many players?". Player 2 uses a controller or the same keyboard.
4. **2 players on a Mac:** same script, then run the included Mac helper from Terminal with "bash". Player 2 uses a controller. This is new and hasn't been played through with a real controller yet.
5. **Online:** the host runs the game and a friend joins through Parsec.

The download page has the full steps, controls and troubleshooting.
```

## 1. itch.io

**Create new project**

- **Title:** The Legacy of Hercule
- **Project URL:** `legacy-of-hercule`
- **Short description / tagline:** A two-player co-op ROM hack of Dragon Ball Z: The Legacy of Goku II for the GBA.
  Hercule is playable.
- **Classification:** Game mods (where itch lists other ROM hacks). **Kind of project:** Downloadable.
- **Release status:** Released.
- **Pricing:** No payments. It is a free fan project, so leave donations off as well.
- **Uploads:** `legacy-of-hercule-v1.0.6.zip`. Tick Windows, macOS and Linux (the patch is the same everywhere).
- **Genre:** Action (or Role Playing).
- **Tags:** romhack, gba, game-boy-advance, co-op, local-co-op, dragon-ball-z, fan-game, action-rpg, 2-player,
  pixel-art
- **Community:** turn on Comments, which is where players report problems (the manual sends them there).
- **Screenshots and cover:** the upload kit, `build/release/upload-kit/` in the play checkout (not in git). It has
  `cover-630x500.png`, `social-preview-1280x640.png`, nine stills in `screenshots/`, the public repo's files in
  `github-repo/`, and `UPLOAD-STEPS.md`.

**Description (paste as is)**

> The Legacy of Hercule is a free fan mod of *Dragon Ball Z: The Legacy of Goku II* (GBA, USA). It adds a second
> player, makes Hercule playable, and adds new chapters, bosses and side modes.
>
> **This is a patch, not a game.** You need your own copy of the original game (USA version) and a free patcher.
> The zip's README walks you through it.
>
> **What's in it**
>
> - **Two-player co-op** on one screen, each player with their own character, health bar and EXP. With two players,
>   enemies come with a twin, bosses come in pairs, and a downed partner can be revived.
> - **Hercule is playable**, with his own moves and a Super Saiyan form after the Cell Games. Krillin and, for a while,
>   Android 16 are playable too.
> - **The story through the Cell saga and after it:** a future prologue with old Hercule, Vegeta's duel with his
>   clone, the ten days before the Cell Games, the Games played fight by fight, the Dragon Ball wishes, a climb through
>   the Arctic to Super Android 13, and an ending.
> - **The World Tournament on Papaya Island:** 1 v 1, 2 v 2 and a Royal Rumble, five tiers, fighters to unlock, and
>   team combos for two players.
> - **The Hyperbolic Time Chamber**, six rooms with a boss in each and Mr. Popo behind the gate.
> - **The Broly chapter, Gero's computer, the trophy hall and Krillin's cave.**
> - **Easy, Normal and Hard**, chosen at a new game.
>
> **How to play**
>
> 1. Patch your ROM with the `.bps` file. The easiest way is Rom Patcher JS in your browser. Flips works too, and so
>    does mGBA's soft-patching.
> 2. **Alone:** open the patched game in any GBA emulator.
> 3. **Two players:** use mGBA 0.10 or newer on a computer. Player 2's controller goes through a small script and a
>    helper program, both in the zip. To play with a friend somewhere else, one of you hosts and the other joins
>    through Parsec.
>
> Two players on Windows is how the game was played and tested. The Mac helper is new and has not been played
> through yet. RetroArch and phone emulators run one player only.
>
> **Base ROM:** Dragon Ball Z - The Legacy of Goku II (USA), SHA-1 `18e0715dec419f3501c301511530d2edcd590f8b`.
> Other versions will not patch.
>
> **Known issues:** some balance numbers are first passes (the tournament, the Time Chamber, boss health on each
> difficulty). Real GBA hardware and the link cable are untested. Found something? Leave a comment with what you
> did, where you were, and whether you played alone or with two players.
>
> How it was made: [VIDEO_URL]
>
> Made by Eldrin Studios with Claude (Anthropic). Art imported from *Dragon Ball Z: Buu's Fury* (Webfoot
> Technologies / Atari).
>
> This is a free, non-commercial fan project, not affiliated with, endorsed by or sponsored by Bandai Namco, Toei
> Animation, Funimation, Webfoot Technologies, Atari or Nintendo. Dragon Ball, Dragon Ball Z and all related names,
> characters and art belong to their owners (Bird Studio / Shueisha, Toei Animation and their licensees). The zip
> contains no game ROM.

---

## 2. GitHub release repo

A **new, separate public repo** (for example `legacy-of-hercule`), not the development repo. The dev repo's history
holds your name and email on every commit, plus local paths. The new repo holds only:

- `README.md`: a copy of `release/README.md`
- `CHANGELOG.md`
- `LICENSE` or `NOTICE`: the disclaimer from the README's section 12
- no code history, no ROMs, no `.bps` in git (the zip goes on the Release)

**Release:** tag `v1.0`, title `The Legacy of Hercule v1.0`, attach `legacy-of-hercule-v1.0.6.zip`.

**Release notes (paste)**

> The first public release of The Legacy of Hercule, a two-player co-op ROM hack of *Dragon Ball Z: The Legacy of
> Goku II* (GBA, USA).
>
> Download `legacy-of-hercule-v1.0.6.zip` below. It holds the BPS patch, the manual, and player 2's helper files. You
> need your own copy of the original game. See the README for patching and two-player setup.
>
> Base ROM SHA-1: `18e0715dec419f3501c301511530d2edcd590f8b`
> Patched ROM SHA-1: `e44abc2fdbd68fc996998b78bf5689974780529e`
>
> What changed: see CHANGELOG.md.
> Report problems in Issues, saying what you did, where you were, and whether one or two players.

Turn on Issues. That makes "report on the download page" work here too.

---

## 3. GBAtemp

**Forum:** GBA homebrew and hacking, or the ROM Hacking, Translations and Utilities section.
**Thread title:** [Release] The Legacy of Hercule v1.0: two-player co-op hack of DBZ: The Legacy of Goku II

> The Legacy of Hercule is a ROM hack of *Dragon Ball Z: The Legacy of Goku II* (USA) that adds same-screen two-player
> co-op, makes Hercule playable, and adds new chapters and side modes.
>
> **Features**
> - Two players with their own character, health bar and EXP; twin enemies, boss pairs and revives with two players
> - Playable Hercule (with a Super Saiyan form), Krillin and Android 16
> - New story through the Cell saga and after it: a future prologue, the ten days before the Cell Games, the Games
>   fight by fight, the Arctic, Super Android 13, an ending
> - World Tournament (1 v 1, 2 v 2, Royal Rumble), Hyperbolic Time Chamber, Broly chapter, trophy hall
> - Easy / Normal / Hard
>
> **Technical**
> - BPS patch on the USA ROM (SHA-1 `18e0715dec419f3501c301511530d2edcd590f8b`). The result is a 16 MiB ROM with the
>   original header (`ALFE`), so emulators and flash carts pick the same save type.
> - One player runs on any emulator. Two players need mGBA 0.10+ with a Lua script and a small helper
>   (Windows and Mac). Remote play works through Parsec.
> - The code is new C compiled into the expanded ROM, with hooks into the original engine (decompiled with Ghidra).
>
> Download: [ITCH_URL] (mirror: [GITHUB_URL])
> How it was made: [VIDEO_URL]
>
> Untested: real hardware and the link cable. Bug reports welcome in this thread.

---

## 4. Romhack Plaza (and ROMhack.ing)

Romhacking.net closed submissions in 2024. Romhack Plaza (romhackplaza.org/submit) is the active database; ROMhack.ing was
read-only when last checked, so look for a submit option there and skip it if there is none.

**Submit a hack.** Fill in these fields:

- **Game:** Dragon Ball Z: The Legacy of Goku II (GBA). Pick the USA entry.
- **Title:** The Legacy of Hercule
- **Version:** 1.0
- **Category / modifications:** Gameplay, Story, Graphics, Multiplayer (whichever the form offers)
- **Base ROM hash:** SHA-1 `18e0715dec419f3501c301511530d2edcd590f8b` (CRC32 `204142e1`)
- **File:** `legacy-of-hercule-v1.0.6.zip` (if the form wants the patch only, `legacy-of-hercule-v1.0.6.bps`)
- **Description:** the itch.io description's first three sections, from the intro down to "How to play".
- **Screenshots:** the same stills as itch.io.

The site checks submissions by hand, so it may take a few days to appear.

---

## 5. Reddit

Read each subreddit's rules before posting. Some ban self-promotion, or allow it only on set days. Post once per
sub, a few hours apart, and reply to comments.

**r/romhacking**, title: *I made a two-player co-op ROM hack of DBZ: The Legacy of Goku II (playable Hercule, new
chapters)*

> v1.0 of The Legacy of Hercule is out. It's a hack of the GBA's Legacy of Goku II that adds same-screen two-player
> co-op (with twin enemies, boss pairs and revives), makes Hercule, Krillin and Android 16 playable, and adds new
> chapters after the Cell saga, a World Tournament, the Time Chamber and a Broly chapter.
>
> It's a BPS patch for the USA ROM. One player runs on any emulator; two players need mGBA plus a small helper
> (Windows and Mac), and Parsec works for playing remotely.
>
> Download: [ITCH_URL]
>
> I also made a video on how it was built (decompiling with Ghidra and working with Claude): [VIDEO_URL]
>
> Bug reports and balance feedback welcome.

**r/dbz** (check its rules for fan games first), title: *I made a co-op version of The Legacy of Goku II where you can
play as Hercule*. Use the same body without the technical paragraph.

**r/GameboyAdvance**, title: *The Legacy of Goku II, now with two-player co-op (fan ROM hack, v1.0.6)*. Use the r/romhacking body.

---

## 6. Kanzenshuu

**Forum:** Fan-Created Works (viewforum.php?f=6). New accounts are approved by hand, which can take days: register early.
**Thread title:** The Legacy of Hercule: a two-player co-op hack of The Legacy of Goku II (v1.0.6)

> I've released a fan ROM hack of *The Legacy of Goku II*. It adds same-screen co-op for two players and makes Hercule
> playable, along with Krillin and Android 16.
>
> The story follows the original through the Cell saga with new and re-staged scenes. It adds a future prologue with
> old Hercule, Vegeta's duel with his clone, Dr. Gero's lab, and the ten days before the Cell Games (Roshi's dojo,
> Cooler on New Namek, a Broly chapter on New Planet Vegeta). The Cell Games play out fight by fight, and afterwards
> come the Dragon Ball wishes, a climb through the Arctic to Super Android 13, and an ending. Separately there's a World
> Tournament on Papaya Island (1 v 1, 2 v 2 and a Royal Rumble), the Hyperbolic Time Chamber with Mr. Popo, and a
> trophy hall where the trophies you find fight you.
>
> It's a patch for the USA cartridge's ROM. Bring your own copy. Download and setup: [ITCH_URL]
>
> Feedback on the story scenes especially welcome.

---

## 7. YouTube

**Making-of video description:** add near the top.

> ▶ Play it: The Legacy of Hercule v1.0 (free patch, needs your own USA version ROM): [ITCH_URL]

**Pinned comment**

> The Legacy of Hercule v1.0 is out: [ITCH_URL]. It's a patch for the USA Legacy of Goku II ROM, with one or two
> players. Setup is in the README inside the zip. Post bugs on the itch.io page.

**Shorts:** add the same link line to the descriptions of the Shorts already posted.
