"""sound_plan.py: every sound of the story, each one on its word or on its picture. Writes sound.json"""
import json, os, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__))); WD = json.load(open('words.json')); END = 47.2
w = lambda l, j=0: WD[l][j][1]; e = lambda l: WD[l][-1][2]; F = []; R = lambda n: f'real/{n}.ogg'
def S(t, f, db, **k): F.append({'t': round(t, 3), 'file': R(f), 'db': db, **k})
def G(t, fs, db, n, ln, spread=.25, rate=(.92, 1.1), **k): F.append({'t': round(t, 3), 'files': [R(f) for f in fs], 'db': db, 'n': n, 'len': ln, 'spread': spread, 'rate': list(rate), **k})
LAUGH = [f'laugh{i}' for i in range(9)]; GASP = ['gasp3', 'gasp4', 'gasp3', 'gasp2', 'gasp3']; STEP = ['step1', 'step2', 'step3', 'step4']; BODY = ['body1', 'body2', 'body3']
def steps(ts, db, **k): [S(t, STEP[i % 4], db - (i % 2) * 1.5, rate=.86 + .05 * (i % 3), pan=.15 * (-1) ** i, rev=.25, **k) for i, t in enumerate(ts)]
def heart(t, db): S(t, 'boom_soft', db, rate=.9, lp=150, cut=[0, .35], big=.05); S(t + .23, 'boom_soft', db - 5, rate=1.05, lp=170, cut=[0, .3])
# 0 hook, fly over the town
S(0, 'boom', -19, lp=900, big=.25); S(w(0, 4), 'whoosh_metal', -23, at='peak', rate=.85, big=.15); S(w(0, 4) + .12, 'flick', -27, rate=.8, big=.3, cut=[0, 2.5])
S(w(1) + .55, 'whoosh_big', -20, at='peak', rate=.9, big=.1); S(w(2, 5), 'bell', -27, cut=[0, 2.6], rate=.8, lp=2600, big=.35, fout=1); S(4.75, 'whoosh_slow', -21, at='peak', rate=.8)
# 3 the strongest man pulls
S(5.03, 'whoosh_fast', -23, rate=.9); steps([5.08, 5.33], -22); S(w(3, 5) - .1, 'cloth2', -24, rate=.8); S(w(3, 5) - .02, 'grind', -20, rate=.55, lp=4200, cut=[0, .95], fin=.05, fout=.12); S(w(3, 5), 'creak', -25, cut=[.2, .7], rate=.7, fout=.1)
S(w(4), 'clang', -15, rate=.62, rev=.35); S(w(4) + .02, 'thump', -19, rate=.8, lp=900)
# 5 ten men, one rope
S(7.12, 'whoosh_fast', -23, rate=1.1); S(w(5, 2) - .1, 'creak', -19, cut=[.2, 1.15], rate=.82, fin=.08, fout=.05); S(w(5, 2) + .25, 'creak2', -23, cut=[.3, 1], rate=1.15, fin=.1); G(w(5, 1), STEP, -22, 9, .9, .7, (.75, .95), lp=2500)
B = 8.49; S(B, 'snap', -12, rev=.3); S(B, 'woodbreak', -12, rate=.8); S(B + .01, 'rope_whoosh', -15, rate=.8, pan=-.3); S(B + .12, 'whoosh_fast', -20, rate=1.2); G(B + .3, BODY, -11, 8, 1.1, .42, (.7, 1), rev=.25); G(B + .34, ['fall', 'cloth3', 'leather'], -20, 6, 1, .45, (.7, .95)); S(B + .38, 'boom_soft', -14, rate=.9, lp=300); G(B + .3, ['whoa'], -24, 1, 1.2, .01, (1, 1), rev=.5, fout=.5)
# 7 the king
S(w(7) - .02, 'fanfare', -22, cut=[.38, 1.75], rev=.3, fout=.45); S(w(7), 'bell', -26, cut=[0, 2], big=.3, fout=1, pan=.3); steps([9.3, 9.66, 10.0], -22); S(9.36, 'plate', -33, rate=1.3); S(9.72, 'plate', -34, rate=1.4)
S(w(8, 3) + .1, 'sniff', -24, cut=[.2, .75]); S(w(8, 3) + .5, 'sniff', -26, cut=[.2, .7], rate=1.1); steps([10.3, 10.75, 11.15], -26)
# 9 grandpa
S(11.3, 'whoosh_soft', -25, rate=.8); S(w(9, 7), 'pianobell', -29, rate=.75, big=.35); S(w(10, 4) - .1, 'riser_air', -30, cut=[.2, 1.6], at='end', fout=.4); S(w(10, 4), 'pianobell', -22, rate=.5, lp=2200, big=.6); S(w(10, 5) + .05, 'boom_soft', -19, rate=.7, lp=220, big=.3); S(w(12), 'cloth1', -27, rate=.8)
# 13 the whole town tries
S(17.05, 'whoosh_big', -21, at='peak', rate=1); G(17.1, STEP, -27, 26, 1.6, 1.4, (.8, 1.1), lp=3000, rev=.3)
for t, r in ((w(14), .7), (w(14, 3), .82), (w(14, 5), .95)): S(t - .02, 'whoosh_fast', -23, at='peak', rate=1.2); S(t + .05, 'grind', -23, rate=r, lp=5000, cut=[0, .3], fout=.05); S(t + .22, 'clang', -17, rate=r, rev=.3)
S(20.2, 'whoosh_soft', -25, rate=.9); S(w(16) - .05, 'riser_tension', -27, cut=[0, 1.6], at='end', fout=.2); S(w(16, 1), 'boom_soft', -16, rate=.75, lp=350, big=.3)
# 17 everybody laughs
G(w(17, 1) - .35, LAUGH, -13, 12, 2.7, .4, (.92, 1.08), tile=5, rev=.18, fout=1.1); G(w(19) + .1, LAUGH, -20, 9, 1.4, .4, (.92, 1.08), tile=5, rev=.25, fout=.9); S(w(18), 'cloth2', -24)
# 20 only Inox: the laugh is gone
S(25.0, 'whoosh_soft', -24, at='peak', rate=.8, big=.2); S(w(20, 4), 'boom_soft', -19, rate=.65, lp=200, big=.3); steps([26.17, 26.6, 27.03], -18, big=.1); steps([27.46, 27.89], -24, big=.15); S(w(22, 2) - .05, 'reverse', -28, at='end', rate=.8)
S(w(23, 1) + .05, 'birds1', -27, cut=[1.0, 1.35], fout=.1, pan=.5, rev=.4)
# 24 the dust, the name
S(w(24, 1), 'rub', -16, rate=.8, lp=6000, cut=[.1, .5], fin=.05, fout=.1); S(w(24, 1) + .42, 'rub', -17, rate=.74, lp=5500, cut=[.75, 1.1], fin=.04, pan=.2); S(w(24, 6) - .15, 'rub', -15.5, rate=.78, lp=6000, cut=[1.3, 1.8], fin=.05, pan=-.1, fout=.15); S(w(24, 3) + .25, 'rocks3', -30, rate=.9); S(e(24), 'rocks1', -26, rate=1.1)
S(w(25, 4) - .05, 'riser_air', -29, at='peak', rate=.9, big=.2); S(w(25, 4), 'pianobell', -24, rate=.6, big=.5); S(w(26), 'bell_low', -25, cut=[1.05, 4], rate=.7, lp=1800, big=.5, fout=1.5)
S(w(27) - .02, 'revcym', -22, at='end', cut=[1.2, 2.5], fout=.02); S(w(27) + .06, 'slam', -10.5, big=.35); S(w(27) + .06, 'boom', -10, big=.2); S(w(27) + .06, 'bell_low', -21, cut=[1.05, 4], rate=.55, big=.4, fout=1.5)
G(33.62, GASP, -13.5, 5, 1.1, .12, (.82, 1.18), rev=.2, fout=.4); G(33.7, ['whoa'], -23, 1, 1.4, .01, (1, 1), rev=.5, fout=.6)
# 29 grandpa on his knees
S(35.2, 'cloth2', -23, rate=.75); S(35.25, 'whoosh_soft', -27, rate=.8); S(w(30, 5) - .12, 'cloth3', -22, rate=.7); S(w(30, 5), 'body1', -13, rate=.8, rev=.3); S(w(30, 5) + .03, 'thump', -19, rate=.7, lp=500); S(w(30, 5) + .1, 'rocks2', -29)
# 31 one hand
S(37.9, 'whoosh_soft', -25, rate=.8); S(w(31, 6) - .1, 'cloth1', -24, rate=.7); S(w(31, 6) + .08, 'leather', -19, rate=.8); S(w(31, 6) + .1, 'tap', -21, rate=.6, big=.5); S(w(32, 1), 'boom_soft', -14, rate=.7, lp=260, big=.35); S(w(32, 1), 'pianobell', -26, rate=.45, lp=1800, big=.6)
for t, db in ((38.15, -21), (39.05, -19), (39.95, -17.5), (40.75, -16), (41.45, -14.5), (42.05, -13)): heart(t, db)
S(40.2, 'whoosh_big', -20, at='peak', rate=.75, big=.15); G(w(33, 4) - .1, GASP, -17, 5, 1, .1, (.8, 1.05), rev=.25, fout=.3)
# 34 the sword moves
M = w(34, 3) + .02; S(M - .07, 'riser', -18, at='end', rate=.75, fout=.01); S(M - .07, 'riser_long', -24, at='end', cut=[2.3, 4.9], fout=.01); S(M - .5, 'rumble', -20, cut=[0, 1.6], fin=.4)
S(M, 'unsheath', -11.5, cut=[.42, 1.5], big=.12, fout=.2); S(M, 'unsheath', -15.0, rate=.75, cut=[.42, 1.4], pan=-.2); S(M, 'rockbreak', -16.0, rate=.62, rev=.3); S(M, 'mine', -18.0, rate=.55); S(M + .02, 'boom', -20.5, rate=.95, big=.12); S(M + .16, 'rockbreak1', -17.0, rate=.7, pan=.35); S(M + .28, 'rocks1', -18.5, rate=.8); S(M + .42, 'rocks3', -21.0, rate=.8, pan=.4); S(M + .5, 'draw', -26.0, rate=.7, big=.5); S(M + .55, 'rocks2', -22.0, pan=-.4); S(M + .5, 'boom', -21.0, rate=.8, lp=700, big=.25)
# the sword comes out, flash, follow for part 2
O = M + 1.0; S(O - .15, 'unsheath2', -18, rate=.9, cut=[.1, 1.3], big=.15); S(O + .2, 'draw', -18, rate=.85, big=.6); S(O + .1, 'whoosh_big', -20, at='peak', rate=1.15); S(O + .32, 'flick', -20, rate=1, cut=[0, 3], big=.4); S(O + .3, 'boom_soft', -16, rate=.8, lp=400, big=.3); G(O + .25, ['whoa'], -17, 1, 1.6, .01, (1, 1), rev=.4, fout=.6); G(O + .2, GASP, -20, 5, 1.1, .12, (.82, 1.18), rev=.2, fout=.4)
Z = START35 = w(35) - .35; S(Z - .02, 'reverse', -18, at='end', rate=.9, fout=.02); S(Z, 'whoosh_metal', -15, at='peak', rate=.9, big=.2); S(Z + .12, 'drum', -13, big=.2, cut=[0, 1.6], fout=.6); S(Z + .57, 'boom', -13, rate=1.05, big=.2); S(Z + .57, 'metalhit', -20, big=.2, cut=[0, 1.8], fout=.8)
stop, quiet = w(22, 2), w(23, 3)
beds = [{'files': [R('talk')], 'db': -30, 'lp': 2600, 'hp': 180, 'rev': .5, 'on': [[0, .55], [1.3, 1], [8.4, 1], [11.2, .8], [12.5, .4], [16.9, .4], [17.3, 1.25], [20, 1], [21.3, .3], [22.7, .25], [23.1, 1], [24.8, .5], [25.1, .12], [26.5, .06], [stop, 0], [END, 0]]},
        {'files': [R('sea1'), R('sea2')], 'db': -38, 'on': [[0, 1.2], [5, 1], [12, .7], [25, .7], [stop - .1, .7], [stop + .35, .05], [quiet + .3, 0], [35, 0], [36, .3], [40, .3], [41, 0], [END, 0]]},
        {'files': [R('birds1'), R('birds2'), R('birds3')], 'db': -37, 'hp': 1200, 'on': [[0, .7], [5, .6], [12, .7], [22.8, .4], [25.2, 1], [stop, 1.6], [quiet - .1, 1.5], [quiet + .12, 0], [END, 0]]},
        {'files': [R('wind1'), R('wind2')], 'db': -33, 'lp': 1500, 'on': [[0, .25], [13, .35], [24.8, .4], [25.6, 1.5], [stop - .15, 1.7], [stop + .3, 0], [36.2, 0], [38, .5], [41, .7], [w(34) - .05, 0], [END, 0]]}]
