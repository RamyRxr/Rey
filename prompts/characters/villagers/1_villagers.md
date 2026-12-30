# Villagers: the four in Village Lane

The four people of the West Village who stand in Village Lane (the grid's `N`). They have known Rey since a villager found him by the river six years ago. The village is under attack, so they are worried and keep close to their houses; they talk to Rey as he passes. Four different people, so each reads at a glance: an old woman, the old man who is the village elder, a big woodcutter, and a young girl.

- **What it is:** one sheet with all four, each in two poses: standing (row 1) and talking (row 2). Each villager stays in their own column. Not made yet.
- **Attach:** Rey's movement sheet (`art_sources/characters/Rey/Movement poses.png`), and start the prompt with: "Use the attached image only as a reference for the art style, the line work, the proportions and the colours. Draw four different people, as described below."
- **Save as:** `art_sources/characters/villagers/villagers.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game: four different original villagers of a small forest village, each drawn twice, in a neat grid of 2 rows and 4 columns. Each column is one villager: the top row shows them standing, the bottom row talking. Evenly spaced, full body, strict side view facing left, the feet of each row standing on the same invisible ground line, every person at their own consistent size in both rows. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so each silhouette reads instantly even when small. Slightly stylised proportions: large heads, about 3.5 to 4 heads tall in total, simple faces with two small dark oval eyes with a tiny white highlight and no drawn nose. Not pixel art, not 3D, not anime, not realistic. Their clothes are worn, patched village clothes in muted earthy colours: browns, moss green, dusty blue, faded ochre and cream. No red or crimson anywhere.

The four villagers, left to right:
1. An old woman, small and a little bent, about as tall as a young man's shoulder. A dusty-blue shawl over a long brown dress, a cream apron, a cloth headscarf with grey hair peeking out, a woven basket of bread on her arm.
2. The village elder, an old man, thin and tall, with a long white beard and bushy eyebrows, a deep moss-green hooded robe with a rope belt, leaning on a gnarled wooden staff taller than himself, a small glowing amber lantern hanging from the staff's top.
3. A big strong woodcutter, a head taller and much broader than a young man, a short brown beard, a faded ochre shirt with rolled sleeves, a dark leather vest and boots, a wood axe resting on his shoulder with its head behind him.
4. A young girl of about ten, small, with two short dark braids, a cream tunic and a short dusty-blue cloak, holding a small cloth doll.

Row 1, standing: each one standing still, a little worried, looking toward the left.
Row 2, talking: the same four, each one talking with a small natural gesture: the old woman with one hand raised, the elder lifting his free hand, the woodcutter with one hand open toward the viewer, the girl hugging her doll and looking up.

Each villager looks exactly the same in both of their poses: same face, same clothes, same colours, same things carried. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
