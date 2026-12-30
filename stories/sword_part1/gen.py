"""writes story.json: the first 10 seconds"""
import json, math, random
random.seed(5); r = lambda a, b: round(random.uniform(a, b), 2)
L, R = ['brick_house', 'bakery_shop', 'knight_inn', 'flower_shop', 'grey_brick_house', 'book_shop', 'bakery_shop'], ['toy_shop', 'photo_shop', 'old_tea_house', 'ice_cream_shop', 'brick_house', 'flower_shop']
P = [[a, -17, 14 - i * 8.6, 90] for i, a in enumerate(L)] + [[a, 18.5, 14 - i * 8.6, -90] for i, a in enumerate(R)] + [['town_hall', 0, 36, 180], ['white_church', -17, 32, 150], ['clock_tower', 17, 30, 200], ['lighthouse', 40, -66, 0, 1.3], ['windmill', -52, -30, 60, 1.2]]
P += [['street_lamp', s * 11, z, 90 if s < 0 else -90] for s in (-1, 1) for z in (8, -8, -24, -40)] + [['cherry_tree', -11.2, -32, 0, .9], ['cherry_tree', 11.5, -15, 80, .8], ['cherry_tree', 34, 16, 10], ['cherry_tree', -34, -8, 40]]
T = {'pieces': P, 'ground': 'grass', 'sea': -47, 'stone': {'x': 0, 'z': 0, 'turn': 0}, 'light': 'sunset', 'lamps': [[-11, 4.2, 8], [11, 4.2, 8], [-11, 4.2, -8], [11, 4.2, -8]],
 'floors': [{'kind': 'flag', 'x': 0, 'z': -10, 'w': 23, 'd': 68}, {'kind': 'cobble', 'x': -12.6, 'z': -10, 'w': 2.6, 'd': 68, 'y': .016}, {'kind': 'cobble', 'x': 12.6, 'z': -10, 'w': 2.6, 'd': 68, 'y': .016}],
 'rail': [[-14, -43.6, 14, -43.6]], 'bunting': [[[-11, 4.4, z], [11, 4.4, z - 3], 1.0] for z in (8, -8, -24)] + [[[s * 11, 4.4, 8], [s * 11, 4.4, -8], .7] for s in (-1, 1)] + [[[s * 11, 4.4, -8], [s * 11, 4.4, -24], .7] for s in (-1, 1)]}

