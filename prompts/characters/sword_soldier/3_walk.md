# Sword soldier: 8-frame march

Sword soldier, the village's walker enemy, a foot soldier of Kobo's army.

- **What it is:** A smoother march: one walk cycle in 8 frames, to replace the 4 walk poses of his movement sheet. Not made yet.
- **Attach:** `art_sources/characters/soldiers/soldier_move.png`.
- **Save as:** `art_sources/characters/soldiers/soldier_walk.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same soldier, the same size, proportions, helmet, armour, colours, emblem, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game enemy: one single walk cycle of this soldier, 8 frames in order, in a neat grid of 2 rows and 4 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the sword) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky chest and shoulders, thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a slim young man. A rounded dark iron helmet (#2E3138) with a wide brim that hides the whole face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson with a dented dark iron breastplate over it. A short tattered dark crimson tabard (#8E1F2A) from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves, a plain leather belt, brown leather boots. In his right hand a plain short iron sword with a simple cross guard. On his left arm a small round wooden shield with an iron rim and a dark iron boss.

The walk: a steady, disciplined march, the sword held low and pointing forward, the shield carried in front of his chest, the body bobbing a little with each step and the tabard swinging. The 8 frames are one full cycle, each a small step from the one before, so that frame 8 leads straight back into frame 1. One foot is always on the ground:
Row 1: 1. contact: right foot forward, its heel just touching the ground, left foot behind; 2. down: right foot flat under the body, knee bent, body at its lowest, left foot lifting; 3. passing: the left leg swinging past the right, body rising; 4. up: standing tall on the right leg, body at its highest, left foot reaching forward.
Row 2: 5. contact: left foot forward, its heel just touching the ground, right foot behind; 6. down: left foot flat under the body, knee bent, body at its lowest, right foot lifting; 7. passing: the right leg swinging past the left, body rising; 8. up: standing tall on the left leg, body at its highest, right foot reaching forward.

The soldier looks exactly the same in every frame: same helmet, same armour, same colours, same emblem, same sword and shield. The sword is in his right hand and the shield on his left arm in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no motion lines, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Frame 8 leads into frame 1: the legs swap sides halfway, in frame 5.
- He is the same size in all 8 frames, with the sword and shield in the same hands.
- Nothing reaches into the next cell.
