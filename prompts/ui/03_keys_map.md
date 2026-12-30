# HUD 3: the keys and the map piece

What Rey has found, in a row at the top right of the screen.

- **What it is:** 5 drawings: a round iron plate with the map piece on it, then Kobo's key, the secret room key and the first Heart key, and the plate on its own (empty).
- **Before you make it:** make `pickups/01_keys_map.md` first. These icons are the same four things, drawn small.
- **Attach:** the finished `art_sources/hud/Keys_design.png` (the four things), and `art_sources/hud/01_charge_circle.png` and `art_sources/hud/02_health_daggers.png` (the HUD's iron and brass).
- **Save as:** `art_sources/hud/collected_objects.png`, next to the first two HUD pictures.
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

How the game uses it: when Rey picks one of them up, its plate appears at the top right of the screen with a short glow, in the order he found them. The empty plate is there in case the row should also show the places of things still to find.

## Prompt

```text
Use the attached images for the game's art style, colours and designs: the first shows the four things the hero picks up (a black iron key with glowing red cracks, a silver key with a green stone, a glowing teal crystal key and a rolled parchment map); the other two are the game's HUD (a round iron vessel, and its health gems and daggers). Do not draw the vessel, the gems or the daggers. HUD icons for a 2D side-scrolling action game: the things the hero has found, 5 frames side by side in one single row, read left to right, evenly spaced. Each frame is centred in its own cell, which is a fifth of the picture's width and its full height, with a clear gap of empty background all around it: no part of one frame reaches into another cell. Draw them big: as big as the picture allows, so that the plate just fits inside its cell. All five are the same size and centred at the same height.

Art style: hand-drawn dark fairytale game art, the same as the attached HUD, with the same dark iron and worn brass. Bold, clean, dark ink outline (#1B2029) of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin pale rim light. Strong, simple shapes that read instantly even when they are small: polished and shiny, but with no tiny details. Crisp, clean edges. Not pixel art, not 3D, not realistic.

The plate: a round plate of dark blackened iron (#2A303B) with a thin ring of worn brass (#C9A25A) around its edge and a thin pale line along its outer rim. Its middle is plain, even dark navy (#0F1B26). Each item lies on the middle of the plate, filling most of it, with its own dark ink outline:
1. The map piece: the rolled parchment map from the first attached picture, cream with its red cord, lying level across the plate.
2. The boss's key: the black iron key with glowing red cracks and the broken-ring emblem for its bow, tilted with its bow at the upper left.
3. The secret room key: the silver key with the glowing green stone in its bow and the vine round its shaft, tilted the same way.
4. The first Heart key: the glowing teal crystal key, tilted the same way.
5. The plate on its own, empty.

The plate is identical in all five frames: the same shape and size, in the same place in its cell; only the item on it changes. Each item is a simpler version of the same thing in the first attached picture: the same shape and colours, with fewer details. No glow, halo, light rays or sparkles outside the shapes: every shape ends at its dark ink outline, which meets the grey background directly (the game adds the glow). No white outline or sticker border. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. No scenery, no shadows, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There is 1 row of 5, each plate inside its own fifth with background all round it.
- The plate is the same in all five: flick between them, and only the item on it changes.
- The four items look like the ones in `art_sources/hud/Keys_design.png`.
- Nothing glows or sparkles out onto the grey background, and there is no white outline.
- Zoom out until a plate is about a fingernail wide, its size in the game: you can still tell the four apart.
