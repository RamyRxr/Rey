# Deep Elderwood

The forest past the Elderwood Edge, deeper and older. Rey comes in on the left at the Edge's lowest path, wades a dark hollow, and either keeps to the ground or climbs a giant tree's roots to a high branch walkway. Bugs live here, and a faint pink glow far to the east hints at their nest. 60 x 34 tiles, taller than one screen.

- **Status:** not painted yet. It was on the map as a gray box until 2026-11-28 and comes back after the gameplay work (`docs/GDD.md`, section 11). The layout below is a first plan; it can change when we build the room.
- **Attach as style references:** the Elderwood Edge's painting (`art_sources/rooms/dusk/elderwood_edge.png`) and Rey's Home's.
- **Settings:** 16:9 (2880 x 1632 px or larger), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
2D side-scrolling game environment: deep inside an ancient forest at night, older, darker and quieter than its edge. It is the next room to the right of the first attached picture. Use exactly the same art style, line work, light and level of detail as the attached pictures, but a new place: no buildings, no paths made by people. Straight-on side view with no perspective, like a painted stage set. 16:9 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: bark, giant roots, stones, ferns, moss, hundreds of small leaves. Everything far away is soft misty shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: deep blue night under enormous trees, still and eerie, a little dangerous. No moon in view. Cool light from the upper left. Small lights only: pale cyan glowing fungi on the roots, a few fireflies, and far away on the right, a faint pink-violet glow deep in the trees, as if something lives there. Thin scratches on the bark and a few broken branches, as if large insects pass this way.

COLOURS: deep teal and slate-blue mist that gets paler with distance, touched with violet far away; dark green and muted violet leaves; dark brown bark; near-black earth; pale cyan fungi; one faint spot of soft pink on the far right. Leaves near the viewer are clearly darker or greener than the mist, never the same blue.

THE GROUND: all earth below the ground is near black with roots and stones, and every flat place has a fringe of moss, ferns and small leaves along its top edge. Every place to stand is completely flat and level, with short vertical banks between them, never slopes or stairs.
- 0-22% of the image width: the forest floor, 88% of the way down the image, coming in from the left edge between two huge dark trunks.
- 22-36%: a shallow dark hollow with still black water and reeds, its flat bottom 93% of the way down; the floor on both sides of it is at 88%.
- 36-60%: the roots of a giant tree rise like a hill, in three thick flat-topped root ledges stepping up to the right: 76%, 64% and 52% of the way down. The tree's huge trunk stands at 55%, its crown beyond the top of the image.
- 58-82%: a long, thick, flat branch of that tree reaches right like a high walkway, 46% of the way down, with hanging moss and vines below it. At its right end, two flat root steps lead back down: 60% and 74% of the way down.
- 60-100%: under the walkway, the forest floor carries on at 88% of the way down: a small open clearing with low ferns and a cluster of pale glowing fungi, then out of the picture at the right edge between two huge dark trunks.

BACKGROUND: layer after layer of enormous misty tree trunks and dark firs, getting paler with distance, a soft gap of night sky in the upper left, and the faint pink-violet glow far away low on the right.

SCALE: a grown person would be one eleventh of the image height. Every gap to walk through is at least one and a half times as tall as that person. The root ledges are each about one person's height above the last.

IMPORTANT: things that hang (moss, vines) are complete, clearly separated, and have only plain misty background behind them. Far things have no dark outlines. No people, no animals, no insects, no text or letters, no symbols, no interface, no light shafts, no border.
```

## 2. Short version

```text
side view of a 2D platformer room deep in an ancient forest at night, hand-painted and hand-inked, dark ink outlines in front, soft blue-violet mist without outlines behind; left: forest floor between huge trunks, a shallow dark hollow of still water; middle: giant tree roots rising in three flat root ledges to a long flat high branch walkway with hanging moss; under it a clearing with pale cyan glowing fungi; far right a faint pink-violet glow in the trees; flat level places to stand, near-black earth, teal and slate blue, dark green and violet leaves, fireflies, strong depth layers, no characters, no text --ar 16:9
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, buildings, houses, paths, UI, HUD, text, letters, symbols, logo, watermark, frame, bright daylight, orange sunset, moon disc, light rays, fog in front of objects, slopes, stairs, curved ground, overhanging earth
```

## Before you keep it, check

- Every place to stand is flat, with short drops between them, no slopes.
- The floor comes in from the left at about the same height as the Elderwood Edge's lowest path (near the bottom).
- The three root ledges and the high branch walkway are easy to see, each about one person's height above the last.
- The pink glow is faint and far away, not a light in the room.
- There's dark earth below the floor, at least a tenth of the picture.
- The far background has no dark outlines, and nothing is cut off at the top.
