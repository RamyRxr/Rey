# Rey: Blade of Chaos — Game Design Document

The source of truth for design and numbers. If code and this file disagree, this file wins (or gets updated first).

The story, lore and characters live in [story_bible.md](story_bible.md). This file only repeats the parts of the story that the design depends on.

## 1. Working title

**Rey: Blade of Chaos**

- Godot project name: `Rey`
- This is a working title and can change later. If it changes, update it here, in `AGENTS.md`, and in Project Settings > Application > Config > Name.

## 2. One-line pitch

> Rey, 18 and without memories, crosses four villages to forge a new Blade of Chaos and stop his corrupted uncle and the entity controlling him.

- **Who:** Rey, 18, with no memory. He carries the Blue Dagger and wears a key around his neck.
- **What:** he crosses four villages, defends them from his uncle's army, and forges a new Blade.
- **Why it matters:** his uncle, controlled by an evil entity, wants to rule every village, and the entity wants the power of both daggers.

## 3. Design pillars

Every feature has to serve at least one pillar. If it serves none, it gets cut.

1. **Fast, punchy combat.** It plays like Dead Cells: an attack starts the moment you press the button, every hit lands with weight (hit-stop, screen shake, knockback), and the roll gets you out of trouble. If something feels slow or floaty, fix it before adding anything new.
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
| Dead Cells | The game style and combat: fast, fluid, punchy movement and fighting | Its roguelite structure: procedural levels, permadeath runs, starting over after death |
| Ori and the Will of the Wisps | The world and map: one connected forest made of distinct areas that flow into each other, each with its own theme and colours, and its glowing light | Its actual art and characters: we draw our own world |
| Hollow Knight | The map and mood: interconnected rooms, paths locked behind abilities, backtracking, a dark atmosphere. Also the main art reference: dark, moody, drawn 2D art (see Art below) | Its combat (Rey's follows Dead Cells), and its actual art, characters and places: we draw our own |

### Art

The game has a dark, moody, drawn 2D look in the spirit of Hollow Knight, at 1920x1080 (decided on 2026-11-21, replacing the painted Ori-like look, which had replaced pixel art). The West Village is a cool teal dusk. Near-black shapes have pale edges and drawn detail lines. Foliage is masses of small outlined leaves in teal, green and violet with glowing specks. Fog layers pale with distance, light shafts and spores drift, and warm window and lamp light is the accent. Each area keeps its own theme and colours, like Ori's areas. Every design is our own: we never copy Hollow Knight's art, characters or places. The art is rendered in Blender as parallax layers and small moving sprites, and Godot adds the motion: plants in the wind, turning sails, smoke, water, flickering light and small animals that react to Rey ([visual_plan.md](visual_plan.md), section 14). The goal is:

- a dark, deep forest lit by glowing light sources
- layered backgrounds that give the world depth
- a forest that feels alive and magical

### Music and sound

To be decided later.

## 5. Demo scope (locked)

The demo is Act 1 of the story: Rey defends the West Village from the uncle's army and earns the first map piece. It lasts about 10 to 15 minutes.

| Element | In the demo |
| --- | --- |
| Level | 1 level: the West Village and the area around it |
| Rooms | 8 to 12 hand-built, connected rooms: places the player moves through, indoors or outdoors (see section 11) |
| Opening | Rey, 18, already lives in the West Village. He talks to the villagers, then heads into the forest to clear the bugs attacking the farms |
| Weapon | The Blue Dagger, with a 3-hit combo |
| Healing | Blue Dagger healing, with limited charges |
| Save point | Refills the healing charges |
| Ability unlock | Wall jump, which opens a path the player saw earlier |
| Enemies | 3 types: walker, flyer, ranged. Bugs in the forest, the uncle's soldiers in the village (which type is which is still open) |
| Boss | Kobo, the commander of the army attacking the village, with 3 phases |
| Story | While Rey is in the forest, the army attacks. He fights his way back through the village and defeats Kobo. Lore tablets hint at the Blade and the two daggers |
| UI | HUD, main menu and map screen (see section 10) |
| Ending | Kobo's key opens a hidden room in the village's main house, where Rey finds map piece 1 of 4. Then a short screen: Rey sets out to find the other villages |

**Not in the demo:** anything that isn't in this table. That includes the other three villages, the other abilities (dash, double jump, dagger armor), the Red Dagger, the Blade of Space, the Blade of Chaos, and any fight with the uncle or the entity. New ideas wait until the demo is finished.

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

Rey is 18 and has lived in the West Village for six years, ever since a local found him by the river with no memory of his life before. He has taken care of himself since he was 12 and helps around the village, so everyone there knows him. The demo starts on an ordinary day: Rey talks to the villagers, then goes into the forest to kill the bugs attacking the farms. While he is away, Kobo's army attacks the village, sent to find the Blue Dagger after someone saw it there. Rey fights his way back, defeats Kobo, and uses the key Kobo carried to open a hidden room in the village's main house, where he finds the first map piece.

## 8. Characters

### Rey

- **Who:** the hero, 18. He remembers nothing from before he was 12.
- **Wants:** to find out who he is, and to protect the villages.
- **Weapon:** the Blue Dagger, with a 3-hit combo. He wears a key around his neck.
- **Look:** to be designed later (tasks 35 and 36).

### Kobo (boss)

- **Who:** the commander of one of the uncle's five armies, the one sent to the West Village to find the Blue Dagger.
- **Fight:** 3 phases. In phase 2, Kobo takes out a second weapon and gets angrier. Phase 3 and the numbers are still to be designed (tasks 56 and 57).
- **End:** Kobo dies. Rey takes a key from the body, and it opens the hidden room in the village's main house, where map piece 1 is.
- **Look:** to be designed later (task 55).

## 9. Open questions

- **Bugs and soldiers:** which of the 3 enemy types (walker, flyer, ranged) are forest bugs, and which are the uncle's soldiers?
- **Kobo's key:** how did Kobo get the key to the main house's hidden room? It should also look clearly different from the key around Rey's neck.
- **Kobo's phase 3:** what changes in the last phase?
- **Character designs:** Rey and Kobo (tasks 35, 36 and 55).
- **Lore tablets:** how many there are, and their texts (task 38).
- **Intro and ending text (task 39):** the demo no longer starts with Rey waking up, so the intro needs a new idea.
- **Wall jump and secret room:** why Rey can suddenly wall jump after the Old Shrine, and what upgrade the secret room holds.
## 10. Map screen

Pressing **Tab** opens a full-screen map, in the style of Ori and the Will of the Wisps.

- **Input:** a new `map` action: Tab on the keyboard, and Select (View) on a gamepad.
- **Pause:** the game pauses while the map is open.
- **Fog:** the map starts empty. Each place appears the first time Rey enters it, and what he has explored is saved with the game.
- **Shows:** the places Rey has visited, the routes between them, Rey's position, the save point, and a marker for where to go next.
- **Secret room:** hidden until Rey finds it, then shown only as a door icon.
- **Look:** like Ori's map: winding, painted passages on black, with thin glowing outlines. Each place has its own colors, soft light, and dark rock islands inside. Ability names are in pink.

## 11. Demo map

A *room* in this doc is any place the player moves through, indoors or outdoors, like a stretch of forest in Ori. The map is [maps/demo_map.svg](maps/demo_map.svg), drawn the way the map screen will look once everything is explored.

The West Village area has 12 rooms, the most the demo scope allows (approved on 2026-11-21). The village itself is split into rooms like Ori's areas:

| # | Place | Purpose | What happens |
| --- | --- | --- | --- |
| 1 | Rey's Home | Start | Rey's hut by the river (the start), his garden, the jetty and the old boat he was found in. Leads east into the village |
| 2 | Village Lane | Story | Houses, the 4 villagers, and the big tree to climb with a lore tablet on top |
| 3 | Village Square | Story, rest, boss | The main house with its locked trapdoor, the save point, the watchtower (the Treetop Path drops in here) and the windmill in the background. During the attack it burns and fills with soldiers, and Rey fights Kobo in front of the main house |
| 4 | Storage Cellar | Ending | The underground storage under the main house (the old "Hidden room"), opened with Kobo's key. Map piece 1, then the demo ends |
| 5 | Farmlands | Story, combat | A farmer asks Rey to deal with the bugs. The first easy bugs |
| 6 | Elderwood Edge | Combat | A little forest. More bugs. Teaches the combo and the roll |
| 7 | Deep Elderwood | Platforming, combat | Flying bugs, and the foot of a cliff Rey can't climb yet (the locked path, seen early) |
| 8 | Bug Nest | Combat | A small arena under the forest. Clearing it finishes the quest |
| 9 | Old Shrine | Ability | The deepest place. Rey gets the wall jump here |
| 10 | The Cliff | Shortcut | Rey wall-jumps up from the Deep Elderwood |
| 11 | Treetop Path | Shortcut, story | Runs back west high above the forest and drops into the village. From up here Rey sees the smoke: the village is under attack |
| 12 | Secret room | Secret | Off the side of the cliff, reachable only with the wall jump. Holds the hidden upgrade |

**Main route:** 1 → 2 → 3 → 5 → 6 → 7 → 8 → 9 → back to 7 → 10 → 11 → 3 (under attack, Kobo) → 4.

The rooms are redone in the new look one at a time, each after the last is approved. Rey's Home, Village Lane, Village Square, Farmlands and Elderwood Edge are built (rooms 1 to 3, 5 and 6), and the grid files keep their old numbers.

## 12. Level layout

Every place is designed with organic shapes (hills, root arches, caves, branches), painted as a first pixel-art concept, and then turned into a tile grid. The HD art of every place is now rendered in Blender from its grid ([visual_plan.md](visual_plan.md), section 13):

- [maps/concepts/](maps/concepts/): the concepts. `NN_place_view.png` is what the player sees, `NN_place_full.png` is the whole place at its real size, and `world_painted.png` shows every place together.
- [maps/demo_layout.svg](maps/demo_layout.svg): the first ten grids fitted together where they sat in the world. It is older than the split of the West Village, so it doesn't show rooms 1 to 3, 5 and 6 as they are now.
- [maps/rooms/](maps/rooms/): one grid per place, plus `world.json` (positions and exits), which the Godot builder reads.

### Look of each place

| Place | Mood |
| --- | --- |
| Rey's Home | Teal dusk: blue-green haze, a weeping willow over the river, Rey's tall hut with warm windows, the climbing tree with its rope swing, the village and its windmill in the fog |
| Village Lane | Teal dusk, a little later: cottages with warm windows, lanterns, washing on a line, the twisted tree with its lookout, the village in the mist |
| Village Square | Teal dusk, darker: the crystal's cyan glow, the hall's fire, lanterns on a rope, the windmill turning in the mist |
| Farmlands | Teal dusk with gold in the wheat and hay: a barn, a scarecrow, a pond, an apple tree, the windmill in the mist |
| Elderwood Edge | Blue-green dusk under great trees: vines, glowing orange mushrooms, far waterfalls |
| Deep Elderwood | Pink-violet mist, layered firs, glowing fungi |
| Bug Nest | Dark purple root cave with glowing pink eggs |
| Old Shrine | Indigo ruins, cyan runes, a beam of light on the pit |
| The Cliff | Cold blue rock and glowing crystals |
| Treetop Path | Sunset over the canopy, smoke rising from the village |
| Secret room | Emerald grotto full of crystals |
| Storage Cellar | Warm stone cellar lit by a lantern |

### Design rules

The movement spec (phase 06) isn't written yet, so the layout assumes the following. If the spec changes them, the layouts get adjusted.

- A design tile is 16 units in the grids and 48 px in the game, and one screen is 40 x 22.5 tiles (1920 x 1080 px).
- Rey is 2 x 3 tiles, and every passage is at least 4 tiles tall.
- Rey jumps up to 4 tiles high and across gaps of up to 6 tiles (the temporary box player jumps 4.5 tiles).
- The wall jump lets Rey climb a single wall.
- Thin platforms can be jumped up through from below.
- Hills and curves become slope tiles, so Rey can walk up them.
- A short fade plays when Rey moves from one place to the next.

### Defaults used

These were suggested earlier and are open to change:

- Rey's hut stands in its own room, the main house is an open cutaway you walk through, and only the storage cellar under it is a separate place.
- During the attack the village comes back on fire, full of soldiers, and a fire wall blocks the way east.
- The quest is to destroy the bug nest.
- Bugs (walker and flyer) live in the forest, and soldiers (walker and ranged) attack the village.
- Thorns hurt and send Rey back to the last safe ground.
- There are five lore tablet spots. Task 38 picks 2 or 3 of them.

### Places

| # | Place | Size in tiles | Screens | Connects to | What's there |
| --- | --- | --- | --- | --- | --- |
| 1 | Rey's Home | 60 x 23 | 1.5 x 1 | Village Lane (east) | Rey's start, the river with a jetty and the old boat, his hut, his garden, a swing, fungi and two branches to climb on the big tree, and the way east under a rock overhang. Its jetty, boat and tree platforms are ledges from its painting ([visual_plan.md](visual_plan.md), section 15) |
| 2 | Village Lane | 60 x 23 | 1.5 x 1 | Rey's Home (west), Village Square (east) | The 4 villagers, three houses, a well, and the big tree to climb with a lore tablet on its lookout. Its platforms are ledges from its painting |
| 3 | Village Square | 60 x 23 | 1.5 x 1 | Village Lane, Farmlands, Treetop Path (a drop onto the watchtower), Hidden room (trapdoor) | The save crystal, the main house with a locked trapdoor, the watchtower. During the attack: 3 soldiers, 2 archers on the roof and balcony, the fire wall, and Kobo in front of the main house. Its platforms are ledges from its painting |
| 5 | Farmlands | 60 x 23 | 1.5 x 1 | Village Square, Elderwood Edge | The farmer by his barn, a hayloft, wheat with a scarecrow, a pond with a jetty, an apple tree to climb, 3 walker bugs. Its platforms are ledges from its painting |
| 6 | Elderwood Edge | 60 x 34 | 1.5 x 1.5 | Farmlands, Deep Elderwood | The path steps down to the east: a hollow log, a thorn pit with a log bridge, a huge tree to climb with a lore tablet near its top, a clearing, 3 walker bugs and 1 flyer. Its platforms are ledges from its painting |
| 7 | Deep Elderwood | 120 x 46 | 3 x 2 | Elderwood Edge, The Cliff (needs the wall jump), Bug Nest (hole in the floor) | The foot of the cliff, root mounds, branches climbing east to a lore tablet, 3 walker bugs and 3 flyers |
| 8 | Bug Nest | 80 x 34 | 2 x 1.5 | Deep Elderwood (a drop: no way back up without the wall jump), Old Shrine | Root cave arena, the nest, an egg pit, 3 walker bugs and 2 flyers |
| 9 | Old Shrine | 80 x 34 | 2 x 1.5 | Bug Nest | Quiet ruins with a lore tablet. Rey drops into a pit, takes the wall jump, and climbs out |
| 10 | The Cliff | 40 x 46 | 1 x 2 | Deep Elderwood, Treetop Path, Secret room | A wall-jump climb with small ledges to rest on, and a breakable wall halfway up |
| 11 | Treetop Path | 200 x 34 | 5 x 1.5 | The Cliff, Village Square (a drop into the watchtower) | A branch run west over brambles, a trunk to wall-jump over, the lookout, 3 flyers and 1 walker bug |
| 12 | Secret room | 40 x 23 | 1 x 1 | The Cliff | The hidden upgrade |
| 4 | Storage Cellar (Hidden room) | 40 x 23 | 1 x 1 | Village Square | Map piece 1 and a lore tablet. The demo ends here |

In total that's about 32 screens of space.

### Tile legend for the grids

| Tile | Meaning | Tile | Meaning |
| --- | --- | --- | --- |
| `#` | Solid ground or wall | `R` | Rey's start (where his feet are) |
| `.` | Open space | `S` | Save point |
| `=` | Thin platform | `N` | Villager |
| `^` | Thorns or brambles | `F` | Farmer |
| `~` | Shallow water (look only) | `E` | Walker bug |
| `D` | Locked trapdoor (Kobo's key) | `V` | Flyer bug |
| `X` | Breakable wall (secret) | `s` | Walker soldier (attack only) |
| `f` | Fire wall (attack only) | `g` | Ranged soldier (attack only) |
| `K` | Kobo | `B` | Bug nest |
| `W` | Wall jump | `U` | Upgrade |
| `M` | Map piece | `L` | Lore tablet spot |
| `O` | Lookout | `P` | Needs the wall jump |
| `/` | Steep slope rising to the right | `\` | Steep slope rising to the left |
| `a` | Gentle slope rising to the right, low half | `b` | Gentle slope rising to the right, high half |
| `c` | Gentle slope rising to the left, high half | `d` | Gentle slope rising to the left, low half |

### In Godot

The level editor is Godot's built-in **TileMapLayer**, with no plugins. `scripts/tools/room_builder.gd` builds the places from the grids:

- `scenes/rooms/<place>.tscn`: one scene per place, with these nodes:
  - `Art`: the painted layers from `assets/art/<place>/` (rendered by `blender/build_places.py`), one `Parallax2D` per layer. Places without art show the pixel concept instead (`TempConceptReference`)
  - `Terrain`: the gray-box tiles. Hidden under the painted layers but still colliding
  - `Markers`: start, villagers, enemies, pickups
  - `AttackOnly`: the soldiers, Kobo and the fire wall, hidden until the attack
  - `Exits`: an area at each opening, with the place it leads to and where Rey arrives
- `scenes/rooms/demo_world.tscn`: every place fitted together. Open it and press F6 to see the whole map.
- `scenes/tools/map_explorer.tscn`: a development tool for flying a camera through the map at the player's view size (1920 x 1080). Like the game camera, the view stops at the edges of the place you're in, and a ghost shows Rey's size. It shows the painted layers with glow, and the backgrounds of the place you're in. Open it and press F6. Controls:
  - **Move:** WASD or the arrow keys. Hold Shift to go faster.
  - **Places:** E for the next place, Q for the previous one.
  - **Whole map:** Space switches to it and back.
  - **Collision tiles:** J shows or hides them.
  - **Only the map:** K hides or shows the text and the ghost.
  - **Zoom:** the mouse wheel.
  - **Quit:** Esc.
- `scenes/main.tscn`: the entry scene (F5). For now it starts in Rey's Home with a temporary box player: A and D or the arrow keys run, Space jumps (hold it to jump higher). Walking into an exit fades to the room it leads to.
- The moving parts of a room's art (swaying plants, lights, smoke, water, animals) come from the extras in its `layers.json`, added by `scripts/tools/room_life_builder.gd` ([visual_plan.md](visual_plan.md), section 14).
- `assets/tiles/graybox_tileset.tres`: the gray-box tiles. Ground and slopes collide on physics layer 1 and thorns on layer 2. The exits watch layer 3, which is for the player.

After changing a grid, rebuild from the project folder:

```bash
godot --headless --path . --import
godot --headless --path . --script res://scripts/tools/room_builder.gd
```
