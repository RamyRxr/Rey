# Rey's Home

Rey's start: the river with a jetty and an old boat, his hut, his garden, a swing, and the big tree to climb. 60 x 23 tiles. Leads east to Village Lane.

- **Status:** painted. In the game: `art_sources/rooms/dusk/reys_home.png`, cut into moving layers.
- **Attach as style references:** Nothing: this was the first painting, the one that set the style.
- **Settings:** 60:23 (2880 x 1104 px), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
Wide panoramic 2D side-scrolling game environment: the complete first room of a dark fantasy platformer, a riverside home at the edge of a forest village at dusk. Straight-on side view with no perspective, like a painted stage set. Very wide image, 60:23 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Smooth ink outlines that swell and taper, soft painted gradients inside the shapes, rounded organic curves, clean readable silhouettes, rich small details. Foliage is dense masses of hundreds of small overlapping leaves, dark underneath and lighter on top, scattered with tiny glowing specks. Tree trunks twist like braided ropes. No 3D look, no flat vector look, no photo textures.

LIGHT AND MOOD: a quiet blue-green dusk, melancholic, mysterious and cozy. A pale glow sits low behind the distant forest, one third from the left. A thin pale-cyan rim of light follows the upper-left edge of every shape. Soft light shafts slant down from the upper left, mist pools near the ground, glowing spores drift in the air. The only warm light is amber, from the hut's windows and one lantern.

COLOURS: deep teal and blue-green shadows, slate-blue haze that gets paler with distance, forest green and muted violet in the leaves, near-black ground, pale-cyan highlights, amber light.

LAYOUT, left to right (percent of image width). The walkable ground is one flat, level line, 78% of the way down the image, broken only by the river. Below it is near-black earth with roots and stones; its top edge has a fringe of small leaves and grass.
- 0-20%: an ancient weeping willow at the left edge, twisted trunk leaning right, long branches arching over the water, a thick curtain of hanging fronds.
- 3-23%: a calm shallow river with a bright surface line. A wooden jetty on posts reaches over it from the right bank, level with the ground. A half-sunk old rowing boat, reeds, cattails, one mossy rock.
- 31-35%: a barrel and a stacked pile of firewood.
- 35-45%: the hero's home, a tall narrow round hut of wooden planks on a stone footing, half the image tall. Steep shingled cone roof whose tip curls over into a hook, crooked smoking chimney pipe, a glowing round window with a cross, a small glowing square window, an arched wooden door.
- 48%: a crooked pole bent into a hook with a hanging caged lantern.
- 54-69%: a small garden with a crooked fence, leafy cabbages and tall flowers with heavy drooping heads.
- 62-97%: a huge old climbing tree, trunk at 79%, its crown touching the top of the image. Flared roots, knots, shelf fungi, climbing ivy, hanging moss and vines. Two thick branches are flat on top so a person can stand on them: a low one reaching left (68-77%), 17% of the image height above the ground, and a high one reaching right (80-90%), 35% above the ground. A rope swing hangs from the low branch. The leaves never hide these two branches.
- 92%: a crooked wooden signpost with two blank arrow boards.
- 97-100%: a dark rocky overhang with hanging roots, above an open passage leading out of the picture.

DEPTH, back to front: dark slate sky; pale misty fir-forest silhouettes; on the right half, distant hills with a windmill, small pointed village huts with lit windows and a tall watchtower; darker trees and bushes; the room itself, sharpest and highest in contrast; near-black blurred leaves framing the corners.

SCALE: a grown person would be one eighth of the image height, and the hut's door is a little taller than that. Keep the path clear for a character to run and jump. No people, no animals, no text, no interface.
```

## 2. Short version

```text
wide panoramic side view of a 2D platformer room at blue-green dusk, hand-painted and hand-inked, smooth tapered ink outlines, soft painted gradients, dense foliage of small outlined leaves with glowing specks; left: ancient weeping willow over a shallow river, wooden jetty, half-sunk boat; middle: tall narrow plank hut, cone roof with a curled hook tip, glowing round window, smoking chimney, lantern pole; garden with drooping flowers; right: huge twisted climbing tree with two flat-topped branches and a rope swing, signpost, rocky overhang; misty fir forest, windmill and village huts behind; flat near-black ground, teal, slate blue and violet, amber window light, light shafts, floating spores, strong depth layers, no characters, no text --ar 60:23
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, low poly, flat vector art, photo, photorealistic, pixel art, anime, perspective, isometric, top-down, people, characters, animals, monsters, UI, HUD, text, logo, watermark, frame, bright daylight, orange sunset, blurry midground
```


## Before you keep it, check

- The ground is one flat line from the left edge to the right edge, broken only by the river.
- The hut's door is a little taller than a person.
- The big tree's two flat branches are easy to see, never hidden by leaves.
- The far background has no dark outlines, and nothing is cut off at the top.
- The picture is as large as your tool allows.
