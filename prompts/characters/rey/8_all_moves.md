# Rey: all his moves in one picture, 64 frames

Rey, the hero, 18, with the Blue Dagger.

- **What it is:** All of Rey's moves on one sheet of 8 rows of 8: the run and the jump (8 frames each), then two moves of 4 frames in each row (2 each for the wall slide and the wall kick). Made: most of his animations in the game come from it.
- **Attach:** his first two sheets, `art_sources/characters/Rey/Movement poses.png` and `art_sources/characters/Rey/rey_poses_combat`, so he keeps his look.
- **Save as:** `art_sources/characters/Rey/rey_full_poses.png`, and a copy as `blender/characters/rey_full.png`, which `blender/build_character.py` cuts into frames (see `docs/visual_plan.md`, section 11.4).
- **Settings:** square and as big as your tool makes: 4096 x 4096 keeps each frame as sharp as the first sheets, 2048 x 2048 is softer but fine, 1024 x 1024 is too small. Use a tool that reads long prompts.

## Prompt

```text
Use the attached images as the exact design of the character and of his moves: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Copy only his look and his poses from them, not their layout. One big animation sheet for a 2D side-scrolling action game: all of this character's moves, 64 frames in a neat grid of 8 rows and 8 columns, read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right. In each row, frames on the ground stand on the same invisible ground line, and frames in the air float in the middle of their cell. Rows 1 and 2 are one 8-frame move each. Every other row holds two moves of 4 frames: the first in its left 4 cells, the second in its right 4 cells. Below, the numbers are the cells of each row, 1 to 8 from left to right. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak, the dagger or its light trail) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). His strikes leave a thin curved cyan light trail that follows the blade.

The moves, each frame a small step from the one before, the cloak and hair always reacting to the movement:

Row 1, the run: one full cycle of a fast, light sprint, body leaning forward a little, arms swinging opposite to the legs, cell 8 leading straight back into cell 1. 1. contact: right heel touching the ground in front, left leg behind; 2. down: right foot flat under him, knee bent, body at its lowest; 3. passing: left leg passing under him, knee high, body rising; 4. up: pushing off the right toes, both feet off the ground, body at its highest; 5. contact: left heel touching the ground in front, right leg behind; 6. down: left foot flat under him, body at its lowest; 7. passing: right leg passing under him, knee high; 8. up: pushing off the left toes, both feet off the ground.

Row 2, the jump, from push-off to landing, the cloak hanging down while he rises and blown up while he falls: 1. push-off: knees bent, pushing off with both feet, arms swung back; 2. launch: just leaving the ground, body stretched long and straight, toes pointed, arms swinging up; 3. rising: knees lifting, arms forward; 4. slowing near the top: knees drawn up, the cloak starting to lift; 5. the top: curled and weightless, knees tucked, the cloak and hair floating; 6. starting to fall: legs reaching down, arms out to the sides; 7. falling fast: legs down and a little apart, arms up, the cloak and hair blown straight up; 8. landing: knees deeply bent, body low, one hand near the ground.

Row 3, left, the idle: one calm breath in, the dagger held low. Only his chest, shoulders, the cloak's hem and a few strands of hair change; his feet, face, hands and dagger stay exactly in place. 1. breathed out, shoulders down; 2. chest a little higher; 3. chest higher, the hem swaying back; 4. fully breathed in, still only a small rise.
Row 3, right, the dash, a burst forward that lasts a blink: 5. crouched and leaning far forward, about to burst; 6. body almost horizontal and stretched long, arms back, the cloak streaming straight back; 7. the same streak, legs trailing, hair whipping back; 8. straightening up out of the dash, the cloak swinging forward.

Row 4, left, strike 1, a fast horizontal slash forward: 1. wind-up: the dagger pulled back behind his shoulder; 2. swing: the arm whipping forward at shoulder height, a short cyan smear behind the blade; 3. slash: the arm fully stretched forward, a wide curved cyan arc in front of him; 4. recover: the arm coming back in, the arc fading to a thin wisp.
Row 4, right, strike 2, a fast backhand slash the other way: 5. wind-up: the arm crossed in front of his chest, the dagger pointing back over his other shoulder; 6. swing: the arm sweeping out across his body; 7. slash: the arm flung out forward, a wide cyan arc going the other way; 8. recover: the arm dropping, back into his ready stance.

Row 5, left, strike 3, the finishing lunge: 1. wind-up: crouched low, the dagger drawn back at his hip; 2. lunge: springing forward off the back foot; 3. thrust: a long lunge, body stretched, the dagger stabbing straight ahead with a strong cyan streak; 4. recover: pulling back out of the lunge, rising, feet coming together.
Row 5, right, the up strike: 5. wind-up: knees bent, the dagger low at his side, looking up; 6. swing: the arm sweeping up past his face; 7. slash: the dagger straight up over his head, a wide cyan arc above him; 8. recover: the arm coming back down, the arc fading.

Row 6, left, the down strike in the air, and the bounce off what it hits: 1. wind-up: in the air, knees pulled up, the dagger raised to his chest, looking down; 2. slash: body curled, slashing straight down below his feet, a wide cyan arc under him; 3. bounce: springing up off the hit, legs tucked, arms up; 4. rising: uncurling, legs stretching down, the cloak trailing down.
Row 6, right, the wall slide and the wall kick, with a plain flat mid-grey (#808080) wall on his left: 5. wall slide: his back to the wall, one hand and one boot against it, sliding down, the cloak pushed up; 6. wall slide: the same, the cloak and hair fluttering a little differently; 7. wall kick: crouched sideways against the wall like a swimmer about to push off, both boots flat against it, knees bent, body leaning away to the right; 8. kicked off: in the air, flying up and away to the right, body arched, arms out, no wall.

Row 7, left, climbing a plain flat mid-grey (#808080) ladder seen from the side, one climbing cycle, cell 4 leading back into cell 1, his hands on the rungs, the dagger still in his right hand: 1. right hand reaching up to a higher rung, left knee raised; 2. pulling himself up; 3. left hand reaching up, right knee raised; 4. pulling himself up again.
Row 7, right, healing with the dagger: 5. standing still, bringing the dagger to his chest with both hands, eyes closing; 6. holding it against his chest, eyes closed, the blade glowing brighter; 7. a soft cyan glow surrounding his whole body, small cyan sparks rising; 8. the glow fading, eyes opening, lowering the dagger.

Row 8, left, getting hit: 1. the hit: flinching, eyes squeezed shut, shoulders hunched; 2. knocked back: head thrown back, body bent backwards, one arm up; 3. thrown back through the air, arms out for balance; 4. recovering: body coming upright again, knees bent, the dagger ready.
Row 8, right, death: 5. the last hit: staggering back, the dagger arm dropping; 6. dropping to his knees, the dagger slipping from his hand; 7. falling forward onto his side; 8. lying collapsed on his side, the dagger on the ground beside him, its glow faded.

Rey looks exactly the same in all 64 frames: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame until it slips from his hand as he dies. Curled and crouched frames are shorter, but his head, hands and boots stay the same size. Plain flat pale grey background (#D9D9D9), or transparent if possible. Apart from the grey wall and the grey ladder: no ground, no scenery, no shadows on the floor, no motion lines apart from the dagger's cyan trail, no dust, no text, no labels, no numbers, no grid lines, no border.
```

