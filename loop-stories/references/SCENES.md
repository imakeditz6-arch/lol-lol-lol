# How to write scenes

`stories/NAME/scenes.py`, run with `python3 stories/NAME/scenes.py` from the skill folder. It writes `story.json`.

```python
import sys; sys.path.insert(0, 'scripts'); from kit import *
s = Story('troll_test', light='evening')
T = P('cave_troll', 0, -9, 0, 'idle')
s.shot([0, 0], [me(0, 3, 180)], K((0, [2.6, 1.2, 7.5], [0, 1.6, 0], 54), (1, [1.2, 1.5, 5.4], [0, 1.7, 0], 50)))
s.shot([2, 0], [me(1.2, 2, 0, mood='shocked', look='camera'), dict(T, moves=[[.9, 'roar']])], K((0, [2.2, 1, 6.4], [.4, 2, 0], 56), (1, [2.4, .8, 7.6], [0, 2.9, -6], 58)))
s.save()          # the last shot gets the white flash and FOLLOW FOR PART 2 (end=None: no end card)
```

## Shots
`s.shot([line, word], cast, camera, options)`: the shot starts when that word is said and ends when the next shot starts. Lines and words count from 0. `s.since(line, word, at)` = seconds from the start of the shot at `at` to a word: use it so that an action happens exactly on its word.

Metres, x right, z to the viewer, y up. A person is 1.75 m. `turn` 0 looks to +z, 180 to -z, 90 to +x.

**Camera** `K((t, [x, y, z], [look x, y, z], fov), ...)`: flies through the points, stretched to the length of the shot. Eye height 1.0 to 1.8, face shot about 1.6 m away with fov 46, whole person 4 m, town view from y 8 to 20. `far('cave_troll')` gives the distance to see a whole monster. For a quick shot without points: `{'shot': 'face|close|medium|full|wide|huge|low|top|insert', 'on': 'Inox', 'side': 24, 'move': 'push|pull|left|right|up|down|orbit|still|crash'}`.

In `forest`, `park`, `graveyard` and rooms, things can stand between the camera and the person: stay within 2.5 to 5 m of the person and look at the pictures. If something covers a person, or the person is cut at the edge, move the camera or the person and look again.

**Cast** `P(who, x, z, turn, move, ...)`, `me(...)` = Inox. `who`: a name (`references/NAMES.txt`), a number (`'3'` is grandpa, `references/characters.jpg`), a creature or monster id.
- `to=[x, z]` walks or runs there; `from`, `until` seconds; `speed`; `move='run'`
- `moves=[[second, 'move'], ...]` changes the move. People: every `move` in library.json. Monsters: see `moves` there (idle, walk, attack, roar, hurt, defeat, some fly)
- `mood` for named people: normal, happy, sad, angry, scared, shocked and more (`MOODS` in engine/town.js)
- `faces=[[second, 'N_laugh']]` for numbered people: pictures in `faces/`; `talk=['3_t1', '3_t2', '3_t3'], talkFrom=second` moves the mouth
- `look`: 'camera', a name, or [x, y, z]
- `hold='king_sword'` puts an item in the hand; `height=3` changes the size; `freeze`, `start`, `phase` for the timing of the move
- `ring(...)` a crowd around a point, `rows('laugh' or 'shock', ...)` people in rows for reactions. Leave the place in front of the camera free: `free=lambda x, z: not (abs(x) < 3 and z > 1)`. More than 90 people is slow.

**Options of a shot**: `place`, `light` (day golden sunset late evening night fog storm winter red inside inside_dark), `speaker='Inox'` (mouth moves, others look there), `fx=['rain'|'snow'|'petals'|'leaves'|'embers'|'dust']`, `flash=[seconds]` lightning, `puffs=[boom(...)]` dust and sparks, `props=[[id, x, z, turn, scale, y]]`, `signs`, `powers=[{'name', 'at', 'on' or x/z, 'size'}]` (first `python3 scripts/power.py NAME fire_ball`), `white=[[t, 0..1]]`, `whip='left'`, `area` (size of the sharp shadow, 14 close, 26 wide).

**A loop story** (the end runs into the start): use `Story(NAME, end=None, loop=True)` and make the last shot `s.shot([last line, 0], [], K((0, [0, 2, 8], [0, 1.5, 0], 50), (1, [0, 2, 8], [0, 1.5, 0], 50)), loop=True)`: the engine shows the first scene there again, so the video starts over without a jump.

