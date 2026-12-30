# Village Lane

The four villagers, three houses, a well, and the big tree to climb with a lore tablet on its lookout. 60 x 23 tiles.

- **Status:** painted. In the game: `art_sources/rooms/dusk/village_lane.png`, cut into moving layers.
- **Attach as style references:** Rey's Home's painting.
- **Settings:** 60:23 (2880 x 1104 px), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
Wide panoramic 2D side-scrolling game environment: a lane of houses in a small forest village at dusk. It is the next room to the right of the attached picture. Use exactly the same art style, colours, line work, light and level of detail as the attached picture, but a completely new place: do not repeat its hut, willow, river or tree. Straight-on side view with no perspective, like a painted stage set. Very wide image, 60:23 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: planks, shingles, stones, bark, hundreds of small leaves. Everything far away is soft blue mist shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: the same quiet blue-green dusk, a little later. No sun in view, only a faint pale glow low in the mist on the left. Cool light from the upper left. Warm amber only from windows and lanterns. Cozy and lived in, slightly mysterious.

COLOURS: deep teal and slate-blue mist that gets paler with distance, dark green and muted violet leaves, near-black earth, amber windows. Leaf edges are dark green, never the same blue as the sky.

LAYOUT, left to right (percent of image width). The walkable ground is one flat, level dirt path, 78% of the way down the image, unbroken from the left edge to the right edge. Below it is near-black earth with roots and stones; its top edge has a fringe of small leaves.
- 0-5%: the end of a dark rocky arch with hanging roots. Its grassy top is 48% of the way down, and an open passage leads out of the picture under it, at path level.
- 7-21%: a low wide cottage with a sagging shingled roof, stone base, round-topped door, two glowing windows, flower boxes and a smoking chimney.
- 23-27%: a stone well with a small shingled roof and a hanging bucket. An old handcart with sacks stands beside it.
- 28-30%: a crooked wooden pole with a hanging caged lantern.
- 32-43%: a tall narrow two-storey house of planks and timber with a steep pointed roof whose tip curls over, a glowing round attic window, a wooden balcony, and a blank hanging shop sign on an iron bracket.
- 44-52%: a clothesline between two posts, with four plain cloths hanging in the open air. A bench and a barrel below it.
- 55-80%: a huge old tree, very different from the one in the attached picture: two thick trunks twisted together, trunk at 67%, its crown touching the top of the image. It has four flat-topped places to stand, like giant steps, each clearly visible and never hidden by leaves: a low branch reaching left (57-65%, 64% of the way down), a branch reaching right (70-79%, 51% down), a branch reaching left (56-65%, 38% down), and a small wooden lookout platform at the top (64-73%, 26% down) with a short upright carved stone tablet standing on it. Moss, ivy, hanging vines and one small hanging lantern.
- 81-92%: a small round house with a mossy domed roof, a round door, one glowing window, a wooden porch and a stack of firewood.
- 93-100%: a wooden village gate: two tall posts and a crossbeam with two hanging lanterns, open at path level, the path continuing out of the picture.

BACKGROUND: dark slate-blue cloudy sky, misty fir forest, and on the right half the village's centre far away in the mist: a big main house, a tall watchtower and small lit houses. No windmill.

SCALE: a grown person would be one eighth of the image height, and every door is a little taller than that. Keep the path clear and empty in front of everything.

IMPORTANT: things that hang (lanterns, sign, cloths, bucket, vines, moss) have only misty background behind them, not walls or trunks. Smoke rises over open sky. Every object is complete. No people, no animals, no text or letters, no interface, no light shafts, no border.
```

## 2. Short version

```text
wide panoramic side view of a 2D platformer room, a lane of cozy houses in a forest village at blue-green dusk, hand-painted and hand-inked, dark ink outlines in front, soft blue mist without outlines behind, flat level dirt path across the whole image, rocky arch at the left edge, low shingled cottage, stone well and handcart, crooked lantern pole, tall narrow house with curled pointed roof and balcony, clothesline with plain cloths, huge twin-trunked twisted tree with four flat step-like platforms and a stone tablet on the top one, small round mossy house, wooden gate with lanterns at the right edge, misty fir forest and distant watchtower, amber windows, no people, no text --ar 60:23
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, UI, HUD, text, letters, logo, watermark, frame, river, lake, willow, windmill, bright daylight, orange sunset, sun disc, light rays, fog in front of objects
```

## Before you keep it, check

- The path is flat and reaches both edges.
- The four tree platforms are easy to see, each about one person's height above the last.
- The hanging things have mist behind them, so I can make them swing.
- The far background has no dark outlines. That's what made the clean cut possible.
- The picture is as big as your tool allows. Yours was 2012 px wide and the room is 2880. An upscaler helps, as long as it doesn't change the drawing.
