# Character prompts

Prompts for the demo's characters, written 2026-12-01. Each character gets **pose sheets**: its look and every key pose. The poses are cut out and played frame by frame (`docs/visual_plan.md`, section 11.4).

**The parts sheets are no longer needed** (decided 2026-12-01, after Rey's): his parts came out at the wrong scale with pieces missing, while his pose sheets were consistent enough to animate frame by frame. Their prompts stay below in case a rig is ever wanted.

**How to use them**
1. Make each character's pose sheet. Pick the result you like best. If you make a second sheet for the same character, attach the first as a reference image, so it stays the same.
2. Save the images in a `characters/` folder in the project, named as below (`characters/rey_poses_move.png` and so on).
3. If the tool can't make a transparent background, the plain pale grey one is fine: it gets removed.

| Order | Character | Images |
| --- | --- | --- |
| 1 | Rey | `rey_poses_move.png`, `rey_poses_combat.png`, `rey_run.png` (a smoother run), `rey_parts.png` |
| 2 | Kobo (boss) | `kobo_move.png`, `kobo_axe.png`, `kobo_hook.png` |
| 3 | Sword soldier (walker) | `soldier_move.png`, `soldier_fight.png` |
| 4 | Crossbow soldier (ranged) | `crossbow_move.png`, `crossbow_fight.png` |
| 5 | Lantern moth (flyer) | `moth_fly.png`, `moth_fight.png` |
| 6 | Walker bug (forest walker) | `bug_move.png`, `bug_fight.png` |

The style is our own: bold ink outlines and flat shapes, in the colours of the painted rooms. No prompt names another game, and every character is original.

---

## 1. Rey

### `rey_poses_move.png`: movement poses

```
Character pose sheet for a 2D side-scrolling action game. One single original character drawn 18 times in a neat grid of 3 rows and 6 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Elegant, light and fast-looking. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy, quiet and determined. Pale skin. Messy dark navy-black hair with a few strands falling over his forehead. A simple face: two small dark oval eyes with a tiny white highlight, a short mouth line, no drawn nose. A short deep-blue hooded cloak (#24466E), hood down on his shoulders, falling to mid-thigh with a ragged, slightly torn hem that trails behind him when he moves. Under it a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth wraps on his forearms and soft brown leather boots. Around his neck, on a thin cord, a small old brass key that glows faint warm gold (#F2C46B). In his right hand a short, slightly curved dagger whose blade glows bright cyan (#6FD3FF), held forward in a normal grip.

The 18 poses, left to right, top to bottom:
Row 1: idle standing relaxed, dagger low; idle breathing in (chest and shoulders slightly raised); run cycle frame 1 (right foot forward touching the ground); run cycle frame 2 (body lowest, knees bent); run cycle frame 3 (passing, one leg under the body); run cycle frame 4 (left foot forward touching the ground).
Row 2: run cycle frame 5 (body lowest on the other leg); run cycle frame 6 (passing on the other leg); jump take-off (crouched, pushing off); jump rising (body stretched up, knees tucked a little, cloak flowing down); jump top (curled, weightless); falling (arms slightly up, cloak and hair blown upwards).
Row 3: landing squash (knees deeply bent, one hand near the ground); dash (body leaning far forward, almost horizontal, cloak streaming straight back); wall slide (back to a wall on his left, one hand and one boot against it, sliding down); wall jump kick (pushing off the wall, body arched away from it); climbing a ladder seen from the side (hands on rungs, one knee raised); looking up (head tilted up, standing still).

Rey looks exactly the same in every pose: same face, same hair, same cloak, same colours, same key and same dagger. Motion is clear and fluid, like key frames from a hand-animated game, with the cloak and hair reacting to each movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `rey_poses_combat.png`: combat poses

```
Character pose sheet for a 2D side-scrolling action game. One single original character drawn 15 times in a neat grid of 3 rows and 5 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face with two small dark oval eyes and a short mouth line, no drawn nose. A short deep-blue hooded cloak (#24466E), hood down, falling to mid-thigh with a ragged hem. Cream linen tunic, brown leather belt with a small pouch, dark slate-grey trousers, cloth wraps on his forearms, soft brown leather boots. A small old brass key glowing faint gold (#F2C46B) on a cord around his neck. In his right hand a short, slightly curved dagger with a bright cyan glowing blade (#6FD3FF). His attacks leave a thin curved cyan light trail.

The 15 poses, left to right, top to bottom:
Row 1: combat ready stance (knees bent, dagger held forward); strike 1 wind-up (dagger pulled back behind his shoulder); strike 1 slash (fast horizontal slash forward, cyan arc trail in front of him); strike 2 wind-up (arm crossed in front of his chest); strike 2 slash (fast backhand slash, a cyan arc going the other way).
Row 2: strike 3 wind-up (crouched low, dagger drawn back at the hip, about to lunge); strike 3 thrust (a long lunge forward, body stretched, dagger stabbing straight ahead with a strong cyan streak); up strike (slashing straight upwards over his head, cyan arc above him); down strike in the air (body curled above the ground, slashing straight down below his feet, cyan arc under him); bounce after the down strike (springing up, legs tucked).
Row 3: heal start (standing still, holding the dagger against his chest with both hands, eyes closed); heal glowing (the same, with a soft cyan glow surrounding his body and small rising cyan sparks); hurt (knocked back, head thrown back, body bent backwards, one arm up); death fall (dropping to his knees, dagger slipping from his hand); death (lying collapsed on his side, dagger beside him, its glow faded).

Rey looks exactly the same in every pose: same face, same hair, same cloak, same colours, same key and same dagger. Attacks are fast and punchy, with clear wind-ups. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `rey_run.png`: an 8-frame run cycle (attach `rey_move.png`)

Written 2026-12-04, for a smoother run than the 6 run poses on `rey_move.png`. One sheet for one move: 8 frames of a single run cycle, in order, so they flow into each other. Save it in `Characters/Rey/`.

```
Use the attached image as the exact design of the character: the same Rey, the same size, proportions, face, hair, cloak, colours, outline and style, nothing changed. Animation sheet for a 2D side-scrolling action game: one single run cycle of this character, 8 frames in order, in a neat grid of 2 rows and 4 columns read left to right, top to bottom, evenly spaced, every frame at exactly the same size and scale, full body, strict side view facing right, the feet of each row on the same invisible ground line. Each frame sits wholly inside its own cell with clear empty space around it: no part of one frame (not even the cloak or the dagger) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail. Slightly stylised proportions: a large head, about 4 heads tall in total, slim body, long thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: Rey, an 18-year-old boy. Pale skin, messy dark navy-black hair, a simple face (two small dark oval eyes with a tiny white highlight, no drawn nose). A short deep-blue hooded cloak (#24466E), hood down, with a ragged hem; a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots. A small old brass key on a cord at his neck, glowing faint gold (#F2C46B). In his right hand a short curved dagger whose blade glows bright cyan (#6FD3FF), held low and forward.

The run: a fast, light, athletic sprint, body leaning forward a little, arms swinging opposite to the legs, the cloak and hair streaming back and swinging with each stride. The 8 frames are one full cycle, each a small step from the one before, so that frame 8 leads straight back into frame 1:
Row 1: 1. contact: right leg reaching forward, its heel just touching the ground, left leg behind; 2. down: right foot flat under the body, knee bent, body at its lowest, left leg swinging forward; 3. passing: the left leg passing under the body, knee high, body rising; 4. up: pushing off the right toes, body at its highest, both feet off the ground, left knee forward.
Row 2: 5. contact: left leg reaching forward, its heel just touching the ground, right leg behind; 6. down: left foot flat under the body, knee bent, body at its lowest, right leg swinging forward; 7. passing: the right leg passing under the body, knee high, body rising; 8. up: pushing off the left toes, body at its highest, both feet off the ground, right knee forward.

Rey looks exactly the same in every frame: same face, hair, cloak, colours, key and dagger, the dagger in his right hand in every frame. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no motion lines, no text, no labels, no numbers, no border.
```

### `rey_parts.png`: parts for the rig (attach the pose sheet)

```
Character parts sheet for 2D cut-out (puppet) animation with bones. Use the attached image as the exact design of the character: the same character, colours, outline and style, nothing changed.

The character: Rey, an 18-year-old boy with pale skin, messy dark navy-black hair, a simple face with two small dark oval eyes, a short deep-blue hooded cloak (#24466E) with a ragged hem, a cream linen tunic, a brown leather belt with a small pouch, dark slate-grey trousers, cloth forearm wraps, soft brown leather boots, a small brass key glowing gold on a cord, and a short curved dagger with a bright cyan glowing blade (#6FD3FF). Art style: hand-drawn dark fairytale game art, bold clean dark ink outline of even weight, simple flat colours with one soft shadow tone and a thin cool rim light.

Draw his body taken apart into separate pieces, laid out flat on the sheet, all in strict side view facing right, at the same scale as the assembled character, with generous empty space between pieces so no piece touches or overlaps another. Each limb piece is complete and has rounded, slightly extended ends at the joints (shoulder, elbow, wrist, hip, knee, ankle), so the pieces overlap cleanly when rotated. No piece is cut off by another.

The pieces: the head with the face and without hair; the hair as its own piece; the eyes as a separate pair; the folded hood; the torso with the tunic and belt; the belt pouch; the back half of the cloak; the front half of the cloak; the cloak's ragged hem as a separate strip; the near upper arm; the near forearm with its wrap; the near hand gripping nothing; the near hand gripping the dagger handle; the far upper arm; the far forearm; the far hand, open; the dagger alone, blade glowing; the near thigh; the near shin; the near boot; the far thigh; the far shin; the far boot; the key on its cord.

In the top left corner, a small fully assembled Rey standing in a neutral pose, as a guide. Plain flat pale grey background (#D9D9D9), or transparent if possible. No text, no labels, no numbers, no border, no shadows.
```

---

## 2. Kobo, the boss

Kobo fights with a great axe. In phase 2 he takes out his second weapon, a chained iron hook. In phase 3 he uses both, and the red cracks in his armour blaze.

He is twice Rey's height, so his poses come in **three sheets of 8**: with more poses per image each would be too small to stay sharp at his size in the game. Make `kobo_move.png` first, pick the best, and attach it when you make the other two, so Kobo stays the same. Save them in `characters/Kobo/`.

### `kobo_move.png`: idle, walk and charge

```
Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: idle (axe resting on his right shoulder, standing heavy and still); idle breathing in (shoulders and chest raised, red cracks a little brighter); heavy walk step 1 (left foot forward, body leaning into the step); heavy walk step 2 (feet passing, body at its highest).
Row 2: heavy walk step 3 (right foot forward); heavy walk step 4 (feet passing on the other side); charge run 1 (leaning far forward, axe held low behind him, left foot pushing off); charge run 2 (the same charge, right foot pushing off, tabard flying back).

Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose. Slow, heavy, powerful movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `kobo_axe.png`: axe attacks (attach `kobo_move.png`)

```
Use the attached image as the exact design of the character: the same Kobo, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: overhead wind-up (axe raised high above his head with both hands, body arched back, red cracks blazing: a clear warning pose); overhead smash (axe slammed down into the ground in front of him, body bent forward, a burst of dust and small rocks at the blade); sweep wind-up (axe pulled far back behind him at waist height, body twisted away); sweep (a wide horizontal swing, axe fully extended in front of him at waist height, a dark motion arc behind the blade).
Row 2: leap crouch (knees deeply bent, axe raised, about to jump: a warning pose); leaping up (rising high, legs tucked, axe raised over his head); falling slam (coming straight down, axe pointed down below him); landing impact (crouched low, axe buried in the ground, a ring of dust and cracks around it).

Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `kobo_hook.png`: hook, hurt and death (attach `kobo_move.png`)

```
Use the attached image as the exact design of the character: the same Kobo, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game boss. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the axe) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly. Heavy, menacing, top-heavy proportions: huge shoulders and arms, a broad chest, a small head sunk into the armour, short thick legs. Not pixel art, not 3D, not anime, not realistic.

The character: Kobo, the brutal commander of an invading army, a huge armoured man about twice as tall as a young man and three times as wide. Heavy dark iron plate armour (#2E3138), dented and scratched, with thin glowing red cracks running through it (#FF3B30) like embers under the metal. A closed iron helmet with a cracked visor showing one narrow glowing red slit for his eyes, and a short broken crest on top. A tattered dark crimson tabard (#8E1F2A) hanging over the armour from chest to knees, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A thick chain around his waist holding a large black iron key with a red-tinted bit. His main weapon: a huge two-handed iron great axe with a chipped crescent blade. His second weapon: a heavy iron hook on a chain, hanging at his left hip until he uses it.

The 8 poses, left to right, top to bottom:
Row 1: roar (the phase change: arms spread wide, axe in his right hand, head thrown back, red cracks blazing all over his armour); hook wind-up (axe in his right hand, swinging the chained hook in a circle above his head with his left hand: a warning pose); hook throw (left arm thrown forward, the hook flying ahead on a short length of chain, about one arm long); hook pull (leaning back, yanking the short chain towards himself with his left hand).
Row 2: hurt stagger (rocked back, one hand to his helmet, axe low); stunned (down on one knee, leaning on the axe, panting, cracks dim); death fall (toppling forward, axe slipping from his hands); dead (lying face down, axe on the ground beside him, red cracks dark).

The chain is always short (about one arm long): the long chain is added in the game. Kobo looks exactly the same in every pose: same armour, same helmet, same colours, same emblem, same key, same weapons. The great axe is in his hands in every pose until he falls. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

## 3. Sword soldier (the walker)

A foot soldier of Kobo's army, about Rey's size. He patrols, spots Rey, charges at him and slashes. He can raise his small shield to block Rey's strikes from the front, so Rey waits for the opening after a slash.

His poses come in **two sheets of 8**, like Kobo's: fewer poses per image keeps each one sharp and inside its own cell. Make `soldier_move.png` first, pick the best, and attach it when you make `soldier_fight.png`, so he stays the same. Save both in `Characters/Soldier/`. (Rewritten 2026-12-03; the old single 16-pose sheet and the parts sheet are dropped.)

### `soldier_move.png`: idle, walk, alert and charge

```
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the sword) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky chest and shoulders, thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a slim young man. A rounded dark iron helmet (#2E3138) with a wide brim that hides the whole face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson with a dented dark iron breastplate over it. A short tattered dark crimson tabard (#8E1F2A) from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves, a plain leather belt, brown leather boots. In his right hand a plain short iron sword with a simple cross guard. On his left arm a small round wooden shield with an iron rim and a dark iron boss.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing guard, sword held low and forward, shield at his side); walk step 1 (right foot forward); walk step 2 (feet passing, body at its highest); walk step 3 (left foot forward).
Row 2: walk step 4 (feet passing on the other side); alert (spotting the player: head snapping forward, body jolting back a little, sword raised, the red eyes flaring brighter); charge run 1 (leaning far forward, sword held out ahead, left foot pushing off, tabard flying back); charge run 2 (the same charge, right foot pushing off).

The soldier looks exactly the same in every pose: same helmet, same armour, same colours, same emblem, same sword and shield. The sword is in his right hand and the shield on his left arm in every pose. A steady, disciplined march; a fast, aggressive charge. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `soldier_fight.png`: slash, block, hurt and death (attach `soldier_move.png`)

```
Use the attached image as the exact design of the character: the same soldier, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the sword) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky chest and shoulders, thin arms and legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a slim young man. A rounded dark iron helmet (#2E3138) with a wide brim that hides the whole face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson with a dented dark iron breastplate over it. A short tattered dark crimson tabard (#8E1F2A) from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves, a plain leather belt, brown leather boots. In his right hand a plain short iron sword with a simple cross guard. On his left arm a small round wooden shield with an iron rim and a dark iron boss.

The 8 poses, left to right, top to bottom:
Row 1: slash wind-up (sword raised high behind his head, body leaning back, weight on the back foot, red eyes flaring: a clear warning pose); slash (a big downward diagonal swing, sword ending low in front of him, body lunging forward, a thin dark motion arc behind the blade); recovering (sword low near the ground, bent over, off balance: an opening); shield block (crouched behind the shield raised in front of his chest, sword drawn back).
Row 2: hurt (knocked back, helmet tipped up, arms flung out); stagger (stumbling backwards, nearly falling); falling (collapsing backwards, the sword slipping from his hand); dead (lying flat on his back on the ground, sword and shield beside him, the red eyes dark).

The soldier looks exactly the same in every pose: same helmet, same armour, same colours, same emblem, same sword and shield. The sword is in his right hand and the shield on his left arm in every pose until he falls. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

---

## 4. Crossbow soldier (the ranged enemy)

A lighter soldier of Kobo's army who keeps his distance and shoots bolts. When Rey comes close he steps back; he aims with a clear red glint before every shot, then has to reload, which is Rey's opening.

His poses come in **two sheets of 8**, like the sword soldier's. Make `crossbow_move.png` first, pick the best, and attach it when you make `crossbow_fight.png`, so he stays the same. Save both in `Characters/Crossbow/`. (Rewritten 2026-12-03; the old single 16-pose sheet and the parts sheet are dropped.)

To make him look like the same army as the sword soldier, you can also attach `soldier_move.png` to the first sheet and start the prompt with: "Use the attached image only as a reference for the art style, the army's colours and its emblem. Draw a different soldier, as described below."

### `crossbow_move.png`: idle, walk, alert, step back and aim

```
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the crossbow) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large hooded head, about 4 heads tall in total, a lean narrow body, thin arms and long thin legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a lightly armoured crossbowman of an invading army, about as tall as a slim young man and thinner than the other soldiers. A deep dark crimson hood (#8E1F2A) over a small dark iron skullcap (#2E3138), the face hidden in shadow except for two small glowing red eyes (#FF3B30). A grey cloth mask over the lower face. A dark brown leather jerkin, and over it a short tattered dark crimson tabard from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A quiver of red-tipped bolts on his back, brown leather gloves, a plain leather belt, tall brown leather boots. He holds a heavy wooden crossbow with a dark iron bow, a taut string and a foot stirrup at its front tip, loaded with a bolt whose tip is red.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing alert, crossbow held across his body, tip pointing down and forward); walk step 1 (right foot forward); walk step 2 (feet passing, body at its highest); walk step 3 (left foot forward).
Row 2: walk step 4 (feet passing on the other side); alert (spotting the player: head snapping up, body jolting, the red eyes flaring brighter); stepping back (a long step backwards away from the player, still facing right, crossbow raised defensively); aiming (crossbow raised level to his shoulder, pointing straight ahead, leaning into it, one eye along the bolt, a thin bright red glint on the bolt tip: a clear warning pose).

The crossbowman looks exactly the same in every pose: same hood, same mask, same clothes, same colours, same emblem, same crossbow. The crossbow is in both his hands in every pose. Light, wary, careful movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `crossbow_fight.png`: shoot, reload, hurt, death and the bolt (attach `crossbow_move.png`)

```
Use the attached image as the exact design of the character: the same crossbowman, the same size, colours, outline and style, nothing changed. Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 7 times, plus his crossbow bolt alone in the last cell, in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the crossbow) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large hooded head, about 4 heads tall in total, a lean narrow body, thin arms and long thin legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a lightly armoured crossbowman of an invading army, about as tall as a slim young man and thinner than the other soldiers. A deep dark crimson hood (#8E1F2A) over a small dark iron skullcap (#2E3138), the face hidden in shadow except for two small glowing red eyes (#FF3B30). A grey cloth mask over the lower face. A dark brown leather jerkin, and over it a short tattered dark crimson tabard from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A quiver of red-tipped bolts on his back, brown leather gloves, a plain leather belt, tall brown leather boots. He holds a heavy wooden crossbow with a dark iron bow, a taut string and a foot stirrup at its front tip.

The 8 cells, left to right, top to bottom:
Row 1: shooting (the recoil: crossbow kicking up, body rocked back, the string slack, no bolt on the crossbow, a small puff of dust in front of it); reloading 1 (crossbow tip on the ground in front of him, one foot in its stirrup, bent over, pulling the string back with both hands: an opening); reloading 2 (standing up, setting a new red-tipped bolt on the crossbow); hurt (knocked back, head thrown back, arms flung out).
Row 2: stagger (stumbling backwards, nearly falling); falling (collapsing backwards, the crossbow slipping from his hands); dead (lying flat on his back on the ground, crossbow beside him, the red eyes dark); the crossbow bolt alone, large and horizontal, pointing right: a dark wooden shaft, dark grey fletching at the back, and a sharp iron head with a glowing red tip (#FF3B30).

The crossbowman looks exactly the same in every pose: same hood, same mask, same clothes, same colours, same emblem, same crossbow. The crossbow is in his hands in every pose until he falls. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

---

## 5. Lantern moth (the flyer)

A forest bug from the Elderwood. It hovers in the air with its abdomen glowing like a lantern, notices Rey, pulls back with a clear wind-up, then swoops down and stings. After the sting it has to beat its wings hard to climb back up, which is Rey's opening.

Its poses come in **two sheets of 8**, like the soldiers'. Make `moth_fly.png` first, pick the best, and attach it when you make `moth_fight.png`, so it stays the same. Save both in `Characters/Moth/`. (Rewritten 2026-12-03; the old single 16-pose sheet and the parts sheet are dropped. Glowing dust and sparks are made in the game.)

### `moth_fly.png`: hover, fly, notice and rise

```
Creature pose sheet for a 2D side-scrolling action game enemy. One single original flying creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, strict side view facing right, its body drawn at the same height in the middle of every cell. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a wing tip or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a lantern moth, a forest insect about as big as a young man's upper body. A round, fuzzy dark teal body (#1E4A4F) with a large, round glowing pale-teal abdomen (#8FF0E0) that lights up like a lantern. A small head with two big round black eyes, each with a single white highlight. Two long curled feathery antennae. A short curved dark stinger under the tip of the abdomen. Two pairs of large, slightly ragged, translucent wings, dark slate blue with pale teal veins and a soft glow along their edges. Six thin dark legs tucked under the body. Eerie but a little cute.

The 8 poses, left to right, top to bottom:
Row 1: hovering, wings fully up; hovering, wings halfway down; hovering, wings fully down; hovering, wings halfway up.
Row 2: flying forward, wings up (body tilted forward, wings swept back); flying forward, wings down (the same tilt); noticing the player (body upright and still, antennae straight up and forward, eyes wide, abdomen glowing much brighter); rising (body tilted up, wings beating hard and blurred, legs dangling, climbing back into the air).

The moth looks exactly the same in every pose: same body, same colours, same glow, same wings and antennae. Light, floating, fluttering movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows, no text, no labels, no numbers, no border.
```

### `moth_fight.png`: swoop, sting, hurt and death (attach `moth_fly.png`)

```
Use the attached image as the exact design of the creature: the same lantern moth, the same size, colours, outline and style, nothing changed. Creature pose sheet for a 2D side-scrolling action game enemy. One single original flying creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, strict side view facing right, its body drawn in the middle of every cell (the last pose lies at the bottom of its cell). Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a wing tip or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a lantern moth, a forest insect about as big as a young man's upper body. A round, fuzzy dark teal body (#1E4A4F) with a large, round glowing pale-teal abdomen (#8FF0E0) that lights up like a lantern. A small head with two big round black eyes, each with a single white highlight. Two long curled feathery antennae. A short curved dark stinger under the tip of the abdomen. Two pairs of large, slightly ragged, translucent wings, dark slate blue with pale teal veins and a soft glow along their edges. Six thin dark legs tucked under the body. Eerie but a little cute.

The 8 poses, left to right, top to bottom:
Row 1: swoop wind-up (pulled back and up, wings raised high and spread wide, abdomen curled forward under the body with the stinger pointing ahead, glowing at its brightest: a clear warning pose); swooping dive 1 (diving forward and down, wings half folded back); swooping dive 2 (a fast streak forward and down, wings folded tight along the body, antennae flat back); stinging (abdomen thrust forward, stinger out, legs spread wide).
Row 2: hurt (knocked back, wings crumpled, glow flickering dimmer); stunned (tilted on its side, wings uneven, eyes squeezed shut, glow dim); dying (falling, wings limp and drooping upwards, glow fading); dead (lying on its back at the bottom of the cell, legs curled up, wings flat, glow out).

The moth looks exactly the same in every pose: same body, same colours, same wings and antennae. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows, no text, no labels, no numbers, no border.
```

---

## 6. Walker bug (the forest walker)

A beetle from the Elderwood's bug nest, the forest's walker (`E` on the room grids). It crawls along the ground with moss and tiny mushrooms growing on its shell, and glows with the nest's spore pink (`#FF8FD1`, the colour of danger and the nest). When it notices Rey it rears up, then crouches and lunges to bite; after the bite its mandibles stick in the ground for a moment, which is Rey's opening. Its mossy shell can hunker down to guard against strikes.

Its poses come in **two sheets of 8**, like the other enemies'. Make `bug_move.png` first, pick the best, and attach it when you make `bug_fight.png`, so it stays the same. Save both in `Characters/Bug/`. (Written 2026-12-03.)

### `bug_move.png`: idle, crawl, notice and scuttle

```
Creature pose sheet for a 2D side-scrolling action game enemy. One single original crawling creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a leg or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a moss beetle, a forest bug low and long, about as tall as a young man's hip and twice as long as it is tall. A big rounded domed shell, very dark green-brown (#1F2A22), with a soft cap of bright moss on top (#5E8C3A) and two or three tiny pale mushrooms growing from it. Along the seam of the shell, a row of small round spots that glow spore pink (#FF8FD1). A small low head under the front of the shell with two small glowing spore-pink eyes, two short bent antennae, and a pair of big curved dark mandibles like pincers. Six thin, jointed, spiky dark legs (three on the near side, three on the far side). Creepy but readable, not gory.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing low, mandibles closed, antennae twitching); crawl step 1; crawl step 2; crawl step 3 (the legs moving in alternating groups of three, the shell bobbing slightly).
Row 2: crawl step 4; noticing the player (rearing up on its back legs, front legs raised, mandibles wide open, the pink spots and eyes flaring brighter); scuttle 1 (a fast low run, body pressed close to the ground, legs blurred, leaning forward); scuttle 2 (the same run, the other legs forward).

The bug looks exactly the same in every pose: same shell, same moss and mushrooms, same colours, same glowing spots, mandibles and legs. A creeping crawl; a fast, nasty scuttle. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `bug_fight.png`: lunge, bite, guard, hurt and death (attach `bug_move.png`)

```
Use the attached image as the exact design of the creature: the same moss beetle, the same size, colours, outline and style, nothing changed. Creature pose sheet for a 2D side-scrolling action game enemy. One single original crawling creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a leg or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a moss beetle, a forest bug low and long, about as tall as a young man's hip and twice as long as it is tall. A big rounded domed shell, very dark green-brown (#1F2A22), with a soft cap of bright moss on top (#5E8C3A) and two or three tiny pale mushrooms growing from it. Along the seam of the shell, a row of small round spots that glow spore pink (#FF8FD1). A small low head under the front of the shell with two small glowing spore-pink eyes, two short bent antennae, and a pair of big curved dark mandibles like pincers. Six thin, jointed, spiky dark legs (three on the near side, three on the far side). Creepy but readable, not gory.

The 8 poses, left to right, top to bottom:
Row 1: lunge wind-up (crouched low and pulled back on its back legs, mandibles spread as wide as they go, the pink spots and eyes blazing at their brightest: a clear warning pose); lunge bite (thrown forward through the air in a long low leap, legs stretched out, mandibles snapping shut in front of it); stuck (landed, head down, mandibles dug into the ground, back end raised, legs scrabbling: an opening); shell guard (hunkered flat to the ground, head, mandibles and legs pulled in under the shell, only the mossy dome showing, the spots dimmed).
Row 2: hurt (knocked back, shell tipped up, legs flailing, a spot flickering); flipped (lying on its back, stunned, legs kicking in the air, soft pale belly showing); dying (curling up, legs folding in, the glow fading); dead (lying on its back, legs curled tight, mandibles open, every spot and eye dark).

The bug looks exactly the same in every pose: same shell, same moss and mushrooms, same colours, same glowing spots, mandibles and legs. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
