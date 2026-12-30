"""soundkit.py: every sound sits on a word or on a picture. In stories/NAME/sound_plan.py:
  import sys; sys.path.insert(0, 'scripts'); from soundkit import *
  s = Sound('NAME'); s.S(s.w(3, 1), 'boom', -14); s.bed(['wind1'], -34); s.music('m_magic_town', -24); s.save()
db = how loud the loudest moment is: -12 very big hit, -18 clear, -24 soft, -30 only felt. One big hit at a time."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HAVE = {f.rsplit('.', 1)[0]: f for f in (sorted(os.listdir(ROOT + '/sfx/real')) if os.path.isdir(ROOT + '/sfx/real') else open(ROOT + '/sfx/names.txt').read().split())}
def R(n): assert n in HAVE, f'no sound {n}. There are: {sorted(HAVE)}'; return 'real/' + HAVE[n]
class Sound:
    def __init__(s, name): s.n = name; s.D = f'{ROOT}/stories/{name}/'; s.W = json.load(open(s.D + 'words.json')); s.T = json.load(open(s.D + 'story.json')); s.end = s.T.get('length_s') or s.W[-1][-1][2] + s.T.get('tail', .8); s.F, s.B, s.M = [], [], []
    def w(s, l, j=0): return s.W[l][j][1]
    def e(s, l): return s.W[l][-1][2]
    def S(s, t, f, db, **k): s.F.append({'t': round(t, 3), 'file': R(f), 'db': db, **k})   # rate, cut=[a, b], at='start|peak|end', rev, big (big room), pan, lp, hp, fin, fout
    def G(s, t, fs, db, n, ln, spread=.25, rate=(.92, 1.1), **k): s.F.append({'t': round(t, 3), 'files': [R(f) for f in fs], 'db': db, 'n': n, 'len': ln, 'spread': spread, 'rate': list(rate), **k})   # many people: laugh, gasp, bodies
    def steps(s, ts, db=-20, rate=.9, **k): [s.S(t, f'step{i % 4 + 1}', db - (i % 2) * 1.5, rate=rate + .05 * (i % 3), pan=.15 * (-1) ** i, rev=.25, **k) for i, t in enumerate(ts)]
    def stomp(s, ts, db=-14): [(s.S(t, 'boom_soft', db, rate=.75, lp=320, big=.25), s.S(t + .02, 'rocks2', db - 9, rate=.7, rev=.3)) for t in ts]   # a giant walks
    def roar(s, t, kind='giant', db=-12): s.S(t, f'roar_{kind}', db, big=.35, rev=.2, fout=.5); s.S(t + .05, 'rumble', db - 7, lp=140, cut=[0, 2.2], fout=1.2, big=.2)   # giant (cave troll, dragon), dark (demon, shadow), big, beast (wolf, animal). t = when the mouth opens
    def thunder(s, t, db=-13): s.S(t, 'thunder1', db, big=.25, fout=.8)   # t = the flash
    def knock(s, t, k=1, db=-15): s.S(t, f'knock{k}', db, rev=.3, big=.1)   # knock1-3
    def door(s, t, how='open', db=-16): s.S(t, {'open': 'door_open1', 'close': 'door_close1', 'slam': 'door_close2'}[how], db, rev=.3); how == 'slam' and s.S(t, 'boom_soft', db - 3, lp=220)
    def fire(s, on, db=-26): s.bed(['fire_loop1', 'fire_loop2'], db, on)
    def rain(s, on=None, db=-27): s.bed(['rain'], db, on)
    def night(s, on=None, db=-31): s.bed(['crickets1', 'crickets2'], db, on)
    def run(s, a, b, db=-20, ground='footgrass', step=.23): [s.S(a + i * step, f'{ground}{i % 4 + 1}', db - (i % 2) * 1.5, rate=.95 + .04 * (i % 3), pan=.12 * (-1) ** i, rev=.15) for i in range(int((b - a) / step) + 1)]   # footgrass footwood footsnow step
    def laugh(s, t, db=-16, n=12, ln=1.6): s.G(t, [f'laugh{i}' for i in range(9)], db, n, ln, .3, (.88, 1.15), rev=.25, tile=3)
    def gasp(s, t, db=-17, n=6, ln=1.1): s.G(t, ['gasp3', 'gasp4', 'gasp2'], db, n, ln, .12, (.82, 1.18), rev=.2, fout=.4)
    def heart(s, t, db=-15): s.S(t, 'boom_soft', db, rate=.9, lp=150, cut=[0, .35], big=.05); s.S(t + .23, 'boom_soft', db - 5, rate=1.05, lp=170, cut=[0, .3])
    def bed(s, files, db=-32, on=None, **k): s.B.append({'files': [R(f) for f in files], 'db': db, 'on': on or [[0, 1], [s.end, 1]], **k})   # wind1 wind2 sea1 sea2 birds1-3 talk
    def music(s, f, db=-23, on=None, start=0, **k): s.M.append({'file': R(f), 'start': start, 'db': db, 'on': on or [[0, 0], [.6, 1], [s.end - .7, 1], [s.end, 0]], **k})   # m_magic_town m_insistent m_observing_the_star m_cinematic_synth_pad m_where_time_stands_still
    def endcard(s, l):   # the white flash and FOLLOW FOR PART 2, l = the line that says it
        t = s.w(l) - .06; s.S(t - .02, 'reverse', -18, at='end', rate=.9, fout=.02); s.S(t, 'whoosh_metal', -15, at='peak', rate=.9, big=.2); s.S(t + .12, 'drum', -13, big=.2, cut=[0, 1.6], fout=.6); s.S(t + .57, 'boom', -13, rate=1.05, big=.2); s.S(t + .57, 'metalhit', -20, big=.2, cut=[0, 1.8], fout=.8)
    def save(s): json.dump({'length': s.end, 'voice': 'voice.wav', 'beds': s.B, 'music': s.M, 'sfx': s.F}, open(s.D + 'sound.json', 'w'), indent=0); print(len(s.F), 'sounds placed')
