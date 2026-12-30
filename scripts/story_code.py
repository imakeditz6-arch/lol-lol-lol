"""story_code.py pack NAME          stories/NAME -> one text (the STORY CODE) that the owner copies into the free video maker
story_code.py open FILE            the STORY CODE -> stories/NAME (prints the name)
story_code.py check NAME           tests script, scenes and sounds without a voice, a browser or tools (works in every Claude)"""
import sys, os, re, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); FILES = ('script.txt', 'scenes.py', 'sound_plan.py', 'voices.json')
def lines(D):
    out = []
    for l in open(D + 'script.txt', encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        gap = sum(float(m[2] or {'long ': .9, 'short ': .28}.get(m[1], .5)) for m in re.finditer(r'\[(long |short )?pause ?([\d.]+)?\]', l)); t = re.sub(r'\[[^\]]+\]', ' ', re.sub(r'^[A-Za-z][\w ]{0,20}:\s+', '', l)); assert not re.search(r'\d', t), 'write numbers as words: ' + t; out.append(([w for w in t.split() if re.search('[A-Za-z]', w)], gap))
    return out
def check(n):
    D = f'stories/{n}/'; t = .03; W = []; real = open(D + 'words.json').read() if os.path.exists(D + 'words.json') else None
    for ws, gap in lines(D):
        r = []
        for w in ws: d = .13 + .043 * len(re.sub('[^A-Za-z]', '', w)); r.append([w, round(t, 3), round(t + d, 3)]); t += d + (.12 if w[-1] in ',.!?' else 0)
        W.append(r); t += .16 + gap
    try:
        if not real: json.dump(W, open(D + 'words.json', 'w')); print(f'about {t:.0f} seconds (guessed, there is no voice yet)')
        for f in ('scenes.py', 'sound_plan.py'):
            r = subprocess.run([sys.executable, D + f], capture_output=True, text=True); print(r.stdout.strip())
            if r.returncode: sys.exit(f'{f} IS WRONG:\n' + '\n'.join(r.stderr.strip().split('\n')[-3:]))
        S = json.load(open(D + 'story.json')); L = {e['id'].lower() for e in json.load(open('library.json'))['models']}; P = json.load(open('engine/sets.json')); bad = []
        for i, s in enumerate(S['shots']):
            if s['place'] not in P and s['place'] not in S.get('sets', {}) and s['place'].lower() not in L and not s['place'].startswith('local:'): bad.append(f'scene {i}: no place {s["place"]}')
            for c in s['cast']:
                w = c['who'].lower()
                if not (w == 'inox' or w in L or 'real_' + w in L or 'person_' + w in L or w.startswith('local:') or w.isdigit() or w in NAMES): bad.append(f'scene {i}: nobody called {c["who"]}')
        if bad: sys.exit('\n'.join(bad))
        print('STORY OK')
    finally:
        if not real: [os.path.exists(D + f) and os.remove(D + f) for f in ('words.json', 'story.json', 'sound.json')]
NAMES = set(re.findall(r'[a-z]+', open('references/NAMES.txt').read().lower()))
if __name__ == '__main__':
    k, a = sys.argv[1:3]
    if k == 'pack': assert re.fullmatch(r'[a-z0-9_]+', a), 'name: small letters, numbers and _ only'; print('=== STORY ' + a + ' ===\n' + '\n'.join(f'=== {f} ===\n' + open(f'stories/{a}/{f}').read().strip() for f in FILES if os.path.exists(f'stories/{a}/{f}')) + '\n=== END ===')
    elif k == 'open':
        t = open(a, encoding='utf-8').read().replace('\r', '').replace('\u00a0', ' '); m = re.search(r'=== STORY ([a-z0-9_]+) ===\n(.*?)\n=== END ===', t, re.S)
        if not m: sys.exit('THIS IS NOT THE WHOLE STORY CODE. Copy it again, from === STORY to === END ===')
        D = f'stories/{m[1]}/'; os.makedirs(D, exist_ok=True); q = re.split(r'^=== ([\w.]+) ===$', m[2], flags=re.M)[1:]
        for f, x in zip(q[::2], q[1::2]): assert f in FILES, f; open(D + f, 'w', encoding='utf-8').write(x.strip() + '\n')
        for f in ('script.txt', 'scenes.py', 'sound_plan.py'): assert os.path.exists(D + f), 'missing in the STORY CODE: ' + f
        print(m[1])
    else: check(a)
