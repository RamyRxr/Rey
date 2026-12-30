# Farmer

The farmer of the Farmlands, who stands by his barn (the grid's `F`) and gives Rey a small quest. A sturdy middle-aged man, worried for his farm while the soldiers and the bugs are about.

- **What it is:** his look and 8 poses: standing and breathing, talking, pointing (where the trouble is), worried, waving, leaning on his pitchfork, and startled. Not made yet.
- **Attach:** Rey's movement sheet (`art_sources/characters/Rey/Movement poses.png`), and start the prompt with: "Use the attached image only as a reference for the art style, the line work, the proportions and the colours. Draw a different person, as described below." If the villagers' sheet exists, attach it too, so he looks like one of them.
- **Save as:** `art_sources/characters/farmer/farmer.png`, then cut it into frames (`blender/build_character.py`, see `docs/visual_plan.md`, section 11.4).
- **Settings:** the biggest image your tool makes (1536 x 1024 or larger). A plain pale grey background is fine: it gets removed.

## Prompt

```text
Character pose sheet for a 2D side-scrolling action game. One single original character drawn 8 times in a neat grid of 2 rows and 4 columns, evenly spaced, every pose at exactly the same size and proportions, full body, strict side view facing left, the feet of each row standing on the same invisible ground line. Each pose sits wholly inside its own cell with clear empty space around it: no part of one pose (not even the pitchfork) reaches into another cell.

Art style: hand-drawn dark fairytale game art. Bold, clean, dark ink outline of even weight around every shape. Simple flat colour shapes, each with one soft shadow tone and a thin cool rim light on the back edge. Very little interior detail, so the silhouette reads instantly even when small. Slightly stylised proportions: a large head, about 4 heads tall in total, a simple face with two small dark oval eyes with a tiny white highlight and no drawn nose. Not pixel art, not 3D, not anime, not realistic.

The character: a farmer of a small forest village, a sturdy middle-aged man, a little taller and broader than a young man, with a round weathered face, a thick dark-brown moustache and short messy hair under a wide-brimmed straw hat with a frayed edge. A faded ochre shirt with rolled sleeves, a patched moss-green waistcoat, brown trousers held by braces, a cloth tied at his neck, and muddy leather boots. He carries a long wooden pitchfork with three iron tines. Muted earthy colours: straw yellow, ochre, moss green, browns. No red or crimson anywhere.

The 8 poses, left to right, top to bottom:
Row 1: standing (pitchfork upright beside him, held in one hand); standing and breathing in (shoulders and chest slightly raised); talking (his free hand open in front of him, mid-word); pointing far away with his free arm outstretched, telling where the trouble is.
Row 2: worried (one hand rubbing the back of his neck, head tilted down); waving hello with his free hand raised high; leaning on his pitchfork with both hands on its handle, relaxed; startled (jumping back a little, eyes wide, the hat tipped up, both hands gripping the pitchfork in front of him).

The farmer looks exactly the same in every pose: same face, same hat, same clothes, same colours, same pitchfork. Plain flat pale grey background (#D9D9D9), or transparent if possible. No ground, no scenery, no shadows on the floor, no text, no labels, no numbers, no border.
```
