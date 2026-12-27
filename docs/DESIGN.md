# Santa's Secret: design and architecture

Contains full story spoilers.

## The secret

Santa is the workshop's best product.

The first Claus died in 1893. The elves could not bear to close, so the head toymaker
built a replacement. The current Santa is a toy: stitched, stuffed, wound once a year,
and made of the only material that moves on its own. Parts wear out. The hands go first.

- **The Naughty List** was never a list of children. It is a parts requisition.
  The names are staff.
- **The toy you assemble in Shift 1** (the "Jolly Fellow") is a scale model of him.
  Order cards specify `HANDS: BLACK`. By Shift 4 the player finds the same bench,
  the same tools and the same order card, at full size.
- **You were hired for your hands.** The application form asked for a glove size.
- **The Prototype** is the toymaker's first attempt.
- **The Forgotten** is the toymaker.
- **The Nutcracker** guards the basement from the inside. Everyone assumes it keeps staff out.

Left unexplained on purpose: who rings the shift bell, why the snow never melts on the
player's bunk, and who has been writing to the player from Bench 4.

## Horror rules

1. **Hands before face.** Every reveal of Santa leads with something small that is wrong.
2. **Work is the leash.** The player must look down at the bench. Things change when they do.
3. **Nobody reacts.** Other elves behave as if nothing happened. That is worse.
4. **Loud scares need room.** One staged one per shift, and between those the small ones in `src/play/Jumps.js`, 55 to 100 seconds apart at the least.
5. **Rules the player can learn.** Santa moves when he is not lit. That makes him fair, and frightening.
6. **Return to cozy.** After the worst moment the music comes back on.

## Shift roadmap

| Shift | Work | Horror | New systems |
|---|---|---|---|
| 1 Orientation | Build Jolly Fellows to order | Blackout, He's Waiting | Everything in stage 1 |
| 2 Missing Inventory | Sorting, stock checks | Security Camera, storage chase | Inventory, documents, storage area |
| 3 Night Shift | Machine repair, alone | Nutcracker, factory chase, the Wrong Present | Patrol AI, hiding, sound detection |
| 4 Restricted Access | None. The bench is downstairs | The Forgotten, Prototype, basement chase | Puzzles, power routing, basement |
| 5 Christmas Eve | One last order | Lockdown, snowstorm chase, Santa hunt | Endings, boss encounters |

## Shift 2, Missing Inventory

**Idea:** Shift 1 taught that light holds him. In Shift 2 he has learned about the light, so being small
and quiet is what keeps you alive. The missing stock is staff.

| Beat | Checkpoint | What happens |
|---|---|---|
| Dormitory | `start` | Wake up, pockets and papers, five beds and four names. Nobody remembers Pip |
| Stock check | `stock` | Count real items on real shelves, refill short lots from the returns trolley. Last lot: *Staff* |
| Watch room | `watch` | The Security Camera. Pip is standing behind you, without his hands |
| Lights out | `night` | Reach the records cage while Santa strolls the aisles, humming. Quiet failure: he walks you to bed |
| The ledger | `cage` | Suspicious records. Lower the page and he is at the door. Storage chase to the hole behind Pip's bunk |

Rules introduced: he hears running, winding and toys. Wind-up soldiers draw him. He does not fit through
the gaps under the shelves. Pip marked those gaps with chalk hands.

**The figure on the camera is not a threat.** Pip points the way. The loud moment is saved for the cage.

Areas: `factory` and `stores` (dormitory, corridor, watch room, stores, cage). Each area has its own light
bake but shares the six light groups, so moods and flickers work everywhere. Only one area is drawn at a
time; the watch room monitors draw the other one into a texture.

## Shift 3, The Night Shift

**Idea:** Shift 2 taught you to be small and quiet. In Shift 3 you have to make noise, because the only way out is to
mend the machines. The work itself is what gives you away.

**What the player learns:** nothing they have built was ever shipped. Behind the conveyor flaps a machine takes every toy
apart and sends the pieces back to the benches. The orders exist to keep hands in practice. And the present with a name on
it says *Wren*: the player is Pip's sibling, signed on under another name to look for him. (Shift 2 plants this: the undelivered
letters are to Wren, and Marnie hears the player say "a name that was not one of ours" in their sleep.)

