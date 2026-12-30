# Kobo: 8-frame walk

Kobo, the boss, commander of the army attacking the West Village.

- **What it is:** A smoother walk: one heavy walk cycle in 8 frames, to replace the 4 walk poses of his movement sheet. Not made yet.
- **Attach:** `art_sources/characters/Kobo/kobo_move.png`.
- **Save as:** `art_sources/characters/Kobo/kobo_walk.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Kobo, the same size, proportions, armour, helmet, colours, emblem, key, weapons, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game boss: one single walk cycle of this character, 8 frames in order, in a neat grid of 2 rows and 4 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His huge two-handed iron great axe with a chipped crescent blade rests on his right shoulder, its blade behind his back, one hand gripping the haft in front of his chest. A heavy iron hook on a chain hangs at his hip.

The walk: slow, heavy and powerful, the body leaning into each step and sinking as each foot lands, the shoulders rolling, the tabard, the chain and the hook swinging. The 8 frames are one full cycle, each a small step from the one before, so that frame 8 leads straight back into frame 1. One foot is always on the ground:
Row 1: 1. contact: left foot forward, its heel striking the ground, right foot behind; 2. down: left foot flat under the body, knee bent, body sunk at its lowest, right foot lifting; 3. passing: the right leg swinging past the left, body rising; 4. up: standing tall on the left leg, body at its highest, right foot reaching forward.
Row 2: 5. contact: right foot forward, its heel striking the ground, left foot behind; 6. down: right foot flat under the body, knee bent, body sunk at its lowest, left foot lifting; 7. passing: the left leg swinging past the right, body rising; 8. up: standing tall on the right leg, body at its highest, left foot reaching forward.

Kobo looks exactly the same in every frame: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe rests on his shoulder in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no motion lines, no dust, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Frame 8 leads into frame 1: the legs swap sides halfway, in frame 5.
- He is the same size in all 8 frames, with the axe on the same shoulder.
- Nothing reaches into the next cell.
