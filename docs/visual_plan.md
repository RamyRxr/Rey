# Visual plan: HD 2.5D

Approved on 2026-11-18 (Step 2 of `docs/prompt-1.md`). Approach chosen: **A, 2D painted layers** (Parallax2D, 2D lights, shaders, particles, smooth collision shapes). Step 3, the improvement loop, is in progress: see section 12.

## 1. Audit: why the current look feels AI-generated and "cardboard"

Screenshots of the current build are in [visual/before/](visual/before/) (`deep`, `village`, `nest`, `treetops`, `shrine`, `world`). They were captured in Godot with `scripts/tools/capture_screenshot.gd`.

1. **Low resolution.** Everything renders at 640x360 and is scaled up, so all edges are chunky, the gradients show dither patterns, and the text is blurry.
2. **Flat cut-outs.** Every background object is a single flat-colour silhouette: trees are lavender triangles (`deep`), cave spikes are paper cones (`nest`), and the canopy is purple blobs (`treetops`). Nothing has volume, texture or light falling across it. Stacked flat planes are exactly what reads as cardboard.
3. **Hard, straight geometry.**
   - Platforms are thin straight slabs floating in the air with nothing holding them (`deep`, `treetops`).
   - The shrine is a box with straight walls and rectangle blocks (`shrine`).
   - The treetop trunk is a straight pillar, branches are rectangles, and the cliff shaft has straight walls.
   - Houses are boxes with identical grids of windows.
4. **Procedural repetition.** Trees of the same size are evenly spaced. Mushrooms are identical, hanging vines are straight lines, and spores are scattered evenly like noise. None of it looks placed by an artist.
5. **Dead terrain.** The ground is a uniform dark mass with a one-pixel rim line, with no rock, moss, roots or soil, and it fills up to 40% of the screen as an empty void.
6. **No real light.** Glows are additive dots pasted on top, and nothing lights the surfaces around it. There are no shadows where objects meet the ground, no rim light on Rey, light shafts are flat translucent stripes, and there's no bloom.
7. **Flat colour.** Each layer is one fill colour, and only the sky has a gradient. Some places are a single hue (the nest is pink on purple), so there's no value structure.
8. **No focal point.** Nothing guides the eye, large areas are empty (the treetop sky), and objects float without anchoring.
9. **Static.** Nothing moves: no sway, no drifting fog, no particles, no shimmer.
10. **Poor readability.**
    - Rey is a dark silhouette that disappears on dark ground.
    - One-way platforms are 1–2 px lines that are hard to see in the nest and the shrine.
    - Enemies are tiny.
11. **No foreground.** Nothing is closer to the camera than the gameplay, so there's no depth framing.

## 2. Technical base

| Setting | Value |
| --- | --- |
| Renderer | **Forward+**, needed for HDR 2D and good glow. Checked with a capture in step 3.1 |
| Resolution | 1920x1080, fullscreen by default |
| Stretch | Mode `canvas_items` since 2026-12-07: the 2D is drawn at the screen's own resolution, its view still 1920x1080 px of the world, so art made bigger than that (Rey's frames, the HUD) is drawn sharp instead of a 1080p picture being stretched. Aspect `keep`. `viewport` had been chosen on 2026-11-18, when `canvas_items` measured 54–57 FPS on a Retina M3; with the painted rooms it holds 120 FPS at 2880x1620 in every room, enemies included (2026-12-07) |
| Textures | Linear filtering with mipmaps. Remove `Nearest` and *Snap 2D Transforms to Pixel*. Drawings made at twice their size (Rey, the HUD) skip the mipmaps where the screen shows them at 70% of their size or more (`scripts/components/sharpness.gd`): sharper on big screens, still smooth on 1080p ones (a negative mipmap bias does nothing in 2D) |
| HDR 2D | On, so bright lights and glowing plants go above 1.0 and bloom |
| World scale | 1 design tile = **48 px** (the 16 px grids x3). One screen stays 40 x 22.5 tiles, so the framing of the level design doesn't change |
| Rey | Hitbox 96 x 144 px (2 x 3 tiles). The art can be about 110 x 150 px with the cloak |
| Camera | Camera2D at zoom 1.0, smoothing on, limits per place, slight look-ahead in the direction of movement |
| Target | 60 FPS at 1080p, checked in every capture step |

The pixel-art rules in `AGENTS.md` and the GDD (16x16 tiles, 640x360, 16–32 colours, Nearest) get replaced in step 3.1.

## 3. Palette

One cohesive palette: deep blues and teals in shadow, warm golds and greens in light. Every fill is a gradient between neighbours in this ramp, never a single flat colour.

**Main ramp, from shadow to light**

| Name | Hex | Name | Hex |
| --- | --- | --- | --- |
| Abyss | `#070B14` | Sage | `#4E8A72` |
| Deep night | `#0D1A2B` | Leaf green | `#7FAE6A` |
| Shadow blue | `#14283D` | Warm green-gold | `#B8C76A` |
| Teal shadow | `#1A3A47` | Gold light | `#F2D27A` |
| Teal mid | `#23545A` | Pale gold | `#FBE9B0` |
| Moss teal | `#2F6E66` | Highlight | `#FFF8E6` |

**Atmosphere (far layers):** far haze `#5E7FA0`, pale haze `#9DB8CF`, mist `#CFE0EA`.

**Glow accents:** spirit cyan `#7FF3FF`, pale cyan `#C8FBFF`, firefly gold `#FFD86B`, spore pink `#FF8FD1` (danger and the nest only), ember orange `#FF8A3D` (fire and the attack only), rune blue `#6FB8FF`.

**Mood of each place**

| Place | Key light | Shadow | Accent |
| --- | --- | --- | --- |
| West Village (now painted, section 15) | Sunset amber `#FFB86B` | `#1A2236` | Lantern gold `#FFD27A` |
| Farmlands (now painted, section 15) | Gold `#F2D27A` | `#2A3A3A` | Green-gold `#B8C76A` |
| Elderwood Edge (painted, section 15; taken off the map on 2026-12-06) | Gold `#F2D27A` | `#14283D` | Leaf green `#7FAE6A` |
| Deep Elderwood | Cool moonlight `#9DE6FF` | `#0D1A2B` | Spirit cyan `#7FF3FF`, a touch of spore pink |
| Bug Nest | Spore pink `#FF8FD1` | `#140B1F` | Violet `#C86AD0` |
| Old Shrine | Rune blue `#6FB8FF` | `#0B1028` | Gold `#F2D27A` |
| The Cliff | Pale haze `#9DB8CF` | `#0D1A2B` | Crystal cyan `#7FF3FF` |
| Treetop Path | Sunset `#FF9A5A` | `#2A1A3A` | Firefly gold `#FFD86B`, smoke `#5A5068` |
| Secret room | Emerald `#8AFFC0` | `#071A14` | Pale cyan `#C8FBFF` |
| Hidden room | Lantern `#FFC06A` | `#1A100A` | Pale gold `#FBE9B0` |

## 4. Layer structure

Every place uses the same stack, from back to front. Far layers repeat sideways (`Parallax2D.repeat_size`), so their art is horizontally seamless.

| # | Layer | Scroll | Content | Treatment |
| --- | --- | --- | --- | --- |
| 1 | Sky | 0.02 | Painted sky and the main light source (moon, sun, glow) | Softest, most tinted |
| 2 | Far | 0.15 | Distant silhouettes: forest, hills, cave walls | Lighter, cooler, low contrast, pre-blurred |
| 3 | Fog A | 0.2 | Drifting mist (shader) | Animated, see-through |
| 4 | Mid-far | 0.35 | Giant tree trunks, ruins, rock formations | Hazed, soft rim light |
| 5 | God rays | 0.45 | Light shafts with dust (shader and particles) | Additive, flickering softly |
| 6 | Mid | 0.6 | Detailed trees, rocks, glowing plants | Medium contrast |
| 7 | Fog B | 0.7 | Low mist in the hollows | Animated |
| 8 | Near background | 0.85 | Big trunks and roots right behind the gameplay | Darker, strong rim light |
| 9 | **Gameplay** | 1.0 | Terrain, platforms, props, Rey, enemies, pickups | Highest contrast, always readable |
| 10 | Foreground detail | 1.0 | Grass, vines and flowers overlapping terrain edges | Sway shader |
| 11 | Foreground framing | 1.25–1.5 | Dark blurred foliage at the screen edges | Nearly black, blurred, never over the path |

## 5. Terrain

