---
name: loop-stories
description: Makes finished vertical story videos (YouTube Shorts, TikTok, Reels) in the "In This Town" style, with the owner's Roblox-style characters, a 3D town, realistic monsters, natural voice, word-by-word captions, sound effects and music. Use it whenever the owner asks for a story, a loop story, a part 1 / part 2, a hook, a script with tags, a voice for a story, a draft, or a full 720p/1080p render, even if they only say "make a story" or "continue the story". It always goes story, script, voice, monster choice, draft, OK, 720p or 1080p, full render.
---

# Loop Stories: the "In This Town" story engine

The owner tells or approves a story, and this skill turns it into a finished video. The engine (three.js in a hidden browser) draws every frame. All models come from the owner's asset repo (`config.json`), downloaded by themselves the first time they are used.

## How to talk to the owner
- Simple English, short messages, friendly. No technical words.
- Everything in the project is in English only: script, captions, file names, titles. Also when the owner writes in another language or asks for another one in passing.
- Never number script lines. Plain lines only.
- The owner has no PC and a usage limit: do not redo work, do not ask what can be decided, do not send walls of text.
- Be honest about sound: it can be measured here, not heard.

## First: can this Claude render?
Everything is in this folder: the engine, the scripts, the faces. Only the models and sounds come from the owner's asset repo (`config.json`), by themselves, when a story needs them.
The skill folder may be read-only, so work in a copy: `cp -r THIS_FOLDER ~/loop-stories && chmod -R u+w ~/loop-stories && cd ~/loop-stories`. Run every command from there.
Then `bash scripts/check.sh`. It says one of these:
- **READY** (Claude Code in the cloud): `bash scripts/setup.sh` once (add the word `grandpa` if the old man speaks), then the steps below.
- **SMALL** (for example the free claude.ai chat): **the small way** below.
- **NOT READY**: say honestly what is missing. If only the browser is missing, try `npm install -g playwright && npx playwright install --with-deps chromium` once. If the asset repo cannot be reached, the owner can allow github.com in Settings (network access for code execution). If it stays NOT READY, make the story, the script and the scenes, test them with `python3 scripts/story_code.py check NAME`, and do not promise a video from this chat.

## The small way (free claude.ai chat)
The same steps, the same engine, models, voice and sounds. Only these commands are different:
- `bash scripts/setup.sh free` once. Every message may start on an empty computer: if the folder is gone, copy it and set up again, and write the story files again from the chat.
- Draft: `bash scripts/free.sh NAME draft`. Full: `bash scripts/free.sh NAME 720` (or 1080, about twice as slow).
- It stops by itself after 200 seconds and says NOT FINISHED. Run the same command again until it says FINISHED. Do not explain every run to the owner. If this computer stops commands earlier, use `SEC=90 bash scripts/free.sh ...`.
- Free messages are limited, so keep the video 10 to 20 seconds, one or two people and one monster in a scene (no big crowd), and make a longer story in parts. If the limit is near, send what is finished.
- Words are not checked by a speech recognizer here, so keep the sounds a little quieter than the voice.

## The steps. One at a time, in this order
1. **Ask for the story.** "What is the story about?" If the owner has no idea, offer three hooks of one second each. Then write the script: first line is the hook, short sentences, 30 to 40 lines for about 45 seconds, one new thing every 2 to 3 seconds. A loop story ends so that the first line fits right after the last. A part story stops at the biggest moment, with "Follow for part two!" as the last line.
2. **Script with tags.** Save `stories/NAME/script.txt`, one line per row, and show it as plain lines. Tags: `[pause]` `[pause 0.8]` `[long pause]` `[slow]` `[fast]` `[quiet]` `[loud]`. Another speaker: `grandpa: Run, kid!` Write numbers as words. Wait for the OK.
3. **Ask about the voice.** "Will you send your voice, or should I make it?"
   - The owner's recording: `tools/py/bin/python scripts/align.py NAME recording.mp3`. Never change their voice, only its loudness.
   - Made here: `tools/py/bin/python scripts/voice.py NAME`. The storyteller is the voice that the owner chose, keep it. Send `voice.mp3` and wait for the OK.
4. **Is there a monster (or a creature)?** Send all three pictures `references/monsters_1_realistic.jpg`, `monsters_2_creatures.jpg`, `monsters_3_horror.jpg` and ask which one to use. Do not choose for the owner.
5. **Build the scenes.** Read `references/SCENES.md`, write `scenes.py` and `sound_plan.py`, look at pictures with `scripts/stills.sh NAME` until every scene is right.
6. **Draft. Always before full quality.** `bash scripts/draft.sh NAME`, send it, ask what to change. The owner's rule: never start with full quality. `full.sh` refuses to run without `stories/NAME/DRAFT_OK`; create that file only after the owner said the draft is good.
7. **Ask: "720p or 1080p?"** Never 2K or 4K.
8. **Full quality.** `bash scripts/full.sh NAME 1080` in the background. Tell the real time (below). When the first pieces are done, check them. Then send the video with a title, a short description and about 10 hashtags, #shorts first.

## Models: always the library first
`library.json` lists everything in the repo: people, monsters, creatures, places, buildings, weapons, items, moves. Search it before anything else. Never make again what is already there. If something is really missing, tell the owner what, then build only that one thing, as good as the rest (blocky people of the same height, realistic monsters, no low poly), and save it as `stories/NAME/assets/ID.glb`, used as `local:ID`.

## What makes it look like the good one (same quality every time)
- Copy the quality of `stories/sword_part1` (the finished example: `gen.py` and `sound_plan.py`).
- Long flowing drone cameras with a wide lens (fov 45 to 58): somebody close in front, the town deep behind. No shaking, no tilted pictures, no cuts under half a second.
- The background is always full: houses, then forest. If empty grass or an empty horizon shows, turn the camera or lower it.
- An important thing (a stone, a door, a sword) looks the same in every scene.
- People are never bigger than houses. Monsters are bigger than people.
- Speaking people look at each other or into the camera. Speakers with a living face are the named ones (`references/NAMES.txt`); the others need a picture in `faces/`.
- Monsters: `evening` and `storm` are scary and still clear. `night` is very dark.
- Captions are one word at a time, on the spoken word (done by itself).
- Sound: only the real sounds of the list in `references/SCENES.md`, never beeps made with code. Every action has its own sound on its exact moment (a door that opens, a knock, every step, a roar when the mouth opens), one big hit at a time, quiet before the big moment. `scripts/sound.sh` must say 0 to 2 words missed, about -14 LUFS, and the limiter not under 0.55.
- No blood.

## Time (4 processors, 15 GB)
Draft: about 1 minute per 10 seconds of video (a full town square is slower). Full 1080p: about 2 minutes per second of video (47 seconds took 90 minutes), 720p about a third faster. Monster scenes with few people are faster than a full town square. Finished pieces are kept: if it stops (a background command may run 2 hours), start the same command again.

## Files
- `scripts/kit.py`, `scripts/soundkit.py`: short ways to write scenes and sounds. `references/SCENES.md`: every option.
- `scripts/power.py NAME POWER`: puts one of the owner's 46 power effects into a story.
- 188 sounds in lossless quality, in `roblox_assets/16_Sounds` of the asset repo, all free to use (`sfx/SOURCES.md`, names in `sfx/names.txt`). Keep new ones lossless too (.flac or .wav, no .mp3). `engine/fx/`: dust, sparks, light.
- `stories/sword_part1/`: the finished example. `stories/example_monster/`, `stories/example_forest/`: two short ones, good for the small way.
