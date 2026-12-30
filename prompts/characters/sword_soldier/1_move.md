# Sword soldier: Idle, walk, alert and charge

Sword soldier, the village's walker enemy, a foot soldier of Kobo's army.

- **What it is:** His look and 8 moving poses. Made: `blender/characters/soldier_move.png`.
- **Attach:** Optional: `kobo_move.png`, for the army's colours.
- **Save as:** `art_sources/characters/soldiers/soldier_move.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the sword) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky chest and shoulders, thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a slim young man. A rounded dark iron helmet (#2E3138) with a wide brim that hides the whole face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson with a dented dark iron breastplate over it. A short tattered dark crimson tabard (#8E1F2A) from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves, a plain leather belt, brown leather boots. In his right hand a plain short iron sword with a simple cross guard. On his left arm a small round wooden shield with an iron rim and a dark iron boss.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing guard, sword held low and forward, shield at his side); walk step 1 (right foot forward); walk step 2 (feet passing, body at its highest); walk step 3 (left foot forward).
Row 2: walk step 4 (feet passing on the other side); alert (spotting the player: head snapping forward, body jolting back a little, sword raised, the red eyes flaring brighter); charge run 1 (leaning far forward, sword held out ahead, left foot pushing off, tabard flying back); charge run 2 (the same charge, right foot pushing off).

The soldier looks exactly the same in every pose: same helmet, same armour, same colours, same emblem, same sword and shield. The sword is in his right hand and the shield on his left arm in every pose. A steady, disciplined march; a fast, aggressive charge. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
