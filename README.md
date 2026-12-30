# Loop Stories + Monster Forge

Story video maker with its own 3D characters, monsters, towns and sounds.

## Claude, start here

The owner gives you this link to make a story video. The full guide is `loop-stories/SKILL.md`.

1. Get only the video maker. Do not download the whole repo, it is 1.3 GB:
   ```bash
   git clone --depth 1 --filter=blob:none --sparse https://github.com/imakeditz6-arch/lol-lol-lol ~/repo
   cd ~/repo && git sparse-checkout set loop-stories && cp -r loop-stories ~/loop-stories && cd ~/loop-stories
   ```
2. Read `SKILL.md` and follow it step by step. Models and sounds are downloaded by themselves when a story needs them.
3. Begin by asking the owner: "What is the story about?" Then script, voice, monster choice, **draft first**, "720p or 1080p?", full video.

Use simple English and short messages. Everything in the videos is in English.

## For the owner

Send this to Claude:

> Use the skill in this repo and make a story: https://github.com/imakeditz6-arch/lol-lol-lol

In claude.ai, "Code execution and file creation" must be on in Settings. If the link does not work there, upload the file `loop-stories.skill` under Customize, Skills.

# What is in this repo

3D models, pictures and videos made with Blender from code, on Claude's cloud computer.

![Five monsters](dragons/creatures_poster_4k.png)

## Monsters and dragons

| Project | Finished files | Code |
| --- | --- | --- |
| **Cartoon dragon** | `dragon/cartoon_dragon.png`, `.blend` files, fire, spin and "how it was built" videos | `dragon/scripts/` |
| **Dragon fight** | `dragons/dragon_fight.mp4`, `dragons/sheet_black_dragon.png`, `dragons/sheet_white_dragon.png` | `dragons/scripts/` |
| **Block city** | `dragons/block_city_4k.png`, `dragons/block_city_sky_4k.png` | `dragons/city/` |
| **Monster Blender files** | `monsters/`: 5 monsters and 2 big dragons as `.blend`, with skeletons | `dragons/blend/` |
| **Monster collection** | `dragons/monster_studio_offline.html`, `dragons/creatures_poster_4k.png`, 3D files in `dragons/creatures/out/` | `dragons/creatures/` |

## Roblox assets

![Characters](roblox_assets/00_Pictures/Characters.jpg)

All the Roblox style models are in `roblox_assets/`. Every folder has a picture sheet in `roblox_assets/00_Pictures/`.

| Folder | What is inside |
| --- | --- |
| `01_Characters` | 146 characters, with a skeleton |
| `02_Hairs`, `03_Jackets`, `04_Clothes_Pictures` | 49 hairs, 16 jackets, shirt and pants pictures |
| `05_Buildings`, `06_Story_Places` | 67 buildings, 67 places with rooms and streets |
| `07_Towns_And_Kingdoms` | a city, a town, an ancient town and 5 kingdoms |
| `08_Swords_And_Weapons`, `09_Items` | 52 weapons, 30 items |
| `10_Creatures`, `11_Realistic_Monsters` | 33 creatures and 13 realistic monsters, with moves |
| `12_Powers` | effect pictures, sounds, videos on black, a Roblox power pack |
| `13_Animations` | 125 moves for the characters |
| `14_Faces` | eyes and mouths |
| `15_Extras` | 186 Roblox builds, the modelling kit, an old Loop Stories version (use the folder `loop-stories` instead) |
| `16_Sounds` | 188 sound effects and music, lossless, all CC0 (`SOURCES.md`) |

`manifest.json` is the list that the Loop Stories skill reads to find characters, places, moves and faces.

## Monster studio

Download `dragons/monster_studio_offline.html` and open it in a browser. Pick a monster, tap **Animate**, drag the dots, move the red line, pose again and press **Play**. It needs no internet and no Blender.

The five monsters in `dragons/creatures/out/` are standard `.glb` files, each with a skeleton and 6 moves. Their sounds are in `dragons/creatures/page/snd/`.

## Running the code

- The scripts expect this repository at `/home/user/blender-on-claude-computer` and Blender's Python (bpy 5.3) at `/opt/blender53/venv/bin/python`, with numpy, scipy, numba, Pillow, OpenEXR, xatlas and fast_simplification.
- `build/` and `dragons/tex/` are not saved here. The scripts make them again, so the first run is slow. For the skin textures, run `scripts/tex.py scales` from the `dragons/` folder, then the same with `pebble` and `noise`.
- To rebuild a monster: `bakeall.sh`, then `pack.sh gaunt` (or another name) in `dragons/creatures/`.
- To rebuild the offline studio: `npm install`, then `python3 make_offline.py` in `dragons/creatures/webtools/`.

## Fonts

Grenze Gotisch, Alegreya Sans and Fredoka use the SIL Open Font License, and Luckiest Guy uses the Apache License 2.0. The licence texts are next to the font files.