music = [{'file': R('m_magic_town'), 'db': -24.5, 'on': [[0, 0], [.4, 1], [w(4) - .25, 1], [w(4) - .05, .05], [6.95, .05], [7.15, 1], [8.42, 1], [8.52, 0], [9.2, 0], [9.6, .9], [10.8, .7], [11.6, 0]]},
         {'file': R('m_insistent'), 'start': 9, 'db': -25, 'on': [[11.0, 0], [12.4, 1], [15, 1.1], [21.9, 1.1], [22.7, .3], [23.0, 0], [24.7, 0], [25.4, 1], [stop, 1], [quiet + .3, .25], [30.4, .25], [w(27) - .1, .5], [w(27) + .1, .2], [35, .2], [36, 0]]},
         {'file': R('m_cinematic_synth_pad'), 'start': 5, 'db': -25.5, 'on': [[33.0, 0], [34, .8], [37, 1], [39.4, 1.2], [w(34) - .1, 1.6], [w(34, 3) - .1, 1.7], [w(34, 3) - .05, 0], [END, 0]]}, {'file': R('m_cinematic_synth_pad'), 'start': 17, 'db': -22, 'on': [[M + .9, 0], [M + 1.6, 1], [END - .7, 1.1], [END, 0]]}]
for q in F:
    if q['db'] < -18 and q['t'] < M: q['db'] += 3   # the small sounds must be heard on a phone too
json.dump({'length': END, 'voice': 'voice.wav', 'beds': beds, 'music': music, 'sfx': F}, open('sound.json', 'w'), indent=0); print(len(F), 'sounds placed')