## Before you keep it, check

- There are 8 rows of 8, and each move sits in its row and half.
- Rey looks the same in every frame: same face, same size, the dagger in his right hand.
- The wall and the ladder are plain grey: the cutter finds them by that colour and takes them out.
- Nothing reaches into the next cell.

## What came out, and what the game does about it

The first picture made from it (2026-12-04):

- It came out 1536 x 1024, not square, its rows not evenly spaced, and its lower rows drawn smaller (down to 0.77 of his idle). The cutter finds the rows and columns from the gaps between them, and each move is scaled up by its measured size (`blender/rey_art/characters.py`). Scaled up 1.2 to 1.6 times, its frames are a little softer than the first sheets'.
- Strike 2 slashes behind him: in the game its two slash frames are turned round, into a backhand that hits in front.
- The down strike came out on the ground, as crouching run poses with one slash in front of him, not in the air slashing below his feet: the game keeps the older down strike and bounce.
- "Getting hit" came out as plain standing and walking poses, with no flinch: the game keeps the older hurt drawing.
- The wall is in front of him, not behind. His slide still works (in the game he faces the wall as he slides), but the push-off came out as a run up the wall: his kick off a wall shows only the leap.
- The dagger is missing from some run and jump frames.

To remake one move, use its own prompt (`3_run.md` to `7_up_down.md`), or this one with only that move's rows.