- **Collision:** smooth `CollisionPolygon2D` shapes instead of tiles. The room builder traces the solid areas of the existing grids, rounds them, and scales them x3. The grids stay the gameplay blueprint, so the level design and all exits are kept.
- **Look:**
  - The inside of the ground is a `Polygon2D` filled with a painted, tileable texture for each place, plus a normal map so lights shade it.
  - A painted moss or grass lip runs along every top edge, using `Line2D` with an edge-strip texture.
  - Hanging roots run along the undersides.
  - The top of the ground has a soft inner shadow, so it reads as volume, not a flat mass.
- **Breaking the silhouette:** hand-placed rocks, roots, vines and mushrooms from the prop sheets, so no edge is a long smooth curve.
- **Platforms:** painted branches, roots and stone slabs that visibly hang from or rest on something. No more floating slabs.

## 6. Lighting

- **Base darkness:** a `CanvasModulate` for each place sets the base darkness and tint.
- **Key light:** a `DirectionalLight2D` (moon, sun) with soft shadows from `LightOccluder2D` on big shapes.
- **Local lights:** `PointLight2D` with soft gradient textures, made in code, for:
  - mushrooms, lanterns and the save crystal
  - runes, eggs and the Blue Dagger
- **Rey:** a back light and rim light that follow him, on normal-mapped character art, plus a faint personal light so he stays readable in dark places.
- **Normal maps:** for terrain textures, big props and characters, so lights wrap around their forms.
- **God rays:** shaped by a shader, with dust particles drifting inside them. Light is where the eye should go, like the next path, a pickup or an exit.

## 7. Post-processing

- **Glow/bloom:** `WorldEnvironment` glow, intensity around 0.7, with an HDR threshold so only real light sources bloom.
- **Tonemap:** Filmic or ACES, with exposure set per place.
- **Colour grading:** per-place brightness, contrast and saturation, plus a colour-correction gradient.
- **Vignette:** soft, about 15–20%, from a screen shader on its own layer.
- **Depth of field:** faked with pre-blurred far and foreground art, plus an optional blur shader on those layers.
- **Film grain:** very light, to hide banding in big gradients.

## 8. Shaders (code)

| Shader | What it does |
| --- | --- |
| `foliage_sway` | Wind sway for grass, leaves and vines, with noise and a phase per instance |
| `fog_layer` | Scrolling layered noise mist, tinted to the place's atmosphere |
| `god_rays` | Soft light shafts with slowly moving noise |
| `water` | Shimmer, reflection and edge foam for the farm pond and wet areas |
| `glow_pulse` | Slow breathing glow for plants, runes, eggs and crystals |
| `layer_atmosphere` | Pushes a layer toward the fog colour and lowers its contrast by depth |
| `screen_vignette_grain` | Vignette and light grain |
| `dissolve` | The secret wall crumbling away |

## 9. Particles (GPUParticles2D)

- **Everywhere:** spores and motes rising slowly, and dust in the light shafts.
- **Forest:** fireflies that wander and pulse, and falling leaves.
- **Caves:** water drips with small splashes.
- **By place:**
  - pink spores in the nest
  - gold dust in the shrine
  - crystal sparkles in the cliff and the secret room
  - embers and smoke in the village during the attack

## 10. Readability rules

- The gameplay layer always has the strongest contrast. Background values are compressed so they never match the platforms.
- Every walkable top edge has a lit lip, and every underside is darker.
- Rey always has a rim light and a faint glow.
- Enemies carry a warm or pink accent (eyes, glow) and contrast with what is behind them.
- Foreground framing stays at the screen edges and fades out toward the middle. It never covers the path, Rey or an enemy.

## 11. Art assets

Everything below is real painted art. Generate it with an AI image tool or paint it, then save it at the path given. Section 13 tests rendering these layers in Blender instead. Until an asset exists, the build uses a placeholder marked `TEMP` in its node name.

**How to generate.** Paste the style block first, then the asset's own prompt.

- **Transparency:** layers and props need a transparent background. If the tool can't make one, use a flat pure magenta (`#FF00FF`) background so it can be cut out.
- **Seamless:** "seamless" means the left and right edges must match so the image can repeat.
- **Size:** generate at the listed size or larger, keeping the same proportions.

> **Style block (characters excluded):** hand-painted 2D video game art, side view, soft painterly brushstrokes, smooth colour gradients, luminous glowing light, deep atmospheric perspective, lush magical forest fantasy world, deep blue and teal shadows, warm gold and soft green highlights, gentle bloom, clean readable silhouettes, high detail, no text, no logo, no border, no characters.

> **Character style block:** hand-painted 2D video game character, side view, soft painterly shading, clean readable silhouette, glowing accents, deep blue and teal shadows with warm gold rim light, full body, separated body parts laid out on a sheet for cut-out animation, transparent background, no text.

### 11.1 First batch: Deep Elderwood (the test place for the improvement loop)

| File (`assets/art/deep_elderwood/`) | Size | Purpose | Prompt |
| --- | --- | --- | --- |
| `sky.png` | 2560x1440 | Layer 1 | Night sky seen through a gap in an ancient forest canopy, teal-blue gradient fading to pale cyan low down, a large soft moon glow upper right, faint stars, gentle haze, no trees |
| `far.png` | 3840x1080, seamless, transparent | Layer 2 | Very distant silhouettes of giant ancient trees and tall pines, pale misty blue-teal, very low contrast, soft blurred edges, tops fading into fog |
| `mid_far.png` | 3840x1080, seamless, transparent | Layer 4 | Distant giant tree trunks with hanging moss, misty teal, soft cool rim light, fog between the trunks |
| `mid.png` | 3840x1080, seamless, transparent | Layer 6 | Mid-distance forest of huge twisted trees and curving roots, small glowing cyan mushrooms and plants, teal and blue with warm gold accents |
| `near.png` | 3840x1080, seamless, transparent | Layer 8 | Massive dark tree trunks and arching roots close to the camera, deep blue shadows, strong cool rim light on the edges, sparse glowing moss |
| `foreground.png` | 2048x2048, transparent | Layer 11 | Four separate dark foreground silhouettes on one sheet: a hanging leafy branch, a fern cluster, a curled root, a tall grass clump; nearly black deep teal, slightly blurred, soft edges |
| `ground.png` | 1024x1024, seamless in all directions | Terrain fill | Ground texture for the inside of forest terrain: dark earth and mossy rock with small roots and pebbles, deep teal and blue-black, soft detail, no strong light direction |
| `edge_top.png` | 1024x128, seamless sideways, transparent | Terrain top lip | Strip of lush moss and short grass growing along the top edge of the ground, tips catching pale cyan and gold light, bottom edge fading to transparent |
| `edge_under.png` | 1024x96, seamless sideways, transparent | Terrain underside | Hanging roots and dripping moss for the underside of ledges, dark teal, fading to transparent at the bottom |
| `branches.png` | 2048x1024, transparent | Platforms | Three long mossy tree-branch platforms with flat walkable tops and curved organic ends, attached to short broken stubs, side view |
| `roots.png` | 2048x1024, transparent | Root arch, supports | Five twisted mossy roots and arches of different sizes, smooth organic curves, side view |
| `rocks.png` | 2048x1024, transparent | Silhouette breakers | Six smooth rounded mossy rocks of different sizes, teal moss on top, side view |
| `glow_plants.png` | 1024x1024, transparent | Light sources | Eight small glowing mushrooms and bioluminescent plants with cyan and soft pink glowing caps |
| `vines.png` | 1024x2048, transparent | Foreground detail | Six long hanging vines with small leaves and glowing seed pods |
| `lore_tablet.png` | 512x768, transparent | Lore tablet | An ancient mossy stone tablet with softly glowing blue runes, half sunk into the ground |

### 11.2 Shared assets

| File (`assets/art/shared/`) | Size | Purpose | Prompt |
| --- | --- | --- | --- |
| `leaves.png` | 1024x512, transparent | Falling-leaf particles | Eight single painted leaves in teal, green and gold, different angles, evenly spaced |
| `save_crystal.png` | 512x768, transparent | Save point | A tall glowing spirit crystal on a mossy stone base, pale cyan light from inside |
| `thorns.png` | 1024x256, seamless sideways, transparent | Thorn hazard | Strip of dark twisted thorny brambles with sharp red-tipped spikes, readable as dangerous |
| `secret_wall.png` | 256x512, transparent | Breakable wall | A cracked section of rock wall with faint light leaking through the cracks |

