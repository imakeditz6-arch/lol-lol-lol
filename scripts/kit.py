"""kit.py: write a story in few lines. In stories/NAME/scenes.py:
  import sys; sys.path.insert(0, 'scripts'); from kit import *
  s = Story('NAME'); s.shot([0, 0], [me(x=.6, z=6)], K((0, pos, look, fov), (1, pos, look, fov))); s.save()"""
import json, math, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIB = {e['id']: e for e in json.load(open(ROOT + '/library.json'))['models']}
CROWD = [1, 2, 4, 5, 6, 8, 12, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 27, 28, 29, 30, 31, 33, 34, 36, 40, 44, 48, 50, 51, 53, 58, 59, 61, 62, 65, 66, 75, 77, 79, 86, 87, 90, 95, 96, 98, 99, 105, 110, 115, 121]   # town people that look good together
FACES = [6, 19, 17, 28, 34, 18, 48, 75, 25, 96, 4, 77]   # these also have faces/N_laugh.jpg and faces/N_shock.jpg
def K(*k): return {'path': [dict(zip(('t', 'pos', 'look', 'fov'), q)) for q in k], 'lens': .006}   # a flowing drone camera. t is 0..anything, it is stretched to the length of the shot
def P(who, x, z, turn=180, move='idle', **o): return {'who': str(who), 'x': x, 'z': z, 'turn': turn, 'move': move, 'y': .012, **o}
def me(x=.6, z=6.3, turn=180, move='idle', **o): return P('Inox', x, z, turn, move, **{'mood': 'normal', **o})
def ring(n=86, r0=5.0, r1=14.5, look=(0, 0), free=lambda x, z: True, seed=5, moves=('idle', 'idle', 'idle_look_around', 'talk', 'cross_arms', 'hands_on_hips', 'point_forward', 'clap', 'cheer')):
    """people around a point, everybody looks at it"""
    R = random.Random(seed); out = []; pts = []
    for _ in range(9000):
        if len(out) >= n: break
        a, d = R.uniform(0, 2 * math.pi), R.uniform(r0, r1); x, z = look[0] + math.sin(a) * d, look[1] + math.cos(a) * d
        if abs(x) > 10.4 or not free(x, z) or any(math.hypot(x - p[0], z - p[1]) < 1.08 for p in pts): continue
        pts.append((x, z)); out.append(P(CROWD[len(out) % len(CROWD)], round(x, 2), round(z, 2), round(math.degrees(math.atan2(look[0] - x, look[1] - z)) + R.uniform(-12, 12)), R.choice(moves), phase=round(R.uniform(0, 3), 2)))
    return out
def rows(face=None, move='idle', z=7.9, n=4, wide=6, seed=5):
    """people in rows that look to -z (for reactions). face = 'laugh' or 'shock'"""
    R = random.Random(seed); out = []; k = 0
    for r in range(n):
        for i in range(-wide, wide + 1):
            x = i * 1.12 + (.56 if r % 2 else 0) + R.uniform(-.12, .12); w = FACES[(i + 6 + r * 6) % 12] if r < 2 else CROWD[(k * 7) % len(CROWD)]; k += 1
            if r == 0 and abs(x) < .4: continue
            c = P(w, round(x, 2), round(z + r * 1.25 + R.uniform(-.15, .15), 2), 180 + R.randint(-8, 8), move, phase=round(R.uniform(0, 3), 2))
            if face and w in FACES: c['faces'] = [[0, f'{w}_{face}']]
            out.append(c)
    return out
def far(id): x, h, z = LIB[id if id in LIB else 'real_' + id]['size']; return round(max(h * 1.5, x * 1.1, z * .8) + 1.5, 1)   # how far the camera has to be to see the whole monster
def boom(img, at, x, y, z, **o): return {'img': img, 'at': at, 'x': x, 'y': y, 'z': z, **{'dur': 1, 'n': 5, 'size': [.3, 1.4], 'color': '#c9b8a2', 'a': .45, 'out': 1.2, 'v': [0, .5, 0], 'spread': .3, **o}}   # dust (smoke_04/07/08, dirt_01), sparks (trace_01, star_06, light_02: add=1), ring (smoke_10: flat=1)
class Story:
    def __init__(s, name, place='story_town', light='sunset', end=('FOLLOW FOR', 'PART 2'), **top): s.n = name; s.place, s.light, s.end, s.top = place, light, end, top; s.W = json.load(open(f'{ROOT}/stories/{name}/words.json')); s.S = []
    def said(s, l, j=0): return s.W[l][j][1]   # film second when word j of line l starts
    def since(s, l, j, at): return round(s.said(l, j) - s.said(*at) + .06, 3)   # the same, counted from the start of the shot that begins at word at=[line, word]
    def shot(s, at, cast, cam, **o): q = {'at': list(at), 'place': s.place, 'light': s.light, 'area': 18, 'cast': [dict(c) for c in cast], 'cam': cam, 'wait': -.06, **o}; s.S.append(q); return q
    def save(s, tail=1.0):
        S = s.S; last = s.W[-1][-1][2]; S[0]['at'] = [0, 0]; S[0]['wait'] = 0; T0 = [0] + [s.said(*q['at']) + q['wait'] for q in S[1:]]; end = last + tail
        for i, q in enumerate(S):
            d = (T0[i + 1] if i + 1 < len(S) else end) - T0[i]; pt = q['cam'].get('path'); assert d > .2, f'shot {i} at {q["at"]} is too short ({d:.2f} s)'
            if pt and pt[-1]['t'] > 0:
                k = d / pt[-1]['t']; q['cam'] = {**q['cam'], 'path': [{**c, 't': round(c['t'] * k, 3)} for c in pt]}
            for n in ('glow', 'wipe', 'nameGlow'):
                if isinstance(q.get(n), list): q[n] = [[round(a * d / q[n][-1][0], 3), b] for a, b in q[n]] if q[n][-1][0] else q[n]
            for c in q['cast']:
                for m in [c['move'], *[m[1] for m in c.get('moves', [])]]: assert m in LIB or c['who'].lower() in LIB or 'real_' + c['who'].lower() in LIB or m.startswith('sword_'), f'no move called {m}, or nobody called {c["who"]}'
        if s.end and len(S) > 1: d = T0[-1] - T0[-2]; S[-1]['end'] = list(s.end); S[-1].setdefault('white', [[0, 1], [.35, 0]]); S[-2].setdefault('white', [[0, 0], [round(d - .22, 2), 0], [round(d - .02, 2), 1]])   # white flash, then the end card
        json.dump({'title': s.n, 'loop': False, 'hit': False, 'tail': tail, 'captionSize': 82, 'captionY': .70, 'shots': S, **s.top}, open(f'{ROOT}/stories/{s.n}/story.json', 'w')); print(len(S), 'shots,', round(end, 1), 's;', ' '.join(f'{i}:{t:.1f}' for i, t in enumerate(T0)))
