# HUD 2 of 2: health and the throwing daggers

Rey's health, in a row beside the charge circle, and his two throwing daggers under it.

- **What it is:** One unit of health in 4 drawings (full, cracking, breaking, empty) and one throwing dagger in 2 (in his hand, thrown). The game repeats them: 5 health units and 2 daggers.
- **Attach:** the finished `UI/01_charge_circle.png`, and `art_sources/characters/Rey/Movement poses.png` (for the Blue Dagger's shape).
- **Save as:** `UI/02_health_daggers.png`.
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

How the game uses it: a full unit for each point of health Rey has and an empty one for each he has lost. When he is hit, the unit he loses plays drawings 1 to 4: it cracks, breaks and is gone. A dagger in his hand is drawn glowing, and a thrown one as its empty shape until it comes back to him.

## Prompt

```text
Use the attached images for the game's art style, colours and design: the first is the game's round charge vessel, the second its hero with his glowing cyan dagger. Do not draw the vessel or the character. HUD icons for a 2D side-scrolling action game: the hero's health and his throwing dagger, 6 frames side by side in one single row, read left to right, evenly spaced. Each frame is centred in its own cell, which is a sixth of the picture's width and its full height, with a clear gap of empty background all around it: no part of one frame, not even a broken piece, reaches into another cell. Draw them big: as big as the picture allows, so that the widest frame just fits inside its cell. All six are centred at the same height.

Art style: hand-drawn dark fairytale game art, the same as the attached vessel, with the same dark iron and worn brass. Bold, clean, dark ink outline (#1B2029) of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin pale rim light. Strong, simple shapes that read instantly even when they are small: polished and shiny, but with no tiny details. Crisp, clean edges. Not pixel art, not 3D, not realistic.

The health gem: one unit of the hero's health, a pale gem set in a thin rim of the vessel's dark blackened iron (#2A303B), with a thin pale line along the rim's outer edge. Its shape: five-sided, pointed at the top, with straight sides and a flat bottom edge, a little taller than it is wide, like a small shield. The gem is smooth, polished pale cream (#F2EAD6), cut with a flat five-sided facet in its middle a shade lighter and bevelled sides around it a shade darker, with a soft warm glow from inside it and one small bright highlight at its upper left.

The throwing dagger: a small spirit copy of the hero's dagger in the second attached image, standing upright with its point up: the same short, slightly curved blade, small crossguard and wrapped grip, but all made of glowing cyan light (#6FD3FF), paler and brighter along the middle of the blade, with a dark ink outline. It is a little shorter than the health gem.

1. The health gem, full.
2. The gem cracking: three or four thin dark cracks running across it, its glow dimmer.
3. The gem breaking: split along those cracks into four or five pieces bursting a little out of the rim, their light fading, every piece still inside the cell.
4. The gem gone: the empty iron rim, with a dark hollow inside it (#1A2633).
5. The dagger, glowing.
6. The dagger gone: only its empty shape, a dark hollow (#1A2633) inside its dark ink outline, with a thin pale line just inside the outline, not glowing.

The iron rim is identical in frames 1 to 4, in the same place in its cell, and the dagger's shape is identical in frames 5 and 6. No glow, halo, light rays or sparkles outside the shapes: every shape ends at its dark ink outline, which meets the grey background directly (the game adds the glow). No white outline or sticker border. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. No scenery, no shadows, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There is 1 row of 6, each drawing inside its own sixth with background all round it, even the broken pieces.
- The iron rim is the same in the first four: flick between them, and only the gem changes.
- The dagger has the same shape in the last two, and looks like Rey's dagger.
- Nothing glows or sparkles out onto the grey background, and there is no white outline.
- Zoom out until the gem is about its size in the game: the full gem and the empty one are easy to tell apart, and so are the two daggers.
