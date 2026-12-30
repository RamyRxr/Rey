# Rey: Combat poses

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** His 15 combat poses (three strikes, up and down strikes, the pogo bounce, healing, hurt, death). Made: `blender/characters/rey_combat.png`.
- **Attach:** `rey_move.png` (in `art_sources/characters/Rey/`, `Movement poses.png`).
- **Save as:** `art_sources/characters/Rey/rey_poses_combat.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game. One single original character drawn 15 times in a neat grid of 3 rows and 5 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face with two small dark oval eyes and a short mouth line, no drawn nose. A short deep-blue hooded cloak (#24466E), hood down, falling to mid-thigh with a ragged hem. Cream linen tunic, brown leather belt with a small pouch, dark slate-grey trousers, cloth wraps on his forearms, soft brown leather boots. A small old brass key glowing faint gold (#F2C46B) on a cord around his neck. In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). His attacks leave a thin curved cyan light trail.

The 15 poses, left to right, top to bottom:
Row 1: combat ready stance (knees bent, dagger held forward); strike 1 wind-up (dagger pulled back behind his shoulder); strike 1 slash (fast horizontal slash forward, cyan arc trail in front of him); strike 2 wind-up (arm crossed in front of his chest); strike 2 slash (fast backhand slash, a cyan arc going the other way).
Row 2: strike 3 wind-up (crouched low, dagger drawn back at the hip, about to lunge); strike 3 thrust (a long lunge forward, body stretched, dagger stabbing straight ahead with a strong cyan streak); up strike (slashing straight upwards over his head, cyan arc above him); down strike in the air (body curled above the ground, slashing straight down below his feet, cyan arc under him); bounce after the down strike (springing up, legs tucked).
Row 3: heal start (standing still, holding the dagger against his chest with both hands, eyes closed); heal glowing (the same, with a soft cyan glow surrounding his body and small rising cyan sparks); hurt (knocked back, head thrown back, body bent backwards, one arm up); death fall (dropping to his knees, dagger slipping from his hand); death (lying collapsed on his side, dagger beside him, its glow faded).

Rey looks exactly the same in every pose: same face, same hair, same cloak, same colours, same key and same dagger. Attacks are fast and punchy, with clear wind-ups. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
