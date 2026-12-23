# Changelog

## v1.0.6 (2026-12-22)

Android 16's chapter, reworked: a new boss in Gero's bunker, Bulma's Dragon Radar at the end, and a lower barrier on
the Dragon Ball hunt. Your save from a save pad carries over, including one made inside 16's chapter. **Emulator
savestates (quick saves) from an older version do not:** save at a save pad in the old version first, then update.
Give the new ROM the same file name as the old one, so the emulator finds your save.

- During the ten days before the Cell Games: if you watched Cell's TV announcement before talking to Bulma in Dr.
  Briefs' workshop, Android 16's chapter could start before Bulma's talk. Talking to her then brought Goku in and
  sent you to Kami's Lookout in the middle of the chapter. Android 16's chapter now starts after Bulma's talk,
  whichever order you do the two in.
- Android 16 now joins at the level of your strongest fighter, with his own boost on top. Before, he copied
  Krillin's level, which stays low unless you play Krillin, so 16 could be weaker than the enemies of his chapter.
  A save made inside his chapter gets the stronger 16 when you load it.
- Android 16's chapter no longer has the two generator scenes at the waterfalls. When you land in the
  Northern Mountains, 16 tells you where Gero's computer is and which way to go.
- At the sealed cave in Android 16's chapter, 16 now walks up to the rocks and blasts them, and the rocks are
  gone afterwards (they stayed on screen before, though you could walk through them).
- Gero's bunker in Android 16's chapter has a new boss: Android 13 is there in place of the two Android 19s. He is
  much stronger than before and calls in three rounds of four robots during the fight. You can fight the robots or
  ignore them. When he is beaten he knocks you down with a big blast and escapes.
- At the end of Android 16's chapter, Bulma gives you the Dragon Radar and tells you to find the seven Dragon Balls
  and bring them to Dende on Kami's Lookout.
- Fixed: a piece of a text box showed at the right edge of the screen while Android 16 watched the birds.
- Android 16's Rocket Punch now shows him from behind when he fires it north. Before, he faced the camera.
- The barrier on the way to the Dragon Ball in the Snowy Highlands now lets anyone through at level 25. It
  needed Goku at level 40 before.
- Krillin also catches up to your strongest fighter's level when Android 16's chapter starts. He was usually
  still at level 1, and you play him in that chapter with two players and after it.
- When Goku joins on Kami's Lookout, he now says that Dr. Briefs wants you in his workshop at Capsule Corporation.
- While Android 16's chapter runs, the world map shows one story star (Dr. Gero's lab). West City's star comes
  back after the chapter, for Bulma's Dragon Radar.

## v1.0.5 (2026-12-21)

A new look for a boss, from players' comments. Your save from a save pad carries over. **Emulator savestates (quick
saves) from an older version do not:** save at a save pad in the old version first, then update. Give the new ROM the
same file name as the old one, so the emulator finds your save.

- Super Android 13 has a new look: the Super Android 13 that was cut from *Buu's Fury*, found in a prototype of that
  game, with his own moves and his own death. He was a recoloured Broly before. His fight is unchanged.

## v1.0.4 (2026-12-21)

Fixes from a player's report. Your save from a save pad carries over. **Emulator savestates (quick saves) from an older
version do not:** save at a save pad in the old version first, then update. Give the new ROM the same file name as the old
one, so the emulator finds your save.

- Fixed: capsules and Senzu beans used from the pause menu never ran out.
- Fixed: using them also changed hidden story progress, which could skip things such as the Cooler fight or a Missing
  Namek. Loading an older save repairs what it can: some of those may be there to do again.
- Fixed, two players: an item used from player 2's pause menu went to player 1's character. It now goes to player 2's.
- Fixed, two players: after a revive, enemies chased that player but never attacked, and nothing could hurt them until the
  next area.

## v1.0.3 (2026-12-21)

Crash fixes in the story, for one and two players. Your save from a save pad carries over. **Emulator savestates (quick
saves) from an older version do not:** save at a save pad in the old version first, then update.
Give the new ROM the same file name as the old one, so the emulator finds your save.

- Fixed: the game crashed after the first fight with Cell if Piccolo won it as Super Namek. The scene on Android 17's
  island had the same mistake.
- Fixed: a bad command when Goku lands on Earth, which could crash the game on some emulators.
- Fixed: Piccolo stood still through the end of the androids' highway fight if he was Super Namek, with the same bad commands.
- The game no longer crashes when a scene asks a character for a pose they don't have, or moves someone who isn't there.
- The Mac helper's message is clearer when it has to try the Mac's own Python.

## v1.0.2 (2026-12-20)

A small fix for two players. The game itself has not changed, so saves and savestates carry over.

- Loading `p2_input.lua` twice now shows a clear message. Before, on Windows, the second copy silently kept player 2
  out; on a Mac it showed a confusing error. If it happens: File > Reset in the Scripting window, then load it once.
- The Mac launcher says so when it moves on to the Mac's own Python.

## v1.0.1 (2026-12-20)

Fixes for two players, mostly on a Mac. The game itself has not changed: the patched ROM is the same as v1.0's, so
saves and savestates carry over. If you play alone, there is nothing to update.

- Player 2 now always leaves a few seconds after their helper closes. On a Mac they stayed, still holding their last
  buttons.
- `Player2-Mac.command` recovers from a failed pygame install, and uses the Mac's own Python when Homebrew's refuses.
- Clearer steps for the Mac in the manual.

## v1.0 (2026-12)

The first public release. Compared with the original *Dragon Ball Z: The Legacy of Goku II* (USA):

**Two players**
- A second player on the same screen, with their own character, health bar, EXP and pause menu.
- "How many players?" is asked each time a game starts or loads.
- Most enemies come with a twin, and bosses come in pairs, when two play.
- A downed player can be revived by their partner within 60 seconds.
- Player 2 switches characters with Select; either player can use save pads, doors and flight spots.
- Story duels between the two players.
- Played with mGBA and a small helper program on Windows or Mac; a far-away friend joins through Parsec.

**Characters**
- Hercule is playable, with his own moves (Flash, Ki Blast, Gun) and a Super Saiyan form after the Cell Games.
- Krillin is playable, and Android 16 for a while.
- Super Saiyan 2 Gohan joins at the Cell Games.

**Story**
- A future prologue with old Hercule, new and re-staged scenes through every chapter.
- Vegeta's duel with his clone, Android 13 with Dr. Gero, twin boss fights.
- The ten days before the Cell Games: Master Roshi's gym and dojo, Cooler on New Namek, the Broly chapter on New
  Planet Vegeta, and "Gero's computer" with Krillin and Android 16.
- The Cell Games played out fight by fight.
- After Cell: the Dragon Ball wishes, a climb through the Arctic, Super Android 13, and an ending.
- Scenes show only the characters being played, alone or in co-op.

**New modes**
- The World Tournament on Papaya Island: 1 v 1, 2 v 2 and Royal Rumble, five tiers, fighters to unlock (many from
  *Buu's Fury*), team combos for two players, and hidden challengers.
- The Hyperbolic Time Chamber: a huge training area, six rooms with bosses, a gate with six lights, and Mr. Popo.
- The trophy hall: statues for the trophies you find, each one a fight.
- Krillin's cave, behind a level-50 barrier.

**Other**
- Easy, Normal and Hard difficulty, chosen at a new game.
- The journal and a world-map star always show where to go next.
- New portraits, sprites and maps.