| Beat | Checkpoint | What happens |
|---|---|---|
| Nights | `start` | Marnie and Tobias go to bed. Mend the Wrap-o-matic, alone. This teaches repair in safety |
| The Wrong Present | `present` | It stops at Bench 4 and knocks. Inside: a soldier kicking the lid, a letter from Pip, a large brass key. The kicking stops. The ticking does not. The Nutcracker's niche is empty |
| The Works | `works` | Climb through the flaps. Clear the Reclaimer. Hammer, and something under the floor hammers back. Look through the grating: Bench 4, seven times too big |
| His rounds | `rounds` | The steam fails and the shutters fall. Mend the governor and the line shaft while the Nutcracker walks |
| The line runs | `chase` | The main switch closes every door but the press line. Out through the machinery, then drop the hammer on him |
| Nobody at the door | none | The red door is knocking. "He was not there to keep you out, little one." |

**The Nutcracker's rules** (Pip's letter and the service card state them, the machine proves them):

1. It sees what moves. Stand still in front of it and it loses interest, even if it is looking straight at you. A lit torch counts when you swing it.
2. It hears tools from far away and footsteps from close by, but its own clockwork deafens it. Walk while it walks. Stop when it stops.
3. It is fast in a straight line and has to stop to turn.
4. It cannot stoop.

It is meant to be the opposite of Santa: he hums and glances, it ticks and stares. Freezing is fatal with him and correct with it.

**Hiding places:** six lockers. Being seen climbing in is fatal. If it comes to look, stop moving the mouse: the door rattles.

**Repair** is done by hand on an open panel: pull out what is jammed, pick gears that mesh and drag them onto the pegs, wind the
nuts down, drive the pins, bring the gauges into the green. Every loud step has a slow quiet version. A and D look over
your shoulder. Leaving a panel keeps your progress.

**Tuning notes**

- If it walks into a player who is standing still, it stops, bends over them for about four seconds, then turns back the way it
  came. Without this it would push against someone who was obeying rule 1.
- It hears about 8 m, and less than half of that while it is walking.
- On the press line it waits for low presses and hammers the shutter down. It starts about a second after the player gets control and eases off when it is
  close, so stopping for one shivering press is allowed. Hesitating at several is not.
- The hammer is a deliberate two-step: take hold of the lever, watch it come, pull when it is underneath.
- After being caught the next try is a little calmer (`Sentry.calm`).

**Testing:** `src/dev/drive.js` plays each shift through the real inputs, and `src/dev/trial.js` repeats the rounds and the chase with
different kinds of player (careful, careless, bold, cautious, late). Neither is included in the built game.

## The sleep between Shifts 3 and 4

`src/story/Dream.js`, `src/world/Home.js`, `tools/blender/home.py`. Checkpoint `home`, filed under Shift 3; `stats.loop` is the time round.

One hall, walked in one direction four times. The lobby at the end is the lobby at the beginning, built twice from the same function, so
stepping from one to the other costs a frame and shows no join (`Home.wrap`). It explains why Shift 4 starts twenty days later, and why Pip was taken.

| Time | What happens | Rule |
|---|---|---|
| Warm | Three knocks. A tape through the letterbox. "Which of you is this?" Wren says "Pip." | None. The player says it, by pressing the button |
| Cold | One coat. One more in the photographs. Something at the end of the hall | He comes nearer while nobody looks |
| Red | DON'T TURN ROUND | He walks one step behind, in the player's own footsteps. Turning past 110 degrees, or walking back, ends it |
| Last | Pip by the tree. "You said my name." | None |

Shift 5 pays it off three times: at the bench, in the Good Hands ending, and in the Midnight ending with Pip.

## Shift 4, Restricted Access

**Idea:** Shift 1 forbids the red door. Shift 4 is an order to open it. The basement runs on one small dynamo, so every step
forward is paid for with light.

**What the player learns:** the first Santa was a toymaker who died in 1893. The house carved a new one. The Naughty List is
a list of staff and what can be used from each of them. The bench downstairs is the same as Bench 4, the same tools and the
same order card, for a man seven feet tall. His hands are due tomorrow.

| Beat | Checkpoint | What happens |
|---|---|---|
| The card | `start` | 23rd December, though yesterday was the 3rd. Everyone works, nobody looks round. The order card says: open the red door. It never had a lock. Something was holding it |
| The guard room | `down` | Safe room. A lamp, a stove, a red line on the floor worn by one pair of boots. Out along the gallery to the dynamo. Someone hangs at the far end, watching |
| The dynamo | `power` | Mend it by hand. The board has one cord and too many sockets: the gallery lamps, or the records shutter. Choosing the records means crossing back in the dark. Something starts to click |
| The list | `list` | Read the Naughty List. A second cord is in the old dormitory, at the only bed that has been made |
| Bench 4 | `bench` | The bench shutter needs both cords, so the whole basement goes dark. Full size: the bench, the head, the black gloves, the card |
| It has learned | `chase` | The clicks do not stop. Every shutter moves. The way you came is shut, and the way out goes through rooms you have never seen |
| The top of the stair | none | Santa is waiting with the tape measure |

