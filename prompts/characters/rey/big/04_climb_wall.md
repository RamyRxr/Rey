# Rey, big poses 4 of 11: ladder and wall

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** His ladder climb, his wall slide and his kick off a wall: 8 poses in 2 rows of 4, drawn big so he stays sharp in the game.
- **Attach:** `art_sources/characters/Rey/Movement poses.png` (the drawing you like) and the finished `art_sources/characters/Rey/big/01_idle_heal.png`.
- **Save as:** `art_sources/characters/Rey/big/04_climb_wall.png`. It is copied into `blender/characters/` when it is cut into frames (`docs/visual_plan.md`, section 11.4).
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

## Prompt

```text
Use the attached images as the exact design of the character: the same Rey, with the same proportions, face, hair, cloak, colours, outline and style, nothing changed. Copy only his look from them, not their layout or their size. Animation sheet for a 2D side-scrolling action game: his ladder climb and his wall moves, 8 frames in a neat grid of 2 rows and 4 columns, read left to right, top to bottom, evenly spaced, full body, strict side view facing right. Every frame is at exactly the same scale. Draw him big: as big as the cells allow, so that the frame that needs the most room just fits inside its cell. Each frame sits wholly inside its own cell with a clear gap of empty background all around it: no part of one frame (not the cloak, the hair, the dagger, its light trail or a glow) reaches into another cell. In each row, frames on the ground stand on the same invisible ground line, and frames in the air float in the middle of their cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Elegant, light and fast-looking. Crisp, clean edges. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF).

The moves, each frame a small step from the one before, the cloak and hair always reacting to the movement:
Top row, climbing a plain flat mid-grey (#808080) ladder seen from the side, standing just in front of him, one climbing cycle, frame 4 leading back into frame 1, his free hand on the rungs, the dagger still in his right hand: 1. his free hand reaching up to a higher rung, one knee raised; 2. pulling himself up; 3. his dagger hand reaching up, hooked over a rung, the other knee raised; 4. pulling himself up again.
Bottom row, on a plain flat mid-grey (#808080) wall, a tall straight strip as high as the cell: 5. wall slide: facing the wall, which stands right in front of him: his free hand and the sole of one boot pressed flat against it, the other knee bent, sliding down, the cloak and hair pushed up by the slide; 6. wall slide: the same pose, the cloak and hair fluttering a little differently; 7. wall kick: now the wall is behind him, on his left: crouched against it with both boot soles flat on it, knees deeply bent, body leaning away to the right, about to spring off; 8. kicked off: in the air, flying up and away to the right, body arched, arms out, no wall.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, with the dagger clearly visible in his right hand in every frame. Curled and crouched frames are shorter, but his head, hands and boots stay the same size. No white outline, white glow or sticker border around him: his dark ink outline meets the grey background directly. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. Apart from the grey ladder and the grey wall: no ground, no scenery, no shadows on the floor, no motion lines, no dust, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There are 2 rows of 4, every frame inside its own cell with background all round it: nothing touches the next frame.
- He looks like the attached drawing, the same in every frame, with the dagger in his right hand.
- No white outline round him.
- The ladder and the wall are plain flat grey with nothing drawn on them: the cutter finds them by that colour and takes them out.
- In frames 5 and 6 the wall is in front of him; in frame 7 it is behind him.
