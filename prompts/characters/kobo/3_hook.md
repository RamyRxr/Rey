# Kobo: Hook, hurt and death

Kobo, the boss, commander of the army attacking the West Village.

- **What it is:** The roar, the chained hook, hurt, stunned and death. Made: `blender/characters/kobo_hook.png`.
- **Attach:** `kobo_move.png`.
- **Save as:** `art_sources/characters/Kobo/kobo_hook.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Kobo, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: roar (the phase change: arms spread wide, axe in his right hand, head thrown back, red cracks blazing all over his armour); hook wind-up (axe in his right hand, swinging the chained hook in a circle above his head with his left hand: a warning pose); hook throw (left arm thrown forward, the hook flying ahead on a short length of chain, about one arm long); hook pull (leaning back, yanking the short chain towards himself with his left hand).
Row 2: hurt stagger (rocked back, one hand to his helmet, axe low); stunned (down on one knee, leaning on the axe, panting, cracks dim); death fall (toppling forward, axe slipping from his hands); dead (lying face down, axe on the ground beside him, red cracks dark).

The chain is always short (about one arm long): the long chain is added in the game. Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose until he falls. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
