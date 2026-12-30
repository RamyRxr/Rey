# Rey: Blade of Chaos

A 2D metroidvania demo made with Godot 4.7. It has painted night rooms, fast dagger combat and a three-phase boss.

![The start screen: the title and the controls over Rey's home at night](docs/screenshots/start_screen.jpg)

Rey is eighteen. Six years ago a villager found him in a boat on the river. He had no memory, only a blue dagger and a key round his neck. Tonight the army of Kobo, a giant in armour, attacks the West Village to take that dagger. Rey fights through the village, beats Kobo and finds the secret room under his house.

> **Status: work in progress.** The first part of the demo can be played from start to end. It has ten rooms, four kinds of enemy, the fight with Kobo and the way to the secret room. The map screen, saving to disk and sound are not built yet (see [What's next](#whats-next)).

## Screenshots

| | |
|---|---|
| ![Rey's Home by the river at night](docs/screenshots/reys_home.jpg) | ![The Village Lane, with the secret key glowing at the top of the big tree](docs/screenshots/village_lane.jpg) |
| **Rey's Home**, where the game starts | **The Village Lane**: the secret key floats at the top of the big tree |
| ![The Main House Hall, lit by its fire and candles](docs/screenshots/main_house_hall.jpg) | ![Rey facing Kobo in front of the Main House](docs/screenshots/kobo_fight.jpg) |
| **The Main House Hall**, above the vault | **Kobo**, inside his wall of fire |
| ![Rey in the Village Square at night, beside the save crystal](docs/screenshots/village_square.jpg) | |
| **The Village Square**, with its save crystal | |

## Features

- **Ten hand-built rooms** make up a village at night. Rooms side by side join with no loading screen. Doors, a ladder, two trapdoors and a well chain link the others.
- **A painted 2.5D look.** Each room is one painting cut into layers. The layers slide at different speeds as the camera moves. The game draws at the screen's own resolution, with HDR glow.
- **Fast movement.** Rey can run, jump, double jump, dash through attacks, and climb ladders and chains. The wall jump is built but locked: it is the reward at the end of the demo.
- **Dagger combat.** Rey has a three-hit combo and can strike up or down. A down strike bounces him off enemies (a pogo). His parry throws attackers off balance. He can throw two daggers that fly out and come back.
- **Healing from a charge.** Each hit Rey lands fills a charge, which he can spend to heal. A save crystal heals him and marks where he comes back after dying.
- **Four enemies:**
  - a sword soldier who raises his shield;
  - a crossbow soldier;
  - a moss beetle that hides in its shell;
  - a lantern moth that dives at Rey.
- **Kobo, a boss with three phases.** He fights with an axe, a chained hook, a charge, and a leap that sends out shockwaves.
- **Keys, locks and a secret room.** The HUD is made of pictures: a charge vessel, five health gems, the two daggers, and the items Rey has found.
- **A start screen, a pause menu and an end screen**, for keyboard, gamepad and mouse. The controls they list are read from the game's own settings.
- **47 automated tests** play the real game with no window and check what happens.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Move | A / D or ← / → | Left stick or D-pad |
| Look up or down, climb | W / S or ↑ / ↓ | Left stick or D-pad |
| Drop through a thin platform | S or ↓ | Down |
| Jump (press again in the air to double jump) | Space | A |
| Attack (hold up to strike up, or down in the air to strike down) | J | X |
| Parry | I | Left trigger |
| Throw the daggers (press again to call them back) | K | Y |
| Dash | L or Shift | B or right trigger |
| Heal (hold while standing still) | Q | Left shoulder |
| Go through a door (down on the Square's trapdoor) | W / ↑, or E | Up, or right shoulder |
| Pause | Esc | Start |
| In a menu: pick, then choose | W / S or ↑ / ↓, then Enter or Space (or the mouse) | Left stick or D-pad, then A |

The gamepad buttons use Xbox names (A is the bottom button). The game starts full screen. To quit, press Esc and choose **Quit**.

## Running the game

You need [Godot 4.7](https://godotengine.org/download) (the Standard build) and [Git LFS](https://git-lfs.com). The pictures are stored with Git LFS, so install it before you clone:

```bash
git lfs install
```

```bash
git clone https://github.com/RamyRxr/Rey.git
```

Open Godot, choose **Import**, pick `project.godot` in the `Rey` folder, and press **F5** to play. The first time, Godot needs a minute or two to import the pictures.

You can also start the game from a terminal in the project folder (if the `godot` program is on your PATH):

```bash
godot --path .
```

```bash
godot --path . --windowed
```

The wall jump is locked until the end of the demo. To try it now:

```bash
godot --path . -- --wall-jump
```

## Tests

Run all 47 game tests:

```bash
tests/run_tests.sh
```

Run only the tests whose name contains "kobo":

```bash
tests/run_tests.sh kobo
```

Also run the Python tests for the art tools (needs Blender 5.3):

```bash
tests/run_tests.sh --blender
```

Each test starts the real game with no window, puts Rey somewhere, presses buttons and checks what happens. For example, the tests check that:

- every ledge holds Rey;
- every one of Kobo's attacks can be dodged;
- the paintings join with no visible seam.

## Project layout

```
scenes/      the game's scenes and their scripts: player, enemies, boss, life (animals), rooms, ui, tools
scripts/     shared code: autoload (GameState), components (health, hits, pickups...), states (Rey's moves), tools (builders)
assets/      what the game loads: art (room layers, character frames, HUD), shaders, tiles
docs/        the design documents, the room grids and world map, screenshots
prompts/     the image prompts behind every picture in the game
blender/     Python tools that cut the character and HUD pictures into game frames, with their tests
tools/       room_cutting/: Python tools that cut each room's painting into layers
tests/       the automated tests and their runner
```

The source pictures (`art_sources/`) and the room-cutting work folders stay on the computer that made them. Only the finished art is in git.

## How it's made

```mermaid
flowchart LR
    P["Prompts<br/>prompts/"] --> I["AI image<br/>generator"]
    I --> S["Source pictures<br/>art_sources/"]
    S --> R["Room cutting<br/>tools/room_cutting/"]
    S --> C["Character and HUD cutting<br/>blender/"]
    R --> A["Game art<br/>assets/art/"]
    C --> A
    G["Room grids<br/>docs/maps/rooms/"] --> B["Room builder<br/>room_builder.gd"]
    A --> B
    B --> T["Room scenes<br/>scenes/rooms/"]
```

- **Design first.** `docs/GDD.md` holds the design and its numbers. `docs/story_bible.md` holds the world and the story.
- **Rooms are written as text.** Each room is a grid of characters in `docs/maps/rooms/`, such as `#` for ground, `=` for a thin platform and `R` for Rey's start. `world.json` places every room on one world map. A Godot script, `room_builder.gd`, turns the grids into scenes.
- **Pictures come from prompts.** Every painting, pose sheet and HUD piece was made with an AI image generator, from the prompts in `prompts/`. The title is the exception: a Python script draws it.
- **Paintings become layers.** SAM 3, an AI model that finds objects in a picture, runs on the computer itself. It and a set of Python tools cut each painting into three layers: the sky, the far forest and the room itself. The tools also paint in what those layers hid.
- **Pose sheets become frames.** Python tools cut each character's pose sheets into frames, all lined up on the feet. Godot plays the frames and adds springy motion between them.

The [full explanation](full_explanation.md) covers every system, tool and command in detail.

## Built with

- [Godot 4.7](https://godotengine.org) (Forward+ renderer, HDR 2D) and typed GDScript
- Python 3.13, run with Blender 5.3's built-in Python (it includes NumPy and OpenImageIO), for the art tools
- [SAM 3](https://github.com/facebookresearch/sam3), run on Apple silicon through [mlx_sam3](https://github.com/Deekshith-Dade/mlx_sam3), for cutting the paintings
- An AI image generator for the paintings, pose sheets and HUD (the prompts are in `prompts/`)
- Git LFS for the pictures

## What's next

- The map screen, and a settings screen
- Saving to disk (for now, progress is lost when the game closes), music and sound
- The Elderwood rooms, the Heart door and the high jump and wall jump that end the demo
- The villagers, the farmer and the lore tablet (their spots are marked)
- Wind, lights, smoke and animals in the night rooms (the shaders and builders for them are ready)

## License

This repository has no license file, so all rights are reserved.
