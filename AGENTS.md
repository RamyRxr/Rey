# Rey: Blade of Chaos — Project Rules

Rules for every AI agent working in this repo. Read this file fully before doing anything.

## Before any task
1. Read `docs/GDD.md` first. It is the source of truth for design and numbers. For story, lore and characters, read `docs/story_bible.md`.
2. Work in **batches of related tasks**, usually one phase of `docs/tasks.csv`. First ask every question the batch needs as one plain list, then do the tasks once the developer has answered.
3. Check `docs/tasks.csv` for each task's "Done when" condition, and stop when it is met. When the batch is done, mark its tasks Done in `docs/tasks.csv` and in the project to-do sheet.

## The game
- **Title:** Rey: Blade of Chaos. Godot project name: `Rey`.
- **Genre:** 2D metroidvania with an HD painted 2.5D look (layered, glowing, inspired by Ori). Movement and combat feel like Dead Cells (fast, fluid, punchy). Level structure is a metroidvania: hand-built interconnected rooms, ability-gated paths, backtracking. **Not a roguelite**: no procedural generation, no permadeath runs.
- **Demo scope (locked):** 1 level, 13 seamless rooms, 1 ability unlock at the very end (high jump and wall jump, from the first key in the Heart door) that opens the way north, 3 enemies (walker, flyer, ranged), 1 boss with 3 phases, save point, Blue Dagger healing with limited charges, HUD, main menu, map screen. Full details in `docs/GDD.md`. Do not add features outside this scope.

## Stack
- Godot 4.7 (Standard build), **Forward+** renderer (for HDR 2D and glow).
- **Typed GDScript only.** Every variable, parameter and return value has a type: `var speed: float = 120.0`, `func take_damage(amount: int) -> void:`. Use `:=` only when the type is obvious from the right side. No C#, no plugins unless agreed first.
- Base resolution 1920x1080, fullscreen, stretch mode `canvas_items` (2D drawn at the screen's own resolution, so art made bigger than 1080p stays sharp; 120 FPS measured at 2880x1620), aspect `keep`, texture filter Linear with mipmaps (art made at twice its size skips them where the screen shows it at 70% of its size or more: `scripts/components/sharpness.gd`), HDR 2D on. No pixel snapping.
- Level grids use 16-unit design tiles, built at 48 px in the game (x3). Rey's hitbox is 96x144 px.
- Art direction, palette, layers and the list of art assets: `docs/visual_plan.md`.
- Painted layers can be rendered with Blender 5.3 from the Python scripts in `blender/` (`docs/visual_plan.md`, section 13). They are typed Python with unit tests in `blender/tests/`.

## Folders
```
scenes/    player/ enemies/ rooms/ boss/ ui/ tools/   (.tscn files; scenes/main.tscn is the entry scene; tools/ = dev-only scenes like map_explorer.tscn)
scripts/   components/ states/ autoload/ tools/   (.gd files; tools/ = editor-time scripts like room_builder.gd)
assets/    sprites/ tiles/ audio/ fonts/ art/   (art/ = painted layers, e.g. the Blender renders)
blender/   Python scripts that build and render the painted layers in Blender (ignored by Godot via blender/.gdignore)
docs/      GDD.md, story_bible.md, tasks.csv, maps (ignored by Godot via docs/.gdignore)
prompts/   the image prompts for every character's pose sheets and every room's painting: characters/<name>/, rooms/ (ignored by Godot via prompts/.gdignore)
tests/     the game's tests: test_*.gd play the real game headless and check what happens; run_tests.sh runs them all
```
A script that belongs to one scene lives next to it with the same name (`scenes/player/player.tscn` + `scenes/player/player.gd`). Reusable scripts (components, states, autoloads) go in `scripts/`.

## Naming (Godot style guide)
| Thing | Style | Example |
|---|---|---|
| Files and folders | snake_case | `health_component.gd`, `walker_enemy.tscn` |
| `class_name`, node names | PascalCase | `class_name HealthComponent`, node `Hurtbox` |
| Functions, variables | snake_case | `func apply_knockback()`, `var is_rolling: bool` |
| Constants, enum values | UPPER_SNAKE_CASE | `const MAX_FALL_SPEED: float = 400.0` |
| Signals | past tense snake_case | `signal health_changed`, `signal died` |
| Booleans | `is_` / `has_` / `can_` prefix | `can_wall_jump` |
| Private members | leading underscore | `var _coyote_timer: float` |

No magic numbers: tunable values are `@export` vars or named constants.

## Architecture
- **Autoloads** (global singletons, in `scripts/autoload/`): `GameState` (abilities, upgrades, flags), `SaveManager` (save/load to `user://`), `AudioManager` (buses Master/Music/SFX), `SceneManager` (room loading and fades). Do not give an autoload a `class_name`.
- **Player** uses a state machine: Idle, Run, Jump, Fall, WallSlide, Dash, Attack, Hurt, Heal, Death, Climb. One script per state in `scripts/states/`.
- **Combat** uses reusable components in `scripts/components/`: HealthComponent, HitboxComponent, HurtboxComponent.
- Prefer signals over direct references between unrelated nodes. Prefer composition (child component nodes) over deep inheritance.

## Input actions (use these names, never raw keys)
`move_left`, `move_right`, `up`, `down`, `jump`, `attack`, `secondary`, `roll`, `interact`, `heal`, `pause`. Each one has keyboard and gamepad bindings in Project Settings > Input Map.

## Never do
- **Never edit `.import` or `.uid` files**, and never touch the `.godot/` folder. Godot generates them.
- Never edit `project.godot` by hand for things the editor UI or `ProjectSettings` can do.
- Never move or rename `res://` files outside the Godot editor (it breaks references) unless every reference is updated.
- Never commit build output, secrets or API keys.

## AI roles
- **Main coding agent:** core systems, architecture, hard bugs.
- **Gemini CLI:** whole-project reviews, planning and explanations.
- **OpenCode (free models):** boilerplate, UI and small scripts.

## Working style
- The developer is new to Godot: explain briefly what each change does and why.
- After a change, run the project (Godot MCP `run_project` + `get_debug_output`) and fix any errors before calling it done.
- Run the tests with `tests/run_tests.sh` (add `--blender` for the Blender scripts' tests too) and keep them all passing. A new feature or fixed bug gets a test in `tests/`: a `test_*.gd` that extends `tests/game_test.gd` (see its header).
- Git: commit before every AI session; one branch per feature, merged when it works. Conventional commits (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`).
