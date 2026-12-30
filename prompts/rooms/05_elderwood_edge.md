# Elderwood Edge

The forest begins: the path steps down to the east, with a hollow log, a thorn pit with a log bridge, and a huge tree to climb with a lore tablet near its top. 3 walker bugs and a lantern moth. 60 x 34 tiles, taller than one screen.

- **Status:** painted. In the game: `art_sources/rooms/dusk/elderwood_edge.png`, cut into moving layers.
- **Attach as style references:** Farmlands' and Rey's Home's paintings.
- **Settings:** 16:9 (2880 x 1632 px or larger), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
2D side-scrolling game environment: the edge of an ancient forest at dusk, where the land steps down into the trees. It is the next room to the right of the first attached picture. Use exactly the same art style, line work, light and level of detail as the attached pictures, but a completely new place: no buildings, no fields. Straight-on side view with no perspective, like a painted stage set. 16:9 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: bark, roots, stones, ferns, moss, hundreds of small leaves. Everything far away is soft blue mist shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: blue-green dusk under big trees, wild and quiet, slightly dangerous. No sun in view. Cool light from the upper left. Small warm lights only: orange glowing mushrooms, a few fireflies, one old lantern. A few broken branches and scratched trunks, as if large insects live here.

COLOURS: teal and slate-blue mist that gets paler with distance, forest green and muted violet leaves, dark brown bark, near-black earth, warm orange mushrooms. Leaves near the viewer are clearly darker or greener than the mist, never the same blue.

THE GROUND: one continuous dirt path that goes down to the right in five flat, level terraces, like giant steps. Each terrace is completely flat. Each drop between two terraces is a short vertical earth bank with roots and stones. All earth below the path is near black with roots and stones, and every terrace has a fringe of moss, ferns and small leaves along its top edge.
- Terrace 1: from 0 to 17% of the image width, 50% of the way down the image.
- Terrace 2: 17 to 33%, 60% of the way down.
- Terrace 3: 33 to 48%, 69% of the way down.
- A pit from 48 to 54%, full of thorny brambles, its bottom 84% of the way down.
- Terrace 4: 54 to 68%, 79% of the way down.
- Terrace 5: 68 to 100%, 88% of the way down, reaching the right edge.

THINGS ON IT, left to right:
- 0-8%: two huge dark trunks frame the way in, with a gap between them at path level, leading out of the picture on the left edge.
- 10-16%: a crooked wooden signpost with two blank boards and an old hanging lantern.
- 18-31%: a fallen mossy log lying flat on terrace 2, hollow, with shelf mushrooms and ferns. A person could stand on top of it.
- 34-47%: the climbing tree, the biggest thing in the picture: a huge old tree growing on terrace 3, its thick twisted trunk at 41%, its crown touching the top of the image. It has five thick flat-topped places to stand, like giant steps, each clearly visible and never hidden by leaves: a branch reaching left at 58% of the way down, a branch reaching right at 48%, a branch reaching left at 38%, a branch reaching right at 28%, and a wide flat platform of woven branches at 18% with a short upright carved stone tablet without any symbols standing on it. Hanging moss, vines and a few glowing orange mushrooms on the trunk.
- 49-53%: thick curled thorn vines in the pit. A long flat branch or fallen trunk lies across the pit like a narrow bridge, level with terrace 3 on its left end.
- 55-67%: big ferns, a cluster of tall glowing orange mushrooms, and one flat-topped boulder.
- 69-88%: an open flat clearing, empty in front, a small fighting area, with stones and low bushes behind it.
- 88-100%: two huge dark trunks with hanging vines, the path running between them and out of the picture on the right edge.

BACKGROUND: a pale misty gap of sky in the upper middle, misty hills and layers of fir and leafy trees getting paler with distance, a faint far waterfall in the mist at 78% of the width.

SCALE: a grown person would be one eleventh of the image height. Every gap to walk through is at least one and a half times as tall as that person.

IMPORTANT: things that hang (lantern, vines, moss) are complete, clearly separated, and have only plain misty background behind them. Far things have no dark outlines. No people, no animals, no insects, no text or letters, no symbols, no interface, no light shafts, no border.
```

## 2. Short version

```text
side view of a 2D platformer room, the edge of an ancient forest at blue-green dusk, hand-painted and hand-inked, dark ink outlines in front, soft blue mist without outlines behind, dirt path going down to the right in five flat terraces like giant steps, huge trunks framing both edges, signpost with lantern, hollow mossy log, enormous twisted climbing tree with five flat step-like branches and a stone tablet on the top one, bramble pit with a log bridge, glowing orange mushrooms, ferns, open clearing on the right, misty forest and faint waterfall behind, no people, no text --ar 16:9
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, buildings, houses, UI, HUD, text, letters, symbols, logo, watermark, frame, bright daylight, orange sunset, sun disc, light rays, fog in front of objects, slopes, stairs, curved ground, overhanging earth
```

## Before you keep it, check

- The path goes **down** to the right in flat steps, with no slopes or stairs.
- It starts around the middle of the left edge and ends near the bottom of the right edge.
- The drops are about one person tall. The exact heights don't matter, because I'll fit the level to the picture.
- The climbing tree's five places to stand are easy to see.
- There's dark earth below the lowest path, at least a tenth of the picture.
- The far background has no dark outlines, and nothing is cut off at the top.
- **Size matters more here:** this room is taller, so a small picture looks softer. Ask for the biggest size your tool has (2880 x 1632 or larger would be ideal).
