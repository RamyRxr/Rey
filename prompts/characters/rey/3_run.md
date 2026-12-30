# Rey: 8-frame run cycle

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** A smoother run: one full cycle in 8 frames, to replace the 6 run poses of the movement sheet. Not made yet.
- **Attach:** `art_sources/characters/Rey/Movement poses.png`.
- **Save as:** `art_sources/characters/Rey/rey_run.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: one single run cycle of this character, 8 frames in order, in a neat grid of 2 rows and 4 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak or the dagger) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short curved dagger whose blade glows bright cyan (#6FD3FF), held low and forward.

The run: a fast, light, athletic sprint, body leaning forward a little, arms swinging opposite to the legs, the cloak and hair streaming back and swinging with each stride. The 8 frames are one full cycle, each a small step from the one before, so that frame 8 leads straight back into frame 1:
Row 1: 1. contact: right leg reaching forward, its heel just touching the ground, left leg behind; 2. down: right foot flat under the body, knee bent, body at its lowest, left leg swinging forward; 3. passing: the left leg passing under the body, knee high, body rising; 4. up: pushing off the right toes, body at its highest, both feet off the ground, left knee forward.
Row 2: 5. contact: left leg reaching forward, its heel just touching the ground, right leg behind; 6. down: left foot flat under the body, knee bent, body at its lowest, right leg swinging forward; 7. passing: the right leg passing under the body, knee high, body rising; 8. up: pushing off the left toes, body at its highest, both feet off the ground, right knee forward.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Frame 8 leads into frame 1: the legs swap sides halfway, in frame 5.
- He is the same size as in the movement sheet, in all 8 frames, with the dagger in his right hand in every one.
- Nothing reaches into the next cell.
