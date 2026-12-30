# Sword soldier: Slash, block, hurt and death

Sword soldier, the village's walker enemy, a foot soldier of Kobo's army.

- **What it is:** His slash with its wind-up, the shield block, hurt and death. Made: `blender/characters/soldier_fight.png`.
- **Attach:** `soldier_move.png`.
- **Save as:** `art_sources/characters/soldiers/soldier_fight.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same soldier, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the sword) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky chest and shoulders, thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a slim young man. A rounded dark iron helmet (#2E3138) with a wide brim that hides the whole face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson with a dented dark iron breastplate over it. A short tattered dark crimson tabard (#8E1F2A) from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves, a plain leather belt, brown leather boots. In his right hand a plain short iron sword with a simple cross guard. On his left arm a small round wooden shield with an iron rim and a dark iron boss.

The 8 poses, left to right, top to bottom:
Row 1: slash wind-up (sword raised high behind his head, body leaning back, weight on the back foot, red eyes flaring: a clear warning pose); slash (a big downward diagonal swing, sword ending low in front of him, body lunging forward, a thin dark motion arc behind the blade); recovering (sword low near the ground, bent over, off balance: an opening); shield block (crouched behind the shield raised in front of his chest, sword drawn back).
Row 2: hurt (knocked back, helmet tipped up, arms flung out); stagger (stumbling backwards, nearly falling); falling (collapsing backwards, the sword slipping from his hand); dead (lying flat on his back on the ground, sword and shield beside him, the red eyes dark).

The soldier looks exactly the same in every pose: same helmet, same armour, same colours, same emblem, same sword and shield. The sword is in his right hand and the shield on his left arm in every pose until he falls. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
