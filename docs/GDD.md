# Rey: Blade of Chaos — Game Design Document

The source of truth for design and numbers. If code and this file disagree, this file wins (or gets updated first).

The story, lore and characters live in [story_bible.md](story_bible.md). This file only repeats the parts of the story that the design depends on.

## 1. Working title

**Rey: Blade of Chaos**

- Godot project name: `Rey`
- This is a working title and can change later. If it changes, update it here, in `AGENTS.md`, and in Project Settings > Application > Config > Name.

## 2. One-line pitch

> Rey, 18 and without memories, crosses four villages to forge a new Blade of Chaos and stop his corrupted uncle and the entity controlling him.

- **Who:** Rey, 18, with no memory. He carries the Blue Dagger and wears a key around his neck.
- **What:** he crosses four villages, defends them from his uncle's army, and forges a new Blade.
- **Why it matters:** his uncle, controlled by an evil entity, wants to rule every village, and the entity wants the power of both daggers.

## 3. Design pillars

Every feature has to serve at least one pillar. If it serves none, it gets cut.

1. **Fast, punchy combat.** It plays like Dead Cells: an attack starts the moment you press the button, every hit lands with weight (hit-stop, screen shake, knockback), and the roll gets you out of trouble. If something feels slow or floaty, fix it before adding anything new.
2. **A dark but hopeful world.** A forest with the glow and depth of Ori and the Will of the Wisps and the mood of Hollow Knight. Hopeful, never cheerful.
3. **Story told through the world.** Rey has no memory, so the player learns the past when he does: through places, short NPC lines and lore tablets.
4. **Exploration that rewards curiosity.** Connected rooms, secrets, and paths you see early but can only reach later. Coming back always pays off.

### What the game is not

- **Not a roguelite:** no procedural levels and no permadeath runs. The rooms are hand-built and the world stays the same.
- **No long intro or cutscenes:** the story comes through the world.
- **Not cheerful:** the tone is hopeful, never cheerful.

## 4. References

| Reference | What we take | What we leave out |
| --- | --- | --- |
| Dead Cells | The game style and combat: fast, fluid, punchy movement and fighting | Its roguelite structure: procedural levels, permadeath runs, starting over after death |
| Ori and the Will of the Wisps | The world and map: one connected forest made of distinct areas that flow into each other. Also the main art reference (see Art below) | Its hand-painted look: Rey is pixel art |
| Hollow Knight | The map and mood: interconnected rooms, paths locked behind abilities, backtracking, a dark atmosphere | Its combat: Rey's combat follows Dead Cells |

### Art

Ori and the Will of the Wisps is the main art reference. Ori is hand-painted and Rey is pixel art (16x16 tiles, a player about 32x48, a palette of 16–32 colors), so we take Ori's mood, light and color, not its painting style:

- a dark, deep forest lit by glowing light sources
- layered backgrounds that give the world depth
- a forest that feels alive and magical

### Music and sound

To be decided later.

## 5. Demo scope (locked)

The demo is Act 1 of the story: Rey wakes up in the West Village, defends it from the army, and earns the first map piece. It lasts about 10 to 15 minutes.

| Element | In the demo |
| --- | --- |
| Level | 1 level: the West Village and the area around it |
| Rooms | 8 to 12 hand-built, connected rooms |
| Opening | Rey wakes with no memory, the key around his neck and the Blue Dagger beside him |
| Weapon | The Blue Dagger, with a 3-hit combo |
| Healing | Blue Dagger healing, with limited charges |
| Save point | Refills the healing charges |
| Ability unlock | Wall jump, which opens a path the player saw earlier |
| Enemies | 3 army types: walker, flyer, ranged |
| Boss | The army commander leading the attack on the village, with 2 phases |
| Story | The army attacks and Rey defends the village. Lore tablets hint at the Blade and the two daggers |
| UI | HUD and main menu |
| Ending | Map piece 1 of 4, then a short screen: Rey sets out to find the other villages |

**Not in the demo:** anything that isn't in this table. That includes the other three villages, the other abilities (dash, double jump, dagger armor), the Red Dagger, the Blade of Space, the Blade of Chaos, and any fight with the uncle or the entity. New ideas wait until the demo is finished.
