# Bug Nest

The cave under the roots where the Elderwood's bugs breed. Rey comes in high on the left from the hollow's cave mouth, climbs down root platforms to the cave floor, and destroys the nest: a huge pulsing pod hanging from the roots in the middle. With the nest gone, the web that seals the tunnel on the right falls, and the way to the Heart Gate opens. 60 x 34 tiles, taller than one screen.

- **Status:** not painted yet. It was on the map as a gray box until 2026-11-28 and comes back after the gameplay work (`docs/GDD.md`, section 11). The layout below is a first plan; it can change when we build the room.
- **Attach as style references:** the Vault's painting (`art_sources/rooms/dusk/vault.png`: an underground room with a soft back wall) and the Elderwood Hollow's (once it exists, else the Elderwood Edge's).
- **Settings:** 16:9 (2880 x 1632 px or larger), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
2D side-scrolling game environment: a giant insect nest in a cave under the roots of an ancient forest, seen as a cutaway, with no sky. Use the same art style, line work and level of detail as the attached pictures, but a new place. Straight-on side view with no perspective, like a painted stage set. 16:9 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything that can be stood on or touched (rock ledges, root platforms, the nest, egg clusters, webs, hanging roots) has a clear dark ink outline and rich small detail. The back wall of the cave is different: painted soft, dark and slightly blurred, with no dark outlines and little detail, so everything in front of it stands out clearly. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: dark, damp and alive, threatening but beautiful. No daylight. The light comes from the nest itself: soft spore-pink glow from egg clusters and glowing fungi, and a stronger pulsing pink glow from the nest in the middle. Thick white webs, slimy dark rock, roots hanging from the ceiling like curtains.

COLOURS: deep purple and near-black rock (#140B1F), dark violet back wall (#2A1838), muted violet roots, off-white webs, spore pink (#FF8FD1) and soft violet (#C86AD0) for every glow. No blue sky, no green leaves.

LAYOUT, left to right (percent of image width). Every place to stand is completely flat and level, with short vertical drops between them, never slopes or stairs. All rock below the floor is near black.
- 0-14%: Rey comes in high on the left: a flat rock ledge 50% of the way down, at the end of a low tunnel at the left edge framed by roots and webs.
- 12-30%: four thick flat root platforms step down from the ledge to the floor, each about one person's height below the last: 60%, 69%, 78% and 86% of the way down.
- The cave floor is flat, 92% of the way down, from 20% to 100% of the width, lumpy slimy rock with a fringe of glowing pink fungi and small eggs along its top edge.
- 30-45%: egg clusters and webs at the back; one wide flat rock shelf 70% of the way down, reachable from the floor.
- 45-75%: the nest, the centre of the picture: a huge organic pod as tall as a third of the image, hanging from a knot of thick roots in the ceiling, its bottom 62% of the way down, well above the floor. Its skin is ribbed and leathery, with glowing pink veins and a soft light inside. The floor under it is wide, flat and open: a place to fight, empty in front.
- 75-86%: another flat rock shelf 72% of the way down, with egg clusters on the wall behind it.
- 86-100%: at floor level, a round tunnel leads out of the right edge, sealed by a thick curtain of white webs from top to bottom.

CEILING: dark rock with stalactites and hanging roots at the top of the image, softly painted, nothing cut off.

SCALE: a grown person would be one eleventh of the image height. Every tunnel is at least one and a half times as tall as that person.

IMPORTANT: the floor is flat and clear, with nothing standing in front of it. The nest, the hanging roots and the web curtain are complete and clearly separated, with only the plain soft back wall behind them. The back wall has no dark outlines. No people, no animals, no insects, no text, letters or symbols, no interface, no light shafts, no border, no gore, no blood.
```

## 2. Short version

```text
side view cutaway of a 2D platformer room, a giant insect nest in a dark purple root cave, hand-painted and hand-inked, dark ink outlines on ledges, roots and webs, soft dark violet back wall without outlines; left: high rock ledge and four flat root platforms stepping down to a flat cave floor; middle: a huge ribbed organic pod with glowing pink veins hanging from ceiling roots above an open floor; right: a round tunnel sealed by a thick web curtain; glowing pink egg clusters and fungi, stalactites, hanging roots, spore pink and violet glow, no sky, no characters, no text --ar 16:9
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, insects, spiders, monsters, sky, daylight, green leaves, UI, HUD, text, letters, symbols, logo, watermark, frame, light rays, fog in front of objects, detailed back wall, dark outlines on the back wall, slopes, stairs, gore, blood
```

## Before you keep it, check

- The floor is flat from 20% of the width to the right edge.
- The ledge high on the left and the four root platforms down to the floor are easy to see.
- The nest hangs clear of the floor, in the middle, with open floor under it.
- The tunnel on the right is sealed by a web curtain from top to bottom.
- The pink glow comes from the nest, the eggs and the fungi only.
- The back wall is soft, with no outlines.