**The Prototype** (Drawing no. 1). Seven foot one of oak, half a plaster face, never given hands. It has fitted what it could find.

1. It runs on a spring. It winds itself, and **each click is one second it can move**. The number is never the same twice.
2. When the spring is spent it stops wherever it is, head hanging. Then it is safe to walk past. If the head is up, it has not finished.
3. It chooses a different way of moving every time it winds: upright, on all fours, or bent over backwards.
4. It goes to the last thing it heard. It has no hands, so it cannot open a cupboard. It can run down leaning on the door.
5. It will not cross the red line. A soldier stood on it for a hundred and thirty years.

**The Forgotten.** The toymaker, or what the parts list left of him. No beard, no voice, no hands. He hangs from the hoist rail by
the back of his nightshirt and drifts along it with his toes trailing.

1. He keeps his distance and never attacks. Walk towards him and he slides away.
2. **He always points at the Prototype** with an empty sleeve. He is the only warning you get that is not a sound.
3. Torchlight hurts him. Hold it on him and he rattles the rail, and the Prototype comes to the noise.

He is meant to be the scariest thing in the basement until the player understands him, and the only help afterwards. In the chase
he hangs in the doorway that is still open.

**Each enemy asks for a different skill:** Shift 1 aim a light, Shift 2 be low and quiet, Shift 3 keep still, Shift 4 listen and count.

**The chase** is built on the spring as well. It sprints faster than the player can run, then has to stop and wind, so the gap opens
and closes. The open way through the records is picked fresh each time, so it has to be read, not remembered.

**Hidden room:** the post room. Every letter home that was ever posted on a Friday. Of all the portraits in the gallery only one has bare
hands. Push it.

**Left unexplained:** who writes from the downstairs bench. The letter in the post room is in the player's handwriting and dated 1893.

## Shift 4 tuning notes

- The Prototype's chase pace is 3.6 m/s in 3.2 s bursts, three clicks between them. Twice per pursuit its spring gives out with its
  fingers already closing (`slips`). A player who stops for up to about 1.2 s at every corner still gets out; 2 s does not. Each
  capture lowers the pace.
- `creep`: once every 38 to 60 s at most, while it is spent, five metres or more away and out of sight, it is suddenly standing
  three to four metres from the player. It cannot hurt from there and goes slack once it has been seen.

## Shift 5, Christmas Eve

**Idea:** every earlier shift taught one way to survive him. Tonight he has read your file, so he knows them too.

**What the player learns:** he is wound once a year, at midnight on the 24th, by whoever has the best hands. The winding is
what the staff are for. Tonight it is due, and nobody is left to do it but Wren.

| Beat | Checkpoint | What happens |
|---|---|---|
| One last order | `start` | The factory at its warmest. Marnie and Tobias at their benches, then not. The doll on the card is Wren |
| Lockdown | `lock` | Alarm, red light, every door shut. The announcements know where you are. Three alarm fuses hold the stair gate shut, one on each far wall. Pull them, then the breaker |
| His office | `office` | His desk, his gloves, your application form. He knocks on his own door, and waits. Hide. He looks where you usually hide |
| The box | `dock` | Behind the clock is where he sleeps: a packing case with straw in it. A chute to the loading dock, a sleigh that has never moved, a door that has to be cranked |
| Whiteout | `storm` | The yard in a blizzard. Shed, handle, gate |
| The gate | `gate` | He cannot pass it. The road is open. Pip is still inside |
| Midnight | `hunt` | Back on the factory floor, his spring nearly spent |

**The snowstorm chase**

1. He follows your footprints. He cannot see any further than you can.
2. A gust fills them in. While the wind is up he has nothing to follow, and neither have you: hold to the rope.
3. There are bells on his belt. When they stop, he is standing still.

**The hunt.** Three parts, each answered with something the player already knows.

1. *Light.* He strains against it, and straining costs him spring. The torch runs down faster than he does.
2. *Keep hands clear.* He reaches across the belt for you beside the press. Start the belt.
3. *Midnight.* He is on his knees with the key in his back, asking.

**Endings** are things the player does, never a menu.

| Ending | How |
|---|---|
| Good Hands | Wind him |
| The Road | Walk out of the gate and keep walking |
| Midnight | Take the key out |
| The Toymaker | Dig up what is buried in the yard and give it back to the one it belongs to |

