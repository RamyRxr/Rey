# Kobo: Idle, walk and charge

Kobo, the boss, commander of the army attacking the West Village.

- **What it is:** Kobo's look and his 8 moving poses. He is twice Rey's height, so his poses come 8 to a sheet to stay sharp. Made: `blender/characters/kobo_move.png`.
- **Attach:** Nothing: this is the first sheet.
- **Save as:** `art_sources/characters/Kobo/kobo_move.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: idle (axe resting on his right shoulder, standing heavy and still); idle breathing in (shoulders and chest raised, red cracks a little brighter); heavy walk step 1 (left foot forward, body leaning into the step); heavy walk step 2 (feet passing, body at its highest).
Row 2: heavy walk step 3 (right foot forward); heavy walk step 4 (feet passing on the other side); charge run 1 (leaning far forward, axe held low behind him, left foot pushing off); charge run 2 (the same charge, right foot pushing off, tabard flying back).

Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose. Slow, heavy, powerful movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
