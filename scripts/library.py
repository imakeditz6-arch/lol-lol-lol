#!/usr/bin/env python3
"""Make library.json: a list of every model, move and sound in the asset repo. Run it again when new files were added to the repo.
  python3 scripts/library.py FOLDER_OF_THE_FULL_REPO"""
import json, os, struct, sys, glob
import numpy as np
repo = sys.argv[1]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = {'01_Characters': 'character', '02_Hairs': 'hair', '03_Jackets': 'jacket', '05_Buildings': 'building', '06_Story_Places': 'place', '07_Towns_And_Kingdoms': 'town', '08_Swords_And_Weapons': 'weapon', '09_Items': 'item', '10_Creatures': 'creature', '11_Realistic_Monsters': 'monster', '13_Animations': 'move'}
def read(f):
    with open(f, 'rb') as h: b = h.read(20); return json.loads(h.read(struct.unpack('<I', b[12:16])[0]))
def mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    x, y, z, w = n.get('rotation', [0, 0, 0, 1]); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    M = np.eye(4); M[:3, :3] = R * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
def box(j):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9); NORM = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
    def go(i, P):
        nonlocal lo, hi; n = j['nodes'][i]; M = P @ mat(n)
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                a = j['accessors'][p['attributes']['POSITION']]; s = NORM.get(a['componentType'], 1) if a.get('normalized') else 1; c = np.array([a['min'], a['max']]) / s; Q = np.eye(4) if 'skin' in n else M
                v = np.array([[c[x][0], c[y][1], c[z][2], 1] for x in (0, 1) for y in (0, 1) for z in (0, 1)]) @ Q.T; lo = np.minimum(lo, v[:, :3].min(0)); hi = np.maximum(hi, v[:, :3].max(0))
        for c in n.get('children', []): go(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: go(r, np.eye(4))
    return lo, hi
old = json.load(open(os.path.join(repo, 'manifest.json'))); chars = {e['file']: e for e in old['characters']}; faces = old.get('faces', []); out = []
for d, kind in KIND.items():
    for f in sorted(glob.glob(f'{repo}/roblox_assets/{d}/*.glb')):
        rel, nm = os.path.relpath(f, repo), os.path.basename(f)[:-4]; j = read(f); mv = [a.get('name', '').removeprefix(nm + '_').lower() for a in j.get('animations', [])]
        e = {'id': nm.lower(), 'kind': kind, 'file': rel}
        if rel in chars: e = {**{k: v for k, v in chars[rel].items() if k in ('id', 'file', 'height', 'rig', 'floor', 'face', 'meta')}, 'kind': kind}
        elif kind == 'monster': e['id'] = 'real_' + e['id']
        if kind == 'move': e['id'] = nm.lower()
        else:
            k = 1 if kind == 'place' else .35; lo, hi = box(j); e['size'] = [round(float(x) * k, 2) for x in hi - lo]; e['k'] = k
            if kind in ('creature', 'monster', 'weapon', 'item'): e['low'] = round(float(lo[1]) * k, 2)
        if mv and kind in ('creature', 'monster'): e['moves'] = mv
        out.append(e)
for f in sorted(glob.glob(f'{repo}/dragons/creatures/out/*.glb')):   # the five Monster Forge monsters
    j = read(f); lo, hi = box(j); nm = os.path.basename(f)[:-4]; out.append({'id': 'real_' + nm, 'kind': 'monster', 'file': os.path.relpath(f, repo), 'size': [round(float(x), 2) for x in hi - lo], 'low': round(float(lo[1]), 2), 'k': 1, 'moves': [a.get('name', '').lower() for a in j.get('animations', [])]})
n = {}
for e in out: n.setdefault(e['id'], []).append(e)
for i, L in n.items():
    if len(L) > 1:
        for e in L:
            if e['kind'] == 'building': e['id'] = 'shop_' + i   # the same name exists as a story place
snd = {os.path.basename(f)[:-4].lower(): os.path.relpath(f, repo) for f in glob.glob(f'{repo}/roblox_assets/12_Powers/Sounds/*.wav')}; pw = {os.path.basename(f)[:-4].lower(): os.path.relpath(f, repo) for f in glob.glob(f'{repo}/roblox_assets/12_Powers/Videos_On_Black/*.mp4')}
with open(os.path.join(root, 'library.json'), 'w') as h:
    h.write('{"faces":' + json.dumps(faces) + ',\n"sounds":' + json.dumps(dict(sorted(snd.items()))) + ',\n"powers":' + json.dumps(dict(sorted(pw.items()))) + ',\n"models":[\n' + ',\n'.join(json.dumps(e, separators=(',', ':')) for e in out) + '\n]}\n')
from collections import Counter; print(Counter(e['kind'] for e in out), len(snd), 'sounds', len(pw), 'powers'); ids = Counter(e['id'] for e in out); print('double names:', [i for i, n in ids.items() if n > 1])
