# Pickups 1: the keys and the map piece

The four things Rey picks up in the village, as they float in the rooms.

- **What it is:** 4 drawings in 2 rows of 2: Kobo's key, the secret room key, the first Heart key and the West Village's map piece. Make this one before `ui/03_keys_map.md`: the icons at the top right of the screen copy these four.
- **Attach:** `art_sources/rooms/room-9-night.png` (the secret room: its floating teal key and rolled map are the Heart key and the map piece to redraw), `art_sources/characters/Kobo/kobo_move.png` (Kobo: his iron, his red cracks and his emblem) and `art_sources/characters/Rey/new design/01_idle_heal.png` (the game's ink and colours).
- **Save as:** `art_sources/hud/Keys_design.png`, next to the HUD's pictures.
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

How the game uses it: each one floats where Rey finds it, bobbing slowly in its own glow, and he takes it by touching it. Its icon then appears at the top right of the screen.
- **Kobo's key** falls where Kobo dies (today a plain key drawn by code).
- **The secret room key** floats on the lookout at the top of the Village Lane's big tree, by the glowing tablet.
- **The Heart key and the map piece** float over the altar in the secret room (today they are painted into the room's picture).

The game adds the glow and the floating, so the picture has neither.

## Prompt

```text
Use the attached images for the game's art style, colours and designs: the first is a secret chamber from the game, with a glowing teal crystal key and a rolled-up map floating over its altar; the second is the game's boss, a huge armoured commander with glowing red cracks in his dark iron and an emblem on his tabard of a dagger pointing down inside a broken ring; the third is the game's hero. Do not draw the chamber or the characters. Game items for a 2D side-scrolling action game: four magical things the hero picks up, 4 frames in a neat grid of 2 rows and 2 columns, read left to right, top to bottom, evenly spaced. Each item is centred in its own cell, which is a quarter of the picture, with a clear gap of empty background all around it: no part of one item reaches into another cell. Draw them big: as big as the cells allow. The three keys stand upright, bow at the top and bit at the bottom, and are all the same height; the map lies level.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline (#1B2029) of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin pale rim light. Strong, simple shapes that read instantly even when they are small: polished and shiny, but with no tiny details. Crisp, clean edges. Not pixel art, not 3D, not realistic.

1. The boss's key, which he wore on the chain at his waist: a big, heavy, crude key of blackened iron (#2A2D33), dented and scratched. Its bow is the army's emblem: a broken iron ring with a dagger pointing down through its middle. Thin glowing red cracks (#FF3B30) run through the iron like embers under the metal, as in the boss's armour. Its bit is tinted dark red (#8E1F1F), with three blunt square teeth.
2. The secret room key, hidden for years at the top of an old tree: an old, slender key of tarnished silver (#B9C2C6) with a long shaft. Its bow is a ring of carved silver leaves around a small round moss-green stone (#7FCB6A) that glows softly from inside. A thin living vine with three small green leaves twines down its shaft. Its bit has fine, leaf-shaped teeth.
3. The first Heart key, which has lain in the secret chamber for ages: the chamber's floating key, redrawn: a slender key carved from clear teal crystal (#4FE3D0), glowing from inside, paler and brighter along its middle, its bow a four-lobed knot like a clover with a tiny bright white core, its shaft and bit cut with sharp, clean facets.
4. The village's map piece: the chamber's floating map, redrawn: an old parchment scroll (#E9DCC0), rolled up and lying level, tied round its middle with a red cord (#B23A2E) whose two ends hang down a little. One end is partly unrolled, showing a torn corner with faint brown ink lines of paths and tiny trees.

The four are clearly different from each other at a glance: black iron and red, silver and green, glowing teal crystal, cream parchment. None of them looks like a small plain brass key. No glow, halo, light rays or sparkles outside the shapes: every shape ends at its dark ink outline, which meets the grey background directly (the game adds the glow and makes them float). No white outline or sticker border. No shadows under them, no stands, no surfaces. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. No scenery, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There are 2 rows of 2, each item inside its own quarter with background all round it.
- The three keys stand upright and are the same height.
- Kobo's key looks like his (dark iron, red cracks, his emblem), and none of the keys looks like Rey's small brass key.
- The Heart key and the map look like the ones floating in the secret room's picture.
- Nothing glows or sparkles out onto the grey background, there is no white outline and no shadow under them.
- Zoom out until each is about a fingertip wide: the four are still easy to tell apart.

Kobo's own drawings show his key on the chain at his waist. When his big poses are made (`characters/kobo/big/`), attach this picture to them too, so the key on his belt matches this one.
