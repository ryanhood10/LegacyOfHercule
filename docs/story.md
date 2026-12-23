# The Legacy of Hercule: the story plan

This file is the current plan: Ryan's decisions, chapter by chapter. What the stock ROM does (scenes,
maps, flags, speaker ids, quotes) is in `docs/story-rom.md`; superseded options, cost estimates and
investigation notes are in `docs/story-archive.md`. Chapter specs and scripts are `data/story/*.json`
and `*.lscript` (format in `docs/scripts.md`, applied in the order listed in `data/hercule.json`
"story"). Game facts come from the script dump (`python tools/script_dump.py map ZONE AREA`, all
maps in `build/scripts/` after a full dump), the quest table and Ghidra.

## 0. Status and how to resume (2026-10-21; update 2026-10-31; 2026-12-19)

**2026-12-19: the public release (`docs/release.md`).** The story is finished as it stands: it ends with the Cell saga
and its post-game. The Buu's Fury campaign (section 6) was dropped on 2026-12-06 (Ryan: "it would take too much time
and we have another project to do"); the no-reveal rule stays as it is. Super Saiyan Hercule is learned at the end of the
Shenron wish scene (2026-12-07, `docs/hercule.md` 3b). Since 2026-11-05 the Time Chamber mode replaces the training
waves (`docs/time-chamber.md`). Where the older notes below say the Buu phase is next, this paragraph holds.

**Since 2026-10-21 (2026-10-31):** the story is as below; the work since has been the World Tournament on Papaya
Island (`docs/tournament.md`: planned 2026-10-24, built and play-tested from 2026-10-25, its team combos added
2026-10-31 in section 25). The drop-ins are F1-F9 (F8 Papaya Island early in the story, F9 the waiting room with
every tier open; `build/play/DROP-INS.txt`). Next is Ryan's playtest notes on the tournament, then its open points
(`docs/tournament.md` 24); the Buu's Fury phase (section 6) was then the story's next step (dropped 2026-12-06).

**Mode: playtest.** Everything through the post-game is built and tested headless, in co-op and with
one player. Ryan is playing it alone (mostly as Krillin) through the drop-in savestates F1-F7 in
`build/play` (`tools/headless/dropins.py`, `docs/testing.md` "Drop-in savestates") and gives feedback
scene by scene; every round so far is built, merged and pushed (`docs/log.md` 2026-10-20 / 21: Gohan
flying into scenes, old Hercule beside Trunks, Gero's empty table, the Cell Games gate / pans / beam
clash / tougher Cells and Juniors, Super 13's health and transformation, Goku's halo, last-hit EXP,
16 selectable until the Games, the dojo, Super Saiyan 2 Gohan's speed, duel endings, Android 16's
moves, the big Saiyan ship with its door and the cast riding along). Not yet played by people: two
players together, and whether the new difficulty numbers feel right. Next: more playtest feedback,
then the Buu's Fury phase (section 6), planned in chat (dropped 2026-12-06).

