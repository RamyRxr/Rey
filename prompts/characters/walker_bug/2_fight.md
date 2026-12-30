# Walker bug: Lunge, bite, guard, hurt and death

Walker bug, the Elderwood's walker, a moss beetle from the bug nest.

- **What it is:** The lunge with its wind-up, stuck (its opening), the shell guard, flipped, hurt and death. Made: `blender/characters/bug_fight.png`.
- **Attach:** `bug_move.png`.
- **Save as:** `art_sources/characters/bug/bug_fight.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Use the attached image as the exact design of the creature: the same moss beetle, the same size, colours, outline and style, nothing changed. Creature pose sheet for a 2D side-scrolling action game enemy. One single original crawling creature drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even a leg or an antenna) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Not pixel art, not 3D, not anime, not realistic.

The creature: a moss beetle, a forest bug low and long, about as tall as a young man's hip and twice as long as it is tall. A big rounded domed shell, very dark green-brown (#1F2A22), with a soft cap of bright moss on top (#5E8C3A) and two or three tiny pale mushrooms growing from it. Along the seam of the shell, a row of small round spots that glow spore pink (#FF8FD1). A small low head under the front of the shell with two small glowing spore-pink eyes, two short bent antennae, and a pair of big curved dark mandibles like pincers. Six thin, jointed, spiky dark legs (three on the near side, three on the far side). Creepy but readable, not gory.

The 8 poses, left to right, top to bottom:
Row 1: lunge wind-up (crouched low and pulled back on its back legs, mandibles spread as wide as they go, the pink spots and eyes blazing at their brightest: a clear warning pose); lunge bite (thrown forward through the air in a long low leap, legs stretched out, mandibles snapping shut in front of it); stuck (landed, head down, mandibles dug into the ground, back end raised, legs scrabbling: an opening); shell guard (hunkered flat to the ground, head, mandibles and legs pulled in under the shell, only the mossy dome showing, the spots dimmed).
Row 2: hurt (knocked back, shell tipped up, legs flailing, a spot flickering); flipped (lying on its back, stunned, legs kicking in the air, soft pale belly showing); dying (curling up, legs folding in, the glow fading); dead (lying on its back, legs curled tight, mandibles open, every spot and eye dark).

The bug looks exactly the same in every pose: same shell, same moss and mushrooms, same colours, same glowing spots, mandibles and legs. Every attack has a big, readable wind-up. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no plants, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
