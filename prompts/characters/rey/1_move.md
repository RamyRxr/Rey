# Rey: Movement poses

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** Rey's look and his 18 movement poses (idle, run, jump, fall, land, dash, wall slide, wall kick, climb, look up). Made: `blender/characters/rey_move.png`.
- **Attach:** Nothing: this is the first sheet.
- **Save as:** `art_sources/characters/Rey/rey_poses_move.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game. One single original character drawn 18 times in a neat grid of 3 rows and 6 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Elegant, light and fast-looking. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy, quiet and determined. Pale skin. Messy dark navy-black hair with a few strands falling over his forehead. A simple face: two small dark oval eyes with a tiny white highlight, a short mouth line, no drawn nose. A short deep-blue hooded cloak (#24466E), hood down on his shoulders, falling to mid-thigh with a ragged, slightly torn hem that trails behind him when he moves. Under it a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth wraps on his forearms and soft brown leather boots. Around his neck, on a thin cord, a small old brass key that glows faint warm gold (#F2C46B). In his right hand a short, slightly curved dagger whose blade glows bright cyan (#6FD3FF), held forward in a normal grip.

The 18 poses, left to right, top to bottom:
Row 1: idle standing relaxed, dagger low; idle breathing in (chest and shoulders slightly raised); run cycle frame 1 (right foot forward touching the ground); run cycle frame 2 (body lowest, knees bent); run cycle frame 3 (passing, one leg under the body); run cycle frame 4 (left foot forward touching the ground).
Row 2: run cycle frame 5 (body lowest on the other leg); run cycle frame 6 (passing on the other leg); jump take-off (crouched, pushing off); jump rising (body stretched up, knees tucked a little, cloak flowing down); jump top (curled, weightless); falling (arms slightly up, cloak and hair blown upwards).
Row 3: landing squash (knees deeply bent, one hand near the ground); dash (body leaning far forward, almost horizontal, cloak streaming straight back); wall slide (back to a wall on his left, one hand and one boot against it, sliding down); wall jump kick (pushing off the wall, body arched away from it); climbing a ladder seen from the side (hands on rungs, one knee raised); looking up (head tilted up, standing still).

Rey looks exactly the same in every pose: same face, same hair, same cloak, same colours, same key and same dagger. Motion is clear and fluid, like key frames from a hand-animated game, with the cloak and hair reacting to each movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
