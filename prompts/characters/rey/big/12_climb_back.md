# Rey, big poses 12: climbing, seen from behind

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** Rey climbing seen from behind, so you watch him go up: the storage cellar's ladder (top row) and the chain that holds the bucket in the secret room's old well (bottom row). 8 poses in 2 rows of 4, drawn big so he stays sharp in the game. They replace the side-view climb in `04_climb_wall.png`; its wall slide and wall kick stay.
- **Attach:** the finished `art_sources/characters/Rey/new design/01_idle_heal.png` (his look and size) and `art_sources/characters/Rey/new design/04_climb_wall.png` (his climb, from the side).
- **Save as:** `art_sources/characters/Rey/new design/12_climb_back.png`. It is copied into `blender/characters/` when it is cut into frames (`docs/visual_plan.md`, section 11.4).
- **Settings:** landscape, 1536 x 1024 (the wide size in ChatGPT).

How the game uses it: on the ladder or the chain, each row plays as he climbs, forwards going up and backwards going down, and holds still when he stops. At the top he presses up and climbs out. The grey ladder and chain are cut away; the game shows the room's own ladder and chain behind him.

## Prompt

```text
Use the attached images as the exact design of the character: the same Rey, with the same proportions, hair, cloak, colours, outline and style, nothing changed. Copy only his look from them, not their layout, their size or their side view. Animation sheet for a 2D side-scrolling action game: the hero climbing, seen from directly behind, so we see his back and never his face. 8 frames in a neat grid of 2 rows and 4 columns, read left to right, top to bottom, evenly spaced, full body. Every frame is at exactly the same scale. Draw him big: as big as the cells allow, so that the frame that needs the most room (an arm reaching high above his head) just fits inside its cell. Each frame sits wholly inside its own cell with a clear gap of empty background all around it: no part of one frame (not the cloak, the hair, the dagger or its glow) reaches into another cell. In each row his body stays at about the same height in every frame, so the row plays as one smooth climb on the spot.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Elegant, light and fast-looking. Crisp, clean edges. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy, seen from behind. We see the back of his head, all messy dark navy-black hair, and the back of his pale neck with the thin cord of his key (the key itself hangs in front of him, hidden). No face, no eyes, not even in profile. A short deep-blue hooded cloak (#24466E), the hood down and folded on his shoulders, hangs down his back to the backs of his knees, with a ragged hem. Below it: dark slate-grey trousers and soft brown leather boots, seen from the heels. His arms, reaching up, show the cream linen sleeves of his tunic and his cloth forearm wraps. In his right hand (on the right of the picture, as we look at his back) a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). He climbs with the dagger still in that hand: his fist holds its grip while his fingers hook over a rung or close round the chain, the blade pointing down along his forearm.

The moves, each frame a small step from the one before, the cloak and hair swinging a little with each pull:
Top row, climbing a ladder straight up: a plain flat mid-grey (#808080) ladder right in front of him, its two rails about twice as far apart as his shoulders are wide and as tall as the cell, its rungs evenly spaced; his body hides its middle. His hands grip the rungs near the rails and his boots stand on the rungs. One climbing cycle, frame 4 leading back into frame 1: 1. his right hand reaching up to a higher rung, his left knee raised with that boot on a higher rung; 2. pulling himself up, his left leg straightening, his body rising; 3. his left hand reaching up to a higher rung, his right knee raised; 4. pulling himself up again, his right leg straightening.
Bottom row, climbing a hanging chain straight up, the chain drawn as one plain flat mid-grey (#808080) strip as thick as his wrist, hanging straight down the middle of the cell from its top to its bottom, in front of him: his hands grip it one above the other, his boots clamp it between them, his knees bent out to the sides. One climbing cycle, frame 8 leading back into frame 5: 5. his right hand reaching up high on the chain, his knees drawn up, his boots clamping it low; 6. pulling himself up, his legs stretching down; 7. his left hand reaching up high, above the right one, his knees drawn up again; 8. pulling himself up, his legs stretching down.

Rey looks exactly the same in every frame, from behind: same hair, cloak, colours and dagger, with the dagger clearly visible in his right hand in every frame. His head, hands and boots stay the same size in every frame. No white outline, white glow or sticker border around him: his dark ink outline meets the grey background directly. Plain flat pale grey background (#D9D9D9) everywhere, not transparent. Apart from the grey ladder and the grey chain: no ground, no scenery, no shadows on the floor, no motion lines, no dust, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There are 2 rows of 4, every frame inside its own cell with background all round it: nothing touches the next frame.
- Every frame shows his back: the back of his head and his cloak, never his face or eyes.
- He looks like the attached drawings (hair, cloak, boots, size), the same in every frame, with the dagger in his right hand, on the right.
- No white outline round him.
- The ladder and the chain are plain flat grey with nothing drawn on them: the cutter finds them by that colour and takes them out.
- Flick through each row: his hands and knees take turns, and his body stays at about the same height.