**He has read your file.** Before he searches the office he says where he will look. A player who used cupboards in Shifts 3 and 4
is told so, and he opens the wardrobe. A player who did not is told that too, and he feels under the desk.

**Left unexplained:** Wren is never cold. The snowmen wear things that belonged to staff, and nobody admits to building them.

## Shift 5 tuning notes

Found by playing it with the robot in `src/dev`, then changed:

- The lockdown could be finished in 17 seconds without once needing the announcements. The three alarm fuses make you cross the
  hall while they are talking.
- The belt can be climbed, and he has to go round by the west end. That is what makes the hall winnable once he has seen you.
- Crouching behind a bench or the belt hides you while he is only looking. It does not work once he is hunting.
- In the storm, being seen brings the next gust sooner. The weather takes your side a little.
- The press gets him on the second go. The first only takes his glove.
- The torch is wound to at least three quarters when the last hunt begins, so the storm cannot leave you with a flat one.
- Every capture adds a tip for that place, and makes him slightly slower there.

## What makes the monsters frightening

- **Wrong motion.** The Prototype is posed about eleven times a second, unevenly. Santa's neck gives all at once and stays bent. The
  Forgotten's head shakes too fast to see, then stops. The Nutcracker's head moves in clicks while its eyes move smoothly.
- **Real parts behind painted ones.** The Nutcracker has wet eyes and a second mouth (`src/characters/gore.js`).
- **Nearer than it was.** Santa steps closer in one blink of the torch. The Prototype creeps.
- **Blood is evidence.** Stains and drag marks say what happened in a room. On the lens it appears only when something reaches you.
- **Too tall, too thin, too few frames.** The Nutcracker is on stilts, with fingers as long as its forearm. It stoops lower the angrier it is, and
  running, it and the Prototype skip frames (`stutter`): the body stays where it was, then is where it has got to. The collision never skips.
- **It moved.** The taken elves (`tools/blender/taken.py`) are still for seconds, then are standing some other way. The choir swaps between three poses
  while nobody looks, and within reach it is always the one that reaches.
- Every one of these has a cooldown, so the big scares stay apart.

### Decision: one kit for every dreadful face

`tools/blender/dread.py` holds the skull, the torn mouth, the teeth, the pits and the lidless stare. Every monster head starts there, so they
look like the work of the same hands, which in the story they are. Black holes stay black: `gore.js` never paints blood over them.

- Santa runs on all fours above 2.2 m/s when he is not reaching, and rears up to grab.
- Being caught by him goes one of three ways (`Shift.scare`), never the same twice running: the lunge, hanging from above, the mouth over the head.
- The choir (`src/play/Choir.js`): the elves who were put away. They only move when unwatched. They take hold and call out, they never kill.
  Dark hall in Shift 5, and The Long Night from the eighth bell.
- Elves have a jaw, brows and lids. Speech opens the mouth in syllables, `stare` raises the brows.
- `src/render/Effects.js`: light under lamps, breath in cold rooms, bloody boot and hand prints. One draw call each.


## Build stages

1. **Player, factory floor, toy bench, one complete scare sequence** (built: Shift 1 plays from clock-in to end card)
2. **Inventory, documents, storage and dormitories, Shift 2** (built: plays from waking up to the end card; 8 papers, camera scene, storage chase)
3. **Nutcracker AI, hiding, machine repair, Shift 3** (built: plays from lights-out to the end card; 12 papers so far, press line chase)
4. **Basement, Forgotten, Prototype, Shift 4** (built: plays from the order card to the top of the stair; 20 papers, switchboard, hidden post room, basement chase)
5. **Lockdown, outdoor snowstorm, Santa hunt, endings, Shift 5** (built: plays from the last order to four endings; 26 papers, storm chase, three-part hunt)
6. **Achievements, chapter replay, difficulty tuning, final polish** (built: 29 achievements, 27 chapters, three difficulties, papers collection, credits, two hidden encounters)

## Stage 6: replay and difficulty

### Decision: difficulty changes the odds, never the rules

Every monster is a set of rules the player learns. Easier or harder must not make a learned rule false,
so `src/core/Difficulty.js` only scales numbers: walking pace, how fast they notice, how far they hear, torch drain,
how much the game eases off after a catch, and how long the clockwork ones rest. No scare or scene is removed on Trainee.
Difficulty can be changed at any time. An attempt remembers the easiest setting it used, so Overtime has to be Overtime throughout.

### Decision: chapters are real saves

The first time a checkpoint is reached, its save is also filed under `ss.marks`. Replaying a chapter restores that save, pockets included.
Chapters reached before this existed use the default data in `src/story/chapters.js`. A run that did not begin at the start of a shift
is marked `part`, and does not count towards awards for a whole shift.