Light, fog, dust, spore and firefly textures are made in code (gradients and noise), so they aren't in this list. Code also draws the title and the menus' small dagger (2026-12-30): `blender/build_title.py` makes `assets/art/ui/title.png` and `menu_dagger.png`, at twice their size in the game. The menus' words are Godot's own font, in the palette's pale haze, and the picked choice is lit pale cyan (`scenes/ui/menu_theme.tres`).

The HUD's pictures (2026-12-07) are in `assets/art/ui/`, cut by `blender/build_hud.py` (pieces listed in `blender/rey_art/hud.py`) from the developer's pictures, `art_sources/hud/01_charge_circle.png` (the charge vessel empty, its light, and full), `art_sources/hud/02_health_daggers.png` (a health gem full, cracking, breaking and empty; a throwing dagger glowing and gone) and `art_sources/hud/collected_objects.png` (2026-12-07: the map piece and the three keys on round iron plates, for the row of things Rey has found at the top right, and an empty plate, not used), which stay out of git. `art_sources/hud/Keys_design.png` (2026-12-07: the same four as they float in the rooms) is cut the same way into `assets/art/pickups/`. Each thing's states are cut on canvases of one size, lined up, at twice their size in the HUD (the vessel 112 px tall, the gems 52, the daggers 44), so they stay sharp on screens bigger than 1080p. The vessel's light is sized to its glass and set in it: `scenes/ui/hud.gd` cuts it level at the charge's height. Unlike a pose sheet, nothing inside a piece counts as background, since a gem's cream and a stud's shine are as pale as it.

### 11.3 The other places (after the Deep Elderwood test passes)

Each place needs the same set as 11.1. Its sizes and purposes match 11.1, with the prompts below. Save them in `assets/art/<place>/`.

| Place | Sky, far, mid-far, mid, near | Ground and edges | Special props (one sheet each, 2048x2048 unless noted) |
| --- | --- | --- | --- |
| West Village (now painted, section 15) | Warm sunset over a forest: amber and peach sky with violet at the top and a low sun on the left. Distant hills, then village rooftops and a watchtower, then cosy houses among big trees, then fences and trunks in warm rim light | Packed earth with grass and small stones; a grass lip with tiny flowers | Rey's house (cutaway front, 1024x1024), two-storey main house with a cellar trapdoor (1536x1536), three small houses, watchtower (768x2048), lantern post (256x512), the big square tree (1536x2048), fences and crates |
| Farmlands (now painted, section 15) | Golden-hour sky with a big soft sun. Rolling hills with a windmill, then fields of wheat, then fences and haystacks | Rich soil with straw; a grass and wheat lip | Haystack (768x512), windmill (1024x1536), crop rows, scarecrow (512x768), pond edge |
| Elderwood Edge (painted, section 15; taken off the map on 2026-12-06) | Afternoon sunbeams through the forest edge, warm gold and green. Light trees, then thicker woods, then a climbable leaning tree | Leaf litter and root soil; a fern and moss lip | Leaning climbable tree (1024x2048), canopy nook, mushroom cluster |
| Bug Nest | No sky. A cave backdrop of a distant cave wall with glowing pink fungi, then stalactites and hanging roots, then curtains of roots near the camera | Slimy dark rock with webbing; a glowing fungus lip | The nest pod (1024x1024, pulsing veins), egg clusters, webs, root platforms |
| Old Shrine | No sky. A huge carved stone hall with arches, then pillars with blue runes, then broken columns | Carved stone blocks with worn edges; a worn stone lip | Wall-jump relic on its pedestal (512x768), broken pillars, rune tablets, a ceiling crack with a light beam |
| The Cliff | Deep chasm walls with rock layers, a thin slice of night sky high above | Layered blue rock; a lip of crystals and moss | Crystal clusters, small ledges, the secret wall (in shared) |
| Treetop Path | Sunset sky with a low sun, then endless rounded canopy tops, then giant tree crowns, then leafy branches; a smoke plume rising far to the left over the village | Dense foliage floor; a leafy lip | Big branch platforms, trunk segment (512x2048), brambles (shared thorns) |
| Secret room | One backdrop (2560x1440): an emerald grotto with crystals and drips | Mossy green stone | Upgrade relic on its pedestal (512x768), crystal clusters |
| Hidden room | One backdrop (2560x1440): a warm stone cellar with arches, shelves and jars, lit by a lantern | Worn cellar stone | Map piece on its pedestal (512x768), shelves and jars, hanging lantern |

### 11.4 Characters (after the character design, task 35)

Frame by frame, the way Hollow Knight's characters move (decided on 2026-12-01). The cut-out rig planned before was dropped: Rey's AI parts sheet came out at the wrong scale with pieces missing, and bones can't fake his flowing cloak, while his pose sheets kept him the same in every pose. Each character's pose sheets (prompts in `prompts/characters/`; bold ink outlines and flat shapes in the rooms' colours) are its frames.

**How a character is built:**
1. Put the pose sheets in `blender/characters/` (Rey's: fourteen pictures of his new design, listed below) and list their poses and animations in `blender/rey_art/characters.py`. A picture that draws the character bigger or smaller than its standing pose is given its `size` against that pose, so every pose comes out at the character's height. Rey's were measured by finding his head in every pose and comparing it with the idle's (2026-12-06).
2. `blender/build_character.py --character <key>`, run with Blender's Python, cuts each pose out of its sheet (`blender/rey_art/sprite_sheet.py`). It removes the plain background (also where it shows through a gap in the figure, between an arm and the body: a spot of its colour of 30 px or more; 6 px or more for Kobo, whose rips and chain links showed as white dots) and any wall or ladder drawn with a pose, turns round a pose drawn facing the wrong way, softens the edges, and shrinks the poses to their size in the game times the character's `detail` (Rey stands 160 px tall; his `detail` of 2 makes his frames 320 px tall, which the game shows at half size, so he stays sharp on screens bigger than 1080p). A sheet whose grid isn't even (`finds_cells`) has its rows and columns found at the widest gaps of background between its poses, so every pose needs clear space round it. A wall or ladder (`has_props`) is told apart by its flat, mid grey (a little less warm than the character's own greys): rails running down most of the pose, or down a quarter of it when nothing but the character breaks them (a ladder he climbs in front of), bars across most of it, and the rungs between two rails. Grey bits much smaller than the prop's biggest piece are the character's own (a fleck of Rey's wraps over a rail), so they stay. A pale part of the figure can be as light as the background. Skin is told apart by being redder, so it stays; a grey one (a sleeve, a shine on armour) is named in the sheet's `painted` list by a point in it, and a wrong point stops the build. Give a new sheet's poses a look on a dark background for holes. A glow drawn round a pose (`has_glow`, Rey's heal) fades out into the background as drawn, instead of ending at a hard edge. It puts every frame on one canvas with the point the character stands on at the same spot: the middle of its torso (found by its colour, Rey's cream tunic), at its feet, or in the air its torso. It writes the PNGs and `frames.json` to `assets/art/characters/<key>/`.
3. After `godot --headless --path . --import`, `scripts/tools/sprite_builder.gd` turns `frames.json` into `<key>_frames.tres`, a SpriteFrames resource with every animation, which can be previewed in the editor. Its `offset` and `scale` metas (from `frames.json`) put the feet at the character's origin and shrink frames made with `detail` to the character's size: `SpriteMotion.hold()` applies both.
4. In the game, Rey's `PlayerLook` (`scenes/player/player_look.gd`) plays those animations on an AnimatedSprite2D, picking one each frame from his state: idle (16 drawings, round and round: a breeze lifts his cloak and hair and lets them fall, then a smaller gust), run (8 drawings, faster the faster he runs), takeoff, jump (6 drawings, each shown by how fast he rises or falls, so it fits any jump height), land, dash, wall slide, wall kick, climb (4 drawings seen from behind, played only while he moves, backwards going down; up a chain, its own 4), look up, the three strikes (4 drawings each; each wind-up flashes for a frame or two, since a strike hits 0.03 s in), the up strike (4) and down strike (2), the bounce after a pogo (2), heal (3), hurt (4) and death (4). Facing left flips the frames.

5. Between the drawings, `scripts/components/sprite_motion.gd` moves each character's drawing at the full frame rate: breathing (Rey only as he heals: his idle's drawings breathe), leaning, squash and stretch, a quick turn, a fading ghost of the pose it leaves, and trails (Rey's dash glows cyan through `assets/shaders/silhouette.gdshader`). It smooths what few drawings can't.

Rey's new design (2026-12-06) comes in eleven pictures, one or two moves each, so each pose is drawn big (his idle 361 px tall) and his frames stay sharp: idle and heal with looking up, run, jump, climb and the wall moves, up strike and getting hit, down strike and bounce, death, dash, and one picture for each of the three strikes. Three more came on 2026-12-07: his climb seen from behind, on a ladder and on a chain (`rey_climb_back`; the side view's climb is no longer used), and his idle in 16 drawings over two pictures (`rey_idle_1`, `rey_idle_2`), each drawing lined up with the first by the parts that stay still. 80 frames in all. Prompts for a single move stay ready in `prompts/characters/`, and 8-frame walks for the sword soldier, the crossbowman and Kobo (not made yet).

Borrowed drawings (2026-12-06): the dagger throw shows strike 3's thrust, the parry strike 1's wind-up, and the double jump his bounce. The parry's barrier, the double jump's ring, the thrown daggers and the clang of a parry or clash are drawn by code in the Blue Dagger's glowing cyan.

| File | Content |
| --- | --- |
| `blender/characters/rey_*.png` | Rey's fourteen pose pictures (his new design, 2026-12-06 and 2026-12-07): `rey_idle_heal`, `rey_idle_1`, `rey_idle_2`, `rey_run`, `rey_jump`, `rey_climb_wall`, `rey_climb_back`, `rey_up_strike_hurt`, `rey_down_strike`, `rey_death`, `rey_dash`, `rey_strike_1` to `rey_strike_3` |
| `assets/art/characters/rey/` | Rey's 64 frames (made 320 px tall, shown at half size), `frames.json` and `rey_frames.tres` (21 animations) |
| `blender/characters/kobo_move.png`, `kobo_axe.png`, `kobo_hook.png` | Kobo's three pose sheets, 8 poses each (he is big, so fewer poses per sheet keeps them sharp) |
| `assets/art/characters/kobo/` | Kobo's 24 frames and `kobo_frames.tres` (18 animations: idle, walk, charge, each attack's wind-up and blow, roar, hook, hurt, stunned, death). He stands 350 px tall with his axe on his shoulder, his body about twice Rey's. His fight: `scenes/boss/` |
| `blender/characters/soldier_*.png`, `crossbow_*.png`, `moth_*.png`, `bug_*.png` | The four enemies' pose sheets, two of 8 poses each (2026-12-03). Poses drawn with loose marks (a "!", a swirl, dust) are cut with `has_marks`, which keeps only their big parts; the crossbow's bolt, drawn alone in its last cell (`is_alone`), is written cropped as `bolt.png` |
| `assets/art/characters/soldier/`, `crossbow/`, `moth/`, `bug/` | Their frames and animations. Heights in the game: the sword soldier 175 px with his helmet, the crossbowman 165, the moth 130 with its wings up, the bug 105 with its mushrooms. Their fights: `scenes/enemies/` |
| `villagers.png` | Four villagers and the farmer, in idle poses |

