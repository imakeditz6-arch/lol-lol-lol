"""voice.py STORY            script.txt -> voice.wav + words.json with natural AI voices (free, runs here, no key)
voice.py --samples "text"    every voice says the same text -> tools/voices.wav, so the owner can choose"""
import sys, os, json, difflib, subprocess, numpy as np, soundfile as sf, sherpa_onnx as s, parselmouth as pm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from words import *
SR = 44100
# name: [voice number, speed, wanted pitch, tempo]. The storyteller is the owner's choice ("voice 4"): keep it for every story of the series
VOICES = {'storyteller': [7, 1.12, 104, 1.05], 'man': [5, 1.12, 140, 1.10], 'grandpa': ['pocket', 1, 118, 1.04]}
U = ROOT + '/tools/supertonic/'; ST = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(*[U + x for x in ('duration_predictor.int8.onnx', 'text_encoder.int8.onnx', 'vector_estimator.int8.onnx', 'vocoder.int8.onnx', 'tts.json', 'unicode_indexer.bin', 'voice.bin')]), num_threads=4))); PK = None
def say(txt, v, sp, seed):
    global PK
    g = s.GenerationConfig()
    if v != 'pocket': g.sid = v; g.num_steps = 14; g.speed = sp; g.extra = {'lang': 'en'}; return np.array(ST.generate(txt, g).samples)
    if PK is None: P = ROOT + '/tools/pocket/'; PK = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(pocket=s.OfflineTtsPocketModelConfig(*[P + x for x in ('lm_flow.onnx', 'lm_main.onnx', 'encoder.onnx', 'decoder.onnx', 'text_conditioner.onnx', 'vocab.json', 'token_scores.json')]), num_threads=4)))
    r, sr = sf.read(ROOT + '/scripts/grandpa_ref.wav'); g.reference_audio = r.astype(np.float32); g.reference_sample_rate = sr; g.num_steps = 8; g.extra = {'seed': str(21 + seed), 'temperature': '0.65'}; return resample_poly(np.array(PK.generate(txt, g).samples), 147, 80)
def trim(a): h = 441; e = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]); m = np.where(e > e.max() * .045)[0]; return a[max(0, m[0] * h - 880):min(len(a), m[-1] * h + 3400)].copy()
def pitch(a): p = pm.Sound(a.astype(float), SR).to_pitch_ac(pitch_floor=75, pitch_ceiling=420).selected_array['frequency']; p = p[p > 0]; return float(np.median(p)) if len(p) > 4 else 0
if sys.argv[1] == '--samples':
    A = []
    for i in range(10): A += [trim(say(f'Voice {"one two three four five six seven eight nine ten".split()[i]}. {sys.argv[2]}', i, 1.05, 0)), np.zeros(SR // 2)]
    sf.write(ROOT + '/tools/voices.wav', np.concatenate(A), SR); print('tools/voices.wav (voice one = number 0 in VOICES)'); sys.exit()
story = sys.argv[1]; D = f'{ROOT}/stories/{story}/'; L = script(story); hear = listener() if os.path.exists(ROOT + '/tools/whisper') else None; f = D + 'voices.json'; VOICES.update(json.load(open(f)) if os.path.exists(f) else {}); level = lambda a: a * .1 / np.sqrt((a[np.abs(a) > .02] ** 2).mean())
for l in L: assert l['who'] in VOICES, f"no voice for {l['who']}. Voices: {list(VOICES)}. Add your own in stories/{story}/voices.json"
if not os.path.exists(ROOT + '/tools/pocket') and VOICES['grandpa'][0] == 'pocket': VOICES['grandpa'] = [8, 1.0, 105, .97]   # the small setup has no extra grandpa voice
G = []   # lines that belong together are said in one breath: sounds much more natural
for i, l in enumerate(L):
    p = L[i - 1] if i else None
    if p and p['who'] == l['who'] and p['gap'] <= .3 and not l['before'] and p['speed'] == l['speed'] and len(G[-1]) < 3 and sum(len(L[j]['words']) for j in G[-1]) + len(l['words']) <= 16: G[-1].append(i)
    else: G.append([i])
def cut(a, X):
    W = align(a, SR, [w for x in X for w in x]); B, k = [], 0
    for x in X: B.append((W[k][1], W[k + len(x) - 1][2])); k += len(x)
    E = [0]
    for (_, e0), (s1, _) in zip(B, B[1:]): lo, hi = max(0, int((e0 - .12) * SR)), int((s1 + .10) * SR); z = a[lo:hi]; h = 441; m = np.array([np.sqrt((z[i:i + h] ** 2).mean()) for i in range(0, max(1, len(z) - h), h)]); E.append(lo + int(np.median(np.where(m <= m.min() * 1.6 + 1e-4)[0])) * h)
    E.append(len(a)); return [trim(a[x:y]) for x, y in zip(E, E[1:])]
A, WD, t = [np.zeros(1323)], [], .03
for g in G:
    v, sp, want, tempo = VOICES[L[g[0]]['who']]; X = [L[i]['words'] for i in g]; txt = ' '.join(L[i]['text'] for i in g); C = []
    for seed in range(8):
        a = trim(say(txt, v, sp * L[g[0]]['speed'], seed)); h = hear(a, SR) if hear else txt; m = difflib.SequenceMatcher(None, norm(txt), norm(h)).ratio()
        try: Z = cut(a, X)
        except Exception: continue
        P = [pitch(z) for z in Z]; off = [abs(12 * np.log2(max(p, 40) / want)) if want else 0 for p in P]; C.append(((1 - m) * 40 + max(off) + np.mean(off), m, Z, h, P))
        if len(C) >= 4 or (m > .995 and max(off) < 1.6): break
    if not C: sys.exit('this line could not be said cleanly, change it a little: ' + txt)
    b = min(C, key=lambda c: c[0]); print(f'{b[1]:.2f}', [round(p) for p in b[4]], txt[:80], '' if b[1] > .99 else '| heard: ' + b[3], flush=True)
    for i, a in zip(g, b[2]):
        l = L[i]; sf.write(D + '_a.wav', a, SR); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', D + '_a.wav', '-af', f'atempo={tempo}', D + '_b.wav'], check=True); a = level(sf.read(D + '_b.wav')[0]) * 10 ** (l['db'] / 20); a[:350] *= np.linspace(0, 1, 350); a[-1300:] *= np.linspace(1, 0, 1300)
        if l['before'] and t > .1: n = int(l['before'] * SR); A.append(np.zeros(n)); t += n / SR
        WD.append([[w, round(x + t, 3), round(y + t, 3)] for w, x, y in align(a, SR, l['words'])]); n = int(l['gap'] * SR); A += [a, np.zeros(n)]; t += (len(a) + n) / SR
for q in ('_a.wav', '_b.wav'): os.remove(D + q)
sf.write(D + '_v.wav', np.concatenate(A), SR); json.dump(WD, open(D + 'words.json', 'w'))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', D + '_v.wav', '-af', 'highpass=f=75,equalizer=f=240:t=q:w=1:g=-1.5,equalizer=f=4200:t=q:w=1.1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000', D + 'voice.wav'], check=True); os.remove(D + '_v.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', D + 'voice.wav', '-b:a', '192k', D + 'voice.mp3']); print(f'{t:.1f} seconds -> stories/{story}/voice.wav, voice.mp3, words.json')