### Achievements

`src/core/Awards.js` listens to the event bus and to saved progress. Game systems do not know it exists.
Notices wait until the player is calm (fear at or below .42), so they never interrupt a chase.
Awards that would spoil the story stay veiled until earned.

### Decision: nowhere is safe

- `src/play/Jumps.js`, the loud ones: turning round, switching the torch on, lowering a paper, looking up from the bench, hiding in a
  locker, opening one that is taken, something sprinting across, and the choir coming closer.
- They never happen while something is after you or somebody is speaking, never the same way twice in three, and never take the controls
  or make a noise a monster can hear. Settings has a switch for them.
- `src/play/Frights.js` also has the slow ones. By night: your own steps a moment late, prints that walk up to you, the choir nearer each
  time the light fails. By day: every hammer stops, somebody whispers without looking up, a figure at the edge of your eye, the lights dip.
- `src/dev/jumps.js` draws each one for checking.

### Hidden encounters

- Shift 3, the red door: listen twice, then knock.
- Any locker in Shifts 1 to 4: stay inside for more than 21 seconds.

### Decision: one fear shader with two dials

`src/render/Dread.js` runs on the raw picture, before bloom and tone mapping. `src/core/Menace.js` drives it.

- **Murk** follows the lighting mood. A cozy shift is clean. As the building goes wrong the walls go ochre and olive and begin to breathe.
  Only real red survives, and it burns. Nothing in it imitates a television: no scan lines, static, tearing or colour fringes.
- **Dread** follows how close a monster is: the edges close in, the picture bends round its face,
  and figures stand in the dark at the edge of sight. They are gone when you look at them.

It shows nothing the player could not already know. Through a wall, closeness counts half and has no direction.
"Fear effects" in Settings scales it. Head movement off cuts the warping to a quarter. Flashing lights off removes the heartbeat pulse and the red lurch.
`src/dev/looks.js` makes a contact sheet of it in every kind of place.

### Decision: the picture is a PlayStation 2 game