## 12. Step 3 order (improvement loop)

For each step: make one focused change, capture screenshots, critique them against the Ori target, improve until the step is clearly better, then commit.

1. **Settings:** Forward+, 1080p, fullscreen, linear filtering, HDR 2D, the x3 world scale, and replacing the pixel-art rules in `AGENTS.md` and the GDD.
2. **Layer structure:** the Parallax2D stack in the Deep Elderwood, with the 11.1 art (or marked `TEMP` placeholders until it arrives).
3. **Terrain:** smooth collision shapes and textured ground with edge strips, platforms on supports, and props that break the silhouettes.
4. **Lighting:** CanvasModulate, the key light, point lights, normal maps, and the light on Rey.
5. **Post-processing:** glow, tonemap, colour grading, vignette and grain.
6. **Life:** particles, sway, drifting fog and the god rays.
7. **Foreground:** the framing silhouettes and the readability pass.
8. **Roll-out:** the same treatment for the other nine places as their art arrives.

The quality of the final look depends mostly on the painted art. Steps 1 and 4–7 are code and can make big progress right away. Steps 2, 3 and 8 need the assets in section 11.

## 13. Blender pipeline (every place of the demo)

> **Retired (2026-12-07).** The places are now painted pictures cut into layers (section 15). This 3D pipeline (`blender/build_places.py`, `build_reys_home.py` and the `rey_art` modules they used) is kept here as a record of how the earlier looks were made. Its code was removed from the project; it is still in the git history (up to commit `dbc0d4f`). Its renders are in `art_sources/old_renders/` (not in git) and `docs/visual/`.

Blender builds each place in 3D from its level grid and renders it as the layers of section 4. The game itself stays 2D. First tested on one Deep Elderwood screen (2026-11-18; before: `docs/visual/step_3_1/deep.png`, after: `docs/visual/blender_test/after.png`), then extended to whole rooms for all ten places.

**Build the art.** From the project folder (a few minutes per place):
- Every place: `blender -b --factory-startup --python blender/build_places.py -- --all`
- One place: `... -- --place deep_elderwood`. Other options: `--only LAYER` (re-render one layer), `--samples N`, `--save-blend PATH` (open the 3D scene in Blender).
- Then add the layers to the rooms: `godot --headless --path . --import` and `godot --headless --path . --script res://scripts/tools/room_builder.gd`.

