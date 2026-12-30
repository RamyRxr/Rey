# Rey: the up and down strikes, 4 frames each

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** Smoother up and down strikes: the strike straight up, and the strike straight down in the air with the bounce off what it hits, each in 4 frames, to replace their single poses (and the bounce) on the combat sheet. Not made yet.
- **Attach:** his combat sheet, `art_sources/characters/Rey/rey_poses_combat`, so the strikes keep their shapes.
- **Save as:** `art_sources/characters/Rey/rey_up_down.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character and of his strikes: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: his up strike and his down strike, each in 4 frames, in a neat grid of 2 rows and 4 columns, one strike per row, read left to right, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, each frame centred in its cell. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak, the dagger or its light trail) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). His strikes leave a thin curved cyan light trail that follows the blade.

The strikes are fast and punchy, each frame a step from the one before:
Row 1, the up strike, slashing straight up: 1. wind-up: knees bent, the dagger held low at his side, looking up; 2. swing: the arm sweeping up past his face; 3. slash: the dagger straight up over his head, a wide cyan arc above him; 4. recover: the arm coming back down, the arc fading to a thin wisp.
Row 2, the down strike in the air, and the bounce off what it hits: 1. wind-up: in the air, knees pulled up, the dagger raised to his chest, looking down; 2. slash: body curled above the ground, slashing straight down below his feet, a wide cyan arc under him; 3. bounce: springing up off the hit, legs tucked, arms up; 4. rising: uncurling as he rises, legs stretching down, the cloak trailing down.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines apart from the dagger's cyan trail, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Row 1 reads as one strike upward, row 2 as one strike downward and the bounce.
- He is the same size in all 8 frames, with the dagger in his right hand in every one.
- The cyan trails stay inside their own cells.
