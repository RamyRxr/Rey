# Farmlands

The farmer by his barn, a hayloft, wheat with a scarecrow, a pond with a jetty, an apple tree. A sword soldier, a crossbowman and 3 walker bugs. 60 x 23 tiles.

- **Status:** painted. In the game: `art_sources/rooms/dusk/farmlands.png`, cut into moving layers.
- **Attach as style references:** Village Square's and Rey's Home's paintings.
- **Settings:** 60:23 (2880 x 1104 px), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
Wide panoramic 2D side-scrolling game environment: farmland at the edge of a forest village at dusk. It is the next room to the right of the first attached picture. Use exactly the same art style, line work, light and level of detail as the attached pictures, but a completely new place: do not repeat their houses, trees, crystal or watchtower. Straight-on side view with no perspective, like a painted stage set. Very wide image, 60:23 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: planks, straw, stones, wheat stalks, small leaves. Everything far away is soft blue mist shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: the same blue-green dusk as the attached pictures, calm and open, a lot of sky. No sun in view. Cool light from the upper left, warm amber only from lanterns and windows. Something has been eating the crops: a few chewed leaves and broken stalks, slightly uneasy.

COLOURS: deep teal and slate-blue sky and mist that gets paler with distance, golden and straw-coloured wheat and hay near the viewer, dark green and muted violet leaves, near-black earth. Roofs and leaves are clearly darker than the sky and never the same blue.

LAYOUT, left to right (percent of image width). The walkable ground is one flat, level dirt path, 79% of the way down the image, broken only by the pond. Below it is near-black earth with roots and stones, with a fringe of straw, grass and small leaves along its top edge.
- 0-6%: a low fence with a wooden post and a hanging lantern. The path comes in from the left edge, open.
- 7-21%: a big open-fronted barn of dark timber with a sagging shingled roof. Its ground floor is open, with stacked hay, tools, sacks and one hanging lantern against the back wall, and a wide hayloft floor sticks out at 55% of the way down, flat and strong enough for a person to stand on. A rope with a wooden pulley and hook hangs from the roof beam, over open air at the barn's right side.
- 22-27%: a wooden cart piled with hay, flat on top, and two round hay bales, one on top of the other.
- 28-44%: a tall wheat field behind the path, hundreds of separate golden stalks with heavy heads, about as tall as a person. A scarecrow with a ragged coat and a pointed hat stands in it at 36%, taller than the wheat, with plain misty sky behind it.
- 45-58%: an open stretch of path with rows of cabbages and pumpkins behind it, a low fence, and some chewed leaves and broken stalks. This part is empty in front, a small fighting area.
- 59-61%: a wooden post with a small hanging bell and a water barrel.
- 62-76%: a calm shallow pond with a bright surface line, lily pads, reeds and cattails, and one mossy rock. A short plank jetty reaches over it from the left bank at path level. Two flat stepping stones stand in the water, level with the path.
- 77-88%: an old apple tree with a thick twisted trunk, a round crown and two thick flat-topped branches that a person can stand on, one to the left at 56% of the way down and one to the right at 40% of the way down, both clearly visible and not hidden by leaves. A ladder leans on it, baskets of apples stand below it, and a tin lantern hangs from the left branch.
- 89-100%: the start of the forest: two huge dark trunks, the first at 91% and the second at the right edge, with hanging moss and vines, roots and ferns. The path runs between them and out of the picture, open.

BACKGROUND: a wide dark slate-blue cloudy sky, rolling misty hills with far fields and tiny lit farmhouses, misty fir forest getting denser toward the right, and between 44% and 57% one large misty windmill on a hill with four clear sails, bigger and closer than the one in the attached picture, with nothing in front of it.

SCALE: a grown person would be one eighth of the image height. Every door and opening is at least one and a third times as tall as that person.

IMPORTANT: things that hang (lanterns, bell, hook, vines, moss) and the windmill's sails are complete, clearly separated, and have only plain misty background behind them. Far things have no dark outlines. No people, no animals, no insects, no text or letters, no symbols, no interface, no light shafts, no border.
```

## 2. Short version

```text
wide panoramic side view of a 2D platformer room, farmland at blue-green dusk, hand-painted and hand-inked, dark ink outlines in front, soft blue mist without outlines behind, flat level dirt path across the whole image, open timber barn with hayloft on the left, hay cart and bales, tall golden wheat field with a scarecrow, rows of cabbages and pumpkins, small pond with jetty, reeds and stepping stones, old apple tree with two flat branches and a ladder, two huge forest trunks at the right edge, large misty windmill on a hill, amber lanterns, no people, no text --ar 60:23
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, crows, UI, HUD, text, letters, symbols, logo, watermark, frame, bright daylight, orange sunset, golden sky, sun disc, light rays, fog in front of objects, steps or slopes on the path
```

## Before you keep it, check

- The path is flat, at the same height on both sides of the pond, and reaches both edges.
- **There's enough dark earth below the path:** about a fifth of the picture. The last two pictures had a little too little.
- The sky is blue, not gold or orange.
- The windmill is fully visible, with sky behind its sails.
- The hayloft, both branches, the stepping stones and the jetty are easy to see.
- The middle (45-58%) is clear, because the first bugs attack there.
- The picture is as large as your tool allows.
