# Rey: 8-frame jump

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** A smoother jump: the whole jump in 8 frames, from pushing off to landing, to replace the 5 jump poses of the movement sheet (take-off, rising, top, falling, landing). In the game each frame shows at its part of the jump (rising fast, slowing at the top, falling faster), so it flows at any jump height. Not made yet.
- **Attach:** `art_sources/characters/Rey/Movement poses.png`.
- **Save as:** `art_sources/characters/Rey/rey_jump.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: one single jump of this character, 8 frames in order, in a neat grid of 2 rows and 4 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, each frame centred in its cell. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak or the dagger) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short curved dagger whose blade glows bright cyan (#6FD3FF), held in a normal grip.

The jump: light, quick and athletic, the cloak and hair always trailing behind the movement: hanging down while he rises, blown up while he falls. The 8 frames, each a small step from the one before:
Row 1, going up: 1. push-off: knees bent, pushing off the ground with both feet, body low and leaning forward a little, arms swung back; 2. launch: just leaving the ground, body stretched long and straight, legs straight below him, toes pointed, arms swinging up, the cloak and hair trailing straight down; 3. rising: knees starting to lift, arms forward, the cloak trailing down behind his legs; 4. slowing near the top: knees drawn up, body leaning a little forward, the cloak starting to lift.
Row 2, the top, the fall and the landing: 5. the top: curled and weightless, knees tucked, the cloak and hair floating loosely around him; 6. starting to fall: legs reaching down, arms lifting out to the sides, the cloak rising; 7. falling fast: legs down and a little apart, arms up and out, the cloak and hair blown straight up; 8. landing: knees deeply bent, body low, one hand near the ground, the cloak settling down over his back.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines, no dust, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- He is the same size in all 8 frames: curled frames are shorter, but his head, hands and boots stay the same size.
- The dagger is in his right hand in every frame.
- Nothing reaches into the next cell.
