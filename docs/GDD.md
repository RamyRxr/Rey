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

The demo is Act 1 of the story: Rey defends the West Village from the uncle's army and earns the first map piece. It lasts about 10 to 15 minutes.

| Element | In the demo |
| --- | --- |
| Level | 1 level: the West Village and the area around it |
| Rooms | 8 to 12 hand-built, connected rooms |
| Opening | Rey, 18, already lives in the West Village. He talks to the villagers, then heads into the forest to clear the bugs attacking the farms |
| Weapon | The Blue Dagger, with a 3-hit combo |
| Healing | Blue Dagger healing, with limited charges |
| Save point | Refills the healing charges |
| Ability unlock | Wall jump, which opens a path the player saw earlier |
| Enemies | 3 types: walker, flyer, ranged. Bugs in the forest, the uncle's soldiers in the village (which type is which is still open) |
| Boss | Kobo, the commander of the army attacking the village, with 3 phases |
| Story | While Rey is in the forest, the army attacks. He fights his way back through the village and defeats Kobo. Lore tablets hint at the Blade and the two daggers |
| UI | HUD and main menu |
| Ending | Kobo's key opens a hidden room in the village's main house, where Rey finds map piece 1 of 4. Then a short screen: Rey sets out to find the other villages |

**Not in the demo:** anything that isn't in this table. That includes the other three villages, the other abilities (dash, double jump, dagger armor), the Red Dagger, the Blade of Space, the Blade of Chaos, and any fight with the uncle or the entity. New ideas wait until the demo is finished.

## 6. World and lore

The world has no name. These are its places:

- **The Mountain Blade:** the mountain, named after the founder's victory over the entity. **Mountain Head Village** is at the top.
- **Whisperfall Woods:** the forest on the mountainside, below Mountain Head Village.
- **The river:** flows from the mountain down to the Elderwood. It is the only way there, and the entity's pit is near it.
- **The Elderwood:** the great forest of the four villages, the **West Village** among them, with the **Heart of the Forest** at its center.

What went wrong:

1. Rey's great-great-grandfather forged the Blade and, with the Blue Dagger (heals) and the Red Dagger (destroys), defeated an evil entity that tried to take Mountain Head Village. He hid the Blade inside the mountain. The entity survived in a pit near the river.
2. Both daggers passed down his bloodline together: his son held both, then his grandson. Neither could use both at once: only the founder ever had.
3. Rey's father and uncle split them: the Blue Dagger went to the father, the Red to the uncle. Trapped in the entity's pit, the uncle became the first since the founder to use both daggers at once, and saved his brother. Afterwards, each brother kept his own dagger.
4. A fragment of the entity moved into the uncle's head and whispered until he grew obsessed. He took the Blade from its chamber, used it with his Red Dagger as the Blade of Destruction, and destroyed Mountain Head Village.
5. Rey's parents fled into Whisperfall Woods with Rey, then 12, and sent him down the river in a boat with the Blue Dagger and the key. A local found him near the river and brought him to the West Village, where he woke up with no memory.
6. Six years later, the uncle has five armies. Four attack the four villages at the same time, and the fifth stays at Mountain Head Village.

## 7. The demo's story

Rey is 18 and has lived in the West Village for six years, ever since a local found him by the river with no memory of his life before. He has taken care of himself since he was 12 and helps around the village, so everyone there knows him. The demo starts on an ordinary day: Rey talks to the villagers, then goes into the forest to kill the bugs attacking the farms. While he is away, Kobo's army attacks the village, sent to find the Blue Dagger after someone saw it there. Rey fights his way back, defeats Kobo, and uses the key Kobo carried to open a hidden room in the village's main house, where he finds the first map piece.

## 8. Characters

### Rey

- **Who:** the hero, 18. He remembers nothing from before he was 12.
- **Wants:** to find out who he is, and to protect the villages.
- **Weapon:** the Blue Dagger, with a 3-hit combo. He wears a key around his neck.
- **Look:** to be designed later (tasks 35 and 36).

### Kobo (boss)

- **Who:** the commander of one of the uncle's five armies, the one sent to the West Village to find the Blue Dagger.
- **Fight:** 3 phases. In phase 2, Kobo takes out a second weapon and gets angrier. Phase 3 and the numbers are still to be designed (tasks 56 and 57).
- **End:** Kobo dies. Rey takes a key from the body, and it opens the hidden room in the village's main house, where map piece 1 is.
- **Look:** to be designed later (task 55).

## 9. Open questions

- **Bugs and soldiers:** which of the 3 enemy types (walker, flyer, ranged) are forest bugs, and which are the uncle's soldiers?
- **Kobo's key:** how did Kobo get the key to the main house's hidden room? It should also look clearly different from the key around Rey's neck.
- **Kobo's phase 3:** what changes in the last phase?
- **Character designs:** Rey and Kobo (tasks 35, 36 and 55).
- **Lore tablets:** how many there are, and their texts (task 38).
- **Intro and ending text (task 39):** the demo no longer starts with Rey waking up, so the intro needs a new idea.
