# Village Square

The save crystal, the hall with its locked trapdoor down to the Storage Cellar, the watchtower to climb, the windmill behind. 3 sword soldiers and 2 crossbowmen. 60 x 23 tiles.

- **Status:** painted. In the game: `art_sources/rooms/dusk/village_square.png`, cut into moving layers.
- **Attach as style references:** Rey's Home's and Village Lane's paintings.
- **Settings:** 60:23 (2880 x 1104 px), the biggest size your tool makes. Make several and keep the best.
- **Tools:** the main prompt suits ChatGPT, Gemini, Flux and similar; the short version suits Midjourney (`--ar` is Midjourney's setting: remove it elsewhere).

## 1. Main prompt

```text
Wide panoramic 2D side-scrolling game environment: the main square of a small forest village at dusk. It is the next room to the right of the attached pictures. Use exactly the same art style, colours, line work, light and level of detail as the attached pictures, but a completely new place: do not repeat their houses, trees, well or gate. Straight-on side view with no perspective, like a painted stage set. Very wide image, 60:23 ratio.

STYLE: hand-painted and hand-inked 2D art by a single artist. Everything near the viewer has a clear dark ink outline and rich small detail: planks, shingles, stones, moss, small leaves. Everything far away is soft blue mist shapes with no dark outlines. No 3D look, no photo textures, no pixel art.

LIGHT AND MOOD: the same quiet blue-green dusk, a little later. No sun in view. Cool light from the upper left. Warm amber only from windows and lanterns, and one pale-cyan glow from the crystal. The heart of the village: proud, welcoming, slightly mysterious.

COLOURS: deep teal and slate-blue mist that gets paler with distance, dark green and muted violet leaves, near-black earth, amber windows. Roofs and leaves are clearly darker than the sky and never the same blue.

LAYOUT, left to right (percent of image width). The walkable ground is one flat, level path of worn paving stones, 82% of the way down the image, unbroken from the left edge to the right edge. Below it is near-black earth with roots and stones, with a fringe of small leaves and grass along its top edge.
- 0-5%: a low mossy stone wall and a wooden post with a hanging lantern. The path comes in from the left edge, open.
- 6-19%: a covered market stall and a small house side by side. The stall has a striped cloth roof, crates, baskets and pumpkins. The house has a round-topped door, one glowing window and a smoking chimney. The stall's roof and the house's roof edge are flat enough for a person to stand on.
- 21-25%: a tall pale-cyan glowing spirit crystal standing on a low mossy stone base, with a few small glowing mushrooms.
- 26-54%: the open village square, an empty fighting area. Only the flat paving in front; behind it only soft misty background and, at 40%, one far, misty notice post. Two thin ropes of small coloured cloth flags and little lanterns hang high across this space, at 25-30% of the way down, between a pole at 27% and the main house.
- 54-79%: the main house, the biggest building in the village, as tall as 70% of the image: two storeys of dark timber and stone, a steep shingled roof with a curled tip, a big glowing round window, a wide balcony along the front at 50% of the way down, banners without symbols, and a smoking chimney. Its ground floor is a cutaway with no front wall: we look straight into a warm hall with a fireplace, a long table against the back wall, shelves and hanging pots. The path continues as the hall's flat floor with no steps and no walls across it, open on both sides. In the floor at 66-69% is a closed wooden trapdoor with iron bands and a big lock, flush with the floor.
- 81-92%: a tall wooden watchtower reaching almost to the top of the image, with a pointed roof and a warm lantern at the top. Its open wooden frame has five flat platforms that a person can stand on, alternating left and right, at 68%, 54%, 40% and 26% of the way down, and the lookout deck at 14%. Each platform is wide, clearly visible and not hidden by anything. A thick mossy tree branch with leaves comes in from the top edge just above the tower.
- 94-100%: a wooden arch over the path with a hanging wheat wreath, a low fence and some hay, and the open path leading out to the fields.

BACKGROUND: dark slate-blue cloudy sky, misty fir forest, hills, and in the open space between 28% and 50% a big windmill with four clear sails on a hill, with misty fields and small lit houses around it.

SCALE: a grown person would be one eighth of the image height. Every door is one and a third times as tall as that person.

IMPORTANT: things that hang (lanterns, flags, wreath, banners, pots, vines) and the windmill's sails are complete, clearly separated, and have only plain background behind them. The windmill is fully visible, with nothing in front of it. Smoke rises over open sky. Far things have no dark outlines. No people, no animals, no text or letters, no symbols, no interface, no light shafts, no border.
```

## 2. Short version

```text
wide panoramic side view of a 2D platformer room, the main square of a forest village at blue-green dusk, hand-painted and hand-inked, dark ink outlines in front, soft blue mist without outlines behind, flat level paved path across the whole image, market stall and small house on the left, pale-cyan glowing crystal on a stone base, wide empty square with a misty windmill behind it, big two-storey timber main house with open cutaway hall, wide balcony and round window, trapdoor in the floor, tall wooden watchtower with five alternating platforms, wooden arch to the fields on the right edge, hanging flags and lanterns, amber windows, no people, no text --ar 60:23
```

## 3. Negative prompt (if your tool has a box for it)

```text
3D render, CGI, flat vector art, photo, pixel art, anime, perspective, isometric, top-down, people, characters, animals, UI, HUD, text, letters, symbols, logo, watermark, frame, river, lake, willow, bright daylight, orange sunset, sun disc, light rays, fog in front of objects, stairs on the path, objects in the middle of the square
```

## Before you keep it, check

- The path is flat from the left edge to the right edge, including through the main house.
- The square (about a quarter of the picture) is empty. Kobo's fight needs the room.
- The watchtower's platforms are easy to see, with about one person's height between them.
- The windmill is fully visible, so its sails can turn.
- **Doors are taller than a person.** They were too short last time.
- The far background has no dark outlines, and nothing is cut off at the top.
- The picture is as large as your tool allows.
