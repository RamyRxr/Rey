# Lantern moth: Swoop, sting, hurt and death

Lantern moth, the Elderwood's flyer.

- **What it is:** The swoop's wind-up, the dive and sting, hurt, stunned and death. Made: `blender/characters/moth_fight.png`.
- **Attach:** `moth_fly.png`.
- **Save as:** `art_sources/characters/moth_fly/moth_fight.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the creature: the same lantern moth, the same size, colours, outline and style, nothing changed. Creature pose sheet for a 2D side-scrolling action game enemy. One single original flying creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, strict side view facing right, its body drawn in the middle of every cell (the last pose lies at the bottom of its cell). Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a wing tip or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a lantern moth, a forest insect about as big as a young man's upper body. A round, fuzzy dark teal body (#1E4A4F) with a large, round glowing pale-teal abdomen (#8FF0E0) that lights up like a lantern. A small head with two big round black eyes, each with a single white highlight. Two long curled feathery antennae. A short curved dark stinger under the tip of the abdomen. Two pairs of large, slightly ragged, translucent wings, dark slate blue with pale teal veins and a soft glow along their edges. Six thin dark legs tucked under the body. Eerie but a little cute.

The 8 poses, left to right, top to bottom:
Row 1: swoop wind-up (pulled back and up, wings raised high and spread wide, abdomen curled forward under the body with the stinger pointing ahead, glowing at its brightest: a clear warning pose); swooping dive 1 (diving forward and down, wings half folded back); swooping dive 2 (a fast streak forward and down, wings folded tight along the body, antennae flat back); stinging (abdomen thrust forward, stinger out, legs spread wide).
Row 2: hurt (knocked back, wings crumpled, glow flickering dimmer); stunned (tilted on its side, wings uneven, eyes squeezed shut, glow dim); dying (falling, wings limp and drooping upwards, glow fading); dead (lying on its back at the bottom of the cell, legs curled up, wings flat, glow out).

The moth looks exactly the same in every pose: same body, same colours, same wings and antennae. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows, no text, no labels, no numbers, no border.
```
