# Dungeon Slasher (Roblox)

A Roblox take on the Steam roguelike *Dungeon Slasher*: a side-scrolling action roguelike where you build runs from combinations of characters, skills and artifacts.

## Plan so far

- **2.5D, not true 2D.** 3D models locked to one axis with a side-on camera. Roblox handles this much better than sprite sheets, and it uses animation and VFX skills directly.
- **Main systems:** combat (hitboxes, combos, dash, knockback), enemy AI and bosses, a skill and artifact synergy system built from small stat and attack modifiers, random room layouts and run flow, and meta progression saved in DataStores.
- **Hardest parts:** how combat feels (needs lots of playtesting), the UI (skill-pick cards, artifacts, forge, run summary) and the sheer amount of content.
- **First version scope:** 1 character, about 15 skills and 10 artifacts, 1 chapter with a boss, 1 mode.
- **Rough timeline:** about 5–7 days of coding for that first version, 2–3 weeks for a fuller game. Art and models are the biggest unknown.

## Character concept art (`art/`)

Every attempt is kept, the bad ones included, in the order they were made.

| Folder | What it is | Notes |
|---|---|---|
| `01_hooded_wanderer_v1` | 18×20 hooded wanderer | First quick sketch. Too simple. |
| `02_hooded_wanderer_v2` | 40×38 shaded hooded wanderer | Mirrored body with light and outlines. The sword from the in-chat version is left out of this recreation. |
| `03_white_haired_swordsman` | 48×64 white-haired swordsman + lit dungeon scene | Built from shapes. Looked stiff and blocky. |
| `04_heroine_standing` | 40×52 female swordswoman, placed pixel by pixel | Better proportions, but stands straight like a stick. |
| `05_heroine_combat_stance` | 80×72 heroine in a sword-ready lunge | **Current best.** Built on a posable skeleton with rounded shading on every limb. |

`sprite_raw.png` is the real-size sprite. `sprite_x8.png` / `sprite_x10.png` are enlarged for viewing. `scene.png` and `closeup.png` show the character in a lit dungeon with torches, blade glow, embers and a vignette. The pixel art is layered with soft lighting, the way Dungeon Slasher mixes art styles.

**Still to improve on 05:** the face (small and crowded) and the outfit (needs layered folds and accessories). The design is also open to change.

## Tools (`tools/`)

Python scripts that generate the art (needs Pillow). Each writes its PNGs to the current folder, and the scene scripts read the sprite PNGs from that same folder.

- `early.py`: recreates attempts 01 and 02
- `hero.py` → `scene.py`: attempt 03
- `heroine.py` → `scene2.py`: attempt 04
- `pose.py` → `scene3.py`: attempt 05. To make a new pose or animation frame, edit the joint positions in the `POSE` section.

```
cd tools
python3 pose.py && python3 scene3.py
```
