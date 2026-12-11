# The Legacy of Hercule: the making-of voiceover (draft, 2026-12-07)

The read-aloud script for the long video, in Ryan's voice, following `docs/making-of.md` Part 0 (segment times, the
"Show" lists and the clip table are there). This is a draft for Ryan to change freely: it is his voice, so any line
can be cut or reworded. Lines in quotes inside the text are the game's own dialogue.

How to read it: one paragraph per take; pause at each `//` (a cut point for the edit). `[SHOW: ...]` is what the picture
is doing under the line, not something to read. About 2,800 words, about 18 minutes of speech at an easy pace; the
footage carries the rest of the ~25 minutes. `LF\` is `F:\DBZYoutube\LongFormVideo`, `EX\` is
`F:\DBZYoutube\FirstRun\exports`.

Numbers used (from `docs/making-of.md`, counted 2026-12-06): 52 days, about 700 commits, about 25,000 lines of C and
25,000 of Python tools, 36 new maps, 105 automatic tests, 9 party slots where the game had 6.

---

## 0:00 Cold open

(Ryan's open, 2026-12-09 and 2026-12-11, lightly shaped from his words: "i wanted to test claude's decompiling features so i
ended up modifying an old game from my childhood, and turn it into co-op..."; "the motivator for me to make this was to test
the decompiling features AND to have a co-op game to play with my brother, even if it was an old gba game")

[SHOW: the title screen and one player alone: an early run, `F:\DBZYoutube\FirstRun\run01.mkv` to `run05.mkv`]

I made this for two reasons. I wanted to test Claude's decompiling features, and I wanted a co-op game to play with my
brother, even if it was an old game. //

[SHOW: `LF\coop\coop01-twin-field` pairs on screen, then `LF\coop\coop05-cell-split` 0:47]

So I took the greatest Game Boy Advance game ever made and turned it into co-op. //

[SHOW: `EX\hercule_super_saiyan_short_FINAL.mp4` the power-up, then `EX\super13_unleashed_ANNOUNCEMENT_STYLE.mp4` the explosion]

And after two months of work, Dragon Ball Z: The Legacy of Hercule was almost ready.

[SHOW: hard cut to the title]

## 0:45 What it is now

[SHOW: the montage: `coop10` Champion banner 4:06, `coop09` bracket 1:27, `EX\hyperbolic_time_chamber_short_FINAL.mp4`,
`EX\mr_popo_trial_short_FINAL.mp4`, `EX\legendary_super_saiyan_short_FINAL.mp4`, Krillin's trophy]

So here's what's in it now. Two-player co-op, all the way through the story. Bosses double when there are two of you,
and if your partner goes down, you can bring them back. // Hercule as a real hero, with a gun, ki attacks, and a Super
Saiyan form. Krillin playable. New bosses the game never had: Android 16, Android 13, Super 13, Broly, Cooler. // A
World Tournament on Papaya Island with dozens of fighters. The Hyperbolic Time Chamber as its own game mode, with Mr.
Popo waiting at the end. And a post-game after Cell. //

It took 52 days. About 700 commits. Around 25,000 lines of new game code, and as much again in tools just to build and
test it. 36 new maps. // And one rule from day one: nothing from the original game is shared. This is a patch. You put
it on your own copy.

## 2:00 Act 1: why an old console is the easy way in (for anyone who wants to make a game)

(Ryan, 2026-12-09: the video is for developers who want to make their own game the easy way; the GBA's limits, and why a
2D sprite game is easier than 3D, then the fundamentals and what we actually did.)

[SHOW: the title screen; the game at 1x, a tiny 240 x 160 window on the desktop]

If you've ever wanted to make your own game, this is honestly one of the easiest places to start. // The Game Boy
Advance came out in 2001, and next to anything today it's tiny. The screen is 240 by 160 pixels. The processor runs at
about 16 megahertz. And every moving thing on the screen, every character, every enemy, every fireball, shares 32
kilobytes of sprite memory. //

[SHOW: a sprite sheet (the pose sheet in the stills), then a map render (`F:\DBZYoutube\FirstRun\making-of\raw\maps`), zoomed until the tiles show]

Those limits sound bad, but they're what makes it easy. Everything is 2D. A character is a small grid of pixels, a few
frames per move. A level is a grid of 8 by 8 tiles. // There's no 3D modeling, no rigging a skeleton, no lighting, no
shaders, no physics engine. If you want a new move, you draw a few frames. If you want a new room, you lay out tiles. //

The whole game is an 8 megabyte cartridge. That's small enough that you can actually understand all of it. // And the
tools are great. An emulator runs it on your PC, you can save at any frame, pause it, and look at every byte of
memory while it runs. //

[SHOW: the Time Chamber's open area full of enemies (`run10.avi` 1:30); a new sprite next to an old one]

The limits still bite, though, and you'll see them all through this video. // Every sprite in the game shares one
palette of 256 colours, so any new art has to be made out of colours that are already there. // That 32 kilobytes of
sprite memory decided how many enemies could be on screen in the Time Chamber. // And at 60 frames a second the
processor gets about 280,000 cycles per frame. Two players and a screen full of doubled enemies is right at the edge.

[SHOW: the laptop and the Raspberry Pi on the desk (capture: a phone shot or a short pan)]

And you don't need a powerful machine for any of this. I ran all of it on my laptop from 2015, with a new SSD put in,
and a Raspberry Pi alongside it to offload some of the work. // [Ryan: say what the Pi took on, in a few words.]

## 3:45 Act 2: how a game like this works, and how we got in

[SHOW: `LF\Ghidra-Screenrecording.mp4`]

First problem: there's no source code. All you have is the cartridge, and that's machine code. // So the first step is
a decompiler, Ghidra, which turns the machine code back into something a person can read. Not with names, though:
every function is just an address. So we named them one at a time. This one reads the buttons. This one is the
player's dash. This one spawns an enemy. //

[SHOW: a simple card: read buttons -> update everything -> draw, 60 times a second]

And once you can read it, a game like this turns out to be a few simple pieces. // There's a loop that runs 60 times a
second: read the buttons, update everything, draw the frame. // Everything that moves is an entity, and every entity
carries a list of functions: what it does each frame, what happens when it gets hit, how it draws. The player is one,
every enemy is one, a fireball is one. //

[SHOW: a sprite's frames; a map with its collision and its enemy and trigger records shown]

A sprite is a set of frames made of tiles, plus a palette. A map is a grid of tiles, a layer that says where you can
walk, and a list of what's placed on it: enemies, people, doors, triggers. // The story scenes are a tiny scripting
language. And a save file is just a block of memory written to the cartridge. // That's basically the whole game. //

[SHOW: `F:\DBZYoutube\FirstRun\making-of\stills\01_rom_map.png`, "Where the new game lives"]

So how do you add to it? A cartridge can hold up to 32 megabytes, and this game only uses 8. So we made it 16, and all
the new code, the new maps and the new art live in the new half. It's written in C, compiled for the Game Boy Advance's ARM chip, and then the
original game's own tables and calls get pointed at it. // Every feature you'll see in this video is that: new code in
the second half of the cartridge, with the original game calling into it.

## 6:30 Act 3: player 2

[SHOW: `F:\DBZYoutube\FirstRun\run01.mkv` "where it started", then `LF\coop\coop01-twin-field`]

The game was built for one player, and it assumed that everywhere. Every one of those assumptions turned into a bug.
// Enemies only chased player one. The camera followed one person. Experience went to one person. Player two couldn't
pick anything up or walk through a door. //

The very first crash was player two dashing. Remember that list of functions every entity carries? To make a second
player, we copied the player's. That list had 48 entries, and we'd only copied some of them. So the moment player two dashed, the game jumped into
nothing. //

[SHOW: `coop01` pairs on screen from 0:02]

Then there was a bigger problem: two players made the game too easy. So we made the twin rule. When two people play,
most common enemies come in pairs, and each one is tougher. // Except the Eggbots. Doubled, they were just
overwhelming and annoying, so they stay single. //

[SHOW: `coop05-cell-split` 0:47-0:55, then `coop06-semi-perfect-split` 0:57-1:02]

Bosses double too, and the story knows it. Fight Cell with two players and he says, "Two of you? Then two of me!" and
splits himself in half. // Semi-Perfect Cell does it too: "Two Saiyans against me? Then I'll even the odds." //

[SHOW: `coop02-gero-13` 0:08, the fight 0:18-1:13]

But we didn't want every boss fight to be two copies of the same guy. That gets old fast. So some bosses come with a
partner instead. // Dr. Gero needed one, so Android 13, a character from the movies who was never in this game, got
written into the main story right beside him. // And having him there is what let him come back in the post-game, as
Super 13. //

[SHOW: `coop07-broly` "KAKAROOOOOT!" about 1:42]

Broly comes with Paragus. Take Paragus down first, and Broly goes into a rage. //

[SHOW: `coop11-revive` 1:30-1:45]

And if your partner goes down, you can run over and revive them. //

I played most of this with my brother, him on a controller over Parsec. Tests can catch a lot, but the things that
only show up when two real people play, like picking up items, resting to heal, using the exits, came out of those
sessions.

## 9:30 Act 4: Hercule becomes a hero

[SHOW: `LF\west-city-mansion-deal.mp4`]

Now, why is it called The Legacy of Hercule? // It actually started as a co-op problem. In two-player, there always has
to be a companion beside you, wherever the story goes. Player two needs somebody to play. //

So we wrote a new first meeting in West City. Hercule sees Piccolo fly and wants to learn the trick, and offers him a
place to live: "Tell you what: you can stay at my mansion while you train. Forty rooms, a pool, room service!" //
Piccolo needs a roof for the next three years, so he takes the deal. And that's why Hercule follows Piccolo
everywhere. //

[SHOW: the pose freezing a screen of doubled enemies, from the two-player footage]

Then we started playtesting, and found something nobody expected. Hercule was the most overpowered character in the
game. // His move where he strikes a pose freezes every enemy on screen for a couple of seconds. And with a partner
beating on frozen enemies, it wins fights. // That's when it became The Legacy of Hercule. //

[SHOW: the gun; `LF\three-year-skip.mp4` ending on "Hercule has learned the Ki Blast!", then `LF\hercule-ki-blast.mp4`]

So we kept writing him in. He got a gun. And after the three-year time skip, he learns the Ki Blast, which he never
had in the original game, because he's spent those three years training with Piccolo. //

[SHOW: `LF\ssj-hercule-wish.mp4`: Yamcha's wish, Hercule's stomach at the TV station, then the notice]

And in the post-game, after Cell, Yamcha makes a wish to Shenron: "I wish we always had someone strong like Goku
around." // Cut to Hercule at the TV station. His stomach growls. "Huh? Must've been something I ate!" // And then:
"Hercule has learned Super Saiyan!" //

[SHOW: `LF\ssj-hercule-transform.mp4`]

The rule for the whole story was canon plus Hercule. The real story stays. Hercule is in it. //

[SHOW: the four-frame power-up next to the twelve-frame one, the pose sheet, the portrait]

Getting him to look right took three tries. The first Super Saiyan power-up was four frames, drawn by code: a recolour
and some rings. Then twelve frames, his own poses over flames. Then his own portrait, from a still I picked, with the
gold moustache and the blue eyes carried onto his sprite. // His Kamehameha pose was put together from his punch
stance and Goku's beam arms.

## 12:00 Act 5: new story and new bodies

[SHOW: a `.lscript` file beside its scene]

Scenes in this game are actually a tiny programming language. So we built a tool that turns them into text and back,
which means the story can be edited like a script. // When I dictate a line, it goes in word for word. And scenes
change depending on who you're playing, and on whether there's one player or two. //

[SHOW: `LF\coop\coop03-dinosaur`]

My favourite story edit: the worst part of the original game was carrying a dinosaur egg from a generator all the way
down to another area. // Now, you fight the mother dinosaur, right there by the generator. //

[SHOW: `LF\krillin-select.mp4`, then `LF\WorkingWithClaude-KrillinCave.mp4`]

Krillin is playable now. His sprites, his moves and his portrait all had to be wired in, and once we knew how, we did
the same for a whole roster of tournament fighters. // He even has his own quest: a level-50 barrier on Kame House
island, a fly pad out to Krillin's Cave, strong enemies, and a trophy at the end. //

[SHOW: the Buu's Fury sheet]

Characters this game never had got borrowed from the sequel, Buu's Fury. We decoded its sprite format and translated
it over. // That's also where one of my favourite bugs came from: the tournament's Majin Vegeta was wearing Vegito's
body, and Vegito was wearing Gogeta's. Two fusions that look almost the same at 32 pixels tall.

## 14:30 Act 6: the World Tournament

[SHOW: `coop08-papaya-board` 0:31, `coop09` menus 0:37, select 0:52, bracket 1:27]

The World Tournament on Papaya Island. Every menu, the bracket, the character select, the champion banners: all built
from nothing. // One versus one, and for two players, two versus two and a Royal Rumble, two against two against
two. Plus a 32-fighter Legend bracket. //

[SHOW: `coop09` banner 3:27, challenger 3:42, level-up 4:42]

Win a tournament and you go up a level, so it doubles as a way to grind. // And the first time you win each mode, a
challenger appears, and you fight them to unlock them. //

[SHOW: `coop10` round card 1:06, "New tournament fighter!" 2:31, banner 4:06; the board again]

There's a board outside the building that tells you how to unlock every fighter. //

## 16:30 Act 7: the Time Chamber and Mr. Popo

[SHOW: the stock Time Chamber room, then `F:\DBZYoutube\FirstRun\run10.avi` 0:00, Popo's opening tour]

In the original game, the Hyperbolic Time Chamber is one small room where you fight ten rounds of training. // I wanted
more than that. What I asked for was: this needs to be a super improved game mode, almost as cool as our tournament. //
A huge open area full of enemies, with rooms out in it. Beat a room's boss, pull a lever, and a light on a gate goes
out, and the enemies outside get harder. Six lights, six rooms, and behind the gate, Mr. Popo. //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 1:10-1:25, "Each lever puts out one light on Popo's gate", "Follow the red carpet"]

And here's the part I didn't expect. Everything I remembered was already in the cartridge. The gate with the lights
and the force beams is the one outside Dr. Gero's lab, and its six lights were already six separate pieces. The levers
are the game's own switches. The jars, the trophy statues: all there. // So the new work was the map, the rooms, a
little art, and Popo himself. //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 1:30-2:00, the void's enemies; the map sketch card]

The open area is about two thousand pixels square. The whole original room would fit in one corner of it. Red
carpets lead out to six buildings: Roshi's dojo, a pirate airship, Frieza's ship, the Namekian ship, a lab, and
Broly's ship. Each one is a room with a boss, and in co-op the boss brings a partner. //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 2:20-2:40, the Namekian ship's fight]

Every lever brings the next tier of enemies outside, seven of them. And the bosses get stronger the more lights are
out, so whichever room you save for last is the hardest one. //

The hardest limit wasn't code, it was memory. The Game Boy Advance has 32 kilobytes for every moving thing on the
screen, and an enemy keeps its piece of that even when it's off screen. // So the void refills: the enemies you walk
away from leave out of sight, and new ones walk in ahead of you. It always feels full, and it never runs out of room. //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 4:20, the portal; 4:30-4:50, Popo's room, "...how strong you are"]

Then Mr. Popo. I described him like this: he teleports to keep distance from you, he shoots blasts, and he has decent
dodge. // Nothing in the original game fights like that, so he's built on the tournament's move library. //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 5:00-6:20, the fight]

He never walks up to you. He throws fans of ki blasts and orbs that follow you. Stay close to him too long and he
vanishes and reappears across the room. He dodges about one hit in three. At half health he gets angry. // And at zero,
he doesn't fall. "Enough. Popo has seen enough." //

[SHOW: `F:\DBZYoutube\FirstRun\run10.avi` 6:30-6:50, the reward]

You get your reward, and then he offers to light all six lights again, harder, for another run. //

[SHOW: `F:\DBZYoutube\FirstRun\run11.mp4` 0:08-0:40, Frieza's throne room; 0:52-1:20, the crystal room and the control room]

A lot of it came from playing it. I loved the open area, but I couldn't find the rooms, so now there are red carpets.
The gate just looked like a gate sitting in the middle of the room, so now it's a wall with a glowing portal. // And
leaving was too easy, so now it asks twice: "Are you sure? You will lose all progress." You have to beat all six bosses
and Popo in one run. // Frieza's ship grew to three rooms, because I wanted a control room. //

[SHOW: the trophy hall]

And there's a trophy hall: statues of the playable characters, and each one is a fight.

## 19:00 Act 8: play-testing

(Ryan, 2026-12-11, rewritten to his framing: "you cant make a game without actually play testing it yourself", what the AI
can do, what it misses, and the F-key save states for play-testing specific parts.)

[SHOW: `LF\run-tests-timelapse.mp4`, then a tiled screenshot sheet from one test]

You can't make a game without actually play-testing it yourself. // The AI can do a lot of it. It runs the game in an
emulator with no window, presses the buttons, takes screenshots, and reads the game's memory to understand what's going
on: where the player is, how much health a boss has left, which scene is running. We ended up with over a hundred of
those tests, and they run after every change. //

[SHOW: a cutscene from the review footage; `LF\coop\coop11-revive`]

But there's a lot it misses. It can't tell if a fight is fun, or way too hard. It can't tell if a cutscene looks
awkward, like Hercule walking up for his line and then just walking away. // And it can't play like two real people on
two controllers. A lot of the co-op bugs, like player two not being able to pick things up, only showed up when my
brother and I played it. //

[SHOW: mGBA with `DROP-INS.txt` beside it; pressing an F key and landing right before a scene]

So I have to play it. But I'm not replaying the whole game every time something changes. // So we use mGBA, the
emulator, with save states on the F keys. With every new build, the AI makes a fresh set: F1 drops me right before one
scene, F2 right before a boss, and so on, with a note saying what each one is. Then I load them up and play-test just
those parts. // Save states break every time the game is rebuilt, so the AI makes new ones each time, and plays each
one through itself before I load it. That's how every clip in this video was filmed.

## 20:30 Act 9: cutscenes that move

[SHOW: `LF\cutscene-before.mp4`]

Then the cutscenes. My rule: never stagnant, every lineup has bodies in it, it fits the story, and it's smooth but not
overdone. //

[SHOW: `LF\cutscene-after.mp4`]

95 scenes got filmed and compared against how the anime staged them. Then we built a toolkit for fights in cutscenes,
afterimage dashes, hit-stop, beam struggles, and re-staged about 50 of them.

## 22:00 Act 10: what working with an AI was really like

(Rewritten 2026-12-11 for a natural flow, Ryan: "doesnt sound like me ... not a natural flow". One story: how a change
went day to day, how it kept track over two months, where it went wrong, what that left for him.)

[SHOW: `LF\WorkingWithClaude-KrillinCave.mp4`]

So what was it actually like working with an AI on this? // Honestly, it worked a lot like directing. I'd play the
game, write down what I didn't like or what I wanted, and tell Claude. Something like, "Hercule should learn Super
Saiyan after the Shenron wish." Then it would dig through the game's code to figure out how, build it, test it, and put
it on an F key for me to try. And we'd go back and forth like that, one thing at a time. //

[SHOW: scroll `CLAUDE.md`, `docs/ids.md`, `docs/log.md`]

What made it work over two months is that everything gets written down. It doesn't remember our last conversation on
its own, so the project keeps its own notes: the rules I gave it, like never share the game's data and keep my lines
word for word, a list of every number it's used in the game, and a log of every change. Every new session reads those
first and picks up right where we left off. //

It definitely got things wrong. The portraits took three tries, because a smoothing filter kept erasing the eyes. It
mixed up Vegito and Gogeta. And the first time I asked for a fly pad, it used the red X sign on the world map, and I had
to tell it, "the red X sign is NOT the game's fly pad." // And it'll sound sure of itself when it's wrong, which is why
everything gets tested, and why I still play it myself. //

But that's kind of the point. It handled the code, and I got to spend my time on the parts I actually care about:
playing it, deciding the story, and how it looks.

## 24:00 Outro

[SHOW: two players walking off, the end of `coop11`]

It runs through the Cell saga and its post-game. // [Ryan: what is next for the game and the channel; the plan's draft
says the Buu saga was planned and set aside to move on, so say it the way you want it said.] //

If you want to see where it goes next, follow along.

[SHOW: the Eldrin end card]
