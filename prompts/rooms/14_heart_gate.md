# Heart Gate

The demo's last room: the door to the Heart of the Forest, an ancient round door in a ring of giant roots, with four key slots. Rey puts in the first Heart key and gains the high jump and wall jump; then he sees the way north, high on a rock wall at the top right, which only those open. The demo ends here. 40 x 34 tiles, a little taller than wide.

- **Status:** not painted yet. It was on the map as a gray box until 2026-11-28 and comes back after the gameplay work (`docs/GDD.md`, section 11). The layout below is a first plan; it can change when we build the room.
- **Attach as style references:** the Bug Nest's painting (once it exists) and the Elderwood Edge's.
- **Settings:** 20:17, for example 2400 x 2040 px (about 6:5). If your tool can't do that, use 5:4 or 1:1. The biggest size your tool makes; make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
2D side-scrolling game environment: a sacred hidden clearing deep in an ancient forest at night, where a giant round door is set into a ring of enormous roots: the door to the Heart of the Forest. It is the next room to the right of the attached pictures. Use exactly the same art style, line work and level of detail as the attached pictures, but a new place. Straight-on side view with no perspective, like a painted stage set. 20:17 ratio, a little taller than wide.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: the door, roots, rocks, moss, ferns. Everything far away is soft misty shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: ancient, sacred and calm after the dark of the nest, full of wonder. Deep blue night with soft teal mist. The door glows: thin lines of warm gold light (#F2C46B) leak from its seams and from its four key slots, and soft spirit-cyan motes (#7FF3FF) drift around it. No other strong lights.

COLOURS: deep teal and slate-blue mist, paler with distance; dark brown roots and bark; grey-green old stone; near-black earth; warm gold in the door's seams; pale cyan motes. Things near the viewer are clearly darker than the mist.

THE GROUND AND THE WAY ON: all earth below the ground is near black with roots and stones, and every flat place has a fringe of moss and small ferns along its top edge. Every place to stand is completely flat and level, never slopes or stairs.
- 0-60% of the image width: a flat open floor of mossy earth and old flagstones, 88% of the way down the image, coming in from the left edge through a low tunnel of roots.
- 20-55%: the door, the centre of the picture: a giant round door of carved dark wood and old stone, as tall as half the image, its bottom at floor level, set into a ring of enormous twisting roots that grow around it like a frame. Around its centre, four key slots in a ring, each a different simple shape (a leaf, a drop, a flame, a star), carved into the door, the first one glowing faintly. Carved patterns of roots and leaves on the door, with no letters or words.
- 60-100%: a high cliff of dark rock and roots rises from the floor to near the top of the image. On it, places to stand, each far apart: one low flat rock ledge 70% of the way down at 64-74%; then nothing for a long way; then a flat ledge 28% of the way down at 80-100%, leading out of the right edge into misty forest, clearly far too high to reach with a normal jump.
- 60-100% at floor level: the floor carries on at 88% of the way down to the foot of the cliff.

BACKGROUND: a ring of enormous ancient tree trunks fading into teal mist, a soft gap of starry night sky above the door, and far up in the upper right, beyond the high ledge, a pale glow of the forest's heart.

SCALE: a grown person would be one eleventh of the image height. The tunnel on the left is at least one and a half times as tall as that person.

IMPORTANT: the floor is flat and clear in front of the door. The door is closed and complete. Hanging roots and vines are complete, clearly separated, and have only plain misty background behind them. Far things have no dark outlines. No people, no animals, no insects, no text, letters or runes, no interface, no light shafts, no border.
```

## 2. Short version

```text
side view of a 2D platformer room, a sacred clearing in an ancient forest at night, hand-painted and hand-inked, dark ink outlines in front, soft teal mist without outlines behind; a giant round carved door set into a ring of enormous roots, warm gold light leaking from its seams and four key slots in a ring, pale cyan motes; flat mossy floor with old flagstones coming in from a root tunnel on the left; on the right a tall dark rock cliff with one low ledge and one very high ledge leading out at the top right; starry sky above the door, calm and full of wonder, no characters, no text --ar 20:17
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, buildings, UI, HUD, text, letters, runes, symbols on the floor, logo, watermark, frame, bright daylight, orange sunset, moon disc, light rays, fog in front of objects, slopes, stairs, curved ground, open door
```

## Before you keep it, check

- The floor is flat from the left edge to the foot of the cliff.
- The door is round, closed, in the middle, with four different key slots in a ring and no writing.
- The cliff's high ledge at the top right is clearly out of reach, and leads out of the picture.
- The gold glow is only in the door's seams and slots.
- The far background has no dark outlines, and nothing is cut off at the top.
