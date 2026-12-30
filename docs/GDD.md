# Rey: Blade of Chaos — Game Design Document

The source of truth for design and numbers. If code and this file disagree, this file wins (or gets updated first).

The story, lore and characters live in [story_bible.md](story_bible.md). This file only repeats the parts of the story that the design depends on.

**Status (30 December 2026):** the West Village part of the demo is playable from start to end: its 10 rooms, Rey's moves and combat, the four enemies, Kobo's fight, the keys and the secret room, the save crystal, the HUD, and the start, pause and end screens. Still to come: the Elderwood rooms and the Heart door that end the demo, the map screen, saving to disk (the save crystal already heals Rey and sets where he respawns in a session), music and sound, the villagers, farmer and lore tablet, and the night rooms' moving extras (wind, smoke, water and animals). Section 5 marks what is built.

## 1. Working title

**Rey: Blade of Chaos**

- Godot project name: `Rey`
- This is a working title and can change later. If it changes, update it here and in Project Settings > Application > Config > Name.

## 2. One-line pitch

> Rey, 18 and without memories, crosses four villages to forge a new Blade of Chaos and stop his corrupted uncle and the entity controlling him.

- **Who:** Rey, 18, with no memory. He carries the Blue Dagger and wears a key around his neck.
- **What:** he crosses four villages, defends them from his uncle's army, and forges a new Blade.
- **Why it matters:** his uncle, controlled by an evil entity, wants to rule every village, and the entity wants the power of both daggers.

## 3. Design pillars

Every feature has to serve at least one pillar. If it serves none, it gets cut.

1. **Fast, punchy combat.** It plays like Dead Cells: an attack starts the moment you press the button, every hit lands with weight (hit-stop, screen shake, knockback), and the dash gets you out of trouble. If something feels slow or floaty, fix it before adding anything new.
2. **A dark but hopeful world.** A forest with the glow and depth of Ori and the Will of the Wisps and the mood of Hollow Knight. Hopeful, never cheerful.
3. **Story told through the world.** Rey has no memory, so the player learns the past when he does: through places, short NPC lines and lore tablets.
4. **Exploration that rewards curiosity.** Connected rooms, secrets, and paths you see early but can only reach later. Coming back always pays off.

### What the game is not

- **Not a roguelite:** no procedural levels and no permadeath runs. The rooms are hand-built and the world stays the same.
- **No long intro or cutscenes:** the story comes through the world.
- **Not cheerful:** the tone is hopeful, never cheerful.

## 4. References

| Reference | What we take | What we leave out |
| --- | --- | --- |
| Dead Cells | The feel of movement and combat: fast, fluid and punchy, with a dash that dodges blows | Its roguelite structure: procedural levels, permadeath runs, starting over after death |
| Ori and the Will of the Wisps | The world and map: one connected forest made of distinct areas that flow into each other, each with its own theme and colours, and its glowing light | Its actual art and characters: we draw our own world |
| Hollow Knight | The map and mood: interconnected rooms, paths locked behind abilities, backtracking, a dark atmosphere. Some of Rey's moves: the down strike that bounces him off enemies, and healing from a charge his hits fill. Also the main art reference: dark, moody, drawn 2D art (see Art below) | Its actual art, characters and places: we draw our own |

### Art

The game has a dark, moody, painted 2D look in the spirit of Hollow Knight, at 1920x1080, drawn at the screen's own resolution, so a bigger screen shows it sharper instead of stretched. The West Village is a moonlit night: a full moon in drifting clouds, misty pine hills, near-black shapes in cool blue light, and warm window, lantern and fire light as the accent. Each area keeps its own theme and colours, like Ori's areas. Every design is our own: we never copy Hollow Knight's art, characters or places. Each room is one painting cut into layers (the sky, the far forest and the room itself) that slide at different speeds as the camera moves, with glowing lights ([visual_plan.md](visual_plan.md), section 15). Next, Godot adds motion: plants in the wind, turning sails, smoke, water, flickering light and small animals that react to Rey. The builders and shaders for this motion exist, but no night room uses them yet. The goal is:

- a dark, deep forest lit by glowing light sources
- layered backgrounds that give the world depth
- a forest that feels alive and magical

### Music and sound

To be decided later.

## 5. Demo scope (locked)

The demo is Act 1 of the story: Rey frees the West Village from the uncle's army, earns its map piece and key, crosses the Elderwood and puts the first key in the door to the Heart of the Forest. It lasts about 10 to 15 minutes.

