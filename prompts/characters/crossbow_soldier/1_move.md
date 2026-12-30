# Crossbow soldier: Idle, walk, alert, step back and aim

Crossbow soldier, the village's ranged enemy.

- **What it is:** His look and 8 poses up to the aim. Made: `blender/characters/crossbow_move.png`.
- **Attach:** Optional: `soldier_move.png`, starting the prompt with: "Use the attached image only as a reference for the art style, the army's colours and its emblem. Draw a different soldier, as described below."
- **Save as:** `art_sources/characters/crossbow/crossbow_move.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game enemy. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing right, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the crossbow) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cold rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Stylised proportions: a large hooded head, about 4 heads tall in total, a lean narrow body, thin arms and long thin legs, small feet. Not pixel art, not 3D, not anime, not realistic.

The character: a lightly armoured crossbowman of an invading army, about as tall as a slim young man and thinner than the other soldiers. A deep dark crimson hood (#8E1F2A) over a small dark iron skullcap (#2E3138), the face hidden in shadow except for two small glowing red eyes (#FF3B30). A grey cloth mask over the lower face. A dark brown leather jerkin, and over it a short tattered dark crimson tabard from chest to mid-thigh, bearing a pale emblem of a downward-pointing dagger inside a broken ring. A quiver of red-tipped bolts on his back, brown leather gloves, a plain leather belt, tall brown leather boots. He holds a heavy wooden crossbow with a dark iron bow, a taut string and a foot stirrup at its front tip, loaded with a bolt whose tip is red.

The 8 poses, left to right, top to bottom:
Row 1: idle (standing alert, crossbow held across his body, tip pointing down and forward); walk step 1 (right foot forward); walk step 2 (feet passing, body at its highest); walk step 3 (left foot forward).
Row 2: walk step 4 (feet passing on the other side); alert (spotting the player: head snapping up, body jolting, the red eyes flaring brighter); stepping back (a long step backwards away from the player, still facing right, crossbow raised defensively); aiming (crossbow raised level to his shoulder, pointing straight ahead, leaning into it, one eye along the bolt, a thin bright red glint on the bolt tip: a clear warning pose).

The crossbowman looks exactly the same in every pose: same hood, same mask, same clothes, same colours, same emblem, same crossbow. The crossbow is in both his hands in every pose. Light, wary, careful movement. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no walls, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
