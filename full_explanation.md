# Rey: Blade of Chaos: the full explanation

This document explains the whole project. It covers:

- what the game is;
- the tools it uses;
- how each part of the game works;
- how the art is made;
- how the game is tested;
- how the project got to where it is.

Read part 1 for the big picture, then go to whichever part you need. The words in *italics* are explained in [part 13](#13-words-used-in-this-document).

## Contents

1. [The game](#1-the-game)
2. [Tools and technology](#2-tools-and-technology)
3. [The project folder](#3-the-project-folder)
4. [How the game runs](#4-how-the-game-runs)
5. [Rey: moves and combat](#5-rey-moves-and-combat)
6. [Enemies, the boss and the animals](#6-enemies-the-boss-and-the-animals)
7. [How a room is built](#7-how-a-room-is-built)
8. [How the art is made](#8-how-the-art-is-made)
9. [Tests](#9-tests)
10. [Commands](#10-commands)
11. [How the project got here](#11-how-the-project-got-here)
12. [What is not built yet](#12-what-is-not-built-yet)
13. [Words used in this document](#13-words-used-in-this-document)

---

## 1. The game

**Rey: Blade of Chaos** is a 2D *metroidvania*: one connected world of hand-built rooms. New abilities open new paths, and the player comes back to old places. It is not a roguelite. The rooms are drawn by hand, not generated, and dying sends Rey back to the last save point, not to the start.

The game has four aims:

- **Fast, punchy combat.** Hits freeze the game for an instant, the screen shakes, enemies are knocked back, and a dash gets Rey out of trouble.
- **A painted look.** Dark and moody, with glowing lights and layers that give depth.
- **A story told by its places.** No long cutscenes.
- **Rewards for curiosity.** Secrets, and paths that Rey sees early but can only reach later.

Its feel takes after three games, without copying their art or characters:

- *Dead Cells*: fast, fluid fighting;
- *Ori*: glow and layered depth;
- *Hollow Knight*: connected rooms and a dark mood.

### The story

Long ago, Rey's great-great-grandfather forged a weapon called the Blade. He also had two daggers that work as its keys:

- the **Blue Dagger**, which heals;
- the **Red Dagger**, which destroys.

The Blade takes on a different power depending on which dagger is in it:

| Dagger in the Blade | It becomes |
|---|---|
| The Blue Dagger | The Blade of Space |
| The Red Dagger | The Blade of Destruction |
| Both daggers | The purple Blade of Chaos |

With the Blade he beat an evil entity. He then hid the Blade in a mountain called the Mountain Blade. The entity survived, in a pit near the river.

The daggers passed down the family. Rey's father got the Blue Dagger and his uncle got the Red. One day, in the pit, the uncle used both daggers at once to save his brother. A fragment of the entity slipped into the uncle's head. Its whispers made him obsessive. He took the Blade and destroyed Mountain Head Village, Rey's home.

Rey's parents fled with Rey, who was 12. They put him in a boat on the river with the Blue Dagger and a key. A villager found him and took him to the West Village. He woke there with no memory.

Six years later, the uncle has five armies. Four of them attack the four villages of the great forest, the Elderwood. The fifth stays at Mountain Head. Kobo, a giant in armour, leads the army sent to the West Village to take the Blue Dagger. The demo starts that night.

The full story, with the later acts and every character, is in `docs/story_bible.md`.

### The demo

The demo is the first act, about 10 to 15 minutes long. This is the world map today:

![The demo's world map: ten rooms, exits in yellow, doors as dashed blue lines](docs/maps/world_map.svg)

| # | Room | Key in the code | What is there |
|---|---|---|---|
| 1 | Rey's Home | `reys_home` | Where the game starts, by the river |
| 2 | Village Lane | `village_lane` | Houses, a watchtower, and the big tree with the secret key at its top |
| 3 | Village Square | `village_square` | The save crystal, soldiers, and the trapdoor down to the Storage Cellar |
| 4 | Farmlands | `farmlands` | Fields and soldiers |
| 5 | Farmlands East | `farmlands_east` | Moss beetles and a lantern moth |
| 6 | Main House | `main_house` | The courtyard where Kobo fights, and the house's door |
| 7 | Main House Hall | `main_house_hall` | Inside the house. A locked trapdoor in the floor drops into the Vault |
| 8 | Vault | `vault` | Under the Hall, with a locked secret door |
| 9 | Secret Room | `secret_room` | The altar with the map piece and the first Heart key. The old well's chain climbs back up to the Main House |
| 10 | Storage Cellar | `hidden_room` | Under the Square, down its trapdoor. A ladder climbs back up |

The main route goes like this:

1. Rey climbs to the secret key at the top of the Lane's big tree. He reaches it with a double jump from the watchtower's balcony.
2. He beats Kobo in front of the Main House, and Kobo drops his key.
3. In the Hall, the trapdoor needs both keys. Rey drops into the Vault, and there is no way back up.
4. The secret key opens the Vault's secret door to the Secret Room. There he finds the map piece and the first Heart key.
5. The well's chain takes him back up to the Main House.

A side trip goes down the Square's trapdoor, a wooden hatch that needs no key, to the Storage Cellar.

### Where the design lives

| File | What it holds |
|---|---|
| `docs/GDD.md` | The game design and all its numbers. This is the source of truth |
| `docs/story_bible.md` | The world, the story and the characters |
| `docs/visual_plan.md` | Art direction, palette and layers. Section 15 records how each room's painting was cut |
| `docs/maps/` | The room grids, `world.json`, and the world map drawing |
| `docs/visual/` | Progress screenshots of each look the rooms have had |
| `docs/screenshots/` | The pictures shown in the README |

## 2. Tools and technology

| Tool | What it is used for |
|---|---|
| **Godot 4.7** (Standard build) | The game engine. It uses the Forward+ renderer, which allows *HDR* 2D and glow. |
| **GDScript**, always typed | All of the game's code. Every variable, parameter and return value has a type, for example `var speed: float = 520.0`. |
| **Python 3.13**, as shipped inside **Blender 5.3** | The art tools. Blender's Python comes with NumPy and OpenImageIO, so the tools run with it, and no Blender window opens. |
| **SAM 3** (Segment Anything 3, by Meta) through **mlx_sam3** | An AI model that finds objects in a picture from words like "tree" or "barrel", and returns each object's outline (its *mask*). mlx_sam3 runs it on Apple silicon. |
| **An AI image generator** | Every painting, pose sheet and HUD picture, made from the prompts in `prompts/`. ChatGPT's image tool gave the best results. |
| **Git** and **Git LFS** | Version control. Git LFS stores the `.png` and `.webp` pictures. |
| **Bash** | `tests/run_tests.sh`, the test runner. |

The SAM 3 model and its Python environment are about 5 GB. They live outside the project, in a folder called `Rey-tools` next to it. A Python environment can't be moved without breaking it, so only the cutting scripts are in the project.

Blender itself, as a 3D program, was tried for the rooms and for Rey, and then dropped ([part 11](#11-how-the-project-got-here)).

## 3. The project folder

```
Rey/
├── project.godot        Godot's settings: window, renderer, input map, autoloads
├── scenes/              scenes (.tscn), each next to the script that belongs to it
│   ├── main.tscn/.gd    the entry scene: rooms, doors, death and respawn
│   ├── player/          Rey: body, camera, look, strikes, thrown daggers, effects
│   ├── enemies/         the enemy base, the four enemies, the bolt, the spawner, a practice dummy
│   ├── boss/            Kobo, his arena, hook, shockwave and key
│   ├── life/            ambient animals: bird, flock, frog, butterfly
│   ├── rooms/           the ten room scenes (built by a script), demo_world.tscn, world_layout.json
│   ├── ui/              the HUD, and the start, pause and end screens with their look
│   └── tools/           the map explorer, a tool for looking over the whole map
├── scripts/
│   ├── autoload/        GameState, plus three empty placeholders
│   ├── components/      reusable parts: health, hitbox, hurtbox, pickup, trapdoor, room art, motion...
│   ├── states/          Rey's state machine and its twelve states
│   └── tools/           scripts run from the command line: the room, sprite and setup builders
├── assets/
│   ├── art/             room layers (a folder per room), characters' frames, HUD and pickup pictures
│   ├── shaders/         the shaders
│   ├── tiles/           the gray-box tile set the rooms collide with
│   └── audio/ fonts/ sprites/   empty for now
├── docs/                design documents, room grids, world map, screenshots
├── prompts/             the image prompts, one file per picture
├── blender/             Python tools for the characters, HUD and world map, and their tests
├── tools/room_cutting/  Python tools that cut the rooms' paintings into layers
├── tests/               the game's tests and run_tests.sh
└── art_sources/         the source pictures (on this computer only, not in git)
```

**Files Godot makes.** Godot generates a `.import` file for each picture (its import settings) and a `.uid` file for each script (a stable ID). It also keeps a cache in the `.godot/` folder. Never edit any of these by hand.

**Folders Godot skips.** An empty file named `.gdignore` tells Godot not to import a folder. `docs/`, `prompts/`, `blender/`, `tools/` and `art_sources/` each have one. Without it, Godot would import their pictures, and an exported game would carry them for nothing.

**What is not in git** (see `.gitignore`):

- `.godot/`
- `art_sources/`: the source pictures, kept on the computer;
- the room-cutting work folders: pictures, masks and layers, about 670 MB. Only the scripts are in git.
- Python caches and build output.

**Conventions:**

- Names follow Godot's style guide:
  - files in `snake_case`;
  - `class_name` and node names in `PascalCase`;
  - constants in `UPPER_SNAKE_CASE`;
  - signals in the past tense (`health_changed`);
  - true-or-false variables start with `is_`, `has_` or `can_`;
  - private members start with `_`.
- No magic numbers: every value worth tuning is an `@export` variable or a named constant.
- A script that belongs to one scene sits next to it, with the same name: `scenes/player/player.tscn` and `scenes/player/player.gd`. Shared scripts go in `scripts/`.
- Commit messages follow Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`.

## 4. How the game runs

### 4.1 Start-up

`project.godot` sets the main scene to `scenes/main.tscn`. The view is 1920x1080 and full screen. Some other settings:

- **Stretch mode `canvas_items`.** The 2D is drawn at the screen's own resolution, so art made bigger than 1080p stays sharp on big screens.
- **Linear filtering with mipmaps** for pictures.
- **HDR 2D on**, so glowing things can be brighter than white and bloom.
- **120 physics steps a second** (Godot's default is 60), so movement is as smooth as a 120 Hz screen can show.

**Autoloads** are scripts that Godot loads before anything else and keeps for the whole game:

- `GameState` holds the game's progress ([4.5](#45-gamestate-what-the-game-remembers)).
- `SaveManager`, `AudioManager` and `SceneManager` are empty placeholders for features not built yet.

**`scenes/main.gd`** does the following when the game starts:

1. It adds the glow, a darkening at the screen's edges, and a black rectangle used for fades.
2. It adds Rey and the HUD.
3. It puts Rey at the `PlayerStart` marker of Rey's Home, then enters the room. He is in place first, so the view starts on him.
4. It opens the start screen over the room, from black ([4.9](#49-the-start-pause-and-end-screens)). Rey waits there until the player picks Play.

### 4.2 One seamless world

Every room has its own place on one big world map. `docs/maps/rooms/world.json` gives each room's position, in tiles. The game places each room scene at its position, so rooms side by side line up exactly. Rey walks from one to the next with no loading screen.

The room builder ([part 7](#7-how-a-room-is-built)) writes `scenes/rooms/world_layout.json`. For each room it lists:

- its rectangle, in pixels;
- its *neighbours*: rooms linked to it by any exit or door;
- its *sides*: the rooms directly west and east of it.

Every frame, `main.gd` checks which room holds Rey's middle. When the room changes, it does four things:

1. It makes that room the current one.
2. It starts loading its neighbours in the background, on other threads.
3. It frees every other room.
4. It moves the camera's limits.

If a neighbour is still loading when Rey gets within 480 px of it, the game loads it at once. So at most the current room and its neighbours are in memory.

When a room appears, `main.gd` adds:

- its enemies;
- Kobo, in the Main House;
- its trapdoor, if it has one;
- any pickups that haven't been taken yet.

Where two rooms meet side by side, their back layers blend across a 600 px band. The sky and forest run on with no seam.

### 4.3 Exits and doors

There are two kinds of way between rooms.

**An exit** is an open edge. Rey walks, falls or climbs across it and is simply in the next room, which is already there. There is no fade. `world.json` lists 13 exits. The room builder uses them to know which rooms are neighbours. In the game they are only open edges.

**A door** is a place where Rey presses a button. The screen fades to black for 0.18 s, Rey is moved to the door's target, and the screen fades back in. A door can have these options in `world.json`:

| Option | Meaning |
|---|---|
| `press` | The button that uses the door: up by default, down for the Square's trapdoor. Interact (E) always works too. |
| `lock` | A `GameState` flag the door needs. The key is used up when the door opens. |
| `from_ladder` | The door works only while Rey holds the top of a ladder or chain. |
| `onto_ladder` | Rey arrives holding a ladder. |
| `one_way` | A note that no door leads back. |

A locked door shows "Locked." above Rey, or a hint about its key.

Except at the top of a ladder, a door only works while Rey stands on the floor and isn't striking. Up and down also aim his strikes, so a downward strike over the trapdoor used to drop him through it. Nothing can hurt him while the screen fades.

There are seven doors:

| From | To | How |
|---|---|---|
| Village Square | Storage Cellar | Down on the trapdoor (a wooden hatch, no key). Rey arrives at the top of the cellar's ladder. |
| Storage Cellar | Village Square | Up, at the top of the ladder |
| Main House | Main House Hall | Up, at the house's door |
| Main House Hall | Main House | Up, at the Hall's door |
| Vault | Secret Room | The secret door. It needs the secret key and uses it up. |
| Secret Room | Vault | Back through the secret door |
| Secret Room | Main House | Up, at the top of the old well's chain (one way) |

The way from the Hall down to the Vault is not a door. It is a **trapdoor** (`scripts/components/trapdoor.gd`), made from the `D` tiles in the Hall's grid. It opens when Rey stands on it and presses down or interact, if he has both Kobo's key and the secret key. It uses up Kobo's key, and Rey falls into the Vault.

### 4.4 The camera

`scenes/player/player_camera.gd` follows Rey 150 px above his feet, smoothly. It moves on the physics steps, as he does. When it moved on every drawn frame instead, he shook on fast screens as he ran.

- When he runs, it looks 120 px ahead.
- If he stands still and holds up or down for 0.4 s, it looks 260 px that way.
- Hits shake it, by up to 14 px.
- Its limits are the current room plus the rooms at its sides, so it never shows past the edge of the world. Walking between rooms, the limits glide. Through a door, they snap.
- During Kobo's fight, the limits close in to the arena's walls of fire.

### 4.5 GameState: what the game remembers

`scripts/autoload/game_state.gd` holds:

| What | Values |
|---|---|
| Flags | `has_wall_jump`, `is_kobo_defeated`, `has_kobo_key`, `has_secret_key`, `has_heart_key`, `has_map_piece` |
| Lists | `found_items` (in the order found), `used_keys`, `opened_trapdoors`, `killed_enemies` |
| Respawn | `respawn_room`, `respawn_position` |

`find_item(flag)` and `use_key(flag)` change these and send the `items_changed` signal, which the HUD listens to. Everything is kept in memory only, so closing the game loses it. Saving is not built yet.

`start_over()` puts every one of these back to how a fresh game has it, for *Back to the start* in the menus. It goes through the script's own list of variables, so a new one can't be forgotten.

### 4.6 Save crystal, death and respawn

- **The save crystal** stands in the Village Square. When Rey comes within 110 px, it heals him to full and makes it his respawn point. It does not refill his healing charge.
- **Health.** Rey has 5 health. When it reaches 0:
  1. The Death state plays for 0.9 s.
  2. The screen fades to black for 0.5 s.
  3. Rey comes back at the last save crystal he touched, or at Rey's Home if he never touched one. He has full health, an empty charge and both daggers.
- **What resets after a death.** Every enemy comes back, and Kobo's fight resets.
- **What stays after a death.** Keys, found items, opened trapdoors and Kobo's defeat.
- **Thorns** take 1 health and put Rey back on the last safe ground he stood on.
- **Enemies** never come within 420 px of a save crystal.

### 4.7 The HUD

The HUD is drawn over the game (`scenes/ui/hud.gd` and `hud_items.gd`). Its pictures are made at twice the size they are shown at, to stay sharp.

- **Top left, the charge vessel.** Its glass fills as Rey lands hits, up to 99, with 11 for each hit. Three lines on the glass light up as each heal (33 charge) becomes available. When the vessel is full, it glows.
- **Next to it, five health gems.** A lost gem cracks, breaks and goes dark.
- **Under the first two gems, the two throwing daggers.** They glow while in Rey's hand and go dark while thrown.
- **Top right, the items found:** Kobo's key, the secret key, the Heart key and the map piece, in the order they were found. A new one pops in with a flash. A used key fades out.

### 4.8 Pickups, keys and locks

| Item | Where Rey finds it | What it opens |
|---|---|---|
| Secret key (silver) | Village Lane, at the top of the big tree | The Vault's secret door, and the second lock on the Hall's trapdoor |
| Kobo's key | Dropped by Kobo when he is beaten | The Hall's trapdoor |
| Map piece | The Secret Room's altar | Nothing yet: the map screen is not built |
| First Heart key | The Secret Room's altar | The Heart door, which is not on the map yet |

A pickup (`scripts/components/pickup.gd`) floats, bobs and glows. When Rey touches it, he takes it: its name rises above him, and it is added to the HUD.

### 4.9 The start, pause and end screens

`scenes/ui/game_screens.gd` opens these over the game, one at a time, and does what the player chooses:

| Scene in `scenes/ui/` | When it opens | What waits behind it |
|---|---|---|
| `start_screen.tscn` | When the game starts | Only Rey: his physics is off, and his home goes on round him |
| `pause_menu.tscn` | When the player presses `pause` (Esc, or Start) | Everything (`get_tree().paused`) |
| `end_screen.tscn` | 2.5 s after Rey takes the first Heart key, once a game | Everything |

- **Each one is a scene** you can open and change in Godot. They share one script (`menu_screen.gd`) and one look (`menu_theme.tres`: the sizes, the colours and the keys' boxes).
- **A button's name says what it does.** Each choice is a button (`menu_choice.gd`), and `game_screens.gd` goes by its node's name, such as `Play` or `StartOver`.
- **How pausing works.** `get_tree().paused = true` stops every node. The screens are told to go on anyway: their *process mode* is `ALWAYS`.
- **The controls list** (`controls_list.gd`) reads the Input Map, so a key changed in Project Settings changes here too. It names each key as the player's own keyboard has it.
- **A key pressed in a menu doesn't reach Rey.** Space and A both jump and choose. A button is chosen when the key is let go, and the game only goes on after that.
- **Back to the start** fades to black, calls `GameState.start_over()` and loads `main.tscn` again.

The game's tests and the screenshot tool begin in the game at once, with `GameScreens.has_start = false`.

## 5. Rey: moves and combat

### 5.1 The state machine

Rey is a *CharacterBody2D* with a 96x144 px body (`scenes/player/player.gd`). His behaviour is split into twelve *states*, one script each in `scripts/states/`:

> Idle, Run, Jump, Fall, WallSlide, Dash, Attack, Parry, Heal, Climb, Hurt, Death

Only one state runs at a time. Each one moves Rey its own way and decides when to switch to another:

- Idle and Run switch to each other, to Jump, to Fall (when he walks off a ledge), or to an action.
- Jump becomes Fall at the top of the jump.
- Fall ends on landing, or becomes WallSlide against a wall once the wall jump is unlocked.
- Dash, Attack, Parry and Heal go back to Idle, Run or Fall when they finish. A jump, a dash or a parry can cut an attack short.
- Hurt follows a hit. Death follows a hit that takes his last health.

`player.gd` holds all the numbers as `@export` values, so they can be tuned in Godot's editor. It also holds the moves that the states share.

### 5.2 Moving

| Move | How it works | Numbers |
|---|---|---|
| Run | Speeds up and stops quickly. He has less control in the air. | 520 px/s. 75% control in the air, 60% speed in water. |
| Jump | The longer the button is held, the higher he goes. He falls faster than he rises and floats a little at the top. | About 4.5 tiles high. 0.1 s of *coyote time*, 0.12 s *jump buffer*. |
| Double jump | One more jump in the air, with a ring of light. | Refills on landing, on a wall, on a ladder, or with a pogo. |
| Dash | A burst forward that passes through attacks, but not thorns. | 1300 px/s for 0.2 s. Once per jump, then 0.6 s to recharge. |
| Drop through | Pressing down on a thin platform drops him through it. | 0.25 s |
| Climb | Up and down ladders and chains. Jump lets go. | 380 px/s |
| Wall slide and wall jump | He slides down a wall and jumps off it. | Locked until the end of the demo. Start the game with `-- --wall-jump` to try it. |

### 5.3 How hits work

Three components in `scripts/components/` handle every hit in the game, for Rey and the enemies alike:

- **HitboxComponent** is an area that deals damage: Rey's blade, an enemy's slash, a crossbow bolt. Each time it is switched on, it hits each target once.
- **HurtboxComponent** is an area that takes hits. It ignores them while its owner can't be hurt, and it can block them (a shield, or Rey's parry). Otherwise it passes the damage on to the health.
- **HealthComponent** counts health and sends signals such as `health_changed` and `died`.

*Collision layers* (`scripts/components/layers.gd`) keep them apart. Rey's hitbox only finds enemy hurtboxes, and enemy hitboxes only find Rey's.

Damage is 1 everywhere, except the third strike of Rey's combo, which does 2.

### 5.4 Rey's attacks

- **Side combo.**
  - Three strikes in a row. The third does 2 damage and lunges forward.
  - From about halfway through a strike, pressing attack again lines up the next one.
  - After a strike, he has 0.35 s to continue the combo.
- **Up strike.** Hold up while attacking.
- **Down strike.** Hold down while attacking in the air. Hitting an enemy or thorns bounces him up: a *pogo*. The pogo refills his dash and double jump.
- **Parry.**
  - A barrier that lasts 0.2 s.
  - When it blocks an attack, the attacker reels back, and Rey gets charge and a moment of safety.
  - A parry that blocks nothing can't be used again for 0.5 s.
- **Clash.** When Rey's strike meets an enemy's weapon, both bounce off, unhurt.
- **Throwing daggers** (`scenes/player/dagger_thrower.gd`, `thrown_dagger.gd`).
  - Rey has two daggers. Each flies out, slows to a stop about 460 px away, and spins back to his hand.
  - A dagger hits each enemy once going out and once coming back.
  - With both daggers out, the button calls them back.
  - A wall or a shield sends a dagger back early. Daggers break crossbow bolts.
  - Daggers give no charge.
- **Heal.**
  - Hold the heal button while standing still. Every 0.9 s, 33 charge becomes 1 health.
  - Rey gains 11 charge for each hit he lands and each parry, up to 99.
  - A hit interrupts the heal.

**How the hits feel:**

- **Hit-stop.** The game freezes for an instant on a hit: 0.035 s when Rey lands a strike, 0.08 s on a parry or clash, 0.12 s when Rey is hurt.
- **When Rey is hurt,** he is knocked back and the screen shakes. Then he blinks for 1.3 s, and nothing can hurt him during that time.
- **When an enemy is hit,** it flashes white and reels back.

### 5.5 How Rey looks

- His frames come from pose sheets, cut by `blender/build_character.py` ([8.3](#83-characters-pose-sheets-to-frames)). He has 22 animations: idle (16 drawings), run, jump, dash, wall, climb, the strikes, throw, parry, heal, hurt, death and more. `scenes/player/player_look.gd` picks the animation from his state every frame.
- The frames are 320 px tall and shown at 160 px. This keeps him sharp on big screens. `scripts/components/sharpness.gd` picks the best filter for the size he is drawn at.
- `scripts/components/sprite_motion.gd` adds motion between the drawings:
  - a springy squash and stretch when he jumps and lands;
  - a lean when he runs;
  - a narrowing when he turns;
  - breathing while he heals;
  - fading copies of him, which make the cyan trail of his dash.

## 6. Enemies, the boss and the animals

### 6.1 How every enemy works

All enemies share a base, `scenes/enemies/enemy.gd`:

- An enemy patrols up to 240 px each way and stops at ledges.
- It sees Rey only when nothing blocks its line of sight. It forgets him 2 s after losing sight of him, and it won't chase him more than 420 px from home.
- Touching an enemy hurts Rey, but he passes through it.
- When hit, an enemy flashes and reels back.
- A dead enemy lies on the ground for 2 s, then fades. It stays dead until Rey dies.

`scenes/enemies/enemy_spawner.gd` places the enemies at the room's markers when the room loads.

### 6.2 The four enemies

| Enemy | Health | What it does | Where |
|---|---|---|---|
| Sword soldier | 6 | Charges and slashes. After two quick hits from the front, he raises his shield for 1 s: hit him from above or behind. | Village Square (3), Farmlands (1), Main House (2) |
| Crossbow soldier | 4 | Keeps his distance, aims (a red glint shows) and shoots. A hit while he aims spoils the shot. A parried bolt flies back at the enemies. | Village Square (2), Farmlands (1) |
| Moss beetle | 5 | Scuttles and lunges to bite. After two quick hits it curls into its shell, and side strikes bounce off. A strike from above flips it over and leaves it open. | Farmlands East (3) |
| Lantern moth | 3 | Flies, hovers above Rey and dives at him. If it crashes into something, it is stunned. | Farmlands East (1) |

### 6.3 Kobo, the boss

Kobo is in `scenes/boss/`. He has 45 health and three phases. Phase 2 starts at 30 health, and phase 3 at 15. Each new phase starts with a roar that pushes Rey back if he is close, and Kobo gets faster in each one.

| Move | Phases | What it does |
|---|---|---|
| Smash | 1, 2, 3 | Brings his axe down in front of him |
| Sweep | 1, 2, 3 | Swings his axe low and wide |
| Hook | 2, 3 | Throws a chained hook. If it catches Rey, it pulls him in. A parry bounces it off. |
| Charge | 2, 3 | Runs across the arena. If he hits a wall, he is stunned. |
| Leap | 3 | Jumps at Rey. His landing sends out two shockwaves. |

- **Dodging.** A well-timed jump dodges every one of his attacks, and a test checks this.
- **Openings.** After a charge he skids, and after a leap he is stuck for 1.2 s. Both are openings to hit him.
- **Counters.** If Rey hits him 4 times within 1.5 s, he stomps the ground. A parry makes him recoil.
- **Choosing moves.** He picks a move every 0.35 s, and never uses the same one three times in a row.
- **The arena** (`kobo_arena.gd`). Kobo wakes when Rey comes close. Two walls of fire close the courtyard, and the camera stays inside it. The fire is a shader (`fire_wall`) that stands on the floor. If Rey dies, Kobo heals fully and waits again, once the screen is dark.
- **When he is beaten,** his key pops up where he fell.

### 6.4 The animals

`scenes/life/` has birds that perch and fly off when Rey comes close, a flock that crosses the sky, frogs that hop into water, and butterflies. They are drawn in code as dark shapes with a pale rim, and they don't fight. They are built, but no night room places them yet: a room would list them under `life` and `flocks` in its `layers.json`.

## 7. How a room is built

### 7.1 The grid

Each room is a text file in `docs/maps/rooms/`, with one character per tile. A tile is 16 design units, which become 48 px in the game. Lines that start with `;` are notes. This is the Storage Cellar's grid. The opening at the top is the shaft its ladder climbs:

```
; 10 Storage Cellar
#############....#######################
#############....#######################
#############....#######################
#############....#######################
#......................................#
#......................................#
  ... (12 more rows like these)
#......................................#
########################################
########################################
########################################
########################################
########################################
```

The main characters (the full legend is in `docs/GDD.md`, "Tile legend for the grids"):

| Tile | Meaning | Tile | Meaning |
|---|---|---|---|
| `#` | Solid ground or wall | `R` | Rey's start |
| `.` | Open space | `S` | Save crystal |
| `=` | Thin platform | `K` | Kobo |
| `^` | Thorns | `s` / `g` | Sword / crossbow soldier |
| `~` | Shallow water | `E` / `V` | Moss beetle / lantern moth |
| `D` | Locked trapdoor | `k` | Secret key |
| `f` | Kobo's wall of fire | `h` / `M` | Heart key / map piece |
| `/` `\` `a` `b` `c` `d` | Slopes | `L` | Lore tablet spot |

### 7.2 world.json

`docs/maps/rooms/world.json` lists every room with:

- its key, number and name;
- its grid file;
- its position on the world map and its size, in tiles;
- a colour, used on the world map drawing;
- its exits and doors ([4.3](#43-exits-and-doors)).

### 7.3 The room builder

`scripts/tools/room_builder.gd` turns the grids into scenes. Run it from the project folder:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://scripts/tools/room_builder.gd
```

It writes three things:

- **`scenes/rooms/<key>.tscn`**, one scene per room. Never edit these by hand: the next build overwrites them.
- **`scenes/rooms/demo_world.tscn`**, all the rooms together, for the map explorer.
- **`scenes/rooms/world_layout.json`**, the rectangles, neighbours and sides that `main.gd` reads.

The builder stops with an error if a grid's size doesn't match `world.json`, or if a room's `layers.json` doesn't match its room.

A built room scene contains these nodes:

| Node | What it is |
|---|---|
| `Art` | The painted layers (`RoomArt`), one *Parallax2D* per layer. The sky scrolls at 0.86 of the camera's speed, the forest at 0.92, and the gameplay layer, where Rey walks, at 1.0. The slower a layer moves, the farther away it looks. |
| `Terrain` | A *TileMapLayer* of the grid's tiles. It is hidden under the art, but it is what Rey collides with. |
| `Ledges` | One-way platforms, traced over the painting's shelves, crates and roofs (from `layers.json`). Rey can jump up through them and stand on top. |
| `Ladders`, `Chains` | Areas Rey can climb (from `layers.json`) |
| `Markers` | Where Rey starts, and where enemies, items and the save crystal go |
| `AttackOnly` | The soldiers, Kobo and the wall of fire |
| `Exits`, `Doors` | The ways out ([4.3](#43-exits-and-doors)) |

### 7.4 layers.json

Each folder in `assets/art/<room>/` holds the room's layers as WebP pictures: `sky_0.webp`, `forest_0.webp` and `gameplay_0.webp`. Indoor rooms have only the gameplay layer, plus a sky seen through the windows in the Hall. Next to them is `layers.json`, written by hand. It lists:

- the layers: file, scroll speed and size;
- the ledges: lines traced over the painting's walkable tops, in tiles;
- the ladders and chains;
- whether the room is indoors.

The builders can also read moving parts from `layers.json`: swaying plants, lights, smoke, mist, water and animals. They are ready for when the night rooms get them.

### 7.5 The map explorer

`scenes/tools/map_explorer.tscn` is a tool for looking over the whole world. Open it in Godot and press F6. A ghost shows Rey's size. Its controls:

| Key | What it does |
|---|---|
| WASD or the arrow keys | Move (hold Shift to go faster) |
| E / Q | Next or previous room |
| Space | Whole map |
| J | Show or hide the collision tiles |
| K | Hide or show the text |
| Mouse wheel | Zoom |
| Esc | Quit |

### 7.6 Adding a room

1. Make its painting, from a prompt in `prompts/rooms/`.
2. Cut the painting into layers ([8.2](#82-rooms-a-painting-cut-into-layers)). Put the layers in `assets/art/<key>/` with a `layers.json`.
3. Write its grid in `docs/maps/rooms/`, and add its entry to `world.json`.
4. Run the room builder, then `python3 blender/draw_world_map.py`.
5. Add a test, `tests/test_<key>.gd`, and run all the tests.

An exit must leave Rey at least a tile and a third from the room's edge, or he would touch the way back at once. A test checks this.

## 8. How the art is made

```mermaid
flowchart TD
    P["Prompt (prompts/)"] --> I["AI image generator"]
    I --> S["Source picture (art_sources/)"]
    S -->|room painting| F["find_objects.py: SAM 3 finds the objects"]
    F --> L["make_layers.py or indoor_layers.py: cut into layers"]
    L --> J["finish_joins.py: join the outdoor rooms"]
    J --> A["assets/art/room/ + layers.json"]
    A --> B["room_builder.gd: room scenes"]
    S -->|pose sheets| C["build_character.py: frames + frames.json"]
    C --> SB["sprite_builder.gd: SpriteFrames"]
    S -->|HUD pictures| H["build_hud.py: HUD and pickup pieces"]
```

The art tools run with Blender's Python. In the commands below, `BPY` stands for its path:

```
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
```

### 8.1 Pictures made from prompts

- `prompts/` has one Markdown file for each picture: the rooms, the characters' pose sheets, the HUD and the pickups. `prompts/README.md` shows the status of each one. Each file says three things:
  - what to attach, such as the character's earlier picture, so he stays the same;
  - the prompt itself;
  - what to check before keeping the result.
- Each picture was made several times with an AI image generator, and the best one was kept.
- The pictures are saved in `art_sources/`, in `characters/`, `rooms/`, `objects/` and `hud/`. That folder stays on the computer and is not in git.
- The prompts describe this game's own world. They never name or copy another game's art.

### 8.2 Rooms: a painting cut into layers

Each room is one painting. It is cut into three layers that slide at different speeds, which gives the flat picture depth. The tools are in `tools/room_cutting/`. Copy the room's picture into `tools/room_cutting/inputs/` first. Each tool writes into a work folder next to it, and those folders stay on the computer.

1. **Find the objects.** `find_objects.py` asks SAM 3 for named things, like "tree", "house" or "fence". It saves a mask for each object it finds. Wide paintings are searched in overlapping squares. It runs with the SAM 3 environment:

   ```bash
   HF_HOME=~/Desktop/Rey-tools/cache/hf ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python find_objects.py PAINTING OUT_DIR --words house tree fence
   ```

2. **Fix what SAM 3 misses.** Each room has a `*_hand_masks.py` script that draws the missing masks from coordinates. For example, `lane_hand_masks.py` draws the Lane's well and the lookout up its tree.
3. **Cut the layers.**
   - **Outdoors**, `make_layers.py` cuts three layers:
     - the back layer: the sky;
     - the middle layer: the far forest;
     - the front layer: the room itself, with its near things and its ground.

     Each layer is painted in behind what used to cover it, so no holes show when the layers slide. It saves WebP pictures, raised or lowered so the path sits on the room's floor line, and a check picture.
   - **Indoors**, `indoor_layers.py` keeps the whole picture as the gameplay layer. It can cut the night seen through the windows out into its own sky layer.
4. **Touch-ups.**
   - `paint_trapdoor.py` takes the Hall's wooden hatch and paints it into the Square as its trapdoor. `paint_trapdoor_open.py` keeps the older open-hole version.
   - `paint_altar.py` paints the map piece and key off the Secret Room's altar, because they are real pickups now.
5. **Join the rooms.** `finish_joins.py` works on the six outdoor rooms:
   - It carries Rey's Home's bush and path on into the Lane.
   - It matches colours across each join, over 240 px.
   - It blends the last 24 px, so nobody can see where one painting ends and the next begins.

   It writes the rooms' `gameplay_0.webp` files. Run it again after re-cutting any outdoor room.
6. **Clean the far forests.** `clean_glows.py` paints out what the cut left behind the front layer (halves of lantern glows, outlines of branches), which showed as the forest slid. Its list of spots is at the top of the file.
7. **Finish.** Write the room's `layers.json` by hand, with the ledges traced on the painting, then build the room ([7.3](#73-the-room-builder)).

There are also tools for checking the work: `overview_clean.py`, `closeups.py`, `fill_closeups.py` and `fill_holes.py` show what SAM 3 found and how the fills look. The exact options used for every room are recorded in `docs/visual_plan.md`, section 15. Each tool explains its own options at the top of its file.

### 8.3 Characters: pose sheets to frames

1. **Pose sheets.** Each character has pose sheets: grids of poses on a plain pale grey background. The prompts are in `prompts/characters/`. Rey has 14 sheets, Kobo has 3, and the four enemies have 2 each. The chosen sheets are copied into `blender/characters/`.
2. **The list.** `blender/rey_art/characters.py` lists each sheet's poses and each animation: which poses it uses, how fast it plays and whether it loops.
3. **Cutting.** `blender/build_character.py` cuts each pose:
   - it removes the background and softens the edges, and keeps the character's own pale parts, such as Rey's face;
   - it removes things drawn into a pose, such as a ladder, a wall or a chain;
   - it lines every pose up on the feet.

   It writes one PNG per pose and a `frames.json` into `assets/art/characters/<name>/`.
4. **In Godot.** `scripts/tools/sprite_builder.gd` turns each `frames.json` into a SpriteFrames file, `<name>_frames.tres`, which the game plays.

Build one character with these commands. The `--character` option takes bug, crossbow, kobo, moth, rey or soldier.

```bash
BPY blender/build_character.py --character rey
```

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://scripts/tools/sprite_builder.gd
```

### 8.4 The HUD, the pickups and the title

`blender/build_hud.py` cuts the HUD pictures in `art_sources/hud/` into the pieces the game draws. The pictures are the charge vessel, the health gems and daggers, the found-item plates, and the floating keys and map. The pieces go into `assets/art/ui/` and `assets/art/pickups/`. Each state gets its own picture: a gem is full, cracking, breaking or empty.

```bash
BPY blender/build_hud.py
```

```bash
godot --headless --path . --import
```

The title has no source picture: `blender/build_title.py` draws it from outlines written in `blender/rey_art/title.py`. Each side of a letter is a facet that rises to a ridge in the middle, lit from the top left, like the HUD's gems. The tail of the Y is the Blue Dagger. The same script draws the small dagger that points at a menu's picked choice. Import again after running it.

```bash
BPY blender/build_title.py
```

### 8.5 The world map drawing

`blender/draw_world_map.py` draws `docs/maps/world_map.svg` from `world.json`. Each room is a box at its place. Exits are yellow bars and doors are dashed blue lines. It needs only plain Python 3:

```bash
python3 blender/draw_world_map.py
```

### 8.6 Shaders

The shaders are in `assets/shaders/`:

| Shader | What it does |
|---|---|
| `vignette` | Darkens the screen's edges |
| `fire_wall` | The flames of Kobo's arena |
| `silhouette` | Draws a frame in one glowing colour (the dash trail) |
| `water` | Shallow water over Rey's legs |
| `room_background`, `room_background_add` | A room's back layers, shown only inside their band where two rooms join |
| `wind_sway`, `painted_wind`, `painted_water`, `painted_smoke`, `painted_fall`, `light_beam` | Motion for painted layers: swaying, ripples, smoke, waterfalls and light shafts. They are ready, but no night room uses them yet. |

One global shader value, `player_position`, lets plants bend away from Rey. `scripts/tools/setup_shader_globals.gd` registers it, and it is already in `project.godot`.

## 9. Tests

### 9.1 How the tests work

Each test is a GDScript file in `tests/` that extends `tests/game_test.gd`. A test runs like this:

1. It starts the real game (`scenes/main.tscn`) with no window (*headless*).
2. It puts Rey somewhere.
3. It presses the real input actions and waits a number of frames.
4. It checks what happened.

Running with `--fixed-fps 60` makes every frame last exactly 1/60 s. So a test plays out the same way every time, as fast as the computer can run it. Enemies are switched off unless the test's `has_enemies()` returns true, so they don't get in the way. The start screen is off too, unless `has_start_screen()` returns true.

Every check prints PASS or FAIL. A test with any failure exits with code 1. Here is part of `tests/test_doors.gd`:

```gdscript
func run() -> void:
	go(HOUSE, AT_THE_DOOR)
	await frames(40)
	check(current() == HOUSE and rey.is_on_floor(), "Rey stands at the Main House's door")
	await tap("up")
	await frames(56)
	check(current() == HALL and rey.is_on_floor(), "up takes him into the hall (%s)" % current())
```

### 9.2 Running them

Run every game test:

```bash
tests/run_tests.sh
```

Run only the tests whose name contains "kobo":

```bash
tests/run_tests.sh kobo
```

Also run the art tools' Python tests:

```bash
tests/run_tests.sh --blender
```

Run one test by hand:

```bash
godot --headless --path . --fixed-fps 60 --script res://tests/test_moves.gd
```

Run only the Python tests:

```bash
BPY -m unittest discover -s blender/tests
```

`run_tests.sh` first imports the project. Then it runs each test, for up to 300 s each. A test fails if it exits with an error, prints a FAIL or SCRIPT ERROR line, or never prints its summary line. To use a different Godot or Python, set the `GODOT` or `BLENDER_PYTHON` environment variable.

### 9.3 What they cover

| Area | Tests |
|---|---|
| Moving | `test_moves`, `test_double_jump`, `test_dash_dodge`, `test_jump_release`, `test_ladders`, `test_player_fixes`, `test_rey_death`, `test_walk_map` |
| Combat | `test_parry`, `test_throwing_daggers`, `test_soldiers`, `test_bugs` |
| Kobo | `test_kobo_fight`, `test_kobo_dodges`, `test_kobo_parry`, `test_kobo_reset`, `test_kobo_edges`, `test_fire_walls` |
| Each room | `test_reys_home`, `test_village_lane`, `test_village_square`, `test_farmlands`, `test_farmlands_east`, `test_main_house`, `test_main_house_hall`, `test_vault`, `test_secret_room`, `test_storage_cellar`. Each one checks the room's layers, its floor line, that every ledge holds Rey, that its platforms can be reached, and its ways out. |
| Joins and the camera | `test_room_borders`, `test_camera_walls`, `test_backgrounds`, `test_joins`, `test_smooth_motion`, `test_start_view` |
| Links between rooms | `test_doors`, `test_door_presses`, `test_links`, `test_key_locks`, `test_vault_no_way_back` |
| Menus | `test_start_screen`, `test_pause_menu`, `test_end_screen` |
| Look and HUD | `test_rey_look`, `test_motion`, `test_full_resolution`, `test_hud`, `test_pickups` |
| Python tools (`blender/tests/`) | Reading the grids, the world layout, cutting characters, cutting the HUD, drawing the title, and the image helpers |

### 9.4 Adding a test

Every new feature or fixed bug gets a test. To add one:

1. Make `tests/test_<name>.gd` with `extends "res://tests/game_test.gd"`.
2. Write its steps in `run()`, using the helpers from `game_test.gd`:

| Helper | What it does |
|---|---|
| `go(room, spot)` | Puts Rey somewhere |
| `tap(action)`, `hold(action)` | Press an input action |
| `press_key(key)`, `press_pad(button)` | Press a real key or gamepad button, which the menus need |
| `screen_name()`, `picked()` | Which screen is open, and which choice is picked on it |
| `frames(n)` | Wait n frames |
| `check(condition, message)` | Check something and print PASS or FAIL |

`run_tests.sh` finds the new test by its name.

## 10. Commands

Run everything from the project folder unless it says otherwise. `BPY` is Blender's Python ([part 8](#8-how-the-art-is-made)).

**Play:**

```bash
godot --path .
```

```bash
godot --path . --windowed
```

```bash
godot --path . -- --wall-jump
```

**Import pictures** (after adding or changing any):

```bash
godot --headless --path . --import
```

**Build the rooms** from the grids:

```bash
godot --headless --path . --script res://scripts/tools/room_builder.gd
```

**Characters:** build the frames, import them, then build the SpriteFrames.

```bash
BPY blender/build_character.py --character rey
```

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://scripts/tools/sprite_builder.gd
```

**HUD pieces, and the title** (then import):

```bash
BPY blender/build_hud.py
```

```bash
BPY blender/build_title.py
```

**The world map drawing:**

```bash
python3 blender/draw_world_map.py
```

**Room cutting:** run these from `tools/room_cutting/`. Each tool lists its own options at the top of its file.

```bash
HF_HOME=~/Desktop/Rey-tools/cache/hf ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python find_objects.py PAINTING OUT_DIR --words house tree
```

```bash
BPY make_layers.py PICTURE OUT_DIR --masks MASKS_DIR --near house_01 --ground-top 640 --size 1968 1104 --lift 9 --check CHECK_DIR
```

```bash
BPY indoor_layers.py PICTURE OUT --size W H --lift N --check CHECK_DIR
```

```bash
BPY finish_joins.py
BPY clean_glows.py
```

**Tests:**

```bash
tests/run_tests.sh
```

```bash
tests/run_tests.sh --blender
```

**A screenshot of a scene:**

```bash
godot --path . --script res://scripts/tools/capture_screenshot.gd -- --scene=res://scenes/main.tscn --out=/tmp/shot.png
```

**Exporting the game:** `world_layout.json` must be on the export's list of files to include (`*.json`), or the game can't place its rooms.

## 11. How the project got here

| Date (2026) | What happened |
|---|---|
| 17 Nov | The repository, Git LFS, and the Godot project, at first with pixel-art settings, the input map and the autoloads |
| 18 Nov | The design: the GDD, the story bible, the demo's map and the map screen. Every place got a first concept picture and a gray-box map. A map explorer was added. The project switched to HD (Forward+, 1080p, HDR 2D) and the map was scaled up three times. A first test screen was rendered in Blender. |
| 20 to 21 Nov | Every place was rendered as Blender layers. Rey's Home was rebuilt in a teal "ink" look, with wind, water and animals. |
| 25 to 28 Nov | **The painted approach.** Rooms were rebuilt from their paintings with moving layers. The demo was laid out as 13 seamless rooms. The Main House, its Hall and the Vault were added. Rooms not yet built were taken off the map. |
| 30 Nov to 2 Dec | Rey became the real player, animated frame by frame from pose sheets. The Secret Room and the Storage Cellar were added. Rooms side by side were blended into one painting. Kobo was animated and his boss fight added. Keys, trapdoors and the secret door were added. |
| 3 to 4 Dec | The tests were gathered in `tests/`. Kobo's attacks were made dodgeable. The soldiers, the moss beetle and the lantern moth were added. Motion between drawings was smoothed. Every prompt was gathered in `prompts/`. |
| 5 Dec | Rey was drawn from a 64-pose sheet. The double jump, parry and clash, throwing daggers and the dash dodge were added. |
| 5 to 6 Dec | **Night.** Every room was rebuilt from a moonlit painting, and Farmlands East was added. The map now ends at the Main House, and the Elderwood Edge was removed. |
| 7 Dec | Rey's new design. A HUD made of pictures. Drawing at the screen's own resolution. Floating keys and map, the top-right item row, and climbs seen from behind. The Square's trapdoor became a closed wooden hatch. The project was cleaned up and these documents were written. |
| 30 to 31 Dec | A last check of the whole game: smoother movement (120 physics steps a second), firmer jumps and doors, and cleaner paintings and characters. The start screen, the pause menu and the end screen. |

**Approaches that were tried and dropped:**

| Tried | Kept instead |
|---|---|
| Pixel art, the first settings | The painted HD look |
| Rooms rendered in Blender from 3D shapes, then an "ink" look | Paintings cut into layers, which looked far better |
| Dusk paintings | Moonlit night paintings, for a darker and more consistent world. The dusk ones are kept in `art_sources/rooms/dusk/`. |
| Rooms built from separate object pictures (27 Nov) | The painted rooms |
| Rey drawn as shapes in Blender (5 Dec) | Pose sheets made as pictures |

The code for the old Blender rooms was removed on 7 December 2026. It is still in the git history, up to commit `dbc0d4f`.

## 12. What is not built yet

- **The map screen.** It is designed in `docs/GDD.md`, section 10.
- **Settings.** There is no settings screen yet, for the volume or full screen.
- **The intro text.** The game opens straight in Rey's Home.
- **Saving.** `SaveManager` is an empty placeholder, and progress lives in memory only. So the start screen has no Continue.
- **Sound.** There is no music or sound. `AudioManager` is an empty placeholder, and `assets/audio/` is empty.
- **The rest of the demo:**
  - the Elderwood rooms;
  - the bug nest;
  - the Heart door;
  - the high jump and wall jump that the Heart key unlocks to end the demo. The wall jump is already coded, but it only turns on with `--wall-jump`.
- **People and lore.** The villagers, the farmer and the lore tablet are not built. The tablet has a marker in the Lane.
- **Motion in the night rooms:** swaying trees, lantern light, smoke, mist, water and animals. The shaders and builders exist, but the rooms' `layers.json` files don't use them yet.

**Places where the documents disagree:**

- **The well's chain.** `world.json` marks it `one_way`, but nothing reads that flag. The chain is one way only because no door leads back.

## 13. Words used in this document

| Word | Meaning |
|---|---|
| Area2D | A Godot node that notices when things overlap it. Hitboxes, ladders and pickups are Area2Ds. |
| Autoload | A script Godot loads at start and keeps for the whole game. Any script can reach it by name, like `GameState`. |
| CharacterBody2D | A Godot node for a body that code moves and that stops at walls. Rey and the enemies use it. |
| Collision layers | Godot's way of choosing which things can touch which. |
| Coyote time | A jump still works for a moment after Rey walks off a ledge. |
| Git LFS | A Git add-on that stores big files, here the pictures, outside the normal history. |
| HDR | High dynamic range. Colours can be brighter than white, so glowing things bloom. |
| Headless | Running Godot with no window, for builds and tests. |
| Hit-stop | The game freezes for an instant on a hit, so the hit feels heavy. |
| Hitbox, hurtbox | An area that deals hits, and an area that takes them. |
| Jump buffer | A jump pressed just before landing still happens when Rey lands. |
| Mask | A black-and-white picture that marks where one object is in a painting. |
| Metroidvania | A game of one connected world, where new abilities open new paths. |
| Mipmaps | Smaller copies of a picture, used when it is drawn small so it doesn't shimmer. |
| Parallax, Parallax2D | Layers that move at different speeds, so some look near and some far. Parallax2D is the Godot node that does it. |
| Pogo | Bouncing up by striking down onto something. |
| SAM 3 | Segment Anything Model 3: an AI model by Meta that outlines objects in a picture from words. |
| State machine | Code split into states (Idle, Run, Jump...), with exactly one running at a time. |
| TileMapLayer | A Godot node that draws and collides a grid of tiles. |
| WebP | A picture format about five times smaller than PNG for the same painting. |