## Places
- `story_town`: the big town (square, 3 lines of houses, forest, sea at -z, town hall at +z). Free square: x -10..10, z -40..25.
- `sword_town`: the same with the sword in the stone at 0, 0. Options `stone=['fail'|'pull', 'play', start]`, `glow`, `wipe`, `nameGlow`, the moves `sword_pull`, `sword_fail`, and `nameOnStone='INOX'` in Story(...). See stories/sword_part1/gen.py.
- Any id of a place, town or building in library.json works as `place`, for example `forest`, `graveyard`, `school_hallway`, `home_bedroom_kid`, `ice_kingdom`.
- Own set: `Story(..., sets={'cave': {'like': 'story_town', 'add': [[id, x, z, turn, scale]], 'light': 'storm'}})`. Keys: pieces, ground (grass sand stone road snow dirt wood none), sea, floors, bunting, signs, scatter, lamps, boxes.

## Sound: stories/NAME/sound_plan.py, then `bash scripts/sound.sh NAME`
```python
import sys; sys.path.insert(0, 'scripts'); from soundkit import *
s = Sound('troll_test'); s.bed(['wind1'], -30); s.music('m_insistent', -25)
s.knock(s.w(0, 1)); s.roar(s.w(2) + .9, 'giant')     # the roar starts when the mouth opens
s.S(s.w(1, 2), 'door_open1', -18, rate=.9, big=.2)  # on word 2 of line 1. A lower rate = bigger and deeper
s.stomp([s.w(3), s.w(3) + .5]); s.endcard(4); s.save()
```
Ready ways: `roar(t, 'giant'|'dark'|'big'|'beast')`, `stomp([t...])` giant steps, `run(from, to, ground='footgrass'|'footwood'|'footsnow'|'step')`, `steps([t...])`, `knock(t)`, `door(t, 'open'|'close'|'slam')`, `thunder(t)`, `rain()`, `night()`, `fire(on)`, `laugh(t)`, `gasp(t)`, `heart(t)`, `endcard(line)`.

Every sound: applause1 applause2 bell bell_low birds1 birds2 birds3 blade1 blade2 blade3 body1 body2 body3 boom boom_soft braam breath1 breath2 breath3 car_horn cat chain1 chain2 clang clap1 clap2 clock cloth1 cloth2 cloth3 coins creak creak2 crickets1 crickets2 dog1 dog2 door_close1 door_close2 door_close3 door_open1 door_open2 draw drum eerie1 eerie2 eerie3 engine fall fanfare fire_burst1 fire_burst3 fire_loop1 fire_loop2 fireworks1 fireworks2 flick footgrass1 footgrass2 footgrass3 footgrass4 footsnow1 footsnow2 footsnow3 footsnow4 footwood1 footwood2 footwood3 footwood4 frog gasp1 gasp2 gasp3 gasp4 glass1 glass2 glass_real1 glass_real2 grind grunt1 grunt2 grunt3 gust heart howl impact_whoosh insects key keyboard knock1 knock2 knock3 laugh0 laugh1 laugh2 laugh3 laugh4 laugh5 laugh6 laugh7 laugh8 leather lock m_cinematic_synth_pad m_insistent m_magic_town m_observing_the_star m_where_time_stands_still mbreath1 mbreath2 metal_fall1 metal_fall2 metalhit mine pianobell plate rain revcym reverse riser riser_air riser_long riser_tension roar_beast roar_big roar_dark roar_giant rockbreak rockbreak1 rocks1 rocks2 rocks3 rooster rope_whoosh rub rumble scrape scrape2 sea1 sea2 serrated shimmer siren slam slide slime1 slime2 snap sniff sparkle1 spell1 spell2 splash1 splash2 splash3 step1 step2 step3 step4 subdrop talk tap thump thunder thunder1 thunder2 thunder_far train unsheath unsheath2 walk1 walk2 water water_drops whoa whoosh_big whoosh_fast whoosh_metal whoosh_slow whoosh_soft wind1 wind2 wipe wipe2 wood_hit1 wood_hit2 woodbreak wop.

Most scenes need three layers: a place (wind, crickets, rain), the actions, and one big hit at the big moment.

If the sounds hide a word or the limiter goes under 0.55, make the loudest sounds of that second 3 to 6 dB quieter.
Run it again after every change of the voice.
