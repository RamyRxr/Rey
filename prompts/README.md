# Prompts

Every prompt for the game's art: the characters' pose sheets and the rooms' paintings, ready to paste into an image tool (ChatGPT, Gemini, Flux, Midjourney and similar). The game cuts each picture into moving pieces: characters into frames played one by one (`docs/visual_plan.md`, section 11.4), rooms into layers that sway and move (section 15). So a picture has to follow its prompt closely: the layout, the plain background, and the poses each kept in their own cell.

The style is our own: hand-drawn dark fairytale art with bold ink outlines and flat shapes, at a blue-green dusk. No prompt names another game, and every character and place is original.

## How to use them

1. Open the file, attach what its **Attach** line says (that keeps the style the same from picture to picture), and paste the prompt.
2. Make several and keep the best. If one part is wrong, ask the tool to fix only that part ("make the floor flat, keep everything else the same").
3. Go through the file's **Before you keep it, check** list.
4. Save it where the file says (characters in `Characters/<name>/`, rooms in `rooms/` as `room-<number>.png`). It is then cut and built into the game: characters as in `docs/visual_plan.md`, section 11.4, rooms as in section 15.

Use the biggest size your tool makes: a small picture looks soft once it fills the screen. Check that your tool's terms allow commercial use.

## Characters (`characters/`)

| Character | Files | In the game |
| --- | --- | --- |
| Rey, the hero | `rey/1_move.md`, `rey/2_combat.md`, `rey/3_run.md` | Move and combat: made. The 8-frame run: **not made yet** |
| Kobo, the boss | `kobo/1_move.md`, `kobo/2_axe.md`, `kobo/3_hook.md` | Made |
| Sword soldier | `sword_soldier/1_move.md`, `sword_soldier/2_fight.md` | Made |
| Crossbow soldier | `crossbow_soldier/1_move.md`, `crossbow_soldier/2_fight.md` | Made |
| Lantern moth | `lantern_moth/1_fly.md`, `lantern_moth/2_fight.md` | Made |
| Walker bug | `walker_bug/1_move.md`, `walker_bug/2_fight.md` | Made |
| The four villagers | `villagers/1_villagers.md` | **Not made yet** |
| The farmer | `farmer/1_farmer.md` | **Not made yet** |

Each sheet is a grid of poses (8 per sheet for most, so each stays sharp), every pose in its own cell, on a plain pale grey background, which the cutter removes. Make a character's first sheet first, then attach it to the next one, so the character stays the same.

## Rooms (`rooms/`)

| # | Room | Size (tiles) | Picture | Status |
| --- | --- | --- | --- | --- |
| 1 | Rey's Home | 60 x 23 | 60:23 | Painted |
| 2 | Village Lane | 60 x 23 | 60:23 | Painted |
| 3 | Village Square | 60 x 23 | 60:23 | Painted |
| 4 | Farmlands | 60 x 23 | 60:23 | Painted |
| 5 | Elderwood Edge | 60 x 34 | 16:9 | Painted |
| 6 | Main House | 69 x 23 | 3:1 | Painted |
| 7 | Main House Hall | 46 x 23 | 2:1 | Painted (the prompt describes the painting as it is now) |
| 8 | Vault | 40 x 23 | 40:23 | Painted |
| 9 | Secret Room | 40 x 23 | 40:23 | Painted |
| 10 | Storage Cellar | 40 x 23 | 40:23 | Painted |
| 11 | Deep Elderwood | 60 x 34 | 16:9 | **Not painted yet**: a first plan |
| 12 | Elderwood Hollow | 60 x 34 | 16:9 | **Not painted yet**: a first plan |
| 13 | Bug Nest | 60 x 34 | 16:9 | **Not painted yet**: a first plan |
| 14 | Heart Gate | 40 x 34 | 20:17 | **Not painted yet**: a first plan |

Rooms 11 to 14 were taken off the map on 2026-11-28 until the gameplay is done (`docs/GDD.md`, section 11). Their layouts are first plans, to settle when each is built.

What every room prompt keeps, because the cutting depends on it:
- Places to stand are flat and level, with short vertical drops between them: no slopes or stairs on the path.
- Outdoors, things near the viewer have dark ink outlines, and the far background is soft mist with none: that is how the room is told from its background.
- Indoors, the back wall is soft and dark with no outlines, for the same reason.
- Things that hang (lanterns, vines, banners) are complete, with only plain background behind them, so they can swing.
- No people, animals or text in a room: characters are added by the game.
