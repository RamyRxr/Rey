# Prompts

Every prompt for the game's art: the characters' pose sheets, the HUD, the things Rey picks up and the rooms' paintings, ready to paste into an image tool (ChatGPT, Gemini, Flux, Midjourney and similar). The game cuts each picture into moving pieces: characters into frames played one by one (`docs/visual_plan.md`, section 11.4), the HUD into its icons, rooms into layers that sway and move (section 15). So a picture has to follow its prompt closely: the layout, the plain background, and the poses each kept in their own cell.

The style is our own: hand-drawn dark fairytale art with bold ink outlines and flat shapes, at a blue-green dusk. No prompt names another game, and every character and place is original.

## How to use them

1. Open the file, attach what its **Attach** line says (that keeps the style the same from picture to picture), and paste the prompt.
2. Make several and keep the best. If one part is wrong, ask the tool to fix only that part ("make the floor flat, keep everything else the same").
3. Go through the file's **Before you keep it, check** list.
4. Save it where the file says (characters in `art_sources/characters/<name>/`, the HUD and the pickups in `art_sources/hud/`, rooms in `art_sources/rooms/` as `room-<number>.png`). It is then cut and built into the game: characters as in `docs/visual_plan.md`, section 11.4, rooms as in section 15.

Use the biggest size your tool makes: a small picture looks soft once it fills the screen. Check that your tool's terms allow commercial use.

## Characters (`characters/`)

