# Elderwood Hollow

A sunken hollow among giant roots, darker and stranger than the forest before it: dead pale trees, webs and the first egg sacs. Rey drops into the hollow, crosses its floor (a place to fight), and climbs a wall of roots to the cave mouth of the bug nest, high on the right. 60 x 34 tiles, taller than one screen.

- **Status:** not painted yet. It was on the map as a gray box until 2026-11-28 and comes back after the gameplay work (`docs/GDD.md`, section 11). The layout below is a first plan; it can change when we build the room.
- **Attach as style references:** the Deep Elderwood's painting (once it exists, else the Elderwood Edge's) and Rey's Home's.
- **Settings:** 16:9 (2880 x 1632 px or larger), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
2D side-scrolling game environment: a sunken hollow deep in an ancient forest at night, darker and stranger than the woods around it, close to a giant insect nest. It is the next room to the right of the first attached picture. Use exactly the same art style, line work, light and level of detail as the attached pictures, but a new place: no buildings. Straight-on side view with no perspective, like a painted stage set. 16:9 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: bark, giant roots, stones, webs, moss, small leaves. Everything far away is soft misty shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: deep night, uneasy and strange, quieter than anywhere before. Cool light from the upper left. Few leaves: many trees here are dead, pale grey and twisted like old bones. Thick white webs stretch between roots and branches. Small clusters of round egg sacs cling to the roots, glowing soft spore pink. Deep scratches cut into the bark.

COLOURS: slate-blue and violet mist that gets paler with distance; pale grey dead wood; dark brown living bark; near-black earth; off-white webs; soft spore pink (#FF8FD1) only in the egg sacs and in a glow from the cave mouth on the right. Things near the viewer are clearly darker than the mist, never the same colour.

THE GROUND: all earth below the ground is near black with roots and stones, and every flat place has a fringe of dead leaves, moss and small ferns along its top edge. Every place to stand is completely flat and level, with short vertical banks between them, never slopes or stairs.
- 0-18% of the image width: the forest floor, 88% of the way down the image, coming in from the left edge between two huge dark trunks.
- 18-26%: a short step down, 93% of the way down.
- 26-62%: the floor of the hollow, wide, flat and open, 96% of the way down, scattered with dead leaves and a few bones of small animals at the back, with webs between the roots behind it. A good place to fight, empty in front.
- 62-82%: a high wall of tangled giant roots rises to the right, with four thick flat-topped roots to stand on, each about one person's height above the last: 84%, 72%, 61% and 50% of the way down.
- 82-100%: at the top of the root wall, a flat rocky ledge 50% of the way down leads into a dark cave mouth at the right edge, framed by roots and thick webs, with a soft pink glow coming from deep inside. Below the ledge, a sheer wall of roots and rock down to the floor.
- Above the hollow, at 30-55%, a dead pale tree leans across, with one flat broken branch 70% of the way down that a person could stand on.

BACKGROUND: a dark gap of night sky in the upper middle, layers of dead and living trees fading into violet mist, a faint pink haze low on the right.

SCALE: a grown person would be one eleventh of the image height. Every gap to walk through, and the cave mouth, is at least one and a half times as tall as that person.

IMPORTANT: webs and hanging roots are complete, clearly separated, and have only plain misty background behind them. Far things have no dark outlines. No people, no animals, no insects, no text or letters, no symbols, no interface, no light shafts, no border.
```

## 2. Short version

```text
side view of a 2D platformer room, a sunken hollow in an ancient forest at night, hand-painted and hand-inked, dark ink outlines in front, soft slate-blue and violet mist without outlines behind; pale dead twisted trees, thick white webs, glowing pink egg sacs on giant roots; left: forest floor stepping down into a wide flat open hollow; right: a wall of giant roots with four flat roots to climb, up to a rocky ledge and a dark cave mouth glowing pink inside; flat level places to stand, near-black earth, eerie and strange, strong depth layers, no characters, no text --ar 16:9
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, spiders, buildings, houses, UI, HUD, text, letters, symbols, logo, watermark, frame, bright daylight, orange sunset, moon disc, light rays, fog in front of objects, slopes, stairs, curved ground, gore, blood
```

## Before you keep it, check

- Every place to stand is flat, with short drops between them, no slopes.
- The floor comes in from the left near the bottom, like the Deep Elderwood's.
- The hollow's floor is wide, flat and empty in front.
- The four roots up the wall and the ledge to the cave mouth are easy to see.
- The pink glow is only in the egg sacs and the cave mouth.
- The far background has no dark outlines, and nothing is cut off at the top.
