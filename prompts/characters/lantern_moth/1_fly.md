# Lantern moth: Hover, fly, notice and rise

Lantern moth, the Elderwood's flyer.

- **What it is:** Its look and 8 flying poses. Made: `blender/characters/moth_fly.png`.
- **Attach:** Nothing: this is the first sheet.
- **Save as:** `art_sources/characters/moth_fly/moth_fly.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Creature pose sheet for a 2D side-scrolling action game enemy. One single original flying creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, strict side view facing right, its body drawn at the same height in the middle of every cell. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a wing tip or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a lantern moth, a forest insect about as big as a young man's upper body. A round, fuzzy dark teal body (#1E4A4F) with a large, round glowing pale-teal abdomen (#8FF0E0) that lights up like a lantern. A small head with two big round black eyes, each with a single white highlight. Two long curled feathery antennae. A short curved dark stinger under the tip of the abdomen. Two pairs of large, slightly ragged, translucent wings, dark slate blue with pale teal veins and a soft glow along their edges. Six thin dark legs tucked under the body. Eerie but a little cute.

The 8 poses, left to right, top to bottom:
Row 1: hovering, wings fully up; hovering, wings halfway down; hovering, wings fully down; hovering, wings halfway up.
Row 2: flying forward, wings up (body tilted forward, wings swept back); flying forward, wings down (the same tilt); noticing the player (body upright and still, antennae straight up and forward, eyes wide, abdomen glowing much brighter); rising (body tilted up, wings beating hard and blurred, legs dangling, climbing back into the air).

The moth looks exactly the same in every pose: same body, same colours, same glow, same wings and antennae. Light, floating, fluttering movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows, no text, no labels, no numbers, no border.
```