| Character | Files | In the game |
| --- | --- | --- |
| Rey, the hero | `rey/1_move.md`, `rey/2_combat.md` | Made |
| Rey, all his moves | `rey/8_all_moves.md` (64 frames on one sheet) | Made, then replaced by the big poses below on 2026-12-06 |
| Rey's single moves | `rey/3_run.md` (8-frame run), `rey/4_idle.md` (4-frame idle), `rey/5_jump.md` (8-frame jump), `rey/6_strikes.md` (the three strikes, 4 frames each), `rey/7_up_down.md` (the up and down strikes, 4 frames each) | **Not made**, and no longer needed: the big poses below replace them |
| Rey, big poses | `rey/big/01_idle_heal.md` to `rey/big/11_strike_3.md`: all his moves in 11 pictures of 4 or 8 poses | Made (2026-12-06, in `art_sources/characters/Rey/new design/`): all his animations come from them. See below |
| Rey, from behind and a smoother idle | `rey/big/12_climb_back.md` (climbing the ladder and the well's chain, seen from behind), `rey/big/13_idle_1.md` and `rey/big/14_idle_2.md` (his idle in 16 drawings, not 4) | **Made** (2026-12-07): `art_sources/characters/Rey/new design/12_climb_back.png`, `13_idle_1.png` and `14_idle_2.png`, in the game. See below |
| Kobo, the boss | `kobo/1_move.md`, `kobo/2_axe.md`, `kobo/3_hook.md` | Made. The 8-frame walk, `kobo/4_walk.md`: **not made**, and no longer needed: the big poses below replace it |
| Kobo, big poses | `kobo/big/01_idle.md` to `kobo/big/12_death.md`: all his moves in 12 pictures of 2 or 3 poses | **Not made yet**: bigger and smoother than his first sheets. See below |
| Sword soldier | `sword_soldier/1_move.md`, `sword_soldier/2_fight.md` | Made. The 8-frame walk, `sword_soldier/3_walk.md`: **not made yet** |
| Crossbow soldier | `crossbow_soldier/1_move.md`, `crossbow_soldier/2_fight.md` | Made. The 8-frame walk, `crossbow_soldier/3_walk.md`: **not made yet** |
| Lantern moth | `lantern_moth/1_fly.md`, `lantern_moth/2_fight.md` | Made |
| Walker bug | `walker_bug/1_move.md`, `walker_bug/2_fight.md` | Made |
| The four villagers | `villagers/1_villagers.md` | **Not made yet** |
| The farmer | `farmer/1_farmer.md` | **Not made yet** |

Each sheet is a grid of poses (8 per sheet for most, so each stays sharp), every pose in its own cell, on a plain pale grey background, which the cutter removes. Make a character's first sheet first, then attach it to the next one, so the character stays the same.

Rey's full sheet and the single-move sheets show each move in order, every frame a small step from the last, so it plays smoothly in the game. They replace that move's few poses on the first sheets. To remake a move the full sheet got wrong, use that move's own sheet. For the others' 8-frame walks, make one first and check how it comes out before making the rest: if a tool can't keep a character the same across 8 frames, the other sheets will have the same problem. These files end with a short **Before you keep it, check** list; the full sheet's also says what came out and what the game does about it.

### Rey's big poses (`characters/rey/big/`)

On the 64-frame sheet each pose is only 100 to 130 px tall, so in the game Rey is enlarged and looks blurry. The big poses draw him about 350 to 450 px tall, which stays sharp even on a 4K screen. That size sets how many poses fit in one 1536 x 1024 picture:

- **8 poses, in 2 rows of 4:** the idle and heal, the run, the jump, the ladder and wall, and the up strike with getting hit.
- **4 poses, in 2 rows of 2:** the moves that need room to the side: the down strike, death, the dash and the three strikes.

How to make them:

1. Make `01_idle_heal.md` first and save it in `art_sources/characters/Rey/big/`. It gets cut and tried in the game, to check his look and size, before you make the rest.
2. Attach the finished `01_idle_heal.png` to the other ten (each file's **Attach** line says so), so Rey looks the same in all 11. Making them one after another in the same ChatGPT chat helps too.
3. Keep clear background between the poses. Where a slash, a glow or the cloak crosses into the next pose, the cutter can't split the picture.

Each file fixes what the 64-frame sheet got wrong: the idle only moves the cloak and hair, strike 2 hits in front of him, the down strike happens in the air, getting hit is a real flinch, the dagger stays in his hand, and there is no white outline round him.

Three more came on 2026-12-07, saved with the others in `art_sources/characters/Rey/new design/`:
- `12_climb_back.md`: his climb seen from behind, on the storage cellar's ladder and on the chain of the secret room's well. It replaces the side-view climb in `04_climb_wall.png`.
- `13_idle_1.md` and `14_idle_2.md`: his idle in 16 drawings instead of 4, so the cloak and hair move smoothly. Make the first, then attach it to the second: together they play as one loop, so they must match.

### Kobo's big poses (`characters/kobo/big/`)

Kobo is about twice Rey's size in the game, so his poses are drawn bigger too: about 550 to 750 px tall, against 450 on his first sheets. At that size only one row of him fits in a 1536 x 1024 picture:

- **3 poses in a row:** where he is narrow: the idle, the walk, the leap, and getting hit with the roar and the hook's wind-up.
- **2 poses in a row:** where he needs room to the side: the charge, the smash, the sweep, the landing, the hook's throw and pull, and his death.

How to make them:

1. Make `01_idle.md` first and save it in `art_sources/characters/Kobo/big/`. It gets cut and tried in the game, to check his look and size, before you make the rest.
2. Attach the finished `01_idle.png` to the other eleven (each file's **Attach** line says so), so Kobo looks the same in all 12. The walk and the charge each take two pictures: attach the first half when you make the second.
3. Keep clear background between the poses. Where the axe, the hook's chain or the tabard crosses into the next pose, the cutter can't split the picture.

His moves stay the ones the game plays today, with smoother loops: the idle has 3 drawings (2 today), the walk 6 (4 today) and the charge 4 (2 today). In the idle only the tabard, the key and the hook move. The drawings have no dust, rocks or ground cracks, which would hang frozen in the air while he holds a pose, and no white outline round him.

## The HUD (`ui/`)

| # | File | What it draws | In the game |
| --- | --- | --- | --- |
| 1 | `ui/01_charge_circle.md` | The circle that fills with the Blue Dagger's light as Rey hits and empties as he heals: empty, its light on its own, and full | Made: in the game since 2026-12-07 |
| 2 | `ui/02_health_daggers.md` | One unit of health (full, cracking, breaking, empty) and one throwing dagger (in his hand, thrown) | Made: in the game since 2026-12-07 |
| 3 | `ui/03_keys_map.md` | The map piece and the keys Rey has found, each on a round iron plate, for the top right of the screen, and the plate empty | **Made** (2026-12-07): saved as `art_sources/hud/collected_objects.png`, in the game (the empty plate is not used) |

The HUD's pictures are saved in `art_sources/hud/` (`01_charge_circle.png`, `02_health_daggers.png`, `collected_objects.png`), and `blender/build_hud.py` cuts them into the icons the HUD draws:

- The circle's light is cut off at the charge's level, so it rises with each hit.
- The lines that mark each heal stay drawn by the game, so the pictures leave them out.
- The game adds the glow, so nothing in the pictures glows out onto the background.
- The keys and the map piece appear at the top right as Rey picks them up.

## Pickups (`pickups/`)

| # | File | What it draws | In the game |
| --- | --- | --- | --- |
| 1 | `pickups/01_keys_map.md` | Kobo's key, the secret room key (at the top of the Village Lane's big tree), the first Heart key and the map piece, as they float in the rooms | **Made** (2026-12-07): saved as `art_sources/hud/Keys_design.png`, in the game |

Save it as `art_sources/hud/Keys_design.png`. The game makes each one float, bob and glow where Rey finds it, so the picture has none of that. Make it before the HUD's `ui/03_keys_map.md`, which draws the same four as small icons.

## Rooms (`art_sources/rooms/`)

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