| Element | In the demo | Built |
| --- | --- | --- |
| Level | 1 level: the West Village and the area around it | The West Village; the Elderwood is to come |
| Rooms | Hand-built rooms joined into one seamless world, indoors and outdoors (see section 11): the West Village's 10, then the Elderwood's up to the Heart door | The West Village's 10 rooms; the Elderwood's are off the map for now |
| Opening | Rey, 18, lives in the West Village, and the game starts with the village under attack by the uncle's army | The soldiers are in; the village's fire and the intro text are to come |
| Weapon | The Blue Dagger, with a 3-hit combo and a parry, and two thrown spirit copies of it that come back | Yes |
| Healing | The Blue Dagger's charge: it fills as Rey hits enemies and is spent to heal (see Rey's moves) | Yes |
| Save point | Heals Rey, and is where he comes back after he dies. A safe spot: enemies keep away from it | Yes: the save crystal in the Village Square |
| Ability unlock | At the very end: putting the first key in the Heart door gives Rey the high jump and wall jump, which open the path north he sees in that room | Not yet: the wall jump is coded but stays locked |
| Enemies | 4 enemies in 3 roles: walker, flyer, ranged. In the village, the uncle's soldiers: the walker is a sword soldier and the ranged enemy a crossbow soldier. In the forest, bugs: the flyer is a lantern moth, and a walker bug (a moss beetle) joins them. Details in section 8, Enemies | Yes: all four |
| Boss | Kobo, the commander of the army attacking the village, with 3 phases | Yes |
| Story | Rey fights the soldiers through the village and defeats Kobo in front of the main house. Below the house he finds the map piece and the first key, then crosses the Elderwood, destroys the bug nest and reaches the Heart door. Lore tablets hint at the Blade and the two daggers | Up to the secret room; the Elderwood part and the lore tablets are to come |
| UI | HUD, start screen (the main menu), pause menu, end screen and map screen (see section 10) | All but the map screen |
| Ending | Rey puts the first key in the door to the Heart of the Forest and gains the high jump. The demo ends there | Not yet. For now the end screen comes when Rey takes that key, in the Secret Room |

**Not in the demo:** anything that isn't in this table. That includes the other three villages, the abilities of the other Heart keys (such as breaking metal doors, or dagger armor), the Red Dagger, the Blade of Space, the Blade of Chaos, and any fight with the uncle or the entity. New ideas wait until the demo is finished. (The dash, the double jump, the parry and the thrown daggers were added to the demo to make the fights, Kobo's above all, more fluid.)

## 6. World and lore

The world has no name. These are its places:

- **The Mountain Blade:** the mountain, named after the founder's victory over the entity. **Mountain Head Village** is at the top.
- **Whisperfall Woods:** the forest on the mountainside, below Mountain Head Village.
- **The river:** flows from the mountain down to the Elderwood. It is the only way there, and the entity's pit is near it.
- **The Elderwood:** the great forest of the four villages, the **West Village** among them, with the **Heart of the Forest** at its center.

What went wrong:

1. Rey's great-great-grandfather forged the Blade and, with the Blue Dagger (heals) and the Red Dagger (destroys), defeated an evil entity that tried to take Mountain Head Village. He hid the Blade inside the mountain. The entity survived in a pit near the river.
2. Both daggers passed down his bloodline together: his son held both, then his grandson. Neither could use both at once: only the founder ever had.
3. Rey's father and uncle split them: the Blue Dagger went to the father, the Red to the uncle. Trapped in the entity's pit, the uncle became the first since the founder to use both daggers at once, and saved his brother. Afterwards, each brother kept his own dagger.
4. A fragment of the entity moved into the uncle's head and whispered until he grew obsessed. He took the Blade from its chamber, used it with his Red Dagger as the Blade of Destruction, and destroyed Mountain Head Village.
5. Rey's parents fled into Whisperfall Woods with Rey, then 12, and sent him down the river in a boat with the Blue Dagger and the key. A local found him near the river and brought him to the West Village, where he woke up with no memory.
6. Six years later, the uncle has five armies. Four attack the four villages at the same time, and the fifth stays at Mountain Head Village.

## 7. The demo's story

Rey is 18 and has lived in the West Village for six years, ever since a local found him by the river with no memory of his life before. He has taken care of himself since he was 12 and helps around the village, so everyone there knows him. The demo starts with the village under attack by Kobo's army, sent to find the Blue Dagger after someone saw it there.

1. Rey fights the soldiers from his home through the lane, the square and the farmlands. Up the lane's big tree he finds a silver key: the secret room key.
2. In the village's main room he defeats Kobo in front of the main house and takes his key.
3. Inside the main house he finds loot and food, and stairs down to a locked vault. Kobo's key and the secret room key open it, and the secret room behind the vault's secret door holds the West Village's **map piece** and the first of the four **Heart keys**. The map piece reveals the West Village and part of the Elderwood on the map screen. Under the village square, a trapdoor (a closed wooden hatch that needs no key) leads down to the storage cellar, with more loot and food.
4. Rey crosses the Elderwood, fights the bugs and destroys their nest.
5. He reaches the door to the Heart of the Forest and puts in the first key. He gains the high jump and wall jump, and sees the way north he can now reach. The demo ends.

Steps 4 and 5 are not built yet: their rooms are off the map for now (section 11).

## 8. Characters

### Rey

- **Who:** the hero, 18. He remembers nothing from before he was 12.
- **Wants:** to find out who he is, and to protect the villages.
- **Weapon:** the Blue Dagger, with a 3-hit combo and a parry, and two spirit copies of it that he throws. He wears a key around his neck.
- **Look:** slim and stylised, about 4 heads tall, with messy dark navy-black hair and a simple face (two small dark eyes, no drawn nose). A short deep-blue hooded cloak with a ragged hem over a cream tunic, a brown belt with a pouch, slate-grey trousers, forearm wraps and soft brown boots. The brass key glows faint gold at his neck, and the Blue Dagger's blade glows cyan. He is animated frame by frame from fourteen pose sheets, one or two moves each ([visual_plan.md](visual_plan.md), section 11.4).

#### Rey's moves

