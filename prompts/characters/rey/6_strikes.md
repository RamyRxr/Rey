# Rey: the three strikes, 4 frames each

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** Smoother strikes: Rey's three-strike combo, each in 4 frames (wind-up, swing, slash, recover), to replace their 2 poses each on the combat sheet. In the game the wind-up only flashes (a strike hits 0.03 s after it starts), the slash holds, and the recover eases him back into his stance. Not made yet.
- **Attach:** his combat sheet, `art_sources/characters/Rey/rey_poses_combat`, so the strikes keep their shapes.
- **Save as:** `art_sources/characters/Rey/rey_strikes.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the character and of his strikes: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: his three dagger strikes, each in 4 frames, in a neat grid of 3 rows and 4 columns, one strike per row, read left to right, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak, the dagger or its light trail) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). His strikes leave a thin curved cyan light trail that follows the blade.

The strikes are fast and punchy, with clear wind-ups, each frame a step from the one before:
Row 1, strike 1, a fast horizontal slash forward: 1. wind-up: the dagger pulled back behind his shoulder, weight on the back foot; 2. swing: the arm whipping forward at shoulder height, body twisting into it, a short cyan smear behind the blade; 3. slash: the arm fully stretched forward, a wide curved cyan arc in front of him, weight on the front foot; 4. recover: the arm coming back in, the dagger lowering, the arc fading to a thin wisp, settling into his ready stance.
Row 2, strike 2, a fast backhand slash the other way: 1. wind-up: the arm crossed in front of his chest, the dagger pointing back over his other shoulder; 2. swing: the arm sweeping out across his body; 3. slash: the arm flung out forward, a wide cyan arc going the other way; 4. recover: the arm dropping, settling into his ready stance.
Row 3, strike 3, the finishing lunge: 1. wind-up: crouched low, the dagger drawn back at his hip, about to lunge; 2. lunge: springing forward off the back foot, the dagger driving forward; 3. thrust: a long lunge, body stretched, the dagger stabbing straight ahead with a strong cyan streak; 4. recover: pulling back out of the lunge, rising, the dagger returning, feet coming together.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines apart from the dagger's cyan trail, no text, no labels, no numbers, no border.
```

## Before you keep it, check

- Each row reads as one strike, from wind-up to recover.
- He is the same size in all 12 frames, with the dagger in his right hand in every one.
- The cyan trails stay inside their own cells.