**How it works**
- **Whole rooms.** A layer that scrolls at speed s covers one screen plus s times the camera's travel across the room (`blender/rey_art/layout.py`, `RoomView`), so far layers stay small and the gameplay layer covers the room exactly.
- **The grid drives everything.** The solid tiles become rounded terrain (`terrain.py`), split into ground (open space above) and overhead masses (ceilings and upper walls, drawn as leafy canopy outdoors, rock in caves, stone blocks in halls). Grass, moss and fungi grow on the walkable tops, moss, roots and stalactites hang from the undersides, and the thin platforms become mossy branches, planks, roots or stone slabs.
- **Markers become props:** lore tablets (`L`), the save crystal (`S`), the bug nest (`B`), relics on pedestals (`U`, `W`, `M`), the trapdoor (`D`), the breakable wall (`X`), brambles (`^`), water (`~`) and the lookout (`O`).
- **Each place has a style** (`places.py`): the palette and mood of section 3, its lights, fog and low mist, its sky (or a cave wall), its family of scenery and its landmarks (the village's houses, watchtower and big tree, the farm's windmill, haystack and fences, the cellar's shelves and lantern).
- **Scenery by family** (`scenery.py`): forest (Deep Elderwood), canopy (Treetop Path), open land (no longer used), cave (Bug Nest, The Cliff, Secret room), hall (Old Shrine) and cellar (Hidden room). The gameplay and front layers are in `stage.py`.
- **Light shafts** are fog lit through gaps in a hidden canopy, or through single openings in a ceiling (the nest's hole, the shrine's beam on the pit, the cellar's trapdoor). EEVEE only draws fog through a perspective camera, so that layer uses a far-away telephoto camera.
- **Output:** `assets/art/<place>/` holds the layers as WebP (about five times smaller than PNG) and `layers.json`. Preview screens go to `blender/build/` (not in git).
- **In Godot:** `scripts/tools/room_builder.gd` adds an `Art` node (`scripts/components/room_art.gd`) to each room scene: one `Parallax2D` per layer, with its glow image added on top and boosted above white so a `WorldEnvironment` glow blooms it. The gray tiles are hidden but still collide. The map explorer shows the art with glow, and only the backgrounds of the place the camera is in. In the game, rooms side by side join without a seam: each layer is mirrored a little past the room's top and bottom (and the backgrounds a whole width to each side), so a layer never ends in mid-view, and the night pictures carry each other's scenes on as painted, their colours matched where they meet (section 15, "Night rooms side by side"). The strips once mirrored 240 px past each painting's right edge over the next room are gone (2026-12-06): over a night picture they laid a ghost copy of whatever stood at the edge (a watchtower, a lamp post).
- **Tests:** `/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests`.

| Layer | Scroll | Content |
| --- | --- | --- |
| `sky` | 0.02 | Sky with its sun or moon (or the far wall of a cave or hall), plus glow |
| `far` | 0.15 | Distant firs, hills, canopy tops, rock columns or arches, deep in the haze |
| `mid_far` | 0.35 | Giant trunks with hanging moss, big trees, the windmill, columns |
| `light_shafts` | 0.45 | Light shafts, added as light (places with a light source) |
| `mid` | 0.6 | Trees, houses, fields, stalactites, crystals, broken columns, fireflies, plus glow |
| `near` | 0.85 | Big trunks, lanterns, rock columns or great columns framing the view, plus glow |
| `gameplay` | 1.0 | The terrain, platforms, props and landmarks, plus glow |
| `front_grass` | 1.0 | Sparse grass in front of Rey's feet (outdoors) |
| `foreground` | 1.25 | Dark leaves or stalactites hanging into the top of the screen |

**Result (2026-11-19)**
- All ten places render in Godot with their painted layers: `docs/visual/blender_map/` has one screen of each place (`01_west_village.png` to `10_hidden_room.png`), and `before_after.png` pairs the old pixel concepts (left) with the new art (right) at the six spots of `docs/visual/step_3_1/`.
- The map explorer holds 60 FPS with every place loaded (measured over 240 frames after start-up at three spots). It uses about 3 GB of video memory, because it loads all ten rooms with uncompressed textures; the game loads one room at a time.
- The art is 9.4 MB of WebP strips for the whole demo (in Git LFS).
- Blender 5.3 quirks the build works around: renders about 9600 px wide crash it, its WebP writer corrupts images wider than about 8000 px, and several places in one process run the GPU out of memory. So each layer renders in padded sections saved as strips at most 4096 px wide, and each place builds in its own Blender process. Renders are written outside the project and strips under a temporary name, so an open Godot editor never imports a half-written file.

**Limits and next steps**
- Video memory: VRAM-compressed texture imports (BPTC) would cut the textures to about a quarter. It is a project-wide import setting, to decide before the game loads several rooms at once.
- The whole-map view of the map explorer shows only the gameplay layers: parallax backgrounds can't be placed for a camera that far out.
- The game's main scene needs `RoomArt.make_glow()` (a `WorldEnvironment` with glow) when it starts showing rooms, or the glow images show as flat white.
- The grid's one-tile steps show as rounded ledges. Smoother hills need slope tiles in the grid, and the smooth collision shapes of step 3.3 should be traced from the same rounded outline.
- The props are simple shapes, so the haze, light and painterly filter carry the look. Detailed models (or CC0 assets) would add richness where the camera lingers.
- Rey and the enemies aren't drawn yet (section 11.4).

## 14. The ink look (from Rey's Home on)

> **Retired (2026-12-07).** The ink look was drawn by the Blender pipeline of section 13. Its code was removed from the project; it is still in the git history (up to commit `dbc0d4f`).

(Rey's Home itself is now a painted room: see section 15.)

On 2026-11-21 Ramy chose a darker, moodier look, closer to Hollow Knight's kind of art than the painted layers of section 13. The rooms are being redone in it one at a time, each after his OK on the last. Rey's Home (room 1) is the first. Every design stays our own: no Hollow Knight art, characters or places.

**The look**
- A low light behind the scene, in haze (teal for the West Village). Shapes are near-black fills with a soft two-tone (lit side a little lighter), a thin pale edge where they face the light, and drawn detail lines (planks, shingles, bark).
- Outlines are an inverted hull: ink all round, pale on the sun-facing side.
- Shading is worked out in the shaders from each surface's normal, never from Blender lights: shadow maps and bounce light turned into a visible grid once snapped into bands.
- Foliage is big pointed leaves, flat-shaded one by one, each in its own shade of green, never round puffs (puffs looked like cartoon balls).
- Trees fork the way real ones do. Bark has drawn lines running along each branch and moss where the wood faces up. The big trees carry details: flared roots (some crossing the ground's edge), knots, shelf fungi, climbing ivy, and moss and vines hanging from their branches.
- A big tree's crown is two sprites: the leaves behind its branches, and a few lighter clumps in front of them. The front clumps never hide a platform.
- Ground faces are near black with a pale lip on top and on sun-facing banks, and with faint strata.
- Fog layers pale with distance: sky, far (0.15), mid_far (0.35), mid (0.6), near (0.85), gameplay (1.0) and foreground (1.25).

**Closer to Ori and Hollow Knight (2026-11-21)**
After Ramy compared it with screenshots of both games, Rey's Home took on more of their techniques. Only the techniques, never their designs:
- Foliage is masses of hundreds of small outlined leaves, in three hues, lighter toward the top, over a dark backing, with glowing specks of pollen.
- The big trunks twist like braided strands.
- The ground has a leafy, sparkling top edge.
- Backgrounds are softer (more blur with distance), with four slow-breathing light shafts and two sizes of drifting glowing spores.
- **Colour schemes**: the same room renders as `teal` (a cool teal dusk: warm hues become teal-blue and greens teal-green, while lamp and window light stays warm) or `golden` (a hazy golden afternoon). `blender/rey_art/schemes.py` does the recolouring, and `--scheme` picks one. Ramy chose **teal** for the West Village on 2026-11-21, so it is the default.

**How it is built**
- `blender/rey_art/ink.py` holds the materials and `shapes.py` the shapes. `trees.py` builds the trees (the climbing tree, willow, broadleaf trees and distant firs), and `village_parts.py` the West Village's other pieces (huts, jetty, boat, fence, lantern, swing, signpost, windmill). `home_sprites.py` holds the moving sprites. `home_common.py` holds the room's shared settings and materials, `home_layers.py` its background and foreground layers, and `home_stage.py` its gameplay layer.
- `blender/build_reys_home.py` renders the layers, the moving sprites and `layers.json` in about 10 seconds. With `--preview CAMERA_X` it renders one stacked screen to `blender/build/reys_home_preview.png` for quick checks.
- Besides its layers, `layers.json` now lists extras that Godot builds (`scripts/tools/room_life_builder.gd`):
  - **props**: sprites placed many times that sway in the wind (grass tufts, reeds, flowers), hang and swing (willow fronds, moss, vines, the rope swing), rustle (the big tree's crown) or turn (the windmill's sails). Rey pushes plants aside as he passes, through the global shader parameter `player_position` (`assets/shaders/wind_sway.gdshader`).
  - **lights**: soft additive glows on windows, lanterns (flickering) and the sun. **beams**: slow-breathing light shafts.
  - **emitters**: chimney smoke, floating motes, falling leaves and drifting mist.
  - **water**: a `WaterSurface` (`assets/shaders/water.gdshader`) drawn over whoever wades in. It slows the player and splashes and ripples when the player or a frog goes in.
  - **life**: birds that fly off when the player comes close and come back later, frogs that hop into the river, butterflies that dart away (`scenes/life/`), and flocks crossing the far sky.
- Rebuild Rey's Home after a change:

```bash
blender -b --factory-startup --python blender/build_reys_home.py
godot --headless --path . --import
godot --headless --path . --script res://scripts/tools/room_builder.gd
```

**Result (2026-11-21)**
- Rey's Home runs in `scenes/main.tscn` with Rey and everything above moving. Captures are in `docs/visual/reys_home/`.
- It runs at the same frame rate as the map explorer under the capture tool.
- The art is about 1 MB.

## 15. Painted rooms (from 2026-11-25)

Ramy generates a painting of each room (its prompt: `prompts/rooms/`) and asks for the room to look exactly like it. The painting itself is the art: it is cut into layers that move, never redrawn. Ten rooms were done this way: Rey's Home (it replaced section 14's version), Village Lane, Village Square (it replaces the old West Village), Farmlands, Main House, Main House Hall (the first indoors), the Vault, the Secret Room, the Storage Cellar and Elderwood Edge. From 2026-12-05 to 12-06 every one of them but the Elderwood Edge was cut anew from Ramy's night pictures, outside Blender (below), and the Farmlands East was added from its own. Then the Elderwood Edge was taken off the map (2026-12-06), which ends at the Main House for now: ten rooms, all night pictures. `painted_home.py` and `painted_hall.py` are only the Blender tests' sample rooms (outdoors and indoors), and `painted_lane.py`, `painted_square.py`, `painted_farm.py`, `painted_house.py`, `painted_vault.py`, `painted_secret.py` and `painted_cellar.py` are out of use.

**How it is built**

> **Retired (2026-12-07).** These steps made the first painted rooms from the dusk paintings (now in `art_sources/rooms/dusk/`, not in git). `build_painted_room.py`, `animate_painted_room.py` and the `rey_art` modules only they used were removed; `patch_fill.py` stays, as the night rooms' cutting tools (`tools/room_cutting/`) use it. Its code was removed from the project; it is still in the git history (up to commit `dbc0d4f`). The night rooms are made as the rest of this section says, from "Rey's Home at night" on, and "Adding a room" at its end sums it up.

1. `blender/build_painted_room.py -- --room <key>` (about 2 minutes) reads `art_sources/rooms/dusk/<key>.png`:
   - `rey_art/cutting.py` tells the misty background from the room by colour, splits it into sky, forest, river, room, smoke, the lantern's light, and loose pieces (boat, swing, lantern, windmill sails), and paints in what each one hid (`patch_fill.py`). Where things are in each painting is listed in its own file (`painted_home.py`, `painted_lane.py`, `painted_square.py`, `painted_farm.py`, `painted_house.py`, `painted_hall.py`, with what moves in `painted_*_zones.py`), as a `PaintedRoom` (`painted_room.py` explains every part). `painted_rooms.py` lists the rooms still built this way: none now (the Elderwood Edge was the last).
   - `painted_export.py` writes them to `assets/art/<key>/` at the game's size, with `layers.json` and the motion maps (`painted_motion.py`).
2. The room builder turns them into the Godot room, as for the other rooms.
3. `blender/animate_painted_room.py -- --room <key>` builds the same moving room as a Blender scene, `blender/build/<key>.blend`. `--video` renders its 24-second loop and `--still` a picture to compare with the painting.

```bash
blender -b --factory-startup --python blender/build_painted_room.py -- --room <key>
godot --headless --path . --import
godot --headless --path . --script res://scripts/tools/room_builder.gd
blender -b --factory-startup --python blender/animate_painted_room.py -- --room <key> --video
```

**What moves**
- A motion map says how much each spot sways (red), rustles (green) and is pushed by Rey (blue). `painted_wind.gdshader` looks the picture up a little to the side by that much: fronds, leaves, moss, flowers, grass and distant treetops move, and trunks, walls and rocks stay still. With `strength` 0 the painting shows as it was painted.
- The river ripples and glints (`painted_water.gdshader`), the smoke drifts (`painted_smoke.gdshader`) and waterfalls pour (`painted_fall.gdshader`). The sails turn, the swing and the lantern swing, and the boat bobs.
- Depth: the sky scrolls at 0.86, the forest at 0.92, the room at 1 and the corner's leaves at 1.08. They line up as painted when the camera is in mid-room. The shifts are small on purpose, to keep the painting's composition.
- Feet on the path (2026-12-05): each night picture is placed so the middle of its path is on the floor line, so Rey's feet land on it (an older painting drew its floor line on the far edge of its path, and he seemed to float behind it; the Elderwood Edge's was drawn 7 px higher for that, and the lift went with the room).
- Rooms side by side (2026-12-04): each room's backgrounds start at its own left edge and blend into the room's on its left over a 600 px band (`assets/shaders/room_band.gdshaderinc`, `RoomArt.set_background_bands`), instead of crossfading as a whole: a painting's background holds patches its own buildings hide, and a whole crossfade showed them over the next room. Everything drawn in a background layer follows its band: pictures, mist, glows (still added as light), beams, sails and birds. A room can show another's far forest (`world.json`'s `background_from`): each room draws that shared forest only in its own stretch, cut cleanly at the border (the two sides are the same picture). Village Lane showed Rey's Home's until Rey's Home was painted anew at night; no room borrows one now. The wind and waterfall shaders find their place in the painting from the texture, so mirrored and moved copies move exactly as the picture does.
- Night rooms side by side (2026-12-06): a night picture goes on in the next one's as painted (a part both pictures show is cut off the earlier room, so the later one shows it whole; first lay their ends side by side at game size: the Farmlands East's picture ends with half of a tree whose other half starts the Main House's, and cut as a repeat, the room looked cut short), so no mirrored strip of its edge is laid over the next room's start: it showed as a ghost copy of what stands there. Two pictures still differ in light and colour, and where they met the line showed, down through the ground, so the rooms' front layers are finished at every join (`tools/room_cutting/finish_joins.py`): row by row, each side is tinted toward the other over 240 px, meeting halfway, and where both are solid their colours are blended over the last 24 px, so their touching columns are the same (a test checks every join). Each side keeps its own see-through parts: a thing that ends at the join on one side, with sky on the other, stays as painted (blended as a whole, a faint mirror copy of it showed in that sky). Between Rey's Home and the Village Lane, where the Lane's picture began with a block of bushes cut off straight, it also carries the Home's bush and path on into the Lane, up to the Lane's rock step, and gives the bushes above the step a leafy edge. It reads each room's last cut, never the game's files: run it again after any outdoor room is cut anew. It reads their colours as stored, beside their alpha: through the project's image loader they came multiplied by alpha, and saved so, every soft edge came out darker the more see-through it was, a dark rim round every outline (2026-12-06; a test checks each room's edges). No wall stands between two rooms side by side wherever both reach: Rey can jump from one into the next at any height.
- Above and below (2026-12-06): a room's layers that move with the gameplay carry on 120 px past its top and bottom, mirrored, so they never end in mid-view; those strips are drawn under every room's own art (`RoomArt.EDGE_UNDER_Z`), as the Main House Hall's floor showed across the Vault's ceiling below it.
- In front of Rey: the ground's leafy lip, the river (he wades in it) and the near bank.
- `scenes/main.gd` draws no vignette over painted rooms, which frame themselves.

**Where Rey walks**: the ground is in the level grid. Platforms (a boat, a swing's seat, branches, roofs) are one-way ledges in `layers.json`: measured on the picture (for an older painting, listed in its painting's file, `LEDGES`, and exported there).

**Result**: standing still, the Blender render differs from the painting by 1% on average, most of it the sharpening that makes up for enlarging it (2012 px wide to 2880). A larger painting (2880 px or more) would be crisper. `PAINTING_SIZE` and the outlines would need the same scaling.

**Rey's Home at night** (2026-12-05; Ramy's picture `art_sources/rooms/room-1-night.webp`, 1672 x 941, kept out of git)
- It replaces the dusk painting: the first of Ramy's ten night rooms (six side by side, from Rey's Home to the Main House, so the view slides straight from one into the next, and the four rooms indoors).
- It is cut by the tools in `tools/room_cutting/`: SAM 3 (its Mac port) finds the sky, the cottage, the willow, the oak and its swing, the fences, barrels, dock, boat, lamp post, bushes and washing; a cutting tool paints in what each layer hides (`blender/rey_art/patch_fill.py`) and saves three layers at the room's size (2208 x 1104 px, moved up 17 px so the middle of the path is on the floor line, row 19): the sky (0.86), the far forest and village (0.92) and the room (1).
- A layer in front reaches 2 px past its mask, outline included, and the layers behind it are painted in 5 px under it: SAM's masks stop a pixel or two inside a thing's painted outline, and a dark outline left behind would show beside it as the layers slide.
- Under the far forest, the sky's layer holds a blur of the forest's layer, not the picture (2026-12-06): where two rooms blend their backgrounds, a little of the sky's layer shows through, and the picture's lanterns and posts showed there faintly, beside their own.
- Drawn 1.32 times the picture's size (2026-12-06), so its top meets Village Lane's: drawn 1.18 times (1968 px wide) it stood two tiles lower, the camera showed more earth under the path than in the Lane, and from the Lane the oak's top showed cut flat.
- 46 x 23 tiles: the floor runs along the middle of the path, the dock ends in a wall where it meets the lake, and the barrels, the swing's seat and two of the oak's branches are ledges, measured on the picture (`assets/art/reys_home/layers.json`). Rey starts in front of his door.
- Nothing moves yet: the swaying willow and oak, the swing, the lanterns' flicker and light, the windows' glow, smoke, mist, fireflies, the water and birds come next.

**Village Lane at night** (2026-12-05; Ramy's picture `art_sources/rooms/room-2-night.png`, 1774 x 887, kept out of git)
- Cut like Rey's Home: SAM finds the sky, the moon, the cottages, the watchtower, the big tree, the cart, barrels, bench, fences, lanterns and lamp posts, the washing and its line, the firewood and the banners. The well and the tree's lookout, which it doesn't find, are outlined by hand (`tools/room_cutting/`).
- The picture is scaled to 2304 x 1152 px, so the middle of its path lands on the Lane's floor line (row 19), and cut to the room's 48 x 23 tiles (its bottom 48 px, plain earth, go). Nothing is lifted, and the Lane's floor stays where it was.
- Its ground is grid row 19, as Rey's Home's is: the two rooms stand at the same height, so their paths and their tops meet. Rey's Home moved 12 tiles east so the shorter Lane still meets the Square.
- The big tree (2026-12-06): as the layers behind it slid, pale patches showed round it: a misty column beside the trunk, where the bush by the trunk (in the far layer) came away from it; the glow in the hole in its leaves over the lookout, lit by the tablet, drifting off with the sky; patchy paint-in in the sky; and a dark speck, the deck's east end and its brace, which the lookout's outline missed. Now the bush, the hole (a pocket of sky the tree closes in all round) and the whole lookout are in the room's layer, and behind the tree the layers are painted in smoothly instead of from patches (`make_layers.py --smooth-behind`): the sky from the open sky round it, the far forest from the forest round it only, its top carrying on the skyline's bumps. Round the tree the room's layer reaches over the paint-in's edge, so at rest the picture shows as painted.
- The rock bank at its west end is a step, a tile in from the room's edge (2026-12-06; it began at the edge, and Rey stood in the Home's bush on it): solid from row 18, with a ledge along its painted top. Rey's Home's bush and path carry on into the Lane up to it (`finish_joins.py`, above), so he walks along the path to its face.
- 15 ledges, measured on the picture: the bank, the left lamp post's crossbar, the cottage's chimney and roof ridge, the well's roof, the cart's sacks, the watchtower's stone base and balcony, a bucket, the bench, the barrels, the lookout, the log pile, and the round house's chimney and roof. The way up to the lore tablet: the floor or the cart to the watchtower's base, then its balcony, then a double jump across onto the lookout.
- The doors are a little shorter than Rey, as in the dusk painting.
- The big tree (2026-12-06): the far forest's layer rose behind it in a smooth pale peak, above the real forest line, which showed beside the trunk as the layers slid. Whatever isn't sky in a box round the tree's crown is now in the room's layer (the cutting tool's `--near-box`), and the peak is gone.
- Nothing moves yet. The hanging lantern's glow is in the far forest's layer, so it slides a little off the lantern: the lights will be redone with the motion.

**Village Square at night** (2026-12-05; Ramy's picture `art_sources/rooms/room-3-night.png`, 2017 x 780, kept out of git)
- Cut like the Lane: SAM finds the sky, the moon, the trees, the cottages, the market stall and its awning, the crystal and its pedestal, the hall and its balcony, the watchtower, the arch, lanterns, fences, barrels, benches, tables, the fireplace, banners, the windmill and the far forest, then ivy and wooden posts. The bushes by the path, which melt into the mist, and the crystal's glow are outlined by hand (`tools/room_cutting/`). The glow and the dark tree behind it are in the room's layer, so the glow stays on the crystal as the layers slide and the tree isn't cut. The tree in its top-left corner is taken out (2026-12-06, the cutting tool's `--erase`), its place in the sky and far forest painted in: its trunk stands off the picture's edge, so only its branches showed, hanging in the sky at the Lane's join (a test checks that sky is clear).
- The picture is scaled to 2880 x 1114 px (the room's first width, 60 tiles). Its path would then sit 25 px too high, so it moves down 25 px, its top rows mirrored above it, and its bottom 35 px of earth are cut: the middle of the path lands on the floor line (row 19). Trimming its sides to fit instead would have cut the stall's posts.
- Its east end is cut off just past the watchtower (2026-12-06): the arch beyond is where the Farmlands' picture begins, and that room shows it whole. So the Square, still where it was, is now 52 x 23 tiles (it was 60); the bit of the arch's post left at the cut is taken out of the room's layer (the cutting tool's `--erase`). The trapdoor stays (columns 37 to 40, over the Storage Cellar's ladder). Since 2026-12-07 it is a closed wooden hatch like the Main House Hall's (from 2026-12-06 it was an open hole): the night picture has none, so `paint_trapdoor.py` (in `tools/room_cutting/`) cuts the Hall's painted hatch out of that room's layer by its outline (the floor stones in front of its foot left out), at its own size (both rooms are 48 px a tile), and sets it on the trapdoor's columns with the middle of its top on the square's floor line, where Rey stands on it as he does in the Hall; its colours go halfway to the night path's round it. The grid is solid ground under it, and down there takes Rey onto the cellar ladder's top (a door, `world.json`). The open trapdoor painted before (a leaf open on the path, a wooden frame and a shaft down through the kerb and the earth) is kept in `paint_trapdoor_open.py`. The windmill on the far hill is kept whole in the far forest's layer (`--far`), as in the Farmlands: its sails' tips had gone to the sky's layer and drifted off its tower.
- 14 ledges, measured on the picture: the stall's barrels and awning, the cottage's chimney and roof ridge, the crystal's pedestal, the hall's two tables and a barrel, its balcony, roof and chimney, the porch roof, a barrel and table by the porch, and the watchtower's balcony (up to the room's east edge). The climbs: barrels, awning, chimney, ridge; the tables, then a double jump onto the hall's balcony, then its roof and chimney; from the balcony across to the watchtower's.
- The save point is at the painted crystal (column 22, 2 tiles right of where it was), and the soldier beyond it moved with it, so he stays 10 tiles away (enemies keep at least 9). The two crossbowmen stand on the cottage's ridge and the hall's balcony. The last soldier stands at column 41 (3 tiles west of where he was), so his reach (420 px) ends inside the shorter room.
- Nothing moves yet: the dusk painting's windmill, lanterns, banners, fire and smoke went with it; they will be redone with the motion.

**Farmlands at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-4-night.png`, 1672 x 941, kept out of git)
- The farm is two rooms now, as in Ramy's pictures: this is its west field, and the Farmlands East (below) its second field, between it and the Main House.
- Cut like the Square: SAM finds the sky, the moon, the trees, the vine arch and its lanterns, the fences and the corn, the scarecrow, the hay bales, the cart, the windmill and the farmhouse on the hill. The bush beside the arch is outlined by hand. The chains and vines hanging from the arch are picked by colour (what isn't the forest's dark blue), so they don't carry the forest seen through the arch with them.
- The corn is in the room's layer, with the fences, so the scarecrow and the bales don't slide against it. The windmill rises above the far hills into the sky: it is kept whole in the far forest's layer (the cutting tool's `--far`), so its sails don't drift away from its tower.
- The picture is scaled to 2017 x 1135 px, so the middle of its path lands on the floor line (row 19), and cut to the room's 37 x 23 tiles, just past the big hay bale. The cart beyond, where the second field's picture begins, is taken out of the room's layer, and its place is painted in from the room's own fence, grass and path around it (the cutting tool's `--erase-fill`), so they carry on to the cut.
- 6 ledges, measured on the picture: the arch's roof, the bush beside it, the scarecrow's two arms, and the low and the big hay bale. The climbs: a double jump onto the bush, then a jump onto the arch's roof; the low bale, then the big one or the scarecrow's arms.
- The farmer stands on the path by the bales (a marker: his quest is to come), a sword soldier on the path, and a crossbowman on the big bale. The barn, the hayloft, the pond and the apple tree went with the dusk painting, and so did wading: no room has water (`~`) now. The three bugs go to the second field.
- Nothing moves yet: the windmill, the lanterns, the corn and the scarecrow's rags will move with the motion.

**Farmlands East at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-5-night.png`, 1969 x 799, kept out of git)
- The farm's second field, a new room between the Farmlands and the Main House: the Main House and the rooms under it moved 57 tiles east to make room.
- Cut like the Farmlands: SAM finds the sky, the moon, the trees, the cart, the pergola and its lantern, fences, bushes, mushrooms and rocks. Three masks are made by hand (`tools/room_cutting/`): the thin vines hanging from the great tree's canopy, picked by darkness (SAM leaves them out, and in the sky's layer they drifted off the tree); the misty pines under the canopy, given to the sky's layer down to the first near thing (the far layer's top had run from one gap in the vines to the next in tall points that slid apart from the pines); and SAM's sky without its specks of light deep in the forest, each of which cut a thin slit down into the far layer.
- The far tree behind the pergola stands up into misty forest: behind it, the sky's layer is a blur of the far layer (the cutting tool's `--blur-behind`), not painted-in sky, which was pale and peeked out beside it as the layers slid.
- The picture is shown whole: scaled to the room's 57 x 23 tiles (2736 x 1104 px, a hair wider than its own shape) and moved up 19 px, so the middle of its path lands on the floor line (row 19). It ends with the left half of a great tree and a lamp post on its left; the Main House's picture starts with the tree's right half and a lamp post on its right, so the two rooms meet as one tree (a test checks both paintings are solid down its trunk at the join). Two boxes (the cutting tool's `--near-box`) put the tree's foot, its roots and ivy, and the rocks by the lamp post in the room's layer: SAM leaves them to the far layer, where they slid off the trunk. A third box does the same for the mushroom tree's foot (2026-12-06): its roots, and the moss, plants and rocks between them, were half in the far layer, and the tree came apart as the layers slid (a test checks its foot is solid in the room's layer).
- It is flat, with no depth (2026-12-06, Ramy's choice): its room's layer is the whole picture, solid (the cutting tool's `--flat 144`), so nothing behind it shows and nothing slides: the mushroom tree looks as painted wherever the camera is (as the layers slid, the sky and forest seen through its leaves and round its trunk changed). Only its first and last 200 px fade in from see-through at the room's edge, where the layers behind still show and blend into the next room's (a test checks it is solid everywhere else).
- 9 ledges, measured on the picture: the cart, the pergola's roof, four mushroom shelves up the great tree's trunk, a rock and two bushes. The climbs: the cart, then the pergola's roof; the mushrooms, one above another, up the trunk.
- The three walker bugs (moss beetles) roam its path, and the lantern moth (from the Elderwood Edge) flies by the lamp post at its east end.
- Nothing moves yet: the lanterns, the vines and the mushrooms will move with the motion.

**Main House at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-6-night.png`, 2172 x 724, kept out of git)
- A wide picture (3:1), so the room stays 69 tiles wide: the big tree's right half with its lamp post (its left half ends the Farmlands East's picture), the broken arch, the cart, the well, the banners, the shed and the whole house, with far houses glowing in the misty pines.
- The map ends here for now (2026-12-06): its east side is a wall. The Elderwood Edge, which came after it, is gone.
- Cut like the Farmlands: SAM finds the sky, the moon, the big tree, the lamp post and lanterns, the arch, fences, bushes, the cart, the banners, the well's roof and bucket, the shed's roof, the house with its roofs, chimneys, balcony, door and windows, the barrels and a chimney's smoke. Four masks are made by hand (`tools/room_cutting/`): the well's posts, braces and stone base, the banners' poles and the shed's post and beam (boxes); the roots, rocks and bushes at the foot of the big tree and the lamp post (a polygon); and SAM's sky without its specks. The smoke is in the room's layer, so it stays on its chimney.
- The picture is scaled to 3312 x 1104 px and moved up 32 px, so the middle of its path lands on the floor line (row 19). Its grid has no ceiling: Rey can climb up to the chimneys at the top of the picture.
- 17 ledges, measured on the picture: the bushes by the big tree, the lamp post's arm, the arch, a bush, the cart, the well's rim and roof, the barrels, the shed's roof, the balcony, the roof, its chimneys and the porch roof. The fences and the banners are not ledges. The climbs: the bushes to the lamp post's arm; the arch; the well's rim to its roof; the barrels to the shed's roof, then the balcony, the roof and its chimneys.
- Kobo fights in the courtyard, his arena running from the big tree's lamp post to the shed (194 to 2354 px); two sword soldiers stand past it, by the house.
- The door (columns 57 to 60) is painted closed: up or interact in front of it takes Rey into the hall (world.json's `doors`), and he comes back out in front of it. Coming up the well from the secret room, he lands on its stone rim.
- Nothing moves yet, and no fire is painted: the attack's flames and smoke will be added as moving effects, so they can die down after Kobo. The dusk painting's lanterns, bucket, leaves, mist and motion maps went with it.

**Main House Hall at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-7-night.png`, 1774 x 887, kept out of git), the first room indoors
- Cut indoors (`tools/room_cutting/indoor_layers.py`): there is no sky, far forest or skyline to cut along, so the whole picture is the room's layer. Its four windows get a back layer (0.86): their glass, found by its colour (bright blue, well above red and green, in a box round each window), is cut out of the room's layer, and the night it shows is painted on past the glass, behind the frames, so it never runs out as it slides.
- The picture is scaled to 2208 x 1104 px (46 x 23 tiles) and moved up 26 px, so the middle of its floor is on the floor line (row 17).
- 15 ledges, measured on the picture: the landing and steps by the door, crates, shelves, a barrel, the cupboard, the gallery, the table, the mantel, the little table by the fire, the stairs and the passage. The climbs: the crates and shelves, or the barrel and the cupboard, to the gallery that runs along the hall; the table to the mantel and on to the gallery.
- At its right end the stairs go down to a passage under the floor. Its trapdoor (columns 40 to 44, under the painted hatch) drops Rey into the vault once he has Kobo's key: the hole and the vault's shaft under it are wider than he is, so he falls straight through.
- It sits apart in the world, reached only by the Main House's door, with the vault under its stairs.
- Nothing moves yet: the fire, the candles, the lanterns, and the sausages and herbs will move with the motion.

**Vault at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-8-night.png`, 1659 x 948, kept out of git), the cellar under the Main House
- Indoors with no window (`indoor_layers.py`): the whole picture is the room's one layer, scaled to 1920 x 1104 px (0.6% taller than to scale) and moved up 22 px, so the middle of its floor is on the floor line (row 17).
- The shaft from the hall's trapdoor (columns 29 to 33) opens over the painted hatch, and the broken ladder under it is painted. No platform reaches back up: a test jumps from every platform, every way, with and without the double jump, and he never gets back into the hall.
- 10 ledges, measured on the picture: the tall shelf and one of its shelves, the crates, the sacks, the table, the wall shelf, a barrel, a crate, and the barrels by the far wall. The broken crate under the ladder is not one.
- The secret door is the painted arched door on the left wall (columns 1 to 5, rows 13 to 16): Kobo's key opens it, to the secret room.
- Nothing moves yet: the dusk painting's lanterns, ladder, lights and motes went with it; the lanterns and the chains will move with the motion.

**Secret Room at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-9-night.png`, 1672 x 941, kept out of git)
- Indoors with no window, cut like the Vault: scaled to 1920 x 1104 px (2.2% taller than to scale) and moved down 5 px (its top rows mirrored), so the middle of its floor is on the floor line (row 18).
- 9 ledges, measured on the picture: the crates and chest by the well, the braziers, the altar, the chest and the crates by the door.
- The map piece (a scroll) and the first Heart key were painted over the altar. On 2026-12-07 they were painted off it (filled in from the wall round them, with its grain), and they float there now as pickups (grid `M` and `h`).
- The door back to the vault (columns 35 to 39) is at rows 14 to 17, its feet on the floor. The way out is the well's chain (`chains` in `layers.json`, built like a ladder: Rey climbs it hand over hand, with his chain drawings): at its top (a door at columns 4 to 8, rows 2 to 6), up takes him out onto the rim of the Main House's well, one way. The well's bucket is painted.
- Nothing moves yet: the braziers' fire, the banners, the vines and the light down the well will move with the motion.

