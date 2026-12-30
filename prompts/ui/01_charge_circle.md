# HUD 1 of 2: the charge circle

The circle at the top left of the screen. It fills with the Blue Dagger's light each time Rey hits an enemy, and empties as he heals.

- **What it is:** The circle in 3 drawings: empty, the light that fills it, and full. Make this one first: it sets the look of the whole HUD.
- **Attach:** `art_sources/characters/Rey/Movement poses.png` (for the game's style and the Blue Dagger's colours).
- **Save as:** `UI/01_charge_circle.png`.
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

How the game uses it: it shows the empty circle, then puts the light (drawing 2) in its window, cut off at the charge's level, so the light rises with each hit. When the charge is full it shows drawing 3. The game draws the lines that mark each heal itself, so the picture has none.

## Prompt

```text
Use the attached image only for the game's art style and colours: its dark ink outline, its flat colours and the cyan glow of the hero's dagger. Do not draw the character. HUD art for a 2D side-scrolling action game: the round vessel that holds the power of the hero's dagger, 3 frames side by side in one single row, read left to right, evenly spaced. Each frame is centred in its own cell, which is a third of the picture's width and its full height, with a clear gap of empty background all around it: no part of one frame reaches into another cell. Draw it big: as big as the picture allows, so that the vessel just fits inside its cell. Frames 1 and 3 are exactly the same size, and all three are centred at the same height.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline (#1B2029) of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin pale rim light. A strong, simple shape that reads instantly even when it is small: polished and shiny, but with no tiny details. Crisp, clean edges. Not pixel art, not 3D, not realistic.

The vessel: a thick round frame of dark blackened iron (#2A303B) with a thin pale line along its outer edge, a thin ring of worn brass (#C9A25A) along its inner edge, and four small brass rivets at its top, bottom, left and right. Two small curled iron leaves grow out of the frame at its lower left and lower right. Inside the frame is a perfectly round window.

1. Empty: the window is dark navy glass (#0F1B26), plain and even, with one faint pale curved reflection along its upper left edge.
2. The light on its own, with no frame: a perfectly round disk exactly the size of the window, filled with the dagger's glowing cyan light (#6FD3FF), paler and brighter towards its middle, with slow, soft swirls of near-white light inside it, and a thin dark ink outline around it.
3. Full: the vessel of frame 1, its window filled to the top with the light of frame 2, and the frame's pale edges and rivets tinted cyan by it.

The frame is identical in frames 1 and 3: the same shape, size, leaves and rivets, in the same place in its cell. No glow, halo, light rays or sparkles outside the shapes: every shape ends at its dark ink outline, which meets the grey background directly (the game adds the glow). No white outline or sticker border. No lines, marks, notches, numbers or symbols in the window. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. No scenery, no shadows, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There is 1 row of 3, each drawing inside its own third with background all round it.
- Drawings 1 and 3 have the same frame: flick between them, and only the window (and the cyan tint) changes. If the frame's shape or leaves move, the circle will jump when it fills up, so make it again.
- Drawing 2 is a plain round disk of light, with no frame round it.
- Nothing glows or sparkles out onto the grey background, and there is no white outline.
- The window has no lines, marks or symbols: the game draws its own heal lines.
- Zoom out until it is small, about its size in the game: it should still read at once as a round frame full of light.
