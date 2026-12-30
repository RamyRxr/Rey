# Crossbow soldier: Shoot, reload, hurt, death and the bolt

Crossbow soldier, the village's ranged enemy.

- **What it is:** The shot, the reload (his opening), hurt and death, and his bolt alone in the last cell. Made: `blender/characters/crossbow_fight.png`.
- **Attach:** `crossbow_move.png`.
- **Save as:** `art_sources/characters/crossbow/crossbow_fight.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same crossbowman, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 7 times, plus his crossbow bolt alone in the last cell, in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the crossbow) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large hooded head, about 4 heads tall in total, a lean narrow body, thin arms and long thin legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a lightly armoured crossbowman of an invading army, about as tall as a slim young man and thinner than the other soldiers. A deep dark crimson hood (#8E1F2A) over a small dark iron skullcap (#2E3138), the face hidden in shadow except for two small glowing red eyes (#FF3B30). A grey cloth mask over the lower face. A dark brown leather jerkin, and over it a short tattered dark crimson tabard from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A quiver of red-tipped bolts on his back, brown leather gloves, a plain leather belt, tall brown leather boots. He holds a heavy wooden crossbow with a dark iron bow, a taut string and a foot stirrup at its front tip.

The 8 cells, left to right, top to bottom:
Row 1: shooting (the recoil: crossbow kicking up, body rocked back, the string slack, no bolt on the crossbow, a small puff of dust in front of it); reloading 1 (crossbow tip on the ground in front of him, one foot in its stirrup, bent over, pulling the string back with both hands: an opening); reloading 2 (standing up, setting a new red-tipped bolt on the crossbow); hurt (knocked back, head thrown back, arms flung out).
Row 2: stagger (stumbling backwards, nearly falling); falling (collapsing backwards, the crossbow slipping from his hands); dead (lying flat on his back on the ground, crossbow beside him, the red eyes dark); the crossbow bolt alone, large and horizontal, pointing right: a dark wooden shaft, dark grey fletching at the back, and a sharp iron head with a glowing red tip (#FF3B30).

The crossbowman looks exactly the same in every pose: same hood, same mask, same clothes, same colours, same emblem, same crossbow. The crossbow is in his hands in every pose until he falls. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