`Renderer.js` draws about 640 lines on High in whole-number pixels (Sharp uses the screen's own), 32 steps of colour with a 4 by 4 dither, no smoothing of edges.
Text and menus stay sharp. Anything measured in lines (dust, steam, snow) reads `LINES` from `util.js`.

### Decision: what the monster is

Santa, pulled. About 2.9 m of him, thin, grey-white, in the same suit gone nearly black with dirt and blood. His own face (`tools/blender/visage.py`):
an old man starved, solid black eyes, two rows of teeth, and a jaw that drops much too far. The beard hangs from the jaw bone, never from the skull,
so it cannot climb over the mouth. He is a little larger every shift (`Game.play`, `santa.size`).
In a catch his arms go round you (`santa.embrace`); reaching straight ahead put a sleeve in front of the face.

- **Nutcracker**: bone face, slab jaw, square teeth, shako. **Prototype**: carved ash, half a plaster mask winking, peg teeth, a beard of nails.
- **The change** (`Santa.js`, `#broken`): he falls, twitches, stretches, bends the wrong ways, whips upright. Short changes use the old standing version.

## Fun

What dragged: talk that could not be hurried, waiting to be allowed to move, and nothing to do about a monster but hide.

- **Hurry** (`Game.calm`): holding Space runs time three times as fast, never while something hunts, never when the scene is about to turn.
- **Baubles** (`src/play/Baubles.js`): breaking one makes a noise elsewhere; a hit stops a hunter for a moment and then it knows where you are.
  Five lie about at random wherever something hunts. A stunned hunter is simply left out of the frame, so no monster needed new rules.
- **Frights** (`src/play/Frights.js`): seven harmless scares, dealt like cards, every half minute or so while something is about but has not seen you.
- **The cage lock** in Shift 2 takes three separate turns. It used to hold the player still in his path. His route now starts somewhere different each try.
- **The Long Night** (`src/story/LongNight.js`): one life, twelve bells, one of eight twists a night. He walks as a man until he sees you.
  The Nutcracker joins at five bells. It is story object number 6 but never writes a checkpoint, only `progress.night`.
  Robot results over 14 nights: Trainee 7 to 12 bells, Full shift 1 to 12, Overtime 1 to 5.

`caught` and `found` are acted on at the start of the next step. Acting at once let loops that were already due survive into the next attempt.

## Size and speed

- `src/core/squeeze.js`: models are stored as differences between neighbours, one byte plane at a time, then gzipped. 176 MB of models become 23.
- `src/world/cells.js`: rooms are cut into 10 m blocks, so what is out of view is not drawn.
- `public/assets/env.bin`: reflections, photographed once by `tools/env.mjs` (dev server running). Take it again if the factory's light changes.
- `Renderer.prepare` builds shaders in parallel behind the loading bar. Relief and roughness textures are 512 (`tools/blender/shrink.py`).

## Sound

Only the voices are recorded. Everything else is made while the game loads.

- `src/audio/takes.js`: the recorded lines, in one file (`voices.bin`) with a list of where each begins (`voices.json`). Read by Kokoro, an open voice model, with `tools/voices`.
  Santa, the loudspeaker and the monster are one recording: the monster is played lower, with a second throat under it and a rattle, the loudspeaker through a horn. The whisper is Santa with the voice taken out and the breath left in.
- `tools/voices/lines.mjs` finds every line in the scripts. Lines with a gap in them are listed there in every way they can be filled. A changed line has to be recorded again.
- No sound plays twice running, and every one is played very slightly higher or lower each time, except the ones with a tune. A footstep is a heel, a toe and some of the floor.
- `src/audio/speech.js`: what says a line that has no recording. A talking machine. Text becomes phonemes (`words.js`, written by hand for every word in the script), phonemes drive vocal cords,
  breath, five throat resonances and a hiss. A new line of dialogue needs its new words adding to `words.js`, otherwise it is guessed.
  The numbers were tuned by scoring how often a spoken word was closest to a clear reading of the same word out of 353.
- `src/audio/creatures.js`: breathing, screams and handling noises, from the same vocal cords.
- `src/audio/Presence.js`: decides who breathes when. It listens and looks, and never changes a rule.
  Santa rattles and sniffs, pants when he gallops, and laughs when he is far off. The Nutcracker's works hide its breathing until it stands still.
- Being found: the room goes silent, you gasp, and 0.4 s later it screams. The wind and drone also draw back as anything comes near.
- Walls muffle, distance dulls, and each area has its own echo (`ROOMS` in `Audio.js`).
- The chase drums, the march, the clockwork and the strings follow the music slider.
- All sounds are made in four background workers while the game loads.

## The microphone

Optional, asked for once, off until allowed. `src/audio/Mic.js` measures loudness against the room and against the player's usual voice, less when the game itself is loud.
Nothing leaves the page. Recordings live in memory only; the outlines of the eight taught phrases (not sound) are kept in `ss.words`, and what you said you liked in `ss.tale`.

| How loud | He comes | He half hears it |
| --- | --- | --- |
| Under your breath | at arm's length | no |
| Talking | to about 6 m | to about 8 m |
| Shouting | to about 8 m | to about 10 m |

- The noise meter, bottom left, shows everything loud you do, with or without a microphone: crouching 1 of 14, walking 5, winding the torch 8, running 9, shouting 14.
- `src/ai/earshot.js`: a voice is whole for 4 m and gone by 13, and a wall takes nearly half. Half hearing makes Santa stop, turn his head roughly that way and carry on. Past that, nothing.
- It is the same `noise` event as a footstep, so every hunter already obeys it. In a locker with something at the door, half a second of talk rattles, a second has you dragged out.
- Words (`src/audio/listen.js`): each phrase is compared with the player's own example. No language model, so any language works. Unsure means no answer.
  Comparing with the game's own voices was tried and was no better than guessing.
- `src/play/Voice.js`: who answers. Santa by the phrase, sometimes in your voice. The Prototype repeats you in pieces. Someone inside the Nutcracker does too. The sewn-up elves hum along.
  With nobody there, it sometimes comes back late from behind you.
- Whole sentences (`src/audio/Ears.js`): the browser's own speech recognition, only where it can run on this computer (`processLocally`). Never the kind that sends sound away. Without it, the taught phrases do the same jobs.
- `src/play/sense.js` works out what kind of thing a sentence is. `src/play/Tempt.js` is what comes of it: ask where he is and he comes round the corner, brag and he runs, be kind and he loses his place, offer a cookie and he looks for it.
  With nobody hunting you he walks out all the same, at most once every 45 seconds, and then he is in your face (never if jump scares are off). Marnie, Tobias and Pip have their own answers to everything.
- `src/play/Drop.js`: say you like something and a very large one falls on you a minute or two later, with a shadow, a whistle and 1.9 seconds to move. Being under it costs a checkpoint, so it never comes while something is hunting you, nor in the last shift. It falls again after the ending, and that one does not miss.
- Santa talks while he hunts with or without a microphone. `src/characters/manner.js`: his face stays on you as he walks off, his head tips over while you look at him.

## Architecture

HTML5, three.js and Vite. Blender (scripted, headless) produces every model, texture and light bake.

```
tools/blender/     asset pipeline: textures, environment, props, characters, light bake
public/assets/     generated output, never edited by hand
src/core/          loop, input, events, state machine, saves, settings, asset loading
src/render/        renderer, post effects, relightable lightmap material, lighting director
src/player/        first-person controller, wind-up torch
src/world/         level loading, collision, interaction, conveyor, snow
src/work/          toy bench, stock check, machine panels and repair
src/characters/    rig wrapper, procedural animation, Santa, elves
src/ai/            enemy state machines
src/items/         pockets, usable items, papers
src/story/         shift scripts, dialogue
src/audio/         synthesised sound bank, music, mixing
src/ui/            HUD, menus, subtitles
```

Systems talk through an event bus. Story scripts call systems. Systems never call story.

### Decision: relightable lightmaps

The brief asks for the same room to feel completely different. Real-time lights cannot give
soft bounced light at a good frame rate in a browser, and one ordinary lightmap cannot change.

Cycles bakes **six separate light groups**, one per colour channel across two textures:
lamp bank near, lamp bank middle, lamp bank far, decorations and furnace, moonlight, emergency red.
The shader multiplies each by a live colour and brightness. Any bank can flicker, die or turn
red independently with full bounced light, for the cost of two texture reads.

Trade-off: light picks up less colour from the surfaces it bounces off.

### Decision: characters sculpted in code

Characters are signed-distance sculpts meshed through OpenVDB, with real geometry for fur and hair.
Both Santa forms share one skeleton, so he can change between them mid-scene.

### Decision: animation in code

Poses are layered at runtime (breathing, head tracking, gait, hunch). He can look at the player
from any pose, which fixed clips cannot do.

## Shift 2 tuning notes

- **The night has two safe answers.** Throw a wind-up soldier and cross behind the noise, or lie low in the corridor until his round takes him to the north aisles (about 80 s). Walking in with the torch lit is meant to fail. Each time he walks you back he is 15% slower to notice you, down to 55%.
- **The chase forgives.** Santa slows when he loses sight of you, stamina lasts 8.5 s instead of 5.5, and he loses 6% speed per catch, down to 82%.
- **Checkpoint 'cage' covers two moments.** Before the ledger it resumes at the ledger; once `stats.told` is set it resumes at the chase.
- **Test robot:** `src/dev/drive.js`. `playShift(part)`, `playShift2(part)`, and `night('careless' | 'patient' | 'decoy')` for balance.

## Decision: the last run
After the belt takes his hand there are thirty seconds to midnight and he spends all of what is left in the spring at once. `Shift5.flee` is one chase through five rooms joined by doors that open on the wrong place: the hall, the corridor underneath, the same corridor with the put-away elves watching, the stores (through the floor), and home. `Hunter.run` keeps him between one and four metres behind whoever keeps moving, and closes on whoever does not. Each room is its own checkpoint (`stats.leg`). Q looks back. A light is always on the way out.

## Decision: somebody is watching
`Watched` runs in dark rooms: eyes that open where you are not looking and go out under the torch, a bear that is always one room-length nearer, objectives that say something else for under a second. Nothing in it can hurt you or change what you have to do. It is off when the fear shader is set to nothing.

## Decision: the picture stays readable
Screen effects belong to the corners. Blood is a 384 by 216 picture in six colours at twelve frames a second, masked so that nothing is drawn in the middle. Fear darkens corners only. Nothing softens the picture: no smear, no after-images, every sample is a whole pixel, no breath in front of your own face, and a slow computer costs one step of sharpness at the most. If an effect hides something the player has to react to, the effect is wrong.

## Decision: it is allowed to be funny
Jokes are deadpan and belong to the bright hours (`Gags`): coworkers, Tobias falling over, running on a polished floor. The one exception is the duck, which goes off at most once a scene, only when something is standing next to you and has gone quiet.

## Decision: the camera has weight
Mouse input is eased over about a thirtieth of a second (Settings, Smooth camera). Steps, landings and scares push a sprung head rather than shaking the picture. Falls are `Player.fall`. Head movement off reduces all of it to a third.

## Decision: they learn where you hide
`src/ai/Habits.js` counts every hiding place you use while hunted. The second time, it is checked first and the game says so. Used again after that warning, it is opened, and the count starts over. The warning always comes before the harm. Santa's own rooms have no lockers, so big presents stand in for them (`src/world/Crates.js`).

## Decision: being seen takes time
An eye beside the noise meter opens as something notices you (`Game.noticed`), so there is always a moment to stop or duck. In The Long Night he turns before he runs, and below the hardest level there is one second chance a night, which costs two bells.

## Decision: small lies are remembered
At a few points somebody asks a question (`Game.choose`, keys 1 and 2, silence is an answer). `Game.bind` keeps what it did to Marnie, Tobias and Pip. It changes what they say, who helps, and who is missing at the end. It never closes off an ending.

## Decision: the quiet shifts are not empty
In Shifts 1 and 2 the portrait by the tree changes when you are not looking (`src/play/Portrait.js`). Nothing there can hurt you.

## Decision: the menu first, the game behind it
The title works after about three seconds and the rest loads while it is up (`Game.init`). In the single file every asset is its own block, read as it arrives. Pressing New Game early waits.

## Decision: dark, never blind
Shifts 2 to 5 are lit for the torch (`src/render/Lighting.js`). With it off you can still find the doors and the edges of things; with it on you can play.

## Decision: two Santas, one man

The good one is the Santa everybody knows: red cheeks, a closed smile, white gloves, and he blinks. The other one never blinks. The first shift works better when there is nothing wrong with him to look at.

He turns in front of the player (`Santa.become`). Both bodies stand in the same skeleton. The bones slide from one build to the other, so arms, fingers and face really stretch, and he is pulled taller in five jerks with a crack for each. The red goes out of the suit from the boots and hands upwards, the cloth rots through, and the face goes last. The same change runs backwards.

Where it happens: far away in the first blackout, close up at the stores cage in shift two, before the final hunt, quickly when he finds somebody in his office or in The Long Night, and backwards when he loses you there or when he is wound up in Good Hands. The light stays plain until his face goes, because red light hides a red suit losing its colour.

## Decision: cosy first

`Game.heat` runs from 0 in Shift 1 to 1 in Shift 5. Frights, jumpscares, the state of the music box and the way he catches you all read it.
In Shift 1 he only taps you on the shoulder. Later there are four kinds of catch, never the same twice running, and sometimes a second face after the dark.

## Decision: the sack

Being caught by the monster in Shifts 2 and 5 can end in his sack (`src/story/Sack.js`): the ride, his workroom under the red door, a key in one of twelve drawers,
and him walking the gallery between you and the stair. The first catch of a shift always, then every third. Caught twice down there, he loses interest and the
story picks up where it was, so nobody can be stuck. Kicking the sack six times puts the key in the first drawer you open.

## Decision: keys live in drawers

`src/play/Drawers.js` places chests and hides one key among them, by the count of drawers opened and not by which, so bad luck has a limit.

## Decision: over, not only under

Space hops; near something low it climbs (`Player.js`). He can climb too. Holding Space still hurries quiet scenes.

## Decision: draw what is seen

`src/render/Sight.js` asks the graphics card, box by box, whether a block of the building, a square of floor with its props, or a person would reach the screen.
What would not is left out, and hidden people move twenty times a second instead of every frame. Anything that appears, jumps or cuts is drawn at once and asked about later.
Far-off coats lose hairs (`Rig.thin`). `src/dev/perf.js`: `versus` times it on and off in turn, `honest` compares pictures with and without it.
The robot does not draw most frames; `drive.loud(true)` makes it. A measurement without that measures nothing.

## Decision: two sets of lines

The kind Santa is cheerful over the loudspeaker in Shift 1; the other one taunts. All 695 spoken lines were made with Kokoro-82M (Apache-2.0) and then
roughened: drifting pitch, less fizz, breaths, chest. `src/play/Score.js` puts a worn music box with missing teeth somewhere far off.

## Decision: the title has company

`src/ui/Stage.js`: he stands there with the sack and the elves in it, then the light goes and somebody else is standing there.

## Decision: say what to do, and where

New players did not know what they were meant to do. `src/play/way.js` lists every objective with its place and one plain sentence of help; `src/play/Guide.js`
keeps the to-do list and hangs a gold star at the furthest part of the route that can be seen, so walking to it always gets you there. A new objective needs a line in `way.js`.
The star stays away on purpose when finding a hiding place or keeping away from somebody is the point, and for a search it only leads to the area.
It prefers a shut door to a secret way round. `src/dev/signs.js` lists any objective with no entry or no place while the robot plays.

## Decision: a practice round

`src/story/Training.js` (story 7) is fourteen small lessons in the dormitory and stores. Santa only plays hide and seek, nothing jumps out and nothing is saved.
Each lesson stays up until it has been done. `src/dev/school.js` goes through it.
