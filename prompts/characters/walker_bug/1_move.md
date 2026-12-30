# Walker bug: Idle, crawl, notice and scuttle

Walker bug, the Elderwood's walker, a moss beetle from the bug nest.

- **What it is:** Its look and 8 moving poses. Made: `blender/characters/bug_move.png`.
- **Attach:** Nothing: this is the first sheet.
- **Save as:** `art_sources/characters/bug/bug_move.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Creature pose sheet for a 2D side-scrolling action game enemy. One single original crawling creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a leg or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a moss beetle, a forest bug low and long, about as tall as a young man's hip and twice as long as it is tall. A big rounded domed shell, very dark green-brown (#1F2A22), with a soft cap of bright moss on top (#5E8C3A) and two or three tiny pale mushrooms growing from it. Along the seam of the shell, a row of small round spots that glow spore pink (#FF8FD1). A small low head under the front of the shell with two small glowing spore-pink eyes, two short bent antennae, and a pair of big curved dark mandibles like pincers. Six thin, jointed, spiky dark legs (three on the near side, three on the far side). Creepy but readable, not gory.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing low, mandibles closed, antennae twitching); crawl step 1; crawl step 2; crawl step 3 (the legs moving in alternating groups of three, the shell bobbing slightly).
Row 2: crawl step 4; noticing the player (rearing up on its back legs, front legs raised, mandibles wide open, the pink spots and eyes flaring brighter); scuttle 1 (a fast low run, body pressed close to the ground, legs blurred, leaning forward); scuttle 2 (the same run, the other legs forward).

The bug looks exactly the same in every pose: same shell, same moss and mushrooms, same colours, same glowing spots, mandibles and legs. A creeping crawl; a fast, nasty scuttle. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
