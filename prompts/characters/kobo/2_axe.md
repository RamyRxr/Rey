# Kobo: Axe attacks

Kobo, the boss, commander of the army attacking the West Village.

- **What it is:** The overhead smash, the sweep and the leap, each with its wind-up. Made: `blender/characters/kobo_axe.png`.
- **Attach:** `kobo_move.png`.
- **Save as:** `art_sources/characters/Kobo/kobo_axe.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Kobo, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: overhead wind-up (axe raised high above his head with both hands, body arched back, red cracks blazing: a clear warning pose); overhead smash (axe slammed down into the ground in front of him, body bent forward, a burst of dust and small rocks at the blade); sweep wind-up (axe pulled far back behind him at waist height, body twisted away); sweep (a wide horizontal swing, axe fully extended in front of him at waist height, a dark motion arc behind the blade).
Row 2: leap crouch (knees deeply bent, axe raised, about to jump: a warning pose); leaping up (rising high, legs tucked, axe raised over his head); falling slam (coming straight down, axe pointed down below him); landing impact (crouched low, axe buried in the ground, a ring of dust and cracks around it).

Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