**Storage Cellar at night** (2026-12-06; Ramy's picture `art_sources/rooms/room-10-night.png`, 1649 x 954, kept out of git)
- Indoors with no window, cut like the Vault: scaled to 1920 x 1104 px and moved up 10 px, so the middle of its floor is on the floor line (row 18). Its side walls are one tile thick (they were two), as painted.
- 13 ledges, measured on the picture: the tall shelf and two of its shelves, the crates (those by the post too), barrels, the table and the long shelf across the back.
- The ladder is painted, and Rey climbs it (`ladders` in `layers.json`, built as an area: up and down, the Climb state). It runs from the floor up the shaft (columns 13 to 16), its sides on the painted rails. Since 2026-12-07 it ends in the cellar, 3 tiles under its top (no ladder comes up into the square): at its top a press of up takes him out of the square's trapdoor onto the floor beside it (a door that works only at the ladder's top, `from_ladder`), and down on the trapdoor takes him back to the ladder's top, holding on (`onto_ladder`).
- Nothing moves yet: the dusk painting's lanterns and unused layer files went with it; the lanterns, and the hams, onions and fish, will move with the motion.

**Elderwood Edge** (taken off the map 2026-12-06): the last room built in Blender from an older painting, after the Main House. The map ends at the Main House for now, so it went with its painting, grid, art, waterfalls and thorn pit; its lantern moth went to the Farmlands East. Its build is in the git history (up to commit 505d9a9).

**Adding a room**: a night picture is cut by the tools in `tools/room_cutting/` (`make_layers.py` from SAM's masks outdoors, `indoor_layers.py` indoors), into `assets/art/<key>/`. Its `layers.json` lists its layers, and the ledges measured on the picture. Outdoors, run `finish_joins.py` after it (above), so it runs on into the rooms beside it with no line, then `clean_glows.py`, which paints out the halves of lantern glows left in the far forest (add the new room's spots to its list). Then write its grid and its `world.json` entry, and run the room builder (`godot --headless --path . --import`, then `godot --headless --path . --script res://scripts/tools/room_builder.gd`). Exits must arrive at least a tile and a third from the room's edge, or Rey touches the way back (a test checks it).