Rey moves with the speed of Dead Cells, and his moves are close to Hollow Knight's: a dash, a 3-hit combo, strikes up and down with a pogo, a parry, two thrown daggers, climbing ladders and chains, and healing from the Blue Dagger's charge. The numbers are `@export` values on `scenes/player/player.gd` and `player_strike.gd`, to tune by playing.

| Move | Key (keyboard / gamepad) | How it works |
| --- | --- | --- |
| Run | A, D / left stick | 520 px/s (about 11 tiles a second), quick to start and stop; a little less control in the air |
| Jump | Space / A | About 4.5 tiles high (1.5 times his height). Letting go early cuts it short, striking or not (a pogo's bounce always goes its whole height); held, he hangs a moment at its top (half gravity below 150 px/s). Rising into a ceiling's corner by 20 px or less, he slips round it. Coyote time 0.1 s, jump buffer 0.12 s. He falls faster than he rises, up to 1500 px/s |
| Double jump | Space / A, in the air | A second jump, as high as the first, with a ring of blue light under him. It comes back when he lands, touches a wall or a ladder, or pogos (so in Kobo's fight: double jump, pogo off his head, jump or dash again) |
| Drop | S / down | Through a thin platform he stands on |
| Climb | W or S / up or down, beside a ladder or chain | Grabs it and climbs at 380 px/s, drawn to its middle; up and down move him. He stops at its top instead of climbing off, and jump lets go with a jump (he can't grab it again for a moment). Down starts it once he is off the floor. He can't strike or dash on it |
| Dash | L or Shift / B or the right trigger | A quick dash of about 6 tiles in 0.2 s, along the ground or through the air (once per jump), with no gravity while it lasts. Like a roll in Dead Cells it dodges blows for its 0.2 s (not thorns: they are ground). 0.6 s before the next |
| Attack | J / X | Two quick slashes, then a stronger thrust (2 damage) that lunges forward, if pressed again within 0.35 s. Pressing during the end of a strike queues the next. He can move while striking, and a strike that lands pushes him back a little |
| Up and down strikes | W or S with J | Up, or down in the air. A downward strike that hits an enemy or thorns bounces him up (a pogo), and gives back his air dash and his double jump |
| Throwing daggers | K / Y | Throws one of two blue spirit copies of the Blue Dagger the way he faces (standing, running or jumping). Each flies about 460 px, slows and comes back to his hand on its own, through anything; with both out, K calls them back. 1 damage going out and 1 coming back, but no charge. They break crossbow bolts; a wall or a shield sends one back early (a shield's can't hit again on the way back). Through a door, or coming back to life, he has both in hand again |
| Parry | I / the left trigger | A barrier of the Blue Dagger's light for 0.2 s. It blocks a blow that can be parried (a swing, a body, a bolt, Kobo's axe or hook; not his shockwaves), fills the charge like a hit, and leaves him safe for 0.3 s. Parried, an enemy reels, a bolt flies back at its shooter, Kobo recoils (never out of an opening, nor out of a phase change's reel and roar) and his hook bounces off. A parry that blocks nothing can't be tried again for 0.5 s |
| Heal | Q / the left shoulder button, held | Standing still, each 0.9 s held spends 33 of the Blue Dagger's charge (out of 99) and heals 1 mask. Each hit on an enemy (or parry) adds 11, so three hits pay for one heal |
| Look | Hold W or S, standing still | The camera looks up or down after 0.4 s. Running, it leans the way he runs. Looking, leaning or shaking, it never shows past the walls of the room he is in |

- **Health:** 5 masks. Most hits take 1.
- **Hurt:** knocked back, a short freeze (0.12 s) and a camera shake, then 1.3 s of blinking in which he can't be hurt. A strike that lands freezes the game for 0.035 s, so the hit is felt.
- **Thorns:** take a mask and put him back on the last ground he stood on. (No room has thorns for now.)
- **Clash:** his strike meeting an enemy's swing (or Kobo's axe), like two blades meeting: a clang, both are thrown back and the enemy's blow is cut short. Neither is hurt.
- **Death:** he fades, and comes back at the last save point he touched (healed, with an empty charge), or at his start if he hasn't touched one. Touching a save point heals him.
- **Wall slide and wall jump:** locked until the first Heart key (`GameState.has_wall_jump`). Pressing into a wall in the air, he slides down it at 200 px/s; jump kicks off it, up and away. Run the game with `godot --path . -- --wall-jump` to try them early.
- **Motion between the drawings:** his animations have few drawings (8 for the run, 6 for the jump), so code moves the drawing in between, at the game's full frame rate (`scripts/components/sprite_motion.gd`). His idle has 16 drawings (a breeze lifts his cloak and hair and lets them fall, then a smaller gust), so code only breathes him while he heals. He leans into his run (4°), stretches with his speed in the air and tilts with it, squashes as he lands (up to 18% of his height) and stretches as he jumps, turns round with a quick narrowing, leaves a faint ghost of the pose he leaves so a change of pose isn't a hard snap, and dashes with a glowing cyan trail. The enemies and Kobo move the same way (Kobo's charge leaves a trail, so do the moth's dive and the bug's lunge).
- **The HUD** shows the Blue Dagger's charge as a round vessel whose glass fills with its light from the bottom, with a line for each heal it can pay for; full, the whole vessel glows. Beside it, the masks as gems in round frames: a lost one cracks, breaks and goes dark, and shines again when he heals. Under them, his two throwing daggers: glowing in his hand, dark while out. At the top right are the keys and the map piece he has found, each on an iron plate, in the order he found them (`scenes/ui/hud_items.gd`): a new one pops in, big and bright, and settles; a key fades out once it has opened its lock.

### Kobo (boss)

- **Who:** the commander of one of the uncle's five armies, the one sent to the West Village to find the Blue Dagger.
- **Fight:** 45 health (Rey's slashes do 1, the combo's thrust 2), in 3 phases. Every hit on Rey takes 1 mask, and so does touching Kobo's body; Rey passes through him and can bounce off his head with a down strike. Every attack can be dodged with a jump, and most by stepping or dashing away. Built in `scenes/boss/kobo.gd`; `tests/test_kobo_dodges.gd` checks each attack leaves a fair jump window.

| Phase | Health | Moves |
| --- | --- | --- |
| 1 | 45 to 31 | Walks at Rey (150 px/s). Close (under 280 px): an **overhead smash** (0.7 s wind-up, axe raised high; it hits up to 210 px in front of him) or a **sweep** (0.6 s wind-up; low, up to 300 px: jump it) |
| 2 | 30 to 16 | He reels and **roars**, then walks 25% faster and adds the **chained hook** (0.7 s wind-up; it flies 720 px at Rey's height and, if it catches him, yanks him towards Kobo; jump it: pulled back, it is harmless) and the **charge** (leans in 0.5 s, then runs 950 px/s, low: jump him; he skids to a stop for 0.5 s, or reels 1.2 s if he hits a wall). He throws the hook close up too, and between moves at range he charges or throws it |
| 3 | 15 to 0 | Another roar; his cracks blaze. Wind-ups and rests take 70% as long. Adds the **leap**: he crouches, jumps at Rey and lands with a blow and two **shockwaves** running along the ground (jump them); then his axe sticks for 1.2 s, the best moment to hit him |

- **His roars** (at each phase change) can't be hurt, and push Rey back (`Player.knock_back`): phase changes give no free hits.
- **His stomp:** if Rey lands 4 hits within 1.5 s, Kobo crouches (0.3 s) and stomps all round him, low: Rey jumps it or steps back. Standing and mashing the attack button loses.
- He chooses a move at most every 0.35 s, never the same one three times running, and rests a moment between moves (0.7 s, shorter in later phases).
- **Playtest (2026-12-03):** a bot that mashes attack next to him now loses every time (it won in 13 s before the retune). A bot that reads his wind-ups and dodges beats him in 45 to 85 s, losing 0 to 2 lives. With 60 health it took up to 3 minutes and 5 lives, too long for the demo's first boss.
- **Arena:** he waits in the courtyard. When Rey comes within 560 px, he roars and walls of fire shut the courtyard (from the gate to just before the house's door) and hold the camera inside it. If Rey dies, the fight ends: as Rey comes back, Kobo is whole again and waits where he started.
- **End:** Kobo dies and, a moment later, drops his key; the walls of fire go out. The key floats where it fell, bobbing and glowing, and Rey takes it by touching it (`GameState.has_kobo_key`); if he leaves it, it waits where Kobo stood. Once beaten, Kobo stays beaten (`GameState.is_kobo_defeated`). What his key opens: section 11, Keys and locks.
- **Look:** a huge armoured man, twice Rey's height, in dented dark iron plate with glowing red cracks, a closed helmet with one red eye slit, and a tattered crimson tabard with the uncle's emblem (a downward dagger inside a broken ring). His key hangs on the chain at his waist: big, black iron, with a red-tinted bit. He fights with a great axe; his second weapon, from phase 2, is a chained iron hook. In phase 3 he uses both and his armour's cracks blaze. He is animated frame by frame like Rey (`assets/art/characters/kobo/`).

### Enemies

Four enemies, animated frame by frame from their pose sheets (`prompts/characters/`) like Rey and Kobo. The village has Kobo's soldiers, the forest its bugs. Each has a clear wind-up before it attacks and an opening after, and touching any of them takes a mask (Rey passes through them, and can pogo off them). Every hit on Rey takes 1 mask. A strike makes an enemy flash and reel back, except mid-attack. Built on `scenes/enemies/enemy.gd`; `tests/test_soldiers.gd` and `tests/test_bugs.gd` play them.

| Enemy | Grid | Health | Where | How it fights |
| --- | --- | --- | --- | --- |
| Sword soldier | `s` | 6 | Village Square (3), Farmlands (1), Main House (2, past Kobo's arena) | Patrols; seeing Rey (650 px), his red eyes flare and he charges (330 px/s). Close, he raises his sword (0.45 s wind-up), slashes, and stays bent over for 0.6 s: the opening. Struck twice from the front within 1.2 s, he raises his **shield** for 1 s: strikes from the front bounce off (Rey is pushed back), from behind or above they land. Then he slashes back |
| Crossbow soldier | `g` | 4 | Village Square (2, on its ledges), Farmlands (1, on the big hay bale) | Keeps his distance: steps back when Rey is closer than 330 px. Aims for 0.75 s with a pulsing red glint (the warning), then shoots a bolt at Rey (900 px/s, at most 50° from level, so from a ledge he shoots down). Then he reloads for 1.3 s: the moment to rush him. A strike while he aims spoils the shot. Rey's strike breaks a bolt in the air |
| Walker bug | `E` | 5 | Farmlands East (3) | A moss beetle from the nest. Crawls; seeing Rey it rears up and scuttles at him (280 px/s). Within 300 px it crouches, pink spots blazing (0.5 s), then lunges in a long low bite; its mandibles stick in the ground for 0.8 s: the opening. Struck twice within 1.2 s, it pulls into its **shell** for 1.4 s: side strikes bounce off, but a strike from above (a pogo) **flips** it onto its back for 1.6 s, harmless to touch and open to strikes |
| Lantern moth | `V` | 3 | Farmlands East (1, by the lamp post at its east end) | Flies, through no walls. Hovers round its spot; seeing Rey it flies to a point above and beside him, pulls back with its wings raised (0.6 s), and dives at where he was (780 px/s). A dive into the ground or a wall stuns it for 0.7 s; after each dive it climbs back up for 0.9 s: the opening. At least 1.2 s between dives. Dead, it falls |

- **A save point is safe:** every enemy keeps at least 420 px (about 9 tiles) away from its room's save point, and leaves Rey alone while he is that close to one: a crossbowman who loses sight of him as he aims holds his shot. So Rey never comes back after dying into a fight.
- **Staying dead:** a killed enemy stays dead, even when Rey leaves the room and comes back, until Rey dies: then every enemy is back where it started (`GameState.killed_enemies`, by "room/marker"). Resting at a save point does not bring them back.
- **Kobo fights alone:** no enemy stands in his arena, and none is allowed to walk into it (each stays within 420 px of where it started).
- **Spawning:** `scenes/enemies/enemy_spawner.gd` puts each room's enemies at its grid's markers when the room loads.
- **Look:** the soldiers wear Kobo's colours (dark iron, the crimson tabard with the broken-ring dagger, glowing red eyes): the sword soldier a wide-brimmed helmet and a round shield, the crossbowman a crimson hood and a cloth mask. The bug is a dark beetle with moss and small mushrooms on its shell and spore-pink spots; the moth is dark teal with a glowing pale-teal abdomen.

## 9. Open questions

- **Kobo's key:** how did Kobo get the key to the vault? (Its look, and the secret room key's, are drawn.)
- **Lore tablets:** how many there are, and their texts.
- **Intro and ending text:** the demo starts in the middle of the attack, so the intro needs a new idea. The end screen has two lines for now: Kobo is beaten and Rey holds the first Heart key, and the way to the Heart of the Forest is still ahead.
- **The Heart keys:** the first one is drawn; still open: the other three, and how the door shows how many it holds.
- **The later abilities:** the second Heart key lets Rey break metal doors; the third's and the fourth's are still open.
- **The bugs:** why they swarm the Elderwood, and how the nest is destroyed.
- **Music and sound:** still to be decided.

## 10. Menus and map screen

### Start screen, pause menu and end screen

All three lie over the game, with their words on the left and the game showing on the right. A small dagger points at the picked choice.

| Screen | When it comes | Choices |
| --- | --- | --- |
| Start screen | The game opens on it, from black: the title and the controls over Rey's Home, where Rey stands and waits | Play, Quit |
| Pause menu | Esc, or Start on a gamepad. Everything stops. It lists the controls, and says that the demo doesn't save yet | Continue, Back to the start, Quit |
| End screen | 2.5 s after Rey takes the first Heart key, once a game. It moves to the Heart door when that is built | Keep exploring, Back to the start, Quit |

- **Keyboard:** the arrow keys or W and S pick, Enter or Space chooses. **Gamepad:** the stick or the D-pad picks, A chooses. **Mouse:** moving over a choice picks it, a click chooses it.
- **Esc** (or Start) also closes the pause menu and the end screen.
- **Back to the start** fades to black and begins a new game: what Rey found, opened and beat is forgotten.
- **The end screen** waits 1 s before it picks out a choice or can be closed, so a jump or a pause pressed as it opens doesn't close it unread.
- **The title:** REY in ivory letters, cut like the HUD's gems, with the Blue Dagger as the tail of the Y. Code draws it (`blender/build_title.py`).

### Map screen

*Not built yet.* Pressing **Tab** opens a full-screen map, in the style of Ori and the Will of the Wisps.

- **Input:** a new `map` action: Tab on the keyboard, and Select (View) on a gamepad.
- **Pause:** the game pauses while the map is open.
- **Fog:** the map starts empty. Each place appears the first time Rey enters it, and what he has explored is saved with the game.
- **Map pieces:** each village's map piece reveals that village and part of the Elderwood at once, explored or not.
- **Shows:** the places Rey has visited, the routes between them, Rey's position, the save point, and a marker for where to go next.
- **Secret rooms:** hidden until Rey finds them, then shown only as a door icon.
- **Look:** like Ori's map: winding, painted passages on black, with thin glowing outlines. Each place has its own colors, soft light, and dark rock islands inside. Ability names are in pink.

## 11. Demo map

A *room* in this doc is any place the player moves through, indoors or outdoors, like a stretch of forest in Ori. The rooms join into one seamless world: no loading and no fade between them, as if the game were one big room seen up close.

### The whole game

```text
                [north village] ─────────────────── outer path ──┐
                      │ (needs the high jump)                    │
   [WEST VILLAGE] ──► [ HEART DOOR ROOM ] ◄── [EAST VILLAGE]      │
                      │ (needs breaking metal doors)             │
                [south village] ─────────────────── outer path ──┘
```

- Four villages lie around the Heart of the Forest. Each has its own rooms, its own boss, a map piece and a Heart key.
- From each village, rooms through the edge of the Elderwood and the Elderwood lead to the **Heart door room**. All four ways meet there. The door room only opens from the inside, so Rey always goes back the way he came.
- The villages are joined by **paths** of about two rooms that end in the next village's lane.
- **Abilities open the way:** the first key gives the high jump and wall jump (the path to the north village). The second gives the power to break metal doors (the paths to the south village).
- Each **map piece** reveals its village and part of the Elderwood on the map screen. The door needs all four **Heart keys**.

### The West Village (the demo)

The village is under attack from the start.

| # | Room | What happens |
| --- | --- | --- |
| 1 | Rey's Home | The start: Rey's cottage by the lake at night, the dock and the old boat he was found in |
| 2 | Village Lane | The marked spots for the 4 villagers and a lore tablet (the NPCs and tablet are to come), two cottages, the well and the watchtower, and the big tree's lookout, where the **secret room key** floats |
| 3 | Village Square | The market stall, the save crystal, the watchtower, and a hall with a trapdoor in front of it (a closed wooden hatch), down to the storage cellar. Soldiers |
| 4 | Farmlands | The farm's west field: a marked spot for the farmer by his hay bales (the NPC is to come), a soldier and a crossbowman |
| 5 | Farmlands East | The farm's second field: the cart, the pergola, the great tree with mushrooms up its trunk, the ruins on the hill. Three moss beetles from the nest, and a lantern moth by the lamp post at its east end |
| 6 | Main House | The village's main room: Rey fights **Kobo** in front of the main house and takes his key. The map ends here for now: its east side is a wall |
| 7 | Main House Hall | Inside the house, through its door: loot and food, a gallery, and at its end the stairs down |
| 8 | Vault | The cellar under the house. Rey drops in through the trapdoor and its ladder breaks, so there is no way back up: the only way on is the **secret door**, which the secret room key opens |
| 9 | Secret Room | Behind the secret door: the **map piece** and the **first Heart key** float over the altar, and Rey takes them; the way out is up the old well's chain, hand over hand: at its top, up takes him out onto the well's rim in the Main House's courtyard |
| 10 | Storage Cellar | Under the square, down its trapdoor: the ladder back up to it, loot and food (no enemies) |

**Taken off the map for now** (2026-11-28), to come back later: Deep Elderwood (bugs), Elderwood Hollow (bugs), the Bug Nest (Rey destroys the nest) and the Heart Gate (Rey puts in the first key, gains the high jump and sees the way north; **the demo ends** there). The Elderwood Edge, the forest's first room east of the Main House, went too (2026-12-06): for now the map ends at the Main House, its east side a wall.

**Main route:** 1 → 2 (the secret room key, up the big tree) → 3 → 4 → 5 → 6 (Kobo's key) → 7 → 8 → 9 → up the well's chain into 6. The hall is entered through the house's door; the vault is a one-way drop from it, through a trapdoor that wants both keys. The storage cellar (10) is a side trip down the square's trapdoor, a closed hatch that needs no key.

All 10 rooms are night paintings, cut into layers that slide at different speeds ([visual_plan.md](visual_plan.md), section 15). The moving extras (wind, smoke, water and animals) are to come.

### Keys and locks

Rey finds three keys and the map piece. Each floats where it is, bobbing and glowing, and he takes it by touching it (`scripts/components/pickup.gd`). Each then shows at the top right of the HUD.

| Item | Where | What it opens |
| --- | --- | --- |
| Secret room key (silver) | On the lookout at the top of the Village Lane's big tree (a double jump from the watchtower's balcony reaches it) | The second lock of the Hall's trapdoor, then the Vault's secret door |
| Kobo's key | Dropped by Kobo when he is beaten | The Hall's trapdoor into the Vault |
| Map piece | Over the Secret Room's altar | On the map screen (to come), it reveals the West Village and part of the Elderwood |
| First Heart key | Over the Secret Room's altar | The Heart door (off the map for now) |

- **The Hall's trapdoor wants both keys.** The Vault has no way back up, and the secret room key opens its secret door, so Rey can't drop in without the key that gets him out. The trapdoor uses up Kobo's key; the secret room key is used up at the secret door.
- **Each lock says which key it wants:** "Locked. Kobo carries the key.", "A second lock, of silver. Its key waits up in the old tree.", and at the secret door "A silver lock. Its key waits up in the old tree."
- **A used key leaves the HUD** (`GameState.use_key`), and a trapdoor that has opened stays open (`GameState.opened_trapdoors`).
- **The Village Square's trapdoor** down to the Storage Cellar has no lock. It is a closed wooden hatch on the square's floor: Rey stands on it, and down takes him through it, with a short fade, to the top of the cellar's ladder, holding on. At the ladder's top, up takes him back out onto the square's floor.

## 12. Level layout

Every place is designed with organic shapes (hills, root arches, caves, branches) and turned into a tile grid. Its art is a painting cut into layers that slide at different speeds ([visual_plan.md](visual_plan.md), section 15). The maps:

- [maps/world_map.svg](maps/world_map.svg): every room where it sits in the world, with its exits (yellow) and doors (dashed). `python3 blender/draw_world_map.py` draws it again from `world.json`.
- [maps/rooms/](maps/rooms/): one grid per place, plus `world.json` (positions and exits), which the Godot builder reads.

### Look of each place

| Place | Mood |
| --- | --- |
| Rey's Home | Moonlit night: a full moon in drifting clouds over misty pine hills and the village, a weeping willow by the lake, Rey's cottage with warm windows and lanterns, the old oak with its rope swing, the dock and the boat |
| Village Lane | Moonlit night: the full moon over misty pines, two cottages with warm windows, lanterns, the well, the watchtower with its banners, washing on a line, the great twisted tree with its lookout and glowing tablet, a manor in the far mist |
| Village Square | Moonlit night: the full moon over misty pines and the windmill, the market stall under its awning, a cottage with warm windows, the save crystal's cyan glow, the hall with its fire, banners and balcony, and the watchtower |
| Farmlands | Moonlit night: the vine arch with its two lanterns over the path, the corn behind a fence, the scarecrow and the hay bales; on the hills, the windmill and a farmhouse under the full moon |
| Farmlands East | Moonlit night: the cart and the pergola with its lantern, the great mossy tree with orange mushrooms up its trunk, misty pines, and ruined arches on the hill under the full moon |
| Main House | Moonlit night: the big tree with its lamp post, a broken stone arch, the cart, the roofed well, red banners, and the village's grandest house with warm windows, a balcony and smoking chimneys; far houses glow in the misty pines. Its fires are to be added as moving effects |
| Main House Hall | Warm night inside: the fireplace with its cauldron, a candle chandelier with sausages and herbs, shelves of bread and pots, the long table with a roast, the gallery under blue moonlit windows, banners, lanterns, and stone stairs down to the trapdoor |
| Vault | A dim, blue, damp cellar: stone pillars, hanging lanterns and chains, cobwebs, shelves of jars, crates, sacks and barrels, the broken ladder under the hatch's warm light, and the old arched door on the left (the secret door) |
| Secret Room | A still, hidden chamber: the altar's teal rune, the map piece and the Heart key floating over it as pickups (painted off the picture), two braziers, old banners, a rack of spears, chests and crates, ivy, and moonlight down the old well onto its bucket |
| Storage Cellar | A warm storeroom: shelves of jars and pots, barrels, hams, onions and fish hanging, sacks and crates, a long shelf across the back, lanterns, and the ladder up to the trapdoor's light |

### Design rules

The layouts follow Rey's moves (section 8). If his moves change, the layouts get adjusted.

- A design tile is 16 units in the grids and 48 px in the game, and one screen is 40 x 22.5 tiles (1920 x 1080 px).
- Rey is 2 x 3 tiles, and every passage is at least 4 tiles tall.
- Rey jumps about 4.5 tiles high and across gaps of up to 6 tiles (higher with the double jump, further with the dash).
- The wall jump lets Rey climb a single wall. He gets it at the very end of the demo, so no room needs it yet.
- Thin platforms can be jumped up through from below, and dropped through by pressing down.
- Hills and curves become slope tiles, so Rey can walk up them.
- Rooms join without a fade or loading: the next room is already there when Rey walks in. Side by side, two rooms have no wall between them (Rey walks and jumps from one into the next), and their paintings run on into each other without a line. Doors are the exception: the Main House's door, the Vault's secret door, the square's trapdoor, the top of the cellar's ladder and the top of the well's chain each take Rey to another room with a short fade.

### Defaults used

These were suggested earlier and are open to change:

- Rey's cottage stands in its own room. The village main house is entered through its door into its own room, with the vault below.
- The village is on fire and full of soldiers from the start (the fire is still to be drawn).
- Bugs (walker and flyer) live in the forest, and soldiers (walker and ranged) attack the village.
- Thorns hurt and send Rey back to the last safe ground.
- The demo has 2 or 3 lore tablets. One spot is marked so far, on the Village Lane's lookout.

### Places

| # | Place | Size in tiles | Screens | Connects to | What's there |
| --- | --- | --- | --- | --- | --- |
| 1 | Rey's Home | 46 x 23 | 1.15 x 1 | Village Lane (east) | Rey's start in front of his cottage, the dock with the old boat (walled off where it meets the lake), barrels, the swing's seat and two of the old oak's branches to climb on, and the way east. Its platforms are ledges drawn along its painting (`assets/art/reys_home/layers.json`; [visual_plan.md](visual_plan.md), section 15) |
| 2 | Village Lane | 48 x 23 | 1.2 x 1 | Rey's Home, Village Square | A rock step a tile in from its west end (the Home's bush and path carry on to it), the marked spots for the 4 villagers and for a lore tablet (the NPCs and tablet are to come), two cottages, the well, the watchtower, and the big tree's lookout with the secret room key floating by it (`k`; a double jump from the watchtower's balcony reaches the lookout). Its platforms are ledges drawn along its painting (`assets/art/village_lane/layers.json`; [visual_plan.md](visual_plan.md), section 15) |
| 3 | Village Square | 52 x 23 | 1.3 x 1 | Village Lane, Farmlands, Storage Cellar (trapdoor) | The market stall, a cottage, the save crystal, the trapdoor in front of the hall, a closed wooden hatch on solid ground (Rey stands on it; down takes him through it, to the top of the cellar's ladder; no ladder shows in the square), the hall with a balcony (a double jump from its long table reaches it), the watchtower, 3 soldiers and 2 crossbowmen. Its platforms are ledges drawn along its painting (`assets/art/village_square/layers.json`; [visual_plan.md](visual_plan.md), section 15) |
| 4 | Farmlands | 37 x 23 | 0.93 x 1 | Village Square, Farmlands East | The farm's west field: the vine arch over the path (a double jump onto the bush beside it, then a jump onto its roof), the corn, the scarecrow (Rey can stand on its arms), the hay bales, a marked spot for the farmer by his bales (the NPC is to come), a soldier on the path and a crossbowman on the big bale. Its platforms are ledges drawn along its painting (`assets/art/farmlands/layers.json`; [visual_plan.md](visual_plan.md), section 15) |
| 5 | Farmlands East | 57 x 23 | 1.43 x 1 | Farmlands, Main House | The farm's second field: the cart and the pergola's roof above it, four mushroom shelves up the great tree's trunk, a rock and two bushes, 3 walker bugs (moss beetles from the nest), and a lantern moth by the lamp post at its east end. Its platforms are ledges drawn along its painting (`assets/art/farmlands_east/layers.json`; [visual_plan.md](visual_plan.md), section 15) |
| 6 | Main House | 69 x 23 | 1.73 x 1 | Farmlands East, Main House Hall (door) | The courtyard where Rey fights Kobo, with 2 sword soldiers past the arena, and the whole main house with its door (up or interact goes in); its east side is a wall, where the map ends for now. The well is where Rey comes up from the secret room. Its platforms (the bushes by the big tree, the lamp post's arm, the broken arch, a bush, the cart, the well's rim and roof, the barrels, the shed's roof, the balcony, the roof, its chimneys and the porch roof) are ledges drawn along its painting (`assets/art/main_house/layers.json`) |
| 7 | Main House Hall | 46 x 23 | 1.15 x 1 | Main House (door), Vault (trapdoor, one way) | Its only door with a landing and steps down, crates, shelves, a barrel and the cupboard up to the gallery, the table, the mantel and the little table by the fire, and at its end stairs down to a passage with a trapdoor into the vault, under the painted hatch (Kobo's key and the secret room key open it). Loot and food. Its platforms are ledges drawn along its painting (`assets/art/main_house_hall/layers.json`) |
| 8 | Vault | 40 x 23 | 1 x 1 | Main House Hall (one way, from above), the Secret Room (secret door) | The trapdoor's broken ladder (painted), the tall shelf and one of its shelves, sacks and crates, the table and wall shelf, a barrel and a crate, the barrels by the far wall, and the secret door on the left (the secret room key opens it). None of its platforms reaches back up. Its platforms are ledges drawn along its painting (`assets/art/vault/layers.json`) |
| 9 | Secret Room | 40 x 23 | 1 x 1 | Vault (secret door), Main House (one way, up the well's chain) | The altar with the map piece and the first Heart key floating over it (`M`, `h`: Rey takes them by touching them), braziers, crates and chests, and the well's chain: Rey climbs it, and at its top up takes him out onto the rim of the Main House's well. Its platforms (the crates and chest by the well, the braziers, the altar, the chest, the crates by the door) are ledges drawn along its painting (`assets/art/secret_room/layers.json`) |
| 10 | Storage Cellar | 40 x 23 | 1 x 1 | Village Square (its trapdoor) | The ladder up the shaft to the trapdoor (Rey climbs it, and at its top up takes him out onto the square's floor), the tall shelf and two of its shelves, crates, barrels, the table and the long shelf across the back. Loot and food (no enemies). Its platforms are ledges drawn along its painting (`assets/art/hidden_room/layers.json`) |

In total that's about 12 screens of space.

### Tile legend for the grids

| Tile | Meaning | Tile | Meaning |
| --- | --- | --- | --- |
| `#` | Solid ground or wall | `R` | Rey's start (where his feet are) |
| `.` | Open space | `S` | Save point |
| `=` | Thin platform | `N` | Villager |
| `^` | Thorns or brambles | `F` | Farmer |
| `~` | Shallow water (look only) | `E` | Walker bug |
| `D` | Locked trapdoor (Kobo's key and the secret room key) | `V` | Flyer bug |
| `X` | Breakable wall (secret) | `s` | Walker soldier (attack only) |
| `f` | Fire wall (attack only) | `g` | Ranged soldier (attack only) |
| `K` | Kobo | `B` | Bug nest |
| `T` | Practice dummy (no longer placed) | `k` | Secret room key (floats; Rey takes it) |
| `W` | Wall jump | `U` | Upgrade |
| `M` | Map piece (floats; Rey takes it) | `L` | Lore tablet spot |
| `O` | Lookout | `P` | Needs the high jump |
| `H` | The Heart door | `h` | First Heart key (floats; Rey takes it) |
| `/` | Steep slope rising to the right | `\` | Steep slope rising to the left |
| `a` | Gentle slope rising to the right, low half | `b` | Gentle slope rising to the right, high half |
| `c` | Gentle slope rising to the left, high half | `d` | Gentle slope rising to the left, low half |

### In Godot

`scripts/tools/room_builder.gd` builds every room's scene from its grid, `world.json` and its painted layers. After changing a grid, rebuild from the project folder:

```bash
godot --headless --path . --import
godot --headless --path . --script res://scripts/tools/room_builder.gd
```

How the rooms, their layers, the seamless world, the doors and the camera work in Godot is explained in [full_explanation.md](../full_explanation.md), parts 4 and 7.
