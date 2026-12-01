# Character prompts

Prompts for the demo's characters, written 2026-12-01. Each character gets **pose sheets**: its look and every key pose. The poses are cut out and played frame by frame (`docs/visual_plan.md`, section 11.4).

**The parts sheets are no longer needed** (decided 2026-12-01, after Rey's): his parts came out at the wrong scale with pieces missing, while his pose sheets were consistent enough to animate frame by frame. Their prompts stay below in case a rig is ever wanted.

**How to use them**
1. Make each character's pose sheet. Pick the result you like best. If you make a second sheet for the same character, attach the first as a reference image, so it stays the same.
2. Save the images in a `characters/` folder in the project, named as below (`characters/rey_poses_move.png` and so on).
4. If the tool can't make a transparent background, the plain pale grey one is fine: it gets removed.

| Order | Character | Images |
| --- | --- | --- |
| 1 | Rey | `rey_poses_move.png`, `rey_poses_combat.png`, `rey_parts.png` |
| 2 | Kobo (boss) | `kobo_move.png`, `kobo_axe.png`, `kobo_hook.png` |
| 3 | Sword soldier (walker) | `soldier_sword_poses.png`, `soldier_sword_parts.png` |
| 4 | Crossbow soldier (ranged) | `soldier_crossbow_poses.png`, `soldier_crossbow_parts.png` |
| 5 | Lantern moth (flyer) | `flyer_moth_poses.png`, `flyer_moth_parts.png` |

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

A foot soldier of the uncle's army. He patrols, spots Rey, and charges.

### `soldier_sword_poses.png`

```
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 16 times in a neat grid of 4 rows and 4 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large helmeted head, about 4 heads tall in total, a stocky body, thin arms and legs. Not pixel art, not 3D, not anime, not realistic.

The character: a foot soldier of an invading army, a little taller and broader than a young man. A rounded iron helmet with a wide brim that hides the face in deep shadow, where only two small glowing red eyes show (#FF3B30). A padded dark grey gambeson, a dented iron breastplate, and a short tattered dark crimson tabard (#8E1F2A) with a pale emblem of a downward-pointing dagger inside a broken ring. Brown leather gloves and boots. In his right hand a plain short iron sword, on his left arm a small round wooden shield with an iron rim.

The 16 poses, left to right, top to bottom:
Row 1: idle standing guard; walk step 1; walk step 2; walk step 3.
Row 2: walk step 4; alert (spotting the player: head snapping forward, body jolting, a small burst of red light at his eyes); charge run 1 (leaning forward, sword held out ahead); charge run 2.
Row 3: attack wind-up (sword raised high behind his head, a clear warning pose); slash (sword swung down in front of him); recovering (sword low, off balance); blocking (shield raised in front, crouched).
Row 4: hurt (knocked back, helmet tipped); stagger (stumbling backwards, arms out); falling down; lying dead on the ground (sword beside him, the red eyes dark).

The soldier looks exactly the same in every pose: same helmet, same armour, same colours, same sword and shield. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `soldier_sword_parts.png` (attach the pose sheet)

```
Character parts sheet for 2D cut-out (puppet) animation with bones. Use the attached image as the exact design of the character: the same character, colours, outline and style, nothing changed.

The character: a foot soldier of an invading army with a rounded wide-brimmed iron helmet hiding his face in shadow, two small glowing red eyes (#FF3B30), a padded dark grey gambeson, a dented iron breastplate, a short tattered dark crimson tabard (#8E1F2A) with a pale emblem of a downward dagger inside a broken ring, brown leather gloves and boots, a short iron sword and a small round wooden shield. Art style: hand-drawn dark fairytale game art, bold clean dark ink outline of even weight, simple flat colours with one soft shadow tone and a thin cold rim light.

Draw his body taken apart into separate pieces, laid out flat on the sheet, all in strict side view facing right, at the same scale as the assembled character, with generous empty space between pieces so no piece touches or overlaps another. Each limb piece is complete and has rounded, slightly extended ends at the joints, so the pieces overlap cleanly when rotated.

The pieces: the helmet with the shadowed face; the pair of glowing red eyes; the torso with the breastplate; the tabard; the near upper arm; the near forearm; the near hand gripping; the far upper arm; the far forearm; the far hand; the near thigh; the near shin; the near boot; the far thigh; the far shin; the far boot; the sword alone; the shield alone.

In the top left corner, a small fully assembled soldier standing in a neutral pose, as a guide. Plain flat pale grey background (#D9D9D9), or transparent if possible. No text, no labels, no numbers, no border, no shadows.
```

---

## 4. Crossbow soldier (the ranged enemy)

A lighter soldier who keeps his distance and shoots bolts.

### `soldier_crossbow_poses.png`

```
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 16 times in a neat grid of 4 rows and 4 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. In the last cell, the crossbow bolt alone, large, as a separate object.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large head, about 4 heads tall in total, a lean body, thin arms and legs. Not pixel art, not 3D, not anime, not realistic.

The character: a lightly armoured crossbowman of an invading army, about as tall as a young man and thinner than the other soldiers. A deep dark crimson hood (#8E1F2A) over a small iron skullcap, the face hidden in shadow except for two small glowing red eyes (#FF3B30). A grey cloth mask over the lower face, a dark leather jerkin, a short crimson tabard with a pale emblem of a downward-pointing dagger inside a broken ring, a quiver of bolts on his back, brown leather gloves and tall boots. He holds a heavy wooden crossbow with an iron bow and a red-tipped bolt.

The 16 cells, left to right, top to bottom:
Row 1: idle (crossbow held across his body); walk step 1; walk step 2; walk step 3.
Row 2: walk step 4; alert (spotting the player, head snapping up, red glow at his eyes); stepping back to keep his distance; aiming (crossbow raised to his shoulder, leaning in, a thin red glint on the bolt tip: a clear warning pose).
Row 3: shooting (recoil, the crossbow kicking up, a small puff in front of it); reloading 1 (crossbow tip on the ground, foot in its stirrup, pulling the string back); reloading 2 (setting a new bolt in place); hurt (knocked back).
Row 4: stagger (stumbling backwards); falling down; lying dead on the ground (crossbow beside him, the red eyes dark); the crossbow bolt alone, pointing right, with a glowing red tip.

The crossbowman looks exactly the same in every pose: same hood, same clothes, same colours, same crossbow. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```

### `soldier_crossbow_parts.png` (attach the pose sheet)

```
Character parts sheet for 2D cut-out (puppet) animation with bones. Use the attached image as the exact design of the character: the same character, colours, outline and style, nothing changed.

The character: a lightly armoured crossbowman of an invading army with a deep dark crimson hood (#8E1F2A) over a small iron skullcap, his face in shadow with two small glowing red eyes (#FF3B30), a grey cloth mask on the lower face, a dark leather jerkin, a short crimson tabard with a pale emblem of a downward dagger inside a broken ring, a quiver of bolts on his back, brown leather gloves and tall boots, and a heavy wooden crossbow with an iron bow. Art style: hand-drawn dark fairytale game art, bold clean dark ink outline of even weight, simple flat colours with one soft shadow tone and a thin cold rim light.

Draw his body taken apart into separate pieces, laid out flat on the sheet, all in strict side view facing right, at the same scale as the assembled character, with generous empty space between pieces so no piece touches or overlaps another. Each limb piece is complete and has rounded, slightly extended ends at the joints, so the pieces overlap cleanly when rotated.

The pieces: the hooded head with the shadowed face; the pair of glowing red eyes; the torso with the jerkin and tabard; the quiver with bolts; the near upper arm; the near forearm; the near hand gripping; the far upper arm; the far forearm; the far hand gripping; the near thigh; the near shin; the near boot; the far thigh; the far shin; the far boot; the crossbow alone, unloaded; the crossbow's string as a separate thin piece; one bolt alone with a glowing red tip.

In the top left corner, a small fully assembled crossbowman standing in a neutral pose, as a guide. Plain flat pale grey background (#D9D9D9), or transparent if possible. No text, no labels, no numbers, no border, no shadows.
```

---

## 5. Lantern moth (the flyer)

A forest bug from the Elderwood. It hovers, then swoops at Rey.

### `flyer_moth_poses.png`

```
Creature pose sheet for a 2D side-scrolling action game enemy. One single original creature drawn 16 times in a neat grid of 4 rows and 4 columns, evenly spaced with clear space around each pose, every pose at exactly the same size and proportions, strict side view facing right, each drawn in the middle of its cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a lantern moth, a forest insect about as big as a young man's upper body. A round, fuzzy dark teal body (#1E4A4F) with a large glowing pale-teal abdomen (#8FF0E0) that lights up like a lantern. A small head with two big round black eyes with a single white highlight each, two long curled feathery antennae, and a short curved stinger under the abdomen. Two pairs of large, slightly ragged, translucent wings, dark slate blue with pale teal veins and a soft glow at the edges. Six thin dark legs tucked under the body. Eerie but a little cute.

The 16 poses, left to right, top to bottom:
Row 1: hovering, wings fully up; hovering, wings halfway down; hovering, wings fully down; hovering, wings halfway up.
Row 2: flying forward (body tilted forward, wings swept back); noticing the player (antennae straight up, abdomen glowing brighter); swoop wind-up (pulled back and up, wings raised high, stinger curled forward: a clear warning pose); swooping dive (diving forward and down, wings folded back).
Row 3: stinging (stinger thrust forward, legs spread); recovering upwards (wings beating hard, rising); hurt (knocked back, wings crumpled, glow flickering); stunned spinning (tilted on its side).
Row 4: dying (falling, wings limp, glow fading); lying dead on the ground (on its back, legs curled, glow out); a single wing alone, open, as a separate object; a small burst of glowing pale-teal dust, as a separate effect.

The moth looks exactly the same in every pose: same body, same colours, same wings and antennae. Plain flat pale grey background (#D9D9D9), or transparent if possible. No scenery, no shadows, no text, no labels, no numbers, no border.
```

### `flyer_moth_parts.png` (attach the pose sheet)

```
Creature parts sheet for 2D cut-out (puppet) animation with bones. Use the attached image as the exact design of the creature: the same creature, colours, outline and style, nothing changed.

The creature: a lantern moth with a round fuzzy dark teal body (#1E4A4F), a large glowing pale-teal abdomen (#8FF0E0), a small head with two big round black eyes, two long curled feathery antennae, a short curved stinger, two pairs of large ragged translucent dark slate-blue wings with pale teal veins, and six thin dark legs. Art style: hand-drawn dark fairytale game art, bold clean dark ink outline of even weight, simple flat colours with one soft shadow tone and a thin cold rim light.

Draw it taken apart into separate pieces, laid out flat on the sheet, all in strict side view facing right, at the same scale as the assembled creature, with generous empty space between pieces so no piece touches or overlaps another. Each piece is complete and has rounded, slightly extended ends where it joins the body, so the pieces overlap cleanly when rotated.

The pieces: the head with its eyes; the near antenna; the far antenna; the thorax; the abdomen without its glow; the abdomen's glow alone, as a soft light shape; the stinger; the near front wing; the near back wing; the far front wing; the far back wing; three near legs, each separate; three far legs, each separate.

In the top left corner, a small fully assembled moth hovering with its wings up, as a guide. Plain flat pale grey background (#D9D9D9), or transparent if possible. No text, no labels, no numbers, no border, no shadows.
```
