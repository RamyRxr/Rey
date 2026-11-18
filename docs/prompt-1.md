Goal: completely rework the visual direction of the game. We are dropping pixel art. The new target is a 2.5D, full-screen HD look inspired by Ori and the Blind Forest / Ori and the Will of the Wisps: smooth, painterly, glowing, atmospheric, alive. The current level looks AI-generated: blocky, full of hard 90° corners, flat colors, and a "cardboard cutout" feel. I want it to look amazing.

## New art direction
- Full HD: base resolution 1920x1080, fullscreen by default, Stretch Mode canvas_items, Aspect keep (or expand), Linear texture filtering with mipmaps. Remove the pixel art settings (Nearest filter, 640x360, pixel snap).
- 2.5D depth: many layers from far background to foreground, each moving at its own speed, with atmospheric perspective (far = lighter, cooler, softer, lower contrast).
- Organic shapes: curved terrain, roots, vines, overhangs, rounded rocks. No boxy walls, no straight edges, no visible tile grid.
- Light as the main storyteller: soft bloom/glow, god rays through the canopy, rim light on the player, glowing plants and mushrooms, pockets of colored light in a dark world.
- Color: cohesive palette with smooth gradients (deep blues/teals in shadow, warm golds/greens in light). No flat fills.
- Life: floating particles (spores, fireflies, dust), swaying grass and leaves, water shimmer, drifting fog.
- Foreground framing: dark, slightly blurred silhouettes of foliage at the screen edges.
- Gameplay readability: the player, enemies and platforms must always stand out clearly against the background.

## Step 1: Decide the 2.5D approach (don't build yet)
Compare these two options for our game, a metroidvania with fast Dead Cells-style movement, built by a solo beginner with AI help:
A) 2D: painted 2D layers (Parallax2D), 2D lights, shaders and particles, terrain built with smooth curved collision shapes.
B) 3D world with 2D gameplay: a 3D scene (meshes, real lighting, depth of field, volumetric fog) with the player locked to a 2D plane.
For each, explain: visual quality, difficulty, performance, how art assets get made, and how it affects the movement code we have. Recommend one and wait for my decision.

## Step 2: Audit and plan (after I choose)
1. Run the game through the Godot MCP and capture screenshots (write a small debug script that saves the viewport to a PNG, then view it).
2. Critique exactly what makes it look AI-generated/cardboard.
3. Write a visual plan: palette (hex values), layer structure, lighting setup, post-processing, shaders, particles, and a list of every art asset needed (with size, purpose and description). Wait for my OK.

## Step 3: Improvement loop
Work in small steps (e.g. resolution and settings → layer structure → terrain shapes → lighting → post-processing → particles → foreground). For each step:
1. Make one focused change.
2. Run the game and capture a screenshot.
3. Critique it honestly against the Ori target:
   - Any hard corners, boxy shapes or visible grid left?
   - Clear depth: foreground / midground / background?
   - Does light guide the eye, with glow and soft shadows?
   - Is the palette cohesive, with gradients instead of flat fills?
   - Does the scene feel alive (motion, particles)?
   - Are the player and platforms easy to read?
4. If it doesn't pass, improve it and repeat. Don't move on until the step is clearly better. Never accept your first result.
5. Commit each step that works.

## Art assets
- Never fake painted art with plain colored polygons or rectangles in code. That's exactly what makes it look cheap.
- What you CAN build in code: shaders, lighting, particles, post-processing, layer setup, placeholder art clearly marked as temporary.
- For real art (backgrounds, trees, rocks, foliage, the character), give me a list of assets with exact sizes and a detailed image prompt for each, written so I can generate them with an AI image tool or paint them myself. Keep the style consistent across all prompts.

## Rules
- Don't break gameplay: collisions, movement and the camera must keep working.
- Keep 60 FPS.
- Show me before/after screenshots at the end of each major step.
- Take your time. Quality matters more than speed.