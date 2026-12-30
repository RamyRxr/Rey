# Rey: 4-frame idle

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** A smoother idle: one slow breath in 4 frames, played forward and back (1, 2, 3, 4, 3, 2), to replace the 2 idle poses of the movement sheet. Not made yet.
- **Attach:** `art_sources/characters/Rey/Movement poses.png`.
- **Save as:** `art_sources/characters/Rey/rey_idle.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: Rey standing idle, one slow breath in 4 frames, in a neat grid of 2 rows and 2 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak or the dagger) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short curved dagger whose blade glows bright cyan (#6FD3FF), held low at his side, pointing forward and down.

The idle: standing relaxed but ready, weight on both feet, knees soft, the dagger low, looking ahead. The 4 frames are one calm breath in, each a very small change from the one before:
1. breathed out: shoulders down, chest relaxed, the cloak hanging straight, hair resting.
2. starting to breathe in: chest and shoulders a little higher, the cloak's hem swaying slightly back, a strand of hair lifting.
3. breathing in: chest and shoulders higher, head lifted a little, the hem a little further back.
4. fully breathed in: chest and shoulders at their highest (still only a small rise: a calm breath), the hem at its furthest back, hair settling.
Only the chest, shoulders, head height, the cloak's hem and a few strands of hair change. The feet, legs, face, hands and dagger stay in exactly the same place and shape in all 4 frames.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Look from frame to frame: only the breath changes. If his face, boots or dagger change shape between frames, they will shimmer in the game: make it again.
- He is the same size as in the movement sheet, in all 4 frames.
- Nothing reaches into the next cell.