# ---------- the big town behind the square ----------
LAND = {'x': 26, 'z': 50, 'rise': .2, 'shore': -46.5, 'streetX': [29, 45], 'crossZ': [-21.5, 16.5, 47], 'streetZ': [52, 68], 'crossX': [22, 64], 'edgeX': 60, 'edgeZ': 84}
def _ss(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def H(x, z):   # same formula as landY in engine/bigtown.js
    q = math.hypot(max(0, abs(x) - LAND['x']), max(0, z - LAND['z'])); return LAND['rise'] * q * q / (q + 12) * _ss(LAND['shore'], LAND['shore'] + 34, z) * (1 - .45 * _ss(120, 260, q))
G = random.Random(41); B = []; homes = ['brick_house', 'grey_brick_house', 'blue_suburb_house', 'green_suburb_house', 'knight_inn', 'flower_shop', 'photo_shop', 'book_shop', 'bakery_shop', 'old_tea_house', 'toy_shop', 'brick_house', 'ice_cream_shop']
wide_ = {'apartment_block', 'blue_suburb_house', 'green_suburb_house', 'knight_inn'}; tints = ['#ffffff', '#ffe3cf', '#f7c9b2', '#fff0c9', '#e9d3c4', '#f4b9a4', '#dfe6ea', '#ffd9a8']; last = [None, None]
def house(x, z, turn):
    n = G.choice([h for h in homes if h not in last]); last[:] = [last[1], n]; d = math.hypot(x, z); f = 4.6; y = H(x + f * math.sin(math.radians(turn)), z + f * math.cos(math.radians(turn))) - .05
    B.append([n, round(x, 2), round(z, 2), turn, round(G.uniform(.96, 1.12), 2), round(y, 2), G.choice(tints), 1 if d > 72 else 0])
def tr(kind, x, z, k=1): B.append(['~' + kind, round(x, 2), round(z, 2), round(G.uniform(0, 360)), round(k * G.uniform(.88, 1.15), 2), round(H(x, z) - .04, 2)])
big = ['oak1', 'oak2', 'tall', 'oak1', 'oak2']
for i, cx in enumerate((37, 53)):   # with the row on the square that makes 3 lines of houses
    for sd in (-1, 1):
        for z in (-38, -28.5, -13, -1.5, 9.5, 25.5, 37):
            if i > 2 and G.random() < .12: tr(G.choice(big), sd * cx, z, 1.1); continue
            house(sd * (cx + G.uniform(-.7, .7)), z + G.uniform(-.6, .6), -90 * sd)
            if G.random() < .8: tr(G.choice(big), sd * (cx + 5.5 + G.uniform(-.6, 1)), z + 5.4, .95)
            if G.random() < .45: tr(G.choice(['cypress', 'bush', 'oak2']), sd * (cx - 4.3), z + 5.6, .8)
for i, cz in enumerate((60, 76.5)):
    x = -55 + 6 * (i % 2)
    while x < 58:
        if min(abs(abs(x) - c) for c in LAND['crossX']) < 7.2: x += 3; continue
        if i > 1 and G.random() < .12: tr(G.choice(big), x, cz, 1.1)
        else:
            house(x, cz + G.uniform(-.6, .6), 180)
            if G.random() < .75: tr(G.choice(big), x + 6, cz + 5.5, .95)
            if G.random() < .45: tr(G.choice(['cypress', 'bush', 'oak2']), x + 6, cz - 4.2, .8)
        x += 11.8
# both sides of the town hall, the back of the front row, and the trees on the square
for sd in (-1, 1): house(sd * 31.5, 33 if sd < 0 else 34, -90 * sd); house(sd * 30.5, 46, 180)
for sd, hx in ((-1, 17), (1, 18.5)):
    for i in range(7): tr(G.choice(big), sd * (hx + 7.0), 9.7 - i * 8.6, 1.0)
for x, z, k, q in ((-9.8, 25.5, 'oak1', .95), (9.8, 25.5, 'oak2', 1.05), (-25, 23, 'tall', 1), (25, 22.5, 'oak1', 1), (-9.7, 44, 'tall', 1.15), (9.9, 45, 'tall', 1.1), (-24, 42, 'oak2', 1.1), (24.5, 41, 'tall', 1), (-26, 28, 'cypress', 1), (12, 38, 'oak1', 1.05), (-9.2, 35, 'cypress', 1), (9.4, 34, 'cypress', 1), (-10.6, 17.2, 'oak2', .8), (10.6, 17.2, 'oak1', .76), (-10.7, -16, 'oak1', .78), (10.8, -33, 'oak2', .82)): tr(k, x, z, q)
for x in (-7.4, -5.0, 5.0, 7.4): B.append(['~hedge', x, 28.0, 0, .8, 0])
for sd in (-1, 1):
    for z in (12.6, 3.0, -5.4, -14.2, -22.8, -31.4): B.append(['~bush', sd * 13.4, z + 6.3 - 7.4, G.randint(0, 360), .85, 0])
def wood(x, z, k): B.append(['~' + G.choice(['oak1', 'oak2', 'tall', 'oak1']) + '_far', round(x, 2), round(z, 2), round(G.uniform(0, 360)), round(k * G.uniform(.85, 1.2), 2), round(H(x, z) - .6, 2)])
for q in range(7):   # a thick wood starts right behind the last house, so no empty grass can be seen
    d = 63 + q * 6.2 + q * q * .55; st = 5.2 + q * .8; k = 1.25 + q * .12; n = int(2 * (d + 12) / st)
    for i in range(n + 1):
        z = -36 + i * st + G.uniform(-1.4, 1.4)
        if z < d + 24:
            for sd in (-1, 1): wood(sd * (d + G.uniform(-1.8, 1.8)), z, k)
    n = int(2 * d / st)
    for i in range(n + 1): wood(-d + i * st + G.uniform(-1.4, 1.4), d + 25 + G.uniform(-1.8, 1.8), k)
T['back'] = B; T['land'] = LAND; T['low'] = -.4; T['pieces'] = [p for p in T['pieces'] if p[0] != 'cherry_tree' or abs(p[1]) < 20] + [['cherry_tree', 10.6, -2, 40, .8]][:0] + [['pirate_ship', -34, -118, 35, 1.0, -.6]]
T['floors'] += [{'kind': 'cobble', 'x': sd * 19.95, 'z': 3, 'w': 12.1, 'd': 98, 'y': .008} for sd in (-1, 1)] + [{'kind': 'flag', 'x': 0, 'z': 38, 'w': 27.8, 'd': 28, 'y': .012}, {'kind': 'cobble', 'x': 0, 'z': -45.2, 'w': 52, 'd': 2.4, 'y': .0}]
ids = [1, 2, 4, 5, 6, 8, 12, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 27, 28, 29, 30, 31, 33, 34, 36, 40, 44, 48, 50, 51, 53, 58, 59, 61, 62, 65, 66, 75, 77, 79, 86, 87, 90, 95, 96, 98, 99, 105, 110, 115, 121]
def ring(n, r0, r1, skip=lambda a, x, z: False):
    out = []; k = 0; pts = []
    while len(out) < n and k < 6000:
        k += 1; a, d = random.uniform(0, 2 * math.pi), random.uniform(r0, r1); x, z = math.sin(a) * d, math.cos(a) * d
        if skip(a, x, z) or any(math.hypot(x - p[0], z - p[1]) < 1.08 for p in pts): continue
        pts.append((x, z)); i = len(out); m = random.choice(['idle', 'idle', 'idle_look_around', 'talk', 'cross_arms', 'hands_on_hips', 'point_forward', 'clap', 'cheer'])
        out.append({'who': str(ids[i % len(ids)]), 'x': round(x, 2), 'z': round(z, 2), 'turn': round(math.degrees(math.atan2(-x, -z)) + r(-12, 12)), 'move': m, 'y': 0.012, 'phase': r(0, 3)})
    return out
crowd = ring(86, 5.0, 14.5, lambda a, x, z: z > 0 and -1.6 < x < 3 and z < 9.6 or abs(x) > 10.4)
# 1  one long drone take: sword and Inox -> up over the crowd -> the town, the sea, the sun
A = {'at': [0, 0], 'place': 'town', 'light': 'sunset', 'speaker': 'Inox', 'area': 26, 'cast': [{'who': 'Inox', 'x': 1.36, 'z': 4.35, 'turn': -8, 'y': .012, 'move': 'idle', 'moves': [[.25, 'point_forward']], 'mood': 'normal', 'look': 'camera'}] + [dict(c) for c in crowd],
 'cam': {'path': [dict(zip(('t', 'pos', 'look', 'fov'), q)) for q in ((0, [1.2, 1.5, 7.5], [.95, 1.72, 0], 50), (1.15, [1.25, 1.62, 8.0], [.9, 1.75, 0], 50), (2.1, [4.6, 5.6, 13.0], [-.6, 1.6, -2], 52), (3.2, [21.0, 20.0, 18.5], [-15.0, 5.6, -6.0], 58), (4.15, [14.5, 13.5, 13.5], [-7.0, 2.8, -3.0], 56), (5.0, [2.6, 4.6, 6.6], [-.1, 2.0, -.2], 48))]}}

ids3 = [6, 19, 17, 28, 34, 18, 48, 75, 25, 96, 4, 77]; no = lambda f: [dict(c) for c in crowd if f(c['x'], c['z'])]
def K(*k): return {'path': [dict(zip(('t', 'pos', 'look', 'fov'), q)) for q in k]}
def sh(at, cast, cam, **o): return {'at': at, 'place': 'town', 'light': 'sunset', 'area': 14, 'cast': cast, 'cam': {**cam, 'lens': o.pop('lens', .006)}, **o}
def aud(face=None, move='idle', kneel=False, gap=1.9):   # the people in rows in front of the stone, everybody looks at it
    out = []; n = 0
    for r_ in range(4):
        for i in range(-6, 7):
            x = i * 1.12 + (.56 if r_ % 2 else 0) + r(-.12, .12); z = 7.9 + r_ * 1.25 + r(-.15, .15)
            if r_ == 0 and abs(x) < .4: continue
            w = ids3[(i + 6 + r_ * 6) % 12] if r_ < 2 else ids[(n * 7) % len(ids)]; n += 1; c = {'who': str(w), 'x': round(x, 2), 'z': round(z, 2), 'turn': 180 + round(math.degrees(math.atan2(x, z)) * .6) + int(r(-8, 8)), 'y': .012, 'move': move if (r_ < 2 or move != 'laugh') else random.choice(['laugh', 'clap', 'point_forward']), 'phase': r(0, 3)}
            if face and w in ids3: c['faces'] = [[0, f'{w}_{face}']]
            out.append(c)
    return out
GP = lambda **o: {'who': '3', 'x': -.7, 'z': 6.5, 'turn': 180, 'y': .012, 'move': 'idle', 'faces': [[0, '3_calm']], **o}
ME = lambda **o: {'who': 'Inox', 'x': .62, 'z': 6.3, 'turn': 180, 'y': .012, 'move': 'idle', 'mood': 'normal', **o}
hero = lambda n, f, **o: {'who': str(n), 'move': 'sword_fail', 'back': True, 'faces': f, **o}
rnd = random.getstate(); front = lambda x, z: not (abs(x) < 3.4 and z > 1)
WD = json.load(open('words.json')); TT = lambda l, j, a, b=0: round(WD[l][j][1] - WD[a][b][1] + .06, 3)   # when a word is said, counted from the start of the shot that begins at word [a, b]

# the strongest man: swoop over the roofs to his face, the stone always from the front
S = [A, sh([3, 0], [hero(39, [[0, '39_try_'], [1.5, '39_shock']])] + no(lambda x, z: not (abs(x + 1.5) < 4 and z > 1)), K((0, [-10.5, 9.5, 11.5], [2.0, 1.6, -2], 54), (.95, [-3.1, 3.1, 4.4], [0, 2.0, -.2], 50), (2.25, [-.6, 1.75, 2.0], [0, 2.55, -.4], 49)), light='late', area=24, stone=['fail', 'play'])]
men = ['2', '29', '34', '28', '33', '51', '50', '91', '95', '12']; z0, st = 5.2, 1.25
rope = [[0, 2.13, -.21], [.12, 1.62, 3.0]] + [[.36, .98, z0 + i * st] for i in range(10)] + [[.4, .3, z0 + 10 * st + .6]]
S.append(sh([5, 0], [{'who': w, 'x': 0, 'z': round(z0 + i * st, 2), 'turn': 180, 'y': .012, 'move': 'pull', 'phase': 0, 'moves': [[round(1.32 + i * .02, 2), 'fall']]} for i, w in enumerate(men)] + no(lambda x, z: (x < -1.6 or z < -1) and not (abs(x) < 1.6 and z > 0)),
  K((0, [4.4, 2.2, 20.2], [-1.2, 1.5, 9.0], 55), (.85, [4.0, 1.7, 12.6], [.0, 1.45, 5.2], 56), (1.25, [4.6, 2.3, 10.8], [.0, 1.4, 4.6], 58), (2.2, [5.6, 4.4, 13.2], [-.6, .6, 6.6], 58)), light='late', area=18, rope={'pts': rope, 'snap': 1.27, 'cut': 1}))
S.append(sh([7, 0], [{'who': '38', 'x': 0, 'z': 13, 'to': [0, 11.4], 'turn': 180, 'move': 'walk_cool', 'y': .012}, {'who': '92', 'x': -1.35, 'z': 16.8, 'to': [-1.35, 15.2], 'turn': 180, 'y': .012}, {'who': '140', 'x': 1.0, 'z': 17.2, 'to': [2.0, 15.0], 'turn': 180, 'y': .012}] + [dict(c, turn=round(math.degrees(math.atan2(-c['x'], 12 - c['z'])))) for c in crowd if abs(c['x']) > 3.2 and c['z'] > 2],
  K((0, [2.6, .5, 7.8], [-.5, 1.75, 13], 58), (1.0, [.7, .8, 8.7], [-.1, 1.6, 12], 55)), light='late', area=18))
S.append(sh([8, 0], [{'who': '38', 'x': .55, 'z': 5.2, 'to': [.55, 6.7], 'turn': 0, 'move': 'walk_sad', 'y': .012, 'faces': [[0, '38_cry']]}] + no(lambda x, z: not (abs(x) < 2.6 and z > 1)), K((0, [1.9, 1.25, 7.4], [.25, 1.45, 5.0], 54), (1.2, [1.7, 1.7, 9.2], [.1, 1.5, 5.6], 54)), light='late', area=18))
# grandpa: one long take, from the crowd and the town into his face
AU = aud()
S.append(sh([9, 0], [GP(talk=['3_t1', '3_t2', '3_t3'], talkFrom=TT(10, 0, 9), look='Inox'), ME(look='3')] + AU, K((0, [6.2, 4.6, .6], [-.6, 1.9, 8.0], 56), (TT(10, 0, 9) - .15, [.75, 1.8, 3.9], [-.35, 1.45, 6.5], 52), (TT(10, 4, 9), [-.45, 1.5, 5.05], [-.74, 1.55, 6.5], 47)), area=20, speaker=None))
S.append(sh([10, 4], [], K((0, [1.0, 1.0, 4.4], [0, 1.75, 0], 50), (1.0, [.1, 1.62, 2.15], [0, 1.9, -.2], 47)), glow=[[0, 0], [.6, .9], [1.1, .4]]))
S.append(sh([11, 0], [GP(moves=[[TT(12, 0, 11), 'shrug']], look='Inox'), ME(look='3')] + AU, K((0, [.05, 1.45, 5.0], [.6, 1.52, 6.3], 46), (TT(12, 0, 11), [-.4, 1.75, 3.4], [-.03, 1.4, 6.4], 52), (TT(13, 0, 11), [-2.7, 3.0, 2.2], [.1, 1.45, 6.9], 55)), area=18, speaker='Inox'))
# today: everybody tries
S.append(sh([13, 0], [hero(33, [])] + no(lambda x, z: not (abs(x) < 1.7 and 0 < z)), K((0, [-6.4, 1.5, 15.2], [0, 1.9, 0], 52), (.75, [-11.5, 7.0, 13.0], [2.0, 2.0, -1], 55), (1.55, [-13.5, 13.0, 9.0], [7.5, 2.6, -3.5], 58)), area=26, stone=['fail', 'play']))
for i, (n, w, t0) in enumerate(((0, 29, 1.1), (3, 92, 1.6), (5, 95, 2.45))): S.append(sh([14, n], [hero(w, [[0, f'{w}_fail']], start=t0)] + no(front), K((0, [0, 2.2, 3.2 - i * .3], [0, 1.98, -.3], 47), (.5, [0, 2.2, 3.0 - i * .3], [0, 1.98, -.3], 47)), stone=['fail', 'play', t0]))
S.append(sh([15, 0], [GP(look='camera', moves=[[TT(16, 0, 15), 'point_forward']], talk=['3_t1', '3_t3'], talkFrom=TT(16, 0, 15)), ME(look='3')] + AU, K((0, [2.6, 2.7, 2.6], [-.3, 1.5, 6.6], 54), (TT(16, 0, 15) - .15, [-.35, 1.5, 4.95], [-.74, 1.54, 6.5], 47), (TT(17, 0, 15), [-.4, .95, 4.35], [-.62, 1.45, 6.5], 52)), area=18))
random.setstate(rnd); LA = aud('laugh', 'laugh'); random.setstate(rnd); SK = aud('shock', 'idle')
dolly = lambda d: K((0, [-4.6, 2.3, 4.0], [-2.6, 1.55, 8.4], 54), (d, [1.9, 1.45, 4.9], [2.1, 1.6, 8.4], 54))
S.append(sh([17, 0], LA, dolly(1.5)))
kid = {'who': '2', 'x': -3.0, 'z': 6.9, 'turn': 104, 'y': .012, 'move': 'point_forward', 'moves': [[TT(19, 0, 18), 'laugh']], 'talk': ['2_t1', '2_t2'], 'faces': [[0, '2_t2'], [TT(19, 0, 18), '2_t1']]}
S.append(sh([18, 0], [kid] + LA, K((0, [.1, 2.1, 5.2], [-2.8, 1.5, 6.9], 50), (TT(19, 0, 18), [-1.2, 1.5, 6.1], [-2.95, 1.52, 6.9], 47), (TT(20, 0, 18), [-1.65, 1.15, 6.55], [-2.97, 1.55, 6.9], 47))))
# I just walked: behind him, then up over the silent square
S.append(sh([20, 0], [ME(look='camera', mood='angry')] + [c for c in aud('laugh', 'idle')], K((0, [1.5, 1.5, 4.75], [.6, 1.52, 6.3], 46), (1.2, [.35, 1.5, 5.0], [.57, 1.54, 6.3], 44)), speaker=None, lens=.012))
S.append(sh([21, 0], [ME(x=.5, z=6.9, to=[.25, 3.7], move='walk_cool')] + no(lambda x, z: not (abs(x) < 2.6 and z > 0)), K((0, [-1.0, 1.0, 9.9], [.3, 1.75, 0], 54), (TT(22, 0, 21), [-1.5, 2.0, 9.0], [.2, 1.95, 0], 54), (TT(23, 0, 21), [-4.2, 6.4, 10.4], [.8, 2.7, -4.5], 57)), area=22, fx=['petals'], still=TT(22, 2, 21), glow=[[0, .1], [1.5, .5]]))
S.append(sh([23, 0], [ME(x=.2, z=3.4)] + no(lambda x, z: not (abs(x) < 2.0 and z > 0)), K((0, [14.0, 17.0, 18.0], [-2.5, 1.0, -2.5], 54), (1.2, [3.8, 8.8, 9.6], [-.1, 1.0, .4], 50)), area=26, glow=.5))
# the name
S.append(sh([24, 0], [{'who': 'Inox', 'x': -.62, 'z': 2.0, 'turn': 155, 'y': .37, 'move': 'propose', 'look': [0, .9, 1.0]}] + no(front), K((0, [2.4, 2.3, 3.9], [-.4, 1.15, 1.3], 54), (1.35, [1.45, 1.55, 3.35], [-.36, 1.08, 1.25], 52)), wipe=[[.2, 0], [1.15, 1]], glow=.4))
S.append(sh([25, 0], no(front), K((0, [.7, 1.7, 3.6], [0, 1.05, 1], 48), (1.2, [.2, 1.25, 2.75], [0, 1.0, 1], 46), (2.6, [0, 1.08, 2.5], [0, .97, 1], 44)), wipe=1, nameGlow=[[0, 0], [1.1, .35], [2.3, 1]], glow=.5))
S.append(sh([27, 0], [{'who': 'Inox', 'x': 0, 'z': 2.35, 'turn': 180, 'y': .37, 'move': 'propose', 'mood': 'shocked', 'look': [0, 1.2, .6]}] + aud(), K((0, [.8, 2.0, .1], [0, 1.55, 2.4], 56), (.25, [.42, 1.7, .72], [0, 1.6, 2.35], 50), (1.2, [.18, 1.64, 1.0], [0, 1.62, 2.35], 48)), wipe=1, nameGlow=1, glow=.5, speaker=None))
# nobody laughs
S.append(sh([28, 0], SK, dolly(1.35), wipe=1))
S.append(sh([29, 0], [{'who': 'Inox', 'x': 0, 'z': 2.9, 'turn': 48, 'y': .012, 'move': 'idle', 'look': 'camera', 'mood': 'normal'}] + no(front), K((0, [2.0, 2.0, 5.9], [-.1, 1.5, 2.9], 52), (1.2, [.85, 1.5, 4.55], [.05, 1.52, 2.9], 47)), wipe=1, glow=.5, speaker=None))
S.append(sh([30, 0], [GP(move='cry_on_knees', faces=[[0, '3_awe'], [.75, '3_bow']])] + SK, K((0, [2.0, 3.0, 2.2], [-.3, 1.2, 6.7], 55), (1.5, [-.25, 1.0, 4.2], [-.68, .95, 6.5], 50)), area=18, wipe=1))
# one hand: one long take from over the square down to the hand
pull = lambda **o: {'who': 'Inox', 'move': 'sword_pull', 'back': True, 'onehand': True, **o}
S.append(sh([31, 0], [pull(freeze=1.6, mood='normal')] + no(front), K((0, [-8.0, 7.0, 10.0], [.8, 1.7, -1], 54), (TT(32, 0, 31) - .1, [-1.0, 2.2, 2.9], [0, 2.12, -.3], 49), (TT(33, 0, 31), [.55, 2.3, 1.55], [.02, 2.14, -.2], 45)), area=20, wipe=1, glow=[[0, .5], [1.4, .9]], nameGlow=.4, speaker=None))
S.append(sh([33, 0], [pull(start=1.4, freeze=.1)] + no(lambda x, z: not (abs(x) < 1.7 and z > 0)), K((0, [-5.0, 6.5, -13.5], [.4, 3.2, 6], 54), (.9, [-7.0, 15.5, -23.5], [1.0, 5.0, 14], 57), (1.9, [4.0, 25.0, -33.0], [.5, 7.0, 26], 58)), wipe=1, glow=1, area=30, speaker=None))
S.append(sh([34, 0], [pull(start=2.5, mood='shocked')] + no(front), K((0, [1.3, 1.8, 3.6], [0, 1.85, -.2], 50), (.75, [.55, 1.65, 2.55], [0, 2.0, -.2], 50), (1.2, [.5, 2.1, 2.5], [0, 2.06, -.2], 51), (1.95, [.85, 1.35, 4.1], [-.12, 2.55, -.2], 53)), wipe=1, stone=['pull', 'play', 2.5], glow=[[0, .8], [.7, 1.05], [1.3, 1.3], [1.8, 1.5]], nameGlow=[[0, .4], [1.5, 1.5]], speaker=None))
S.append(sh([35, 0], [pull(start=5.0, freeze=5.0, mood='angry')] + no(lambda x, z: not (abs(x) < 1.8 and z > 0)), K((0, [-1.6, 1.0, 5.4], [-.1, 3.0, -.2], 56), (2.2, [1.5, 1.15, 5.8], [-.1, 3.1, -.2], 56)), wipe=1, stone=['pull', 5.0], glow=1.4, nameGlow=1, speaker=None, end=['FOLLOW FOR', 'PART 2'], white=[[0, 1], [.35, 0]], wait=-.35))
START = [WD[q['at'][0]][q['at'][1]][1] + (q.get('wait', -.06) if i else 0) for i, q in enumerate(S)]; START[0] = 0; END = WD[-1][-1][2] + 1.1
def scale(v, k): return [[round(a * k, 3), b] for a, b in v] if isinstance(v, list) else v
for i, q in enumerate(S):   # every camera move and effect is stretched to the exact time of the words
    d = (START[i + 1] if i + 1 < len(S) else END) - START[i]; T_ = q['cam']['path'][-1]['t']; k = d / T_
    for c in q['cam']['path']: c['t'] = round(c['t'] * k, 3)
    for n in ('glow', 'wipe', 'nameGlow'):
        if n in q: q[n] = scale(q[n], k)
    w = lambda l, j: WD[l][j][1] - START[i]
    if q['at'] == [3, 0]: q['cast'][0]['faces'][1][0] = round(w(4, 0) - .05, 2); q['cast'][0]['start'] = .25; q['stone'] = ['fail', 'play', .25]
    if q['at'] == [5, 0]:
        sn = round(w(6, 1), 2); q['rope']['snap'] = sn
        for j, c in enumerate(q['cast'][:10]): c['moves'] = [[round(sn + .05 + j * .02, 2), 'fall']]
        P_ = q['cam']['path']; P_[2]['t'] = sn; P_[1]['t'] = round(sn * .66, 3)
    if q['at'] == [30, 0]: q['cast'][0]['faces'][1][0] = round(w(30, 5), 2)
    if q['at'] == [34, 0]: o_ = 3.42 - w(34, 3); q['stone'] = ['pull', 'play', round(o_, 2)]; q['cast'][0]['start'] = round(o_, 2)
    if q['at'][0] == 22: q['still'] = round(w(22, 2), 2)
for q in S:
    if q.get('speaker', 1) is None: q.pop('speaker')
    for c in q['cast']:
        if 'faces' in c and not c['faces']: c.pop('faces')
A['cam']['lens'] = 0
# dust, sparks and light
def shot(l): return next(i for i, q in enumerate(S) if q['at'] == l)
i = shot([24, 0]); S[i]['puffs'] = [{'img': m, 'at': a, 'dur': .95, 'x': x, 'y': .93, 'z': 1.06, 'n': 3, 'late': .15, 'spread': .08, 'v': [.45, -.05, .35], 'size': [.12, .52], 'color': '#d8c6a8', 'a': .8, 'seed': j} for j, (m, a, x) in enumerate([('smoke_07', .15, -.3), ('smoke_08', .42, -.05), ('smoke_07', .72, .18), ('smoke_04', .95, .35)])] + [{'img': 'dirt_02', 'at': .3, 'dur': .8, 'x': .05, 'y': .9, 'z': 1.08, 'n': 3, 'late': .5, 'spread': .15, 'g': 2.2, 'v': [.2, .2, .2], 'size': [.18, .3], 'color': '#a8957a', 'a': .8}]
i = shot([34, 0]); m_ = WD[34][3][1] - START[i]; out_ = m_ + 1.25
S[i]['puffs'] = [{'img': 'smoke_10', 'at': m_, 'dur': 1.3, 'x': 0, 'y': 1.62, 'z': -.2, 'flat': 1, 'size': [.4, 4.2], 'color': '#d6c6ae', 'a': .55}, {'img': 'smoke_04', 'at': m_, 'dur': 1.3, 'x': 0, 'y': 1.6, 'z': -.15, 'n': 7, 'spread': .15, 'out': 1.5, 'v': [0, .6, 0], 'size': [.25, 1.0], 'color': '#cdbba2', 'a': .4}, {'img': 'dirt_01', 'at': m_, 'dur': .9, 'x': 0, 'y': 1.65, 'z': -.1, 'n': 5, 'spread': .1, 'out': 1.6, 'v': [0, 2.6, 0], 'g': 5.5, 'size': [.25, .55], 'color': '#8d8478', 'a': .95},
 {'img': 'light_02', 'at': m_ + .02, 'dur': .7, 'x': 0, 'y': 1.75, 'z': 0, 'size': [.3, 2.6], 'color': '#7fe9ff', 'a': .3, 'add': 1}, {'img': 'trace_01', 'at': m_ + .05, 'dur': .55, 'x': 0, 'y': 1.75, 'z': -.1, 'n': 12, 'late': 1.2, 'spread': .1, 'out': 1.8, 'v': [0, 2.4, 0], 'g': 3, 'size': [.35, .15], 'color': '#ffd98a', 'a': 1, 'add': 1, 'power': 2}, {'img': 'star_06', 'at': out_ + .12, 'dur': .9, 'x': -.4, 'y': 2.85, 'z': .1, 'size': [.4, 3.4], 'color': '#c9f6ff', 'a': .95, 'add': 1, 'spin': 0, 'power': 1.6}, {'img': 'circle_02', 'at': out_ + .1, 'dur': .6, 'x': -.35, 'y': 2.7, 'z': 0, 'size': [.3, 5.5], 'color': '#9eeeff', 'a': .55, 'add': 1}]
d_ = START[i + 1] - START[i]; S[i]['white'] = [[0, 0], [round(d_ - .22, 2), 0], [round(d_ - .02, 2), 1]]
json.dump({'title': 'The Sword In The Stone, Part 1', 'loop': False, 'hit': False, 'tail': 1.1, 'nameOnStone': 'INOX', 'captionSize': 82, 'captionY': .70, 'sets': {'town': T}, 'shots': S}, open('story.json', 'w')); print(len(S), 'shots')

for i, q in enumerate(S): q['wait'] = q.get('wait', -.06) if i else 0
d = json.load(open('story.json')); d['shots'] = S; json.dump(d, open('story.json', 'w'))

import sys; print('END', END, 'frames', math.ceil(END * 30))