**Offered polish, all wanted since 2026-11-01 (the plan: `docs/perfect-pass.md` 3; build after the two-player playtest):** the story's lead
missing from scenes other than the Frieza stretch when someone else plays; the Gero rubble and bunker
scenes show no Krillin or 16; Gohan's Super Saiyan 1 only from the Cell Games (could start in the
Time Chamber); real two-player testing; the six Cell Juniors' spawn not looked at. **Built 2026-11-01 on `pp-story`
(the perfecting pass's story piece): all but the two-player testing; the table below.** Ryan plans at a slow pace, one decision at a time, answered from the
player's point of view and grounded in ROM facts, with no suggestions he did not ask for. Record each
decision in this file the same turn. Build a part of the story only after Ryan says its plan is done.

**The story's lead in every scene (perfecting pass 3.1, 2026-11-01).** The lead is the character the story last
made active (`companion.c`). When nobody plays him, an actor of his walks or flies in (CoopCall 22 guards), or, where
the scene is his fight and his body carries the staging, he is made player 1 behind a 20-frame fade (the way Vegeta's
Android 19 fight already did; player 2 on him takes player 1's character instead). Speaker 1 shows the lead's
portrait only while he is in the scene (player 2 plays him or his actor stands), else player 1's own. Every scene
looked at:

| chapter / scene | lead | can nobody play him? | done |
|---|---|---|---|
| future prologue: the training, the knock-out, Gohan's death | Trunks | no (only Trunks) | old Hercule (player 2 / the companion) handed to an actor that walks into the knock-out and the death scene (Ryan's note 8.2, CoopCall 31) |
| Krillin's visit (Gohan's room) | Gohan | no (Krillin joins in it) | none |
| the forest spirit and its end | Gohan | yes, alone as Krillin | Gohan's actor (53) walks up, watches the fight from the edge, stands with him in the clearing, runs on to the cave |
| Frieza's landing, the return, the Goku-arrival site, Trunks' talk | Gohan | yes | Gohan's actor (built 2026-10-20); now Krillin's actor too when nobody plays Krillin (alone as Gohan) |
| home, the cave, the woods, the dream / phone / nap (dead), the missing children, the music shop | Gohan | yes | no scene staging him: the player's own lines (speaker 250, `player_lines.json`) |
| West City: Goku's arrival, Piccolo's talk and exit, the mansion deal, Hercule's talk | Gohan | yes | the stock already stages "the other one" (Piccolo or Gohan) in Piccolo's exit; the player's own lines, Piccolo's without "Gohan" |
| Triceratops Jungle and its end | Gohan (Piccolo plays) | Piccolo-only area | no change; speaker 1 now shows Piccolo there (was Gohan's portrait) |
| Amenbo Island, "Oh no!  Yamcha!" | Gohan | yes | the stock stages Gohan (53) and Krillin (76) as actors itself; "%s" is the player's name and portrait |
| Vegeta's chapter: space, the landing, zone 7, the 19 fight | Vegeta | no until the landing; the 19 fight makes Vegeta player 1 (2026-10-18) | none |
| Piccolo's chapter: Gero's three stages, the lab cutaway, the road | Piccolo | yes (Gohan, Hercule, Krillin selectable) | Gero's stages: since 2026-11-05 Piccolo's "Hercule.  Get behind me." only when both are played ("Only who is played" below); the cutaway shows the lab only; the road makes Piccolo player 1 (stock) |
| the Lookout, first visit (Kami defers) | Piccolo | yes | Piccolo made player 1 behind a fade (his body walks the scene) |
| Gohan's house, Trunks' chapter (the capsule and the skin) | Trunks | alone as Gohan | the stock stages "the other one" (Trunks 128 or Gohan 53) itself; Trunks' lines name him explicitly |
| the fusion (the Lookout) | Piccolo | no (the scene makes him player 1, stock) | none |
| Gingertown: Cell's introduction, the fight, the end | Piccolo | yes (Hercule selectable) | Piccolo made player 1 behind a fade at the introduction (the arm, the Kamehameha are his body's) |
| the lab basement: plans room, larva, computer, out of the lab | Trunks | yes, alone as Krillin | Trunks' actor (128) walks in, blasts the larva and the computer, runs out, flies off; Krillin's stock actor now only when nobody plays Krillin (alone as Krillin he stood twice); Trunks' "%s" lines name the lead |
| Kame House: Goku wakes | Trunks | yes, alone as Krillin | Krillin stays home: player 1 Krillin hands over to Trunks in the fade (only Trunks stays selectable) |
| the Lookout: the Time Chamber, the duel | Vegeta / Trunks | handled 2026-10-18 (Trunks walks as an actor when not player 1; the duel's players) | none |
| Kame House: the androids land; the island fight with 16 | Piccolo | yes (Hercule, Krillin selectable at the yard's pad) | Piccolo made player 1 behind a fade (his deal, his fight; player 2 Hercule or Krillin as planned) |
| zone 12: Semi-Perfect Cell, the kick | Vegeta | yes (Trunks selectable) | Vegeta made player 1 behind a fade (his fight, his kick); in co-op Trunks as player 2 |
| Perfect Cell's second stage | Trunks | no (the scene makes him player 1) | none |
| the ten-day wait: Briefs', the gym, the dojo, Cooler, the chamber, Broly, Gero's computer | anyone / Vegeta (Broly) / Krillin and 16 (Gero) | Broly: actors already; Gero: yes | Gero's computer: Krillin's and 16's actors (3.2); Cooler's lines on speaker 1 now show Piccolo |
| the Cell Games: the grounds, the ring, every fight, the struggle | per fight (scripted player 1) | no (each fight makes its fighter player 1) | none; the six Juniors checked (3.4) |
| the post-game: the wishes, the finale, the summit | Gohan / player 1 | no (the wishes make Gohan player 1; the finale's line is player 1's own) | none; speaker 1 now shows player 1 at the finale |

**Staging pass (Ryan, 2026-11-05, branch `nb-story-staging`: "characters shouldnt be stagnant ... account for 1p mode or 2p mode ... dont over-do it i just want things to be SMOOTH"), no new lines.** Every speaker has a body now in these scenes, whoever plays: the forest spirit (Krillin's actor alone as Gohan; the camera lowered, the box hid Frieza and the players stood below the view), Triceratops' end (Hercule comes out, Piccolo's actor alone as Hercule), zone 7 ("clown": Hercule's actor runs up, leaves before the fight; 13 walks to his twin's spot, gets up after the fight and flies to Vegeta), the landing (alone Hercule walks off; with two players player 2's stale entity waits out the scene and Hercule's actor hands over on his spot), the Lookout (Hercule comes up through the gate, `PICCOLO` on his own portrait speaker), Kami's boost (Hercule from further off, tries out a punch, steps back), Kame House (Krillin's actor comes up to say he stays), Cooler (the Namekian walks to his twin's spot), Gero's computer (the actor by the table goes out the door round it, the birds walk: a fly has no pose on them, Krillin wanders over, 16 turns, back home by Briefs' table with Bulma on screen and Hercule walking in: alone he walks out, with two players he hands over to player 2's entity), Broly (all walk in from off screen, the others step back out, Paragus to his twin's spot; Vegeta flies in for "tearing the whole planet apart" when nobody plays him; the debrief, Bulma meets them, each speaker steps up), the summit (no Gohan beside a player 2 on Super Saiyan 2 Gohan; the watchers were off screen all scene: they run in to the view's edges, Krillin starts forward at 18, all fall back at the shake, clear to the rim's edge for the fight; Vegeta's actor beside player 1 for "clankers"). Test `staging_*.txt` (`docs/testing.md` "Scene staging").

**The cutscene pass, chapters 1-4 (2026-11-06, `nb-cs1`; the guidelines `docs/cutscenes.md`, per scene `docs/cutscenes/batch1_ch1-4.md`).** How the scenes are shown changed, not what happens: Frieza's landing, Gohan's death, space, 19's battlefield, the lab door and the road's end are re-staged; no line was added or reworded. Three things touch the story's telling and each is one commit: Vegeta's Super Saiyan debut before "does a machine like yourself ever experience fear?" (shown, his form in the fight as the stock has it), his stock "Silly robot..." said right after 19's explosion instead of after 13 has left, and the road's end, where the fight after "Who's next?" is seen (Vegeta, Trunks and Gohan, Piccolo, Tien fall in turn) before the stock ending with everyone lying where the stock has them. Old Hercule's line at Gohan's death is where Ryan put it.

**Only who is played is in a scene (Ryan, 2026-11-05, after playing alone as Piccolo: Hercule walked up for his dialogue, then walked away, "that doesnt make sense ... these cutscenes need to be dynamic in that the user could be playing as 1 player OR co-op with a combination of characters"; asked where Hercule should be in one player: "not there at all"). Built on branch `nb-presence`; it replaces the stand-ins of the staging pass above.** A party member nobody plays is not in the scene: alone only player 1's character, in co-op the two players' characters. His lines are skipped, or said by a present character where the scene needs the beat; the lines answering him are skipped or reworded with them. Scripts branch with CoopCall 22 op 4 (1 = played; `docs/scripts.md` 2.2b). Story characters stay (villains, the androids, Paragus, Bulma, Kami, the stock arrivals). Per chapter:
- Gero's chapter: no Piccolo or Hercule actor anywhere; Gero's first stage, the doors (Hercule's offer and "Run?" only when he is played, "Get behind me" only with both, 13's answer without "Negotiate?" when Hercule is not there, "scrap ya" for Hercule alone), the road's bow-out and the road's end (Hercule backs Krillin only when played). The lab: 13 stands beside Gero from the first line and walks up with him, in view above the text box, turning as they talk, then the revenge beat as before.
- Chapter 1: no Gohan or Krillin actor in the forest spirit, Frieza's landing or the Goku-arrival site; their lines by who plays (each reworded line below). Krillin's visit keeps him (he joins there).
- Chapter 2: the dinosaur peace: Hercule's credit and Piccolo's answer only when played. Chapter 3: "clown" only when Hercule is played; at the landing alone Hercule is not there (he only becomes selectable), with two players he meets Vegeta and becomes player 2 as before.
- Chapter 5: the first Lookout visit's exchange only when Hercule is played. Chapter 6: no Krillin NPC alone as Trunks, no Trunks alone as Krillin; Krillin's lines only when played, the exchange at the computer only with both.
- Gero's computer: no Krillin or 16 actor; Krillin walks into the workshop only with two players; 16's lines are player 1's alone as Krillin (who blasts the rubble himself); Hercule walks in at home only with two players.
- Broly: the trip's others have no actors in the yard, the ship, the landing, the rim or the debrief; their lines only when played. The summit: no party watchers (Tien and Yamcha stay); Vegeta's "clankers" only when he is played.
- The Cell Games: alone Hercule is in no scene before a fight and has none of his three alone lines; with two players he stands where player 2 respawns as before.

**Kept for the plot (party members in a scene nobody plays them in):** the road's stock ending (Piccolo leaves alone for Kami's Lookout, the fusion needs it; Vegeta, Gohan, Trunks arrive as in the stock story); Hercule at Kami's boost (his +3 levels are the beat); Trunks at Goku's waking alone as Krillin (Goku takes him to the Lookout and he plays on); Krillin, Trunks' fly-in and Vegeta's body in zone 12 (Krillin by Ryan's same-day answer "Krillin stays"); 16 in the birds' scene alone as Krillin (his choice to go to the Cell Games); Vegeta at the rim of New Planet Vegeta if nobody plays him (Paragus' betrayal is his; boarding makes him player 1, so not in play); Hercule at the Cell Games where Goku calls him out after fight 2, carrying 16's head, in the beam struggle and its aftermath.

**Kept for the plot, added 2026-11-06 (`nb-cs3`):** Gohan in the Lookout's finale whoever plays (an actor unless player 1 plays a Gohan: three of its stock lines are his and two are said to him); the finale's other party members are the stock wish scene's cast, and a player who is one of them takes that actor's place.

**New line variants (drafts, for Ryan):** 13 at the door, "Negotiate?  Heh.  Here's my offer, chump: turn around and run, or me and the Doc scrap ya." (Hercule alone) and "Heh.  Here's my offer, chump: turn around and run, or me and the Doc scrap ya." (no Hercule); the forest, "GOHAN: Huh?  The whole forest just went quiet.", "KRILLIN: Huh?  The whole forest just went quiet...  Something is here.", Gohan's "Frieza AND Cooler?!", Krillin's "They're gone...  Were they even real?", "GOHAN: The spirit of the forest...  Let's get my armor from the cave."; the landing, Gohan's "Uh...  who's your friend?"; the arrival, "KRILLIN: So how do you know Goku's going to arrive at this spot, anyway?" and Yamcha asking Krillin's stock question; the basement, player 1's "Destroying the computer set off some sort of self-destruct!  We better get out of here!" and "Let's head back to Master Roshi's Island.  Maybe Goku is getting better."; Gero's computer, "Android 16 sets out for Dr. Gero's lab in the Northern Mountains." and "KRILLIN: ...Then again, nothing a little ki can't fix.  Stand back!" (16's own lines said by player 1 alone as Krillin, unchanged words); Broly, "PARAGUS: Then come, my king.  Your people are waiting." (Vegeta alone), Vegeta's "back to the ship!" and Krillin's "Long story" said by player 1 when nobody plays them. Gone: Piccolo's exit lines in Gero's chapter ("Keep them busy", "You want this fight so badly?"), Hercule's three alone lines at the Cell Games, 16's "I will watch the computer". Tests: `ch4_staging.txt`, `staging_*.txt`, `cell_staging.txt` check that no actor of an unplayed party member stands (`docs/testing.md` "Scene staging").

**Standing rules (Ryan):**

- Nothing reveals Hercule as the hero before the Buu phase (the prologue caption rewrites were
  removed; `data/hercule-text.json` is empty).
- One player controls the world map: whoever stepped on the flight sign; the other is a passenger
  with no entity there (`docs/coop-design.md`).
- Both-down: when bosses fight as a pair, the first to fall stays down on the map until the other
  is beaten, and only then does the fight's defeat script run. Half health: some bosses end at about
  half health and are reused later. Both are per-stat rules in the table in `src/coop/bosses.c`; the
  logic is in `src/coop/enemies.c`.
- Duplicate NPC: a map actor that shows a character one of the players is controlling is not
  spawned; its dialogue still plays with the portrait (`src/coop/actors.c`).
- Duels: both fighters start as Super Saiyans with no drain, the final blow leaves the loser at 1 HP,
  a draw goes to player 1, no level handicap (pride is the stake). The winner's pad keeps the lead
  role and the loser's pad plays the role the story gives the loser (the pads swap when player 2
  wins). Code: `src/coop/duel.c`, the clone in party slot 7.
- Hercule and Krillin stay weaker than the Z fighters (growth in `data/hercule.json`,
  `docs/hercule.md`).
- Android 13 is held back until after Cell: he returns after the Dragon Ball wish revives everyone,
  17 and 18 included (4g). His earlier appearances (beside 19, beside Gero, in the lab) stay, and since
  2026-12-22 he is the boss of Gero's bunker in 16's chapter, where he escapes (4g).

**Chapters.** All built and tested headless (`docs/testing.md`); specs in `data/story/`.

| # | what happens | player 1 / player 2 | spec | status |
|---|---|---|---|---|
| 1 | Future prologue with old Hercule; Krillin visits Gohan; the forest "spirit" fight (Frieza + Cooler); no Krillin NPC at the landing site; Goku arrives as stock (4) | Trunks / old Hercule, then Gohan / Krillin | `ch1_opening` | merged 2026-10-18 |
| 2 | West City: Hercule joins after the mansion deal with Piccolo; Triceratops Jungle (4) | Gohan / Krillin; jungle Piccolo / Hercule | `ch2_west_city` | merged 2026-10-18 |
| 3 | Space clone duel; Hercule meets Vegeta at the landing; zone 7; Android 19 + base-form 13 (both-down, 13 flees); the skip's boosts (4b) | Vegeta / clone, then duel winner Vegeta / loser Hercule | `ch3_duels`, `ch3_zone7` | merged 2026-10-18 |
| 4 | Piccolo's chapter: Gero + 13 at the lab door, 13 in the lab, the road with Piccolo + Vegeta vs 17 + 18, stock ending (4c) | Piccolo / Hercule; road Piccolo / Vegeta | `ch4_piccolo` | merged 2026-10-18 |
| 5 | Lookout (Hercule stays), Trunks' chapter, Kami's boost for Hercule then the fusion, Gingertown vs Imperfect Cell + duplicate (4d, 4e) | Trunks / Gohan; Piccolo / Hercule | `ch5_lookout` | merged 2026-10-18 |
| 6 | Lab basement, Kame House, Time Chamber duel (Vegeta vs Trunks), Android 16 island fight to half health, Cell arrives (4e) | Trunks / Krillin; duel Vegeta / Trunks; island Piccolo / Hercule or Krillin | `ch6_basement`, `ch3_duels`, `a16_island` | merged 2026-10-18 |
| 7 | Semi-Perfect Cell + duplicate, Cell absorbs 18, Perfect Cell vs Ascended Trunks + Krillin to half health, Krillin's one-hit KO, the Games announced (4f) | Vegeta / Trunks; Trunks / Krillin | `ch7_cell` | merged 2026-10-18 |
| 8 | Ten-day wait: Roshi's 2v2 gym and the animal-ninja finale (4f) | any (save pad) | `ch8_gym` | merged 2026-10-18 |
| 8 | Cooler with his Namekian servant, Piccolo gate (4f) | any | `ch8_cooler` | merged 2026-10-18 |
| 8 | Roshi's dojo sparring, players 1 v 1 (4g) | the two players | `wait_spar` | merged 2026-10-19 |
| 8 | Time Chamber training waves, ten rounds (4g), **retired 2026-11-05**: the Time Chamber mode replaces them (`docs/time-chamber.md`: the open area, six rooms, Mr. Popo; the trophy hall behind the same door, 14) | any | `wait_chamber`, `chamber`, `chamber_popo`, `trophy` | waves merged 2026-10-19; the mode merged 2026-11-05 |
| 8 | Broly side chapter (4g) | Vegeta / Trunks on arrival, any of the trip's five | `broly` | merged 2026-10-19 |
| 8 | "Gero's computer": Krillin + 16 back to the lab, Android 13 and his robots (two 19s until 2026-12-22), ends as Krillin + Hercule (4g) | Krillin / Android 16 | `ch9_gero` | merged 2026-10-19 |
| 9 | The Cell Games: solo fights, the Cell Juniors, Goku names Hercule, the beam struggle, Super Saiyan 2 Gohan joins (4h) | per fight, each player alone (4h) | `cell_games` | built 2026-10-19 |
| 10 | Post-game on the Lookout: the wishes, the arctic explosion, the finale, the Buu's Fury question, the ending (4i) | any | `postgame` | built 2026-10-19 |
| 10 | The arctic route: the world-map landing and its star, the climb, the ridge pad (4i) | any | `arctic_route` | built 2026-10-19 |
| 10 | The arctic summit: 13 absorbs 17 and 18, the Super 13 fight, the explosion (4i) | the two players, as anyone | `arctic_summit` | built 2026-10-19 |

`data/archive/ch8_arctic.lscript` is the removed arctic Android 13 encounter, kept as a record and not
built (`docs/story-archive.md`).

**Open (next, Ryan in chat):**

- Ryan's playthrough: what he wants changed once he has played it (the numbers below are ours).
- ~~The Buu's Fury phase (section 6)~~ (dropped 2026-12-06). Also section 7.

**Numbers Ryan may want to change (our tuning, not his):** Kami's boost (+3 levels and a full
refill); the gym duos (stats 106 + 98 and 64 + 64, also fought in single-player); Broly 8000 HP
(52/54/50), Paragus 2000 HP (24/22/20), the rage (full HP, +10 attack, +6 defence, chase x1.3), the
win's 20000 EXP; the bunker's Android 13 at 9000 HP (38/32/30; 180% HP in co-op) and his three rounds of four robots (the stock lab robot); Android 16 as a player at Krillin's
level with 1.5x his strength and endurance; the generator scenes and the home scene's lines in the
16 chapter.

**Reward ideas for the training waves (moot: the waves were retired 2026-11-05; the Time Chamber mode pays its own rewards):** a full HP / EP refill between rounds;
a one-time +3 capsule or Senzu bean the first time "Training completed!" is reached; a bonus round 11
of Cell Juniors (stat 26, already a regular-sized sprite). Today the waves pay EXP from kills only.

## 2. Decision (Ryan, 2026-10-17): "Canon plus Hercule"

The DBZ story stays beat for beat; Hercule is written into the scenes as the man who was also
there, and player 2 is whoever makes sense in the chapter (old Hercule in the future prologue,
Krillin in the Gohan chapters, Hercule from West City on). The twist is kept for the end: a surprise
Super Saiyan Hercule beats Majin Buu, and against Buu the fusion is Goku + Hercule instead of
Goku + Vegeta. Vegito stays for Janemba (Ryan's call; the film has Gogeta against Janemba, and
whether Buu's Fury has a Janemba fight at all is still to be checked in that ROM). Hercule gains;
nobody else loses their moment.

## 4. The opening and West City (Ryan, 2026-10-17; chapters 1 and 2)

- **Future prologue:** Trunks is player 1; player 2 is old Hercule (his Buu-saga look, sprite 158 on
  row 24), Trunks' buddy, comic relief, powerless, with no hint of what he becomes. He rides the time
  machine back and leaves with Trunks after Goku's arrival.
- **Present day:** Krillin walks in instead of phoning; player 2 is Krillin from here.
- **The forest "spirit" fight:** Gohan and Krillin go into the forest (the Battle Armor cave gives
  the reason) and fight Frieza and Cooler (stat 41 + stat 111 on Cooler's sprite 34, always a pair);
  afterwards they are told it was the spirit of the forest. No "it was a dream", no teleport home.
- **Landing site:** no Krillin NPC, because player 2 is Krillin; his lines stay, spoken by the player.
  Goku's arrival plays as stock.
- **West City:** Gohan and Krillin fly there; Piccolo becomes playable, and **Hercule joins** after
  the mansion deal (he wants Piccolo's flying "magic trick", Piccolo needs a roof for the three
  years). Hercule is in the party from here on.
- **Ryan's one-player notes (2026-11-01, `docs/perfect-pass.md` 8; built in the perfecting pass):**
  - the knock-out: after Future Gohan knocks Trunks out, HERCULE: "What are you doing?!" GOHAN: "It's not safe out
    there, Hercule!  You stay here and watch after Trunks." (Ryan's lines), then the stock "Sorry about that, Trunks";
    old Hercule walks up the path with Trunks for it (player 2's entity handed to an actor, CoopCall 31);
  - Gohan's death: old Hercule walks up beside Trunks as an actor instead of stopping and popping back;
  - Krillin, when nobody plays him (alone as Gohan), walks up with the Z fighters at Frieza's landing, flies over
    to Trunks with them and flies in at the Goku-arrival site (his stock path, CoopCall 22 guards);
  - talking to old Hercule beside Trunks: player 1's character asks "Who are you?" (Krillin's own portrait, else
    the lead's box), OLD HERCULE: "Ha ha ha!  Oh, don't worry, kid, you'll find out!" (Ryan's line, the laugh ours);
  - Goku's arrival talk: old Hercule faces the speakers (right) instead of the camera;
  - his interruption: "Psst!  Trunks!  Is it safe to come out now?" then Ryan's "Trunks!  You didn't say we would be
    runnin' into guys like that on this trip!  That Frieza fella isn't coming back, is he?";
  - Goku's call to West City (maps 11 / 12): "GOKU: Alright, it's about time to fly over to West City and meet up
    with Piccolo." (no "Gohan": Krillin may be player 1).
  - player 1's own lines (8.9-8.11): the speaker-1 box shows the lead only while he is in the scene, else player 1's
    own character; the stock lines that named or spoke as Gohan where someone else can play now carry player 1's
    name and portrait or drop "Gohan" (`data/story/player_lines.json`, every line listed in `docs/perfect-pass.md` 8
    and the log): Goku's house door and the woods, the armor cave ("I should get the armor"), the wilderness
    animals, the Red Ribbon robots ("the old Red Ribbon Army Goku fought years ago"), Chiaotzu's "Aren't you afraid,
    %s?", West City's "Sure!", Piccolo's two lines without "Gohan", "Who are you?" to Hercule, the "Eyes of the
    Lion" pair, the four missing children. Lines the stock already branches by character (the scientists, Roshi's
    "Hey Gohan!") and dead ones (the dream, the phone, the nap) are unchanged. Yajirobe's "What's up, %s?" already
    reads the player's name (`krillin.c` `vm_push_name_hook`): "What's up, Krillin?" in the test.
- **Triceratops Jungle:** Piccolo's solo stretch with Hercule only as player 2 (level 1 beside
  Piccolo; Gohan and Krillin are locked inside and given back on the way out); Hercule claims the
  credit for the dinosaur peace treaty.

## 4b. Vegeta's chapter: the clone duel (Ryan, 2026-10-17)

1. **Space cutscene, rewritten.** Vegeta trains against his "shadow", a clone of himself. The clone
   lands a couple of punches; Vegeta's blast sends it into the rocks (explosion). Vegeta taunts it as
   an inferior copy. The clone goes Super Saiyan first: only one of them leaves alive, it is done
   living in his shadow; it knocks Vegeta into an explosion. Vegeta's monologue (his race enslaved,
   the true prince surpassed by a low-class Saiyan from Earth, and now a clone meant for poultry
   training reaches the legend; it is in his DNA, it is his legend, he takes what is his) and he
   transforms.
2. **The duel.** Player 1 controls Vegeta, player 2 the clone, both Super Saiyan, to the final blow
   (duel rules in section 0).
3. **Result.** The winner plays Vegeta. One line, "VEGETA: I've won. I'm a Super Saiyan", fade to the
   landing map. Whoever won is the only player in control until Hercule turns up.
4. **Hercule arrives at the landing map** (zone 6 area 22, map 166, so the loser sits out one scene,
   not fourteen robot areas): "Thank God he's arrived, we need you in the fight." Vegeta: who the
   hell are you? He is Hercule; Piccolo told him to wait here and watch for Vegeta. From here the
   loser of the duel is Hercule (the only selectable player-2 character), useless beside Vegeta
   through the robot zone and the Android 19 fight.
5. **The Android 19 fight stays Vegeta's, made two-on-two.** **Android 13, base form** (sprite 165,
   stat 110) stands with 19 and 20 in the zone 7 area 1 scene (Goku coughing, 19 volunteering) and is
   introduced there, then fights beside 19 as his partner (always a pair, so in single-player too).
   Both-down: when both are beaten, 19 explodes and 13 flies off, swearing revenge and saying not even
   they know Dr. Gero's "true plan". Then the stock scene: 20 flees, Vegeta chases him, Piccolo
   becomes player 1.
6. **Three-year skip boosts.** Krillin and Hercule get the same +1 level and full refill as Gohan and
   Piccolo (Ryan: boosted too, but kept weaker; curves in `docs/hercule.md`).

## 4c. Piccolo's chapter (Ryan, 2026-10-17): Hercule stays player 2

Player 2 defaults to Hercule, but the save pad keeps the other unlocked characters selectable (this
is where the duplicate-NPC rule came from: Krillin as player 2 never meets his own NPC). Hercule
gets a line per scene: scared of the lab door, hiding behind Piccolo when 17 and 18 wake.

**Gero's lab door:** the players fight Dr. Gero (Android 20) at the door in his three stages, with
robot escorts, and **Android 13 backs Gero up** as his partner (stat 112, both-down); 13 flies off
when the pair is beaten. Hercule offers to "negotiate". Inside the lab (zone 8 area 60) the stock
scene plays: Gero wakes 17 and 18 and dies at their hands; 13 watches, then **swears revenge for his
father (Ryan, 2026-11-05), blasts 17 and 18 and flies north: that is where he goes until the post-game**
(2026-11-06: this happens in the stock scene at the lab door, where 17 kills Gero; the first cutaway only shows Gero waking
them, with 13 beside him: one death, not two)
(the summit: "This is for the Doc"). 17 and 18 shrug it off. Hercule and Piccolo stand as actors when nobody
plays them (`docs/howto.md` "Stage a scene").

**The road: Piccolo and Vegeta fight 17 and 18.** In the series it is Vegeta who fights 18 on this
road and loses, with Piccolo beaten too, so this is closer to the source than the stock scene. For
the fight Vegeta is the only player-2 choice (whoever lost the duel gets Vegeta back here); 17 joins
as 18's partner (his fight sprite 9), both-down, and the blast knocks both players flat before the
stock dialogue resumes. Hercule is player 2 again for the stock ending and stands with Krillin for
the plea; the kiss stays Krillin's.

## 4d. After the road: Lookout, Trunks' chapter, the fusion (Ryan, 2026-10-17)

- **World map rule:** only the player who stepped on the flight sign controls the world map
  (section 0).
- **Lookout, first visit:** Piccolo flies there with Hercule. When Kami defers and the script locks
  Piccolo out, Hercule is locked out too and stays at the Lookout.
- **Trunks' chapter:** player 1 Trunks, player 2 Gohan, everyone else locked out (Krillin is busy
  moving Goku to Roshi's). Nothing else in the story changes here.
- **The fusion scene, combined:** before Kami fuses with Piccolo he draws out Hercule's "potential"
  for befriending and treating Piccolo well: +3 levels and a full HP / EP refill (Ryan's note said
  "level + EXP"; the amount is ours), then the fusion plays as written. Piccolo and the boosted
  Hercule go to Gingertown together.
  **Staged 2026-11-06 (`docs/cutscenes/batch2_ch5-9.md` 5.5 / 5.6):** the whole fusion plays on the Lookout (Kami glides into
  Piccolo, the burst throws Hercule on his back, Mr. Popo watches from the stair head); no line changed.

## 4e. Gingertown to the island (Ryan, 2026-10-18)

- **Gingertown: Imperfect Cell fights with a Multi-Form duplicate.** Cell has Tien's cells, so the
  split is Tien's technique and Piccolo says so; Cell plus Cell as a pair, both-down: a body that
  falls is reabsorbed, and when both are beaten Cell pulls himself together and escapes as in the
  stock scene. Players: Piccolo and the Kami-boosted Hercule; Krillin and Trunks arrive at the end as
  scripted. Cell Juniors stay for the Cell Games.
- **After the fight:** Trunks and Krillin go back to Dr. Gero's lab; the locked pair for the **lab
  basement** is Trunks + Krillin (his NPC copy is left out by the duplicate-NPC rule), while Hercule
  flies on with Piccolo.
- **Kame House:** Goku wakes as stock; Piccolo is a scene actor there, not playable. Krillin stays
  home at Kame House when Trunks flies to the Lookout.
- **The Lookout:** player 2 is Hercule (he belongs in the stock party from West City on).
- **Time Chamber duel.** When Vegeta and Trunks go in, fade to black and cut to the two of them
  walking into the chamber. Trunks: let's get settled in. Vegeta demands they spar right now. Cut to
  the two players facing each other: a second duel with the same rules as the space one. The
  winner's pad plays Piccolo in the next scene, the loser's pad plays Hercule. Then fade back to the
  Lookout where Goku sends Piccolo to Roshi's island. The chamber interior is a new map, zone 15 area
  2 (built 2026-10-18, `docs/maps.md`): a white void with the living quarters at the top edge and a
  door back to the Lookout. While Vegeta and Trunks are inside, the playables are Piccolo (player 1)
  with Hercule, Krillin or Gohan.
- **Android 16 is the island boss (decided 2026-10-18).** The Kame House dialogue changes: 16 is
  furious that Goku is not there, and Piccolo tricks him ("beat me on the next island and I'll tell
  you where Goku is"). The fight is Piccolo and player 2 (Hercule or Krillin; Krillin can be picked at
  the yard's save pad before the scene) against 16 over the two stock stages, with new fighting
  frames (sprite 160, stat 109), heat-seeking rockets that lock on and detonate after three seconds,
  rocket barrages, big explosives across the field, none of which hurt 16, and a rocket punch
  (`src/coop/android16.c`). 17 and 18 watch; the fight ends at half health (4f); Cell arrives as
  scripted and the warp to the Lookout follows.

## 4f. Boss endings and the road to the Cell Games (Ryan, 2026-10-18)

- **Android 16 is not killed.** The island fight is hard but ends when 16 is down to about half
  health; Cell arrives and the stock warp follows. 16 is kept for later: the stock game already
  brings him back asking for repairs, and the "Gero's computer" chapter (4g) uses him.
- **Semi-Perfect Cell vs Vegeta and Trunks:** Cell splits into two (Multi-Form duplicate), the same
  mechanics as Gingertown. The stock twist stays: Cell talks Vegeta into letting him absorb 18.
- **Perfect Cell vs Trunks and Krillin:** after Vegeta goes down from the kick, Krillin flies in (as
  in the series, detonator in hand) and the pad that played Vegeta switches to Krillin (the pads trade
  players, so the Trunks player is player 1 from here). Ascended Trunks and Krillin fight Perfect Cell
  with no partner; the fight ends at about half of Cell's health when he laughs it off ("All you've
  done is pump up your muscles"), and Krillin's rush and one-hit KO is the opening beat of the
  scripted ending. Trunks' transformation beats stay as scripted.
- **Staging (Ryan, 2026-11-05: "characters shouldnt be stagnant", "account for 1p mode or 2p mode"; built, `ch7_cell.lscript`):** who can
  be here: Vegeta alone or Vegeta + Trunks, then Trunks alone or Trunks + Krillin; the chamber exit clears everyone else's selectable bit, so
  Hercule cannot be player 2 before Perfect Cell's end. Player 2's Trunks makes way for the actor in the fade after the first fight (he has no
  entity in areas 5 and 6 anyway), so "Here's my son!" flies him in in both modes. In co-op Cell's split shows: a second body walks out of the
  first to the spot his twin takes. Vegeta's body lies right of Cell from the kick until he gets up. **Krillin now flies in in one-player
  games too** and stays beside Vegeta through the fight, so his rush and one-hit KO are the same story alone. Draft line, alone only, Claude's:
  KRILLIN: "...Yeah. You're right. I'll get Vegeta out of the line of fire. Give him one for me!"
- **Cutscene pass (2026-11-06, `docs/cutscenes/batch2_ch5-9.md` 7.2, 7.4, 7.6):** Vegeta's power-up pushes Cell back; the absorption,
  Perfect Cell's silent reveal, the kick that does not move him and the blow that throws Vegeta are staged; **the Final Flash was
  added between the kick and Cell's lesson (Claude's, for Ryan's review, one commit: Cell stands through it, the story is
  unchanged)**; Trunks is on a knee under Cell for "How gracious of you!".
- **After Perfect Cell:** the default pair is Trunks + Krillin; Vegeta stays selectable (his
  barriers are needed to progress), Piccolo and Hercule too; the pad lets players change.

**Roshi's gym, redesigned.** The matches are **2 v 2**: the two players against Yamcha & Tien, then
against Hercule & Krillin (each win still pays a +3 capsule). If one player is currently Hercule or
Krillin, only the other of that duo stands in the room, and talking to him gives "Sorry, Master Roshi
says I can only fight duos with Krillin on my team right now" (or "...with Hercule..."), so the
players come back with different characters. When both duos are beaten, the **final fight**: Roshi
has hired special animal ninjas for a different kind of training: wild animals (alligator, hawk,
ladybug, pterodactyl, sabertooth tiger, scorpion, snake, T-rex, triceratops) plus two ninjas; clear
the room for the last capsule (built as three rounds, flags 363-375; flag 214 at the end).

**Side quests in the wait.**

- **Cooler:** keep the Piccolo gates as they are (reachable in the wait; no level gate) and make the
  fight two-player: Cooler fights beside **a strong Namekian servant** (sprite 166, Piccolo's set
  recoloured; stat 113), explained in the dialogue as a Namekian warrior taken from Namek by Frieza's
  family and kept by Cooler. Both-down.
- **Android 13 in the arctic:** planned and built 2026-10-18, removed the same day when Ryan held 13
  back until after Cell (4g). The arctic map (zone 15 area 1, a snowfield with a cave behind an "Only
  Vegeta" barrier, flag 380) stays built with an empty cave. Details in `docs/story-archive.md`.
- **Broly:** the side chapter is in 4g. Its arena is zone 15 area 3 (a wasteland basin with a pod
  crater); zone 15 area 4, a walled crater imported from Buu's Fury, is built but no chapter uses it.

Half-health endings are one rule in the boss table (`src/coop/bosses.c`): a boss with an "ends at N%"
value fires its defeat action at that threshold instead of at zero HP.

## Android 16 as a player (Ryan, 2026-10-21)

All four of his moves can be picked with L: Rocket Punch, Afterimage Rush, Big Bang and Ki Blast. As a player
he is a little weaker than before (still above Krillin); Android 16 the boss is unchanged.

## Duels (Ryan, 2026-10-20)

A duel never ends the game: the final blow leaves the loser at 1 HP, "Player N wins the duel!" (the dojo's
sparring match names the winner's character instead), and both players are back to full health and ki.

## 4g. The ten-day wait, revised (Ryan, 2026-10-18 and 2026-10-19)

- **The Dragon Ball hunt (Ryan, 2026-12-22):** "i dont want them level gated too high like the game originally
  has them." The seven balls (map data): Northern Wastelands, Warlord's Domain, Northern Mountains (12 rooms in) and
  Outside Gingertown, Tropical Islands, Snowy Highlands are chests; Mr. Vodka's mansion (East District 439) is the
  General Tao scene. Only the Snowy Highlands ball had a barrier on its way (Goku, level 40); it now opens for anyone
  at level 25 ("Open it to anyone", "lower level too"; `data/story/dragon_balls.*`). The other barriers near the
  balls guard side areas.

- **Android 13 is held back until after Cell.** He absorbs 17 and 18 to become Super 13, so his
  return comes after the Dragon Ball wish brings everyone (17 and 18 included) back to life. The
  arctic encounter built in chapter 8 came out of the wait; his earlier appearances (beside 19,
  beside Gero, watching in the lab) stay. **His motive (Ryan, 2026-11-05): 17 and 18 killed Gero, his father;
  he swears revenge in the lab and flies off, and waits in the arctic for the post-game.**
- **Kept as planned:** Roshi's 2v2 gym and its finale; Cooler with his Namekian servant, reachable
  in the wait (the gate is the stock "Only Piccolo" barrier; there is no level gate).
- **Roshi's dojo sparring (built and merged 2026-10-19, `data/story/wait_spar`):** once the players
  have cleared all three dojo matches and Roshi has handed over the last +3 capsule (flag 214),
  talking to him in the Capsule Corp atrium ends with his offer ("the dojo is yours. One on one... no
  prizes, just pride!"). In co-op he books the dojo (flag 440) and walking onto the sparring mat starts
  a duel between the two players as they are (`CoopCall 1` with player 2's own slot, no clone, no pad
  swap, no story stakes, as many times as they like); the loser is left at 1 HP, a caption names the
  winner ("Piccolo wins the sparring match!"), both are healed and the fade returns them to Capsule
  Corp. Alone, Roshi says you need a partner. Tested headless (both outcomes, the repeat, single-player).
- **Dragon Ball race:** dropped (Ryan).
- **Time Chamber training waves (approved by Ryan; built and merged 2026-10-19,
  `data/story/wait_chamber`, `src/coop/waves.c`; **superseded 2026-11-05 by the Time Chamber mode, `docs/time-chamber.md` 12: the door leads to the open area, Gohan's Super Saiyan comes at the first lever**):** instead of grinding in the wild, the players
  enter the Hyperbolic Time Chamber (zone 15 area 2) from Kami's Lookout and fight ten rounds of stock
  enemies in fixed tiers, harder as the rounds go up. It opens at the start of the ten-day wait (flag
  157, after Cell's announcement; the game never shows Goku and Gohan coming out). Mr. Popo stands
  beside the chamber door (zone 9 area 3, A facing the door, the stock "You cannot enter" spot) and
  points the players to it ("Goku and Gohan have finished their training... ten rounds, each one
  stronger than the last... You may walk out at any time"). Before each round a caption "Round N" (A
  to start it); the round's four enemies (eight in co-op with their twins) spawn on a ring around the
  players; when none is left standing, a short pause and the next caption. After round 10 a caption
  says "Training completed!" and nothing more spawns (the first time before the Cell Games it also gives Gohan
  his Super Saiyan, 4h). The chamber's door returns to the chamber room
  and stops the training at any time; the Lookout door starts it again from round 1. Repeatable.
  Rewards: EXP from the kills only (ideas in section 0). The rounds (stock stat / sprite, HP before
  the co-op x1.5; four records per round):

  | round | enemies | HP |
  |---|---|---|
  | 1 | 2 wolves (57 / 148), 2 hawks (107 / 64) | 675, 700 |
  | 2 | 2 sabre-toothed tigers (92 / 108), 2 Kuma mercenaries (70 / 91) | 750, 940 |
  | 3 | 2 ninjas (75 / 96), 2 pterodactyls (80 / 105) | 900, 900 |
  | 4 | 2 Warlord's henchmen (12 / 142), 2 warthogs (56 / 145) | 900, 900 |
  | 5 | 2 hawks (84 / 65), 2 wolves (104 / 149) | 1000, 1000 |
  | 6 | 2 Warlord's henchmen (51 / 143), 2 tiger bandits (10 / 19) | 1100, 1120 |
  | 7 | 2 Eggbots (40 / 47), 2 pterodactyls (88 / 106) | 1130, 1200 |
  | 8 | 2 ninjas (86 / 98), 2 Eggbots (39 / 46) | 1400, 1349 |
  | 9 | sabre-toothed tiger (89 / 110), 2 scorpions (47 / 112), ninja (45 / 97) | 1750, 2000, 1600 |
  | 10 | snake (48 / 117), 2 wolves (50 / 147), Destroyer (32 / 38) | 3530, 3980, 4200 |

  Round sizes are set by free OBJ VRAM, not a fixed count (measurements in `docs/story-archive.md` J).
  Tested headless (every round, leaving and re-entering, single-player) and round 3 in the fork.
- **Android 16 side chapter: "Gero's computer" (decided 2026-10-19; built and merged 2026-10-19,
  `data/story/ch9_gero`, `docs/scripts.md` section 5).** Player 1 is Krillin and player 2 is Android
  16, locked for the whole chapter. It fills a gap: the game never shows 16 repaired, and he next
  stands at the Cell Games arena with his bomb removed (`docs/story-rom.md` section 8).
  - *Trigger:* after Cell's TV announcement and Bulma's Scouter talk (flag 156, since 2026-12-21), entering Dr. Briefs' workshop
    (zone 6 area 5) plays a new scene: Dr. Briefs says 16 is repaired and the bomb is out; 16 wakes and
    picks up a signal from Gero's lab: the computer is running again. Krillin goes with him because he
    has been down there. While the chapter runs, the lab's landing site on the world map shows a star. 16 joins at the level of the party's strongest fighter (most EXP) with x1.4 HP and x1.3 strength and endurance (Krillin's level until 2026-12-22). Krillin is levelled up to the same level at the chapter's start (his own growth, 2026-12-22). When Goku joins on the Lookout (the stock scene before the chapter) he says Dr. Briefs wants them in his workshop (2026-12-22), and West City's star is off during the chapter.
  - *The lab:* the zone 8 lab maps in the Northern Mountains. The robot grunts are back online. In the workshop 16 sits up and steps off the table after
    "Systems online" (2026-12-22); in the bunker the pods open on a flash and a shake. On the first walk off the
    landing pad (zone 8 area 1) 16 says where the computer is and the way (west, then north to the lab; 2026-12-22,
    flag 427). The two generators under the waterfalls (areas 27 and 40) were dropped (Ryan, 2026-12-22: "Remove the
    whole step"); flags 423 / 424 are unused. The stock game
    seals the cave mouth into the basement after the self-destruct, so 16 punches through the rubble,
    and the basement door leads to the computer room again (investigation in `docs/story-archive.md`).
  - *The bunker boss (Ryan, 2026-12-22, replacing the two Android 19s):* **Android 13, base form**, is
    at the computer reading the Doc's files. He tells them his last stage is to take in two other
    androids, and that Cell got 17 and 18 first ("Shame. I coulda been somethin' special"): the hint at
    Super 13 after the wish. One 13, much stronger than before (stat 120: 9000 HP, 38/32/30), no twin
    in co-op ("we could just make him stronger instead of duplicating"). During the fight he calls in
    **three rounds of four robots** (the lab's own robot; a ring, a hum, a white flash, then four at the
    walls and the door; the next round after one is cleared; `bunker.c`, CoopCall 39); the players may
    ignore them. Beaten, he gets up, hits the players with a big blast that downs them (one or both),
    and is gone in a flash. Krillin and 16 wonder where he went, but Cell comes first; they smash the
    computer so he cannot come back to it. This revises "held back until after Cell" above: base 13
    appears once here; Super 13 is still the post-game.
  - *The way home:* on the way out 16 stops to watch the birds, and tells Krillin he will go to the
    Cell Games (this is why he stands at the arena later).
  - *End:* warp back to Capsule Corp; the players become Krillin (player 1) and Hercule (player 2),
    and 16 is never playable again (he stays a scene actor). From here the players proceed to the
    Cell Games.
  - *Krillin and 16 as actors (2026-11-01, the perfecting pass):* the one of the two nobody plays (alone: the
    other one; with two players, nobody) walks into the generator scenes (16; dropped 2026-12-22), the rubble (both: 16 walks up to
    the rubble and punches, then they go on into the cave) and the bunker (in behind the player; by the wall during
    the 19s' fight, back for the file), and stands with player 1 for the birds, where player 1 takes his own
    character's spot. When 16 is the actor his bunker line is "Do not let them grab you, Krillin. They drain power
    through their hands. I will watch the computer." (Claude's) instead of "I will do the punching."
  - *Build notes:* 16 plays in the last party slot during the chapter (sprite 175, row 25, Rocket
    Punch ability 22; `src/coop/a16player.c`). Area 47's top exit was broken in the stock game too and
    is fixed. Flags 420-439. Tested headless end to end (`tools/headless/ch9_gero.txt`), and the bunker
    fight and Rocket Punch in the fork. Tunable choices are in section 0.
- **Broly side chapter (decided 2026-10-18; built and merged 2026-10-19, `data/story/broly`,
  `docs/scripts.md` section 5):**
  - *Trigger:* right after Cell's TV announcement in the Briefs' residence (zone 6 area 16, where
    Bulma already hands over the Scouter Note), Bulma walks in (she is not in the room after Perfect
    Cell) and adds: tell Vegeta a ship is arriving for him in the backyard, and it looks like a Saiyan
    ship (flag 400).
  - *Backyard:* the Capsule Corp lawn (zone 6 area 21). A Saiyan ship stands on the patio (since
    2026-10-21 a big round ship drawn as map art, below); without Vegeta as a player a narration line
    says Vegeta should see it. With Vegeta, Paragus steps out and says he has found a New Planet Vegeta for him to rule as
    king. Vegeta goes aboard; Trunks follows with Krillin, Gohan and Piccolo; the ship leaves. Those
    five are the only selectable characters until the way home (Hercule stays home).
  - *The ship ride (Ryan, 2026-10-20):* the ship is twice its art's size (128 x 64, sprites 171 + 172, a left
    and a right half on one spot). After Paragus' offer the others go aboard and the players walk to the
    door at the ship's foot themselves (flag 377); inside (zone 15 area 9, Buu's Fury's round room, its
    Capsule Corp pad cleared) the ship shakes for a few seconds while nobody moves ("The ship blasts off
    for New Planet Vegeta..." / "The ship lands.", flag 378), then the room's door leads out beside the
    landed ship and Paragus' welcome. After Broly the ride home plays in the same room ("The ship escapes
    the exploding planet and heads home..." / "The ship lands back at Capsule Corp."), and the ship stays
    parked in the backyard. Narration lines Claude's drafts.
  - *The big ship with a door (Ryan, 2026-10-21: "make the ship bigger! double it again! ... more detail
    ... give a door to go in the front and actually enter and leave"; "all the characters from the prior
    cutscene should be in the ship, and when we land ... they all get off"):* the ship is 256 x 160 map art
    (`tools/shipart.py`: a grey sphere with panel lines and rivets, a red cockpit dome, a crest, a purple
    ring of lights, swept fins, four landing legs, an open lit door with a ramp at its front), the
    backyard's look while it is parked (`data/maps/yard_ship.json`, `src/coop/shipyard.c`) and painted
    into New Planet Vegeta's landing zone. Paragus steps out of its door for his scene; afterwards the
    players walk up the ramp into the doorway to board (before Paragus' offer the doorway gives "The
    ship's hatch stands open.  Whoever flew it here can't be far..."). Paragus and the rest of the
    trip's cast stand in the ship's room during the flight and walk out of its door first after the
    landing; the players then walk out of the room's door and appear in the ship's doorway outside, the
    others already waiting at the foot of the ramp for Paragus' welcome, after which they all walk ahead
    around the ship toward the basin (the rim scene has them there). The ride home is the same: the
    others ride in the room and get off first, the players walk out of the ship's door into the
    backyard (flag 379) where Bulma and the others wait for the debrief. Paragus' scene plays once. The
    hatch line is Claude's draft. To fit the ship on New Planet Vegeta, Goku's pod crater (scenery on
    the plain above the basin, out of reach) was removed.
  - *Arrival:* New Planet Vegeta is the Broly arena (zone 15 area 3) with a landing zone added south
    of the basin and the ship (no save pad since 2026-10-20); Vegeta is player 1 and Trunks player 2
    on arrival.
  - *The fight:* crossing into the basin, everyone appears on screen for the stock-style dialogue
    (each actor only when no player plays him; Broly mistakes Gohan for Kakarot's son), then only
    player 1 and player 2 fight Broly (stat 115) and Paragus (stat 116), on Cooler's melee boss AI.
    Broly is the real boss and much stronger; Paragus is weak and easy. If Paragus dies first,
    Broly's health refills once and he becomes stronger and faster (rage at his father's death).
    Numbers in section 0.
  - *Models:* Broly appears only as the Legendary Super Saiyan (sprite 159, from Buu's Fury), already
    waiting in the basin; no base-form Broly. Paragus is Vegeta's Saiyan-armor set (sprites 137-140)
    dressed as the movie's Paragus since 2026-11-13 (black hair, a moustache, the white chest as his cape, a green skirt, bare limbs; it was Vegeta made old, grey with a goatee) (sprite 170, `tools/brolysprites.py`), with a matching
    edit of Vegeta's dialogue portrait (portrait 120).
  - *End:* after both fall, a huge explosion, a debrief in the backyard with Bulma, fade to black,
    and the party is exactly as before the trip (selectable bits, player 1 and player 2; flags
    400-419).
- **The wait's story is complete (Ryan, 2026-10-19):** after the 16 chapter the players proceed to
  the Cell Games; no more story is planned for the wait.
- **Castle defense (Ryan, idea for later, not MVP):** each Dragon Ball found cuts to a separate
  castle-defense game where waves of Cell Juniors try to steal it. The hunt appears to gate the Cell
  Games (`docs/story-rom.md` section 8); confirm in play before building on it.

- **16 selectable until the Cell Games (Ryan, 2026-10-20):** after the workshop scene 16 is in the party and
  selectable on the save pads, so the two players can trade who is Krillin and who is 16; he stays after the
  chapter and leaves for good at the Cell Games' start, where he is the stock NPC who dies. Alone, player 1 is 16
  after the scene (Krillin stands by the table as an actor; switch to him at a save pad).

## 4h. The Cell Games (Ryan, 2026-10-19; built 2026-10-19, `data/story/cell_games`)

Stock flow, fight by fight with the scripted player 1: `docs/story-rom.md` section 9. Ryan's plan
(2026-10-19). Draft lines below are Claude's, for Ryan to change.

**Before fight 1 (unchanged):** the arena grounds, Hercule's ring scene (his punches do nothing,
"Your ignorance is painful," one blow sends him gliding off the ring).

**Hercule's strength (Ryan): kept as it is.** His growth (`docs/hercule.md` 2) already brings his
toughness level with Gohan's around level 40 (less HP, more defence, a little more strength, less ki
power, no beams), and as player 2 he cannot lose the fight: at 0 HP player 2 gets back up at half HP
beside player 1. Only player 1 going down ends a fight.

**The no-reveal rule (Ryan): fine as planned.** Hercule is pulled in as Gohan's sidekick and the world
still believes his fake "single handedly" story; he is not revealed as the true hero until the Buu's
Fury storyline.

**A lost solo fight (Ryan): normal game over, as now.** When player 1 reaches 0 HP the stock game plays
the death animation and the game over. Player 2's solo fights (2, J2, J4) are built by handing player
2's pad the main character (the duels' pad swap), so their losses are the same game over; player 2's
own entity would only get back up at half HP.

**After the Games (Ryan):** Hercule's level is not touched (the stock `SetCharacterLevel 5, 40` and
"Hercule is now an available character!" are removed). Goku stays playable ("Keep Goku", already
applied) but now wears a halo, because he is dead: every one of his frames gets the halo of his stock
"dead" pose (group 17 in every player record, two frames of standing), so he keeps his full moveset
and transformations (built and merged 2026-10-19: sprites 176 / 177, rows 26 / 27,
`tools/halosprites.py`; Buu's Fury has no haloed Goku).

**One Cell until the end (Ryan):** every Cell fight before the last has a single Perfect Cell, no co-op
twin (stats 21-24 get `BOSS_NO_TWIN`); the twin Cells are saved for the final fight.

**Solo fights with a title card.** Fights 1 and 2, and the Cell Junior fights, are fought by one
player alone; the other player watches (no entity on the field, no damage). A title card before each
says who fights: "Player 1 fights" / "Player 2 fights". Ryan: this is one of the only times a player
fights alone.

| # | where | fights | against | notes |
|---|---|---|---|---|
| 1 | the ring | player 1 as Goku, alone | Perfect Cell, no twin | stock end: Cell destroys the ring |
| 2 | the desert | player 2 as Goku, alone | Perfect Cell, no twin | new end: Goku subs in Hercule (below) |
| 3 | the desert | player 1 Gohan + player 2 Hercule | Perfect Cell, no twin | stock end: 16's failed self-destruct, Cell kills him, Cell spawns the Juniors (four now) |
| J1 | the desert | player 1 as Krillin, alone | Cell Junior | new fight |
| J2 | the desert | player 2 as Piccolo, alone | Cell Junior | |
| J3 | the desert | player 1 as Vegeta, alone | Cell Junior | |
| J4 | the desert | player 2 as Trunks, alone | Cell Junior | stock end: 16's head scene, Gohan turns Super Saiyan 2 |
| 7 | the desert | player 1 Gohan (Super Saiyan 2) + player 2 Hercule | Perfect Cell, no twin | new end: two Cells come back (below) |
| 8 | the desert | player 1 Gohan + player 2 Hercule | **two Perfect Cells** (the final fight, both-down) | then the beam struggle |

Fights 1-8 keep the stock numbering (J1-J4 replace the stock 4-6). Each player fights alone three
times (player 1: Goku, Krillin, Vegeta; player 2: Goku, Piccolo, Trunks), two of them against
Juniors, and the pair fights Cell together three times (3, 7, 8).

**End of fight 2 (new).** Goku still gives up, but names Hercule instead of Gohan. Draft:
- GOKU: "I give up, Cell. But the tournament isn't over. There's someone else who's going to fight
  you... Hercule! Get out here!"
- Hercule walks out to the ring, stops, clutches his stomach. HERCULE: "Ooh... ohhh, my stomach! Must
  have been something I ate! The champ can't fight like this!"
- CELL: "This is your replacement, Goku? The clown I threw out of the ring?"
- Cut to GOHAN: "I can't let Hercule face Cell alone!" Gohan walks out beside him.
- HERCULE (straightening up): "Well... since the kid insists... stand back, boy, and watch a
  professional!"

**The Cell Juniors.** Cell spawns four (stock three), one per fight; each falls before the next player
steps in, with the title card between.

**16's head scene (stock, kept).** Hercule is already on the field, so he is the one who carries 16's
head over, as in the stock scene, played by player 2's Hercule rather than a separate actor.

**End of fight 7 (new).** Stock until the explosion: Cell spits out 18, swells, Goku teleports him to
King Kai's planet. Then, when he comes back: two separate pieces of Cell survived the explosion, so
two Perfect Cells return, stronger. Draft:
- CELL: "Did you miss me? When I exploded, two pieces of my core survived... and each one grew back
  perfect!" CELL (the second): "Twice the perfection!"
- Trunks is killed and Vegeta attacks as in the stock scene; Goku speaks to Gohan from the Other
  World as in the stock scene.

**The beam struggle (new staging).** The two Cells stand side by side firing; Gohan and Hercule stand
side by side firing back. Goku encourages both. Draft, adapting the stock lines:
- GOKU: "Dig deeper, Gohan! You too, Hercule!"
- HERCULE: "Wh-who said that?!" (a callback to his line when 16's head speaks to him)
- CELL: "These are your last minutes! Make them count!"
- GOKU: "Gohan, raise it higher! Hercule, hold on! He needs you!"
- HERCULE: "The champ... never... backs down!!!"
- VEGETA: "ARGHHH!!!" (stock: his blast distracts the Cells)
- GOKU: "Release it, both of you! Remember all the pain he's caused! NOW MAKE THAT YOUR POWER!"
- GOKU: "Now's your chance!"
The stock ending follows, including Hercule's "I DEFEATED CELL! SINGLE HANDEDLY!", which is now half true.

**Additions (Ryan, 2026-10-19; draft lines Claude's):**
- **No save pad** at the arena: as in the stock game, a game over sends the players back to their
  last save before the Games.
- **The ring barrier (Ryan, 2026-10-20):** Goku only, as in the stock game, but no level gate (stock: level
  40; the 2026-10-19 build let anyone through at level 30). The fight-1 script makes player 1 Goku.
- **Super Saiyan 1 Gohan (Ryan, 2026-10-20):** from the Games' start Gohan is the teen Gohan of the cutscenes
  (sprite 56, row 2) and can go Super Saiyan on B (stock kept him on kid Gohan's row, no transformation,
  until the scripted Super Saiyan 2). **Since 2026-11-01 (the perfecting pass, `docs/perfect-pass.md` 3.3) he has
  it from the Time Chamber:** the first "Training completed!" of the wait's training waves (before the Games, flag
  468) puts him on row 2 with the caption "Gohan can now transform into a Super Saiyan!" (Claude's line), so he
  transforms in the wait's fights too. The Games' own steps (the ring's row 2, the scripted Super Saiyan 2, Super
  Saiyan 2 Gohan in slot 8) are unchanged.
- **Hercule's walk-out and Gohan's entrance (Ryan, 2026-10-20):** the camera pans up to the crowd, Hercule
  steps in and the camera follows him down between Goku and Cell, pans to Cell for his line, then up to
  Gohan, who flies into the ring.
- **Hercule's excuse when Goku calls him out (before the stomach ache):** HERCULE: "Heh... I only
  slipped last time, you know!"
- **Hercule leaves after fight 3 and comes back changed.** When Cell spawns the Juniors: HERCULE: "Uh...
  this fight is a little too much for the champ right now. I'll, uh... supervise from over there!"
  and he runs behind the rocks (the watching player). He returns in the 16's-head scene, whose stock
  lines already end with him changing his mind ("Enough! I will help you! It would be shameful for a
  world champion to run away."), and after Gohan's Super Saiyan 2 he steps back in: HERCULE: "The
  champ is back! Let's finish this together, kid!"
- **16's last words, a short callback** to the birds he watched with Krillin, added to his stock
  speech to Gohan: "The birds I watched with Krillin... protect them, Gohan."
- **Everyone helps in the beam struggle:** Vegeta's stock blast hits one Cell, and Piccolo, Krillin,
  Tien and Yamcha blast the other (each a short line or shout), before Goku's "Now's your chance!"

**Ryan's F4 play-test (2026-10-20):**
- **Tougher Cell Games:** every Perfect Cell +60 % HP and +15 % chase speed (stats 21-25 and the second Cell 140),
  the Juniors +50 % HP and +15 % speed (`bosses.h` `CELL_*`, the boss rules' new `hp_pct` / `speed_pct`).
- **Two Juniors each for Vegeta and Trunks:** Cell spawns six Juniors; J3 and J4 are a pair (stat 141 + 142,
  both-down, two bars), J1 and J2 stay one each.
- **The beam struggle (Ryan):** one clash, Gohan's and Cell's: Hercule stands behind Gohan and the second Cell
  behind Cell, both in the beam pose with their beams adding to their partner's, every beam stopping where the
  clash meets; at the end Hercule's beam pushes through with Gohan's, the second Cell explodes with Cell, and
  Hercule stays.
- **The last fight to 0:** fight 8's bars run over the whole HP (stock: drawn over 20-100 %, so they looked a fifth
  full when the Cells fell).

**Hercule's beam pose (Ryan): new art**, copied from how Goku and Gohan look in their Kamehameha
(built and merged 2026-10-19: sprite 72 group 18, `tools/herculesprites.py`). Every other Cell Games
decision above is made.

**Staging (Ryan, 2026-11-05: "Hercule needs to be written into all the Cell scenes because P2 could be them", "dont over-do it"; built, `tools/gen_cell_games.py`).**
Player 1 is Goku at the ring, player 2 anyone selectable, but player 2's choice changes nothing: his entity is gone in every scene (solo modes, warps
without entities) and he is bound to Hercule for fights 3, 7 and 8. So each scene plays one staging with Hercule's actor, in both modes: flat on his back after
fight 3 (alone, on his feet: he had left), up for "supervise from over there" and off to where 16's head finds him; back the way he left, to Gohan's side; on the field after fight
7, backing away from the bomb and jumping with the rest at Cell's return; at Gohan's side before fight 8. Before a team fight he stands where player 2 respawns
(12 px left of player 1), so the handover does not show. Alone there is no partner in those fights, and he says so and clears off, which suits him. Each Junior
fighter flies down from the crowd. In the aftermath the four standing fighters walk in; Hercule takes it in, gets ignored, and goes to find the cameras. Draft lines, Claude's:
- before fight 3, alone: HERCULE: "Go ahead, kid, you warm him up for me! I'll, uh... study his weak points from back here!"
- before fight 7, alone, after "Let's finish this together, kid!": "...Right behind you, kid! Way, way behind you!"
- before fight 8, alone: HERCULE: "Tell you what, kid... this one's all yours. The champ wouldn't dream of stealing your moment!"
- the aftermath, both modes: HERCULE: "Is... is it over? Ha! Hahaha! Of course it's over! Did everybody see that?!"

**The cutscene pass (2026-11-06, branch `nb-cs3`; shot by shot in `docs/cutscenes/batch3_games-postgame.md` section 3).** No line changed and none was
added. What the player now sees differently: Hercule's punches land under a Cell who does not flinch; the ring is seen breaking; Goku lowers his guard
to give up, the crowd turns to a Hercule who was leaving, and alone he clears off before fight 3; Cell crushes 16's head underfoot and Gohan's change
has tremors, a silence and the white (**his scream is read before the white, so he is silent once transformed: Ryan's to keep or drop, its own
commit**); 18 lies where Cell spat her out; the bomb ticks under every line and Goku and Cell flicker out without a white; Vegeta's charge is a volley
and Gohan takes the shot meant for him; in the struggle the clash moves and **Goku's spirit stands at Gohan's shoulder while his lines are open (an
image where the stock has a voice: for Ryan to review, its own commit)**; the Cells go in one wave, no explosions. Decided against and not built: a
Senzu Bean for Cell, any new line.

**Triggers and side content around the Games (Ryan, 2026-10-19):**
- **The arena stays locked until the Krillin + 16 chapter is done** (flag 421), on top of the stock
  Dragon Ball gate (flag 191). The Broly chapter is optional: playable before or after the Games, and
  it stays available any time after its trigger.
- **Title cards for the team fights too:** "Players 1 & 2 fight!" before fights 3, 7 and 8.
- **Super Saiyan 2 Gohan as fast and strong as in the fight (Ryan, 2026-10-20):** his row 28 takes the stock
  Super Saiyan 2 row's class (0x030021E4: combat bytes 100, HP regeneration, the aura loop; he walks about 70 %
  faster than Gohan) while staying a base form (flags 0), so nothing turns him back into Gohan.
- **Super Saiyan 2 Gohan as his own character:** sprite 58 is a full playable set (the stock game
  already gives player 1 a Super Saiyan 2 Gohan for fights 7 and 8, so a display row with it exists).
  After the Games he joins as a separate, very strong party member; regular Gohan stays selectable.
  Needs a ninth party slot (`PARTY_SLOTS=9`; slots 0-7 are taken).

**Levels (Ryan):** no level check and no level raise: Goku fights 1 and 2, and Krillin, Piccolo, Vegeta
and Trunks fight the Juniors, at whatever level they have when the Games start.

**Built (2026-10-19), and how it differs from the plan in small ways:** every fight plays with the fighters
above, tested end to end headless (`docs/testing.md` "Cell Games"). Details for Ryan:
- In player 2's solo fights player 1's pad is ignored, so the title card and the scene after the fight are
  advanced by player 2's A (it reads as "your turn").
- In the 16's-head scene player 2 is hidden and the stock Hercule actor carries the head (scripts cannot walk a
  player's entity); player 2 is Hercule again for fight 7 right after "The champ is back!".
- Gohan's power-up before Super Saiyan 2 no longer waits for its animation (it never ended in co-op tests).
- In the beam struggle Hercule and the second Cell fire held beams (refreshed at each step, since a beam fades
  on its own); the big clash spark stays between Gohan and the first Cell (it is part of the map).
- Super Saiyan 2 Gohan joins at the very end with "Super Saiyan 2 Gohan is now an available character!"
  (CoopCall 20); the statue for beating Cell is the stock one.

**Build list (mechanics, no decision needed):** hide the watching player during solo fights; the title
cards; player 2's pad driving the main character (Goku, then Piccolo and Trunks) while player 1 watches; Krillin and the fourth Junior
record; `BOSS_NO_TWIN` on stats 21-24 and a `BOSS_PAIR` rule for the twin Cells; player 2's Hercule
carrying 16's head instead of the Hercule actor; two Cells and two beams in the struggle scene; the ending without Hercule's level set and message; the ring barrier (any character, level 30);
Hercule behind the rocks during the Junior fights; the Z fighters' blasts at the second Cell;
no co-op twin for the Juniors in the solo fights;
Goku's haloed sprites (and display rows) swapped in when the Games end.

## 4i. After the Cell Games: the wishes and the Android 13 post-game (Ryan, 2026-10-19; the Lookout part built 2026-10-19)

Stock flow: `docs/story-rom.md` section 9 (the wish scene, the fly-over, the credits, the Trunks
epilogue, then the title screen; the talk-show bonus ending).

- **Wish 1 unchanged:** everyone Cell killed comes back; Goku cannot return and chooses to stay dead.
- **Wish 2 changed (Ryan):** instead of Krillin's wish to take the bombs out of the Androids, someone
  (Yamcha) slips: "I wish we always had someone strong like Goku around," and Shenron answers "YOUR
  WISH IS GRANTED." What it did stays a mystery (it unlocks Hercule's potential; no game change yet,
  it pays off in the Buu phase).
- **The bomb wish and 18's reaction to it are gone** (see Krillin's interrupted wish below).
- **The arctic explosion:** a screen shake and word of a big explosion in the arctic; 18 says she is
  going to check it out. This leads into the Android 13 post-game.
- **No credits yet:** a star on the world map marks the arctic (zone 15 area 1); the players go there
  and fight Android 13.
- **The real ending later:** the players return to the Lookout to end the game and start the credits.
- **17 and 18 at the arctic (Ryan):** 18 flies off after the Lookout scene, looking for 17 and going to
  check out the explosion, so 13, 17 and 18 are all there when the players arrive. The scene is set on
  arrival: a struggle between them and 13, some dialogue, then 13 absorbs 17, then 18, and transforms
  into Super 13.
- **Super 13 (Ryan): new art, a big towering boss** with lots of health, like Cell. New sprite with
  animations and fighting moves, a full AI strategy, slow-moving, attacking with combinations of
  different ki blasts and large ki blasts; since he is slow, his blasts partly home in on the
  players. (Base 13 is sprite 165; Super 13, the blue-skinned muscle form, is in neither ROM. The
  Android 16 boss, `android16.c`, already has homing projectiles and a special-attack scheduler to
  build on.)
- **One fight (Ryan):** players 1 and 2 against Super 13, after he has absorbed 17 and 18 (no fight
  against base 13).
- **Anyone can fight (Ryan):** the players arrive as whoever they are and fight as them. Those two
  characters say they have to stop this; the rest of the party watches from the sideline, so open
  dialogue still works (lines written per speaker or with the player's name; the duplicate-NPC rule
  keeps the two players' characters off the sideline).
- **After 13 (Ryan):** back to Dende's Lookout. Since 2026-11-25 (Ryan: "it shouldnt transport me to kamis lookout. the cutscene
  should have everyone celebrating, and then the player says 'we should get back to Kamis lookout' and thats it!") the summit
  scene ends with everyone celebrating (Tien and Yamcha come over, each throws up his victory pose with a hop), Vegeta's line when
  he is played, player 1's "We should get back to Kami's Lookout.", "Journal Updated!", and the players stay on the summit; its
  world-map sign (dark during the fight) takes them on, the Lookout's star is back on the world map (382), and arriving below Dende
  (or talking to him) plays the finale (`pg_finale_cond`). (2026-10-20 to 11-25 the scene faded and warped below Dende.) The players' characters say they are happy to finally
  have time to relax with no enemies to fight. Dende's last line: "Talk to me if you want to discuss
  our times of peace!"
- **Dende's prompt, from then on whenever he is talked to:** "Are you ready to see how it all ends?" Yes / No.
  (Ryan's first wording offered to "start 'Dragon Ball Z: Buu's Fury' co-op"; reworded 2026-12-19 for the release, the Buu
  campaign being dropped.)
  - No: DENDE: "Okay. Come talk to me when you're ready!"
  - Yes: a second prompt, "Are you sure?  This plays the ending." Yes / No; Yes plays the
    ending and the game returns to the title screen (nothing saves on the way).
  - To build: stock dialogue has no yes/no choice (a search of every map script found none); the
    closest UI is the save pad's two-option menu (Save / Switch Characters).
- **The ending (Ryan):** the credits that originally followed the Dragon Ball wishes, and the bonus
  ending (Hercule's "Late Night with Rob Howard") always plays too, no statues or level 50 needed.
  Draft order (Claude's): the talk show, the credits, the Trunks epilogue, "The End". (The Buu's Fury campaign that
  was to follow is dropped, 2026-12-06.)
- **The arctic (Ryan):** the Vegeta barrier is removed. The arctic is reachable only in this post-game
  (today nothing in normal play leads there: it needs a world-map landing that appears with the
  explosion, plus the star), and it is reworked into a slightly new map with a somewhat different size
  (room for a towering boss and the watchers on the sideline).
- **Krillin in the wish scene (Ryan):** KRILLIN: "I have a wish..." and Yamcha blurts out his wish
  first. No Krillin and 18 moment: that is not part of our story.
- **The explosion cue (Ryan), at the Lookout after the wishes:** a screen shake. BULMA: "What was that
  explosion!? Don't tell me you guys didn't finish off Cell!" PICCOLO: "No, I told you I no longer
  sense Cell! There was just a great pulse of power in the Arctic." ANDROID 18: "It must be my brother.
  I'm going to go check on him." (It is really 17 and 13 fighting, which sets the stage.)
- **Android 16 (Ryan):** the first wish brings him back too, but he stays out of the game and the story
  from here on; he may return in the Buu's Fury part.
- **Goku as an angel (Ryan):** Goku stays playable with his halo, including against Super 13; no
  explanation needed.
- **The arctic, as a route (Ryan):** a landing spot in the far north of the world map (with the star),
  a couple of areas of enemies climbing a mountain, a save pad at the top of the climb, then the next
  area: a big open clearing on the summit where the battle is. A flight spot back to the world map
  once there. (Zone 15 area 1 reworked plus new zone-15 areas; enemies for the climb to pick.)
  **Built 2026-10-19 (maps and access only):** zone 15 areas 1 and 5-8, the far-north landing behind
  flag 381 with the star until flag 382, Snowy Highlands' wolves, lions, birds, bandits and tiger
  bandits on the climbs; the scenes are the post-game chapter's (spots in `docs/maps.md` 9a).
- **Hercule's tease after Yamcha's wish (Ryan):** cut to Hercule at the TV station: his stomach growls
  for a second. HERCULE: "Huh? Must've been something I ate!"
- **The Lookout scene keeps Gohan teasing Krillin about 18** and her "Not that easy" (Ryan).
- **The whole party flies to the arctic:** PICCOLO: "We're all going." (Ryan)
- **Pre-fight lines against Super 13:** a few characters get their own line when they are one of the
  two players; everyone else uses one generic line (Ryan).
- **The epilogue, rewritten (Ryan).** Stock: after the credits Future Trunks returns to his timeline,
  destroys that timeline's 17 and 18, then its Cell, and "The End." New: Trunks returns, says he is
  ready to take the Androids down, and old Hercule (the future timeline's Hercule from our prologue)
  walks up: "Hey! I already beat them with my Megaton Punch while you were gone!" He doesn't know why,
  but he feels stronger than he has ever been. A hint that our timeline's Hercule will one day be the
  hero. Then "The End."
- **The end of Super 13 (Ryan):** he explodes at the end, and 17 and 18 die with him. VEGETA: "*spits*
  At last. The end of those clankers."
- **Difficulty (Ryan):** Super 13 is slightly harder than Cell; no extra reward.
- **Rocks on the summit (Ryan, 2026-10-20):** four breakable rocks for health / ki around the clearing.
- **More health and a bigger transformation (Ryan, 2026-10-20; the lines Claude's drafts, approved):** 14000 HP
  with two players, 9800 alone. After absorbing 18: the camera closes in, three growing surges, ANDROID 13:
  "Yes...  YES!  I can feel their power!", "The whole mountain is shaking...", a long white-out, Super 13 and
  the biggest shake with his music starting, "Now...  I am complete!", SUPER 13: "Look at me.  Even Cell would
  tremble!"
- **Defaults (Claude's, Ryan may change):** before Super 13 is beaten, Dende points the players north
  ("That power in the Arctic... someone has to stop it!") and his Buu's Fury prompt only appears after
  13; 18 is removed from any place that shows her once she is dead; the arrival scene plays in full the
  first time and in short after a reload at the summit save pad; Super Saiyan 2 Gohan joins with
  "Super Saiyan 2 Gohan is now an available character!" when the Games end; Super 13 is tuned a little
  above the twin-Cell fight.

**Built so far (2026-10-19, `data/story/postgame`, tested headless end to end):** everything on the Lookout: the
wishes, Hercule's tease at the TV studio, the explosion, 18 leaving, the Arctic opening on the world map, Dende's
reminder, the finale, both questions, and the ending (talk show, credits, the new epilogue with old Hercule, the title
screen). The arctic maps are merged (`arctic_route`). The summit is built too (`data/story/arctic_summit`, through
`data/maps/arctic_summit.json`): 13 against 17 and 18, the absorptions, "I am complete!", a line from player 1's
character (Vegeta, Hercule, Krillin and Piccolo have their own; the rest share "We have to stop this!") and one
naming player 2, the fight, the explosion, Vegeta's "clankers", flag 382; the sideline watchers stand only when
neither player plays them. 13 turns into Super 13 (sprite 180, portrait 122) in the scene, and the fight is the Super
13 boss (stat 145, `src/coop/super13.c`); the full scene plays again after a reload at the ridge pad (a flag saved after the pad cannot tell). Notes for Ryan: Dende's
question answers with the button that closes its last page (A yes, B no); the epilogue's old Hercule uses the Buu's
Fury Hercule sprite (158), so builds without `roms/buu.gba` show his stock sprite instead.

**The cutscene pass (2026-11-06, branch `nb-cs3`; `docs/cutscenes/batch3_games-postgame.md` sections 5 and 6).** No line changed and none was added.
The finale stands whoever plays: player 1 on Piccolo, Vegeta, Trunks or Krillin takes that character's place (there were two of him); **Gohan is in the
finale whoever plays** (an actor unless player 1 plays a Gohan: the goodbyes are his and to him; kept for the plot, as the wish scene's cast is); player
2's character stands too, Goku and Hercule beside the group; player 1 Piccolo opens with his own "Peace...  for now." and the shared line shows player
1's own portrait. The talk show's guest is Hercule whoever player 1 was. The wishes: Krillin steps up, Yamcha muses it first, everyone turns on him;
Hercule is mid-brag when his stomach growls; Piccolo senses the Arctic before the blast and 18 looks back once at Krillin. The summit: the players
stand in the picture; 17 and 18 fight, 13 throws them down and absorbs them where they fall; each surge blows the snow out; Tien and Yamcha's blasts
do nothing and his one blast lays them out at the rim for the fight; **a retry in the same session plays a short form** (he stands transformed, his
last line, the players' lines), which is 4i's own default ("in full the first time and in short after a reload at the summit save pad") as far as RAM can tell: after a loss and the reload that follows it; after the console was off, or a soft reset, the full scene plays again (Ryan kept that).

**Pre-play check (Ryan, 2026-10-20):** no healing between the Cell Games fights (the arena's breakable rubble
drops HP / EP pickups, as in the stock game); the journal lists our chapters; Super 13 gets a boss track; Broly
stays reachable after the Games with lines that fit either way; losing to Super 13 replays the summit scene from
the ridge pad (kept); fight 2 is player 2's in co-op, and alone player 1 plays it.

**Mechanics (Ryan, 2026-10-20):** reviving a downed partner (hold A for 3 s beside them; 10 s on Normal before
a game over) and a difficulty chosen once at a new game (Easy / Normal / Hard). Not wanted: prize money and a
shop, a city-defence mission. No player-count setting: one player is playing without the second controller
(built 2026-10-20, `docs/coop-design.md` "One player").

## 6. Buu's Fury (phase 2; decided 2026-11-01: chapters inside our ROM, not a separate ROM; facts in `docs/story-buu-rom.md`)

**Dropped 2026-12-06** (Ryan: "it would take too much time and we have another project to do"). Kept below as the record.
Its imported art stays in the release (`docs/release.md`). Dende's post-game question still names Buu's Fury
(`tools/gen_postgame.py`).

- The aura from the Cell Games is real; when Goku needs a fusion partner against Buu, Hercule is
  the one there: a new row and sprite for the fused form in the Buu ROM. Vegito stays for Janemba
  (whether that fight exists in Buu's Fury is still unchecked).
- The final blow on Buu is Super Saiyan Hercule's, with the Spirit Bomb beat kept as his crowd call.
- Done so far: Buu's Fury's sprite format is decoded and its art converts into LoG2
  (`docs/sprites.md` "Buu's Fury": old Hercule 158, Broly 159, the ship 171), and its maps use
  LoG2's format (`docs/maps.md`). Still needed: a pass over its party, display rows, scripts and
  saves, save conversion from LoG2, the fusion scene as a script edit, the fused form's sprite.

## 7. Still open

- **Tournament mode** (Ryan, 2026-10-24/25): a World Tournament on Papaya Island open from chapter 1; planned and
  built on 2026-10-25 (`docs/tournament.md`); in Ryan's playtest rounds since (`docs/tournament.md` 15-24), with the
  fighters' dialogue (`docs/tournament-dialogue.md`).
- Super Saiyan Hercule's look: gold afro (what we have) or a different "Super Human" look?
- Name of the Goku + Hercule fusion in our text ("Gokule" is the fan name).
- UI note: save-pad switching with only two characters already works as a trade (player 1 taking
  player 2's character hands player 2 the old one).
