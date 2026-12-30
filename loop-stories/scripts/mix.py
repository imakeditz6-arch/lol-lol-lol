"""mix.py STORY OUT.wav [voice|beds|music|sfx ...]: voice + real recorded sounds from stories/STORY/sound.json
 beds : {file(s), db, on:[[t, gain 0..1], ...], lp, rev}   a place sound that loops without a seam; gain follows the points
 music: {file, start, db, on:[[t, gain], ...]}
 sfx  : {t, file, db, rate, cut:[a, b], at:'start'|'peak'|'end', rev, big, pan, lp, hp, fin, fout}   db = how loud its loudest 50 ms is
 group: {t, files, n, spread, rate:[lo, hi], db, len, ...}   many people doing the same thing (laugh, gasp, footsteps)
Files come from the story folder or from roblox_assets/16_Sounds in the owner's asset repo. Beds and music go down while somebody talks."""
import sys, json, os, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt, fftconvolve
from fractions import Fraction
sys.path.insert(0, 'scripts'); import repo; SND = 'roblox_assets/16_Sounds/'
d = f'stories/{sys.argv[1]}/'; J = json.load(open(d + 'sound.json')); repo.many([SND + os.path.basename(f) for k in ('beds', 'music', 'sfx') for q in J[k] for f in q.get('files', [q.get('file')]) if not os.path.exists(d + f)]); only = sys.argv[3:]; SR = 48000; N = int(J['length'] * SR); T = np.arange(N) / SR; C = {}
def load(f, rate=1):
    if (f, rate) in C: return C[f, rate].copy()
    p = next((q for q in (d + f, f) if os.path.exists(q)), None) or repo.get(SND + os.path.basename(f)); x, sr = sf.read(p, always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1); q = Fraction(SR / sr / rate).limit_denominator(300); C[f, rate] = resample_poly(x, q.numerator, q.denominator, axis=0); return C[f, rate].copy()
def filt(x, lo, hi):
    if hi: x = sosfilt(butter(2, min(hi, 22000), 'low', fs=SR, output='sos'), x, axis=0)
    if lo: x = sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), x, axis=0)
    return x
def level(x): h = int(.05 * SR); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return np.sqrt(((p[h:] - p[:-h]) / h).max()) if len(x) > h else np.sqrt((x ** 2).mean() * len(x) / h)
def ends(x, a, b):
    x = x.copy(); a = max(1, min(int(a * SR), len(x) // 2)); b = max(1, min(int(b * SR), len(x) // 2)); x[:a] *= np.linspace(0, 1, a)[:, None] ** 1.5; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5; return x
def room(sec, lp, seed, pre): R = np.random.default_rng(seed); n = int(sec * SR); h = R.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; h = filt(h, 180, lp); h = np.vstack([np.zeros((int(pre * SR), 2)), h]); return h / np.sqrt((h ** 2).sum(0))
dry = {k: np.zeros((N, 2)) for k in ('beds', 'music', 'sfx')}; wet = np.zeros((N, 2)); big = np.zeros((N, 2))
def add(b, x, t):
    a = int(t * SR)
    if a < 0: x = x[-a:]; a = 0
    x = x[:max(0, N - a)]; b[a:a + len(x)] += x
curve = lambda on: np.interp(T, [p[0] for p in on], [p[1] for p in on])[:, None]
def loop(files, n, xf=1.2):
    out = np.zeros((n + SR * 9, 2)); p = 0; k = int(xf * SR); i = 0
    while p < n + k:
        x = load(files[i % len(files)]); x = x / np.sqrt((x ** 2).mean()); c = min(k, len(x) // 3); w = np.ones(len(x)); w[:c] = np.sin(np.linspace(0, np.pi / 2, c)); w[-c:] = np.cos(np.linspace(0, np.pi / 2, c)); x = x * w[:, None]; m = min(len(x), len(out) - p); out[p:p + m] += x[:m]; p += len(x) - c; i += 1
    return out[k:n + k]
for b in J['beds']:
    x = filt(loop(b['files'], N), b.get('hp'), b.get('lp')); x = x / np.sqrt((x ** 2).mean()) * 10 ** (b['db'] / 20) * curve(b['on']); dry['beds'] += x; wet += x * b.get('rev', 0)
for m in J['music']:
    x = load(m['file'], m.get('rate', 1)); h = np.hanning(int(2.5 * SR)); s_ = np.sqrt(fftconvolve((x ** 2).mean(1), h / h.sum(), 'same').clip(1e-9)); x = x / s_[:, None] ** .75; x = x / np.sqrt((x ** 2).mean()); t0 = m['on'][0][0]; a = int(t0 * SR); x = x[int(m.get('start', 0) * SR):][:N - a]; y = np.zeros((N, 2)); y[a:a + len(x)] = x; dry['music'] += filt(y, m.get('hp'), m.get('lp')) * curve(m['on']) * 10 ** (m['db'] / 20)
def one(q):
    x = load(q['file'], q.get('rate', 1)); c = q.get('cut'); x = x[int(c[0] * SR):int(c[1] * SR)] if c else x; x = filt(x, q.get('hp'), q.get('lp')); x = ends(x, q.get('fin', .002), q.get('fout', .06)); return x / max(level(x), 1e-6)
def place(q, x):
    x = x * 10 ** (q['db'] / 20); p = (q.get('pan', 0) + 1) * np.pi / 4; x = x * [np.cos(p) * 1.414, np.sin(p) * 1.414]; at = q.get('at', 'start'); k = 0
    if at == 'end': k = len(x) / SR
    if at == 'peak': h = 960; e = np.convolve((x ** 2).mean(1), np.ones(h), 'same'); k = int(e.argmax()) / SR
    add(dry['sfx'], x, q['t'] - k); add(wet, x * q.get('rev', .12), q['t'] - k); add(big, x * q.get('big', 0), q['t'] - k)
for q in J['sfx']:
    if 'files' in q:
        R = np.random.default_rng(int(q['t'] * 100)); y = np.zeros((int(q['len'] * SR), 2))
        for i in range(q['n']):
            x = one({**q, 'file': q['files'][i % len(q['files'])], 'rate': round(float(R.uniform(*q['rate'])), 3)}); x = np.tile(x, (q.get('tile', 1), 1)); o = int(R.uniform(0, q['spread']) * SR); p = R.uniform(.1, .9) * np.pi / 2; x = x[:len(y) - o]; y[o:o + len(x)] += x * [np.cos(p), np.sin(p)] * 10 ** (-R.uniform(0, 9) / 20)
        y = ends(y, .002, q.get('fout', .3)); place(q, y / level(y))
    else: place(q, one(q))
v = load(J['voice'])[:N]; v = np.vstack([v, np.zeros((N - len(v), 2))]); print('voice loudest', round(20 * np.log10(level(v)), 1))
rv = fftconvolve(wet, room(.9, 4200, 1, .022), axes=0)[:N]; rb = fftconvolve(big, room(3.2, 3000, 2, .03), axes=0)[:N]
k = int(.12 * SR); e = np.convolve(np.abs(v).mean(1), np.hanning(k) / np.hanning(k).sum(), 'same'); talk = np.clip(e / .045, 0, 1); hit = np.convolve(np.abs(dry['sfx']).mean(1), np.hanning(k) / np.hanning(k).sum(), 'same'); hit = np.clip(hit / .12, 0, 1)
g = {'beds': 1 - .35 * talk, 'music': (1 - .42 * talk) * (1 - .4 * hit), 'sfx': 1 - .3 * talk}; parts = {k_: dry[k_] * g[k_][:, None] for k_ in dry}; parts['room'] = (rv + rb) * (1 - .25 * talk)[:, None]; parts['voice'] = v
out = sum(x for k_, x in parts.items() if not only or k_ in only or (k_ == 'room' and 'sfx' in only)); out = sosfilt(butter(2, 28, 'high', fs=SR, output='sos'), out, axis=0); n = int(.05 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None]
pk = np.abs(out).max(1); a = 240; w = np.lib.stride_tricks.sliding_window_view(np.pad(pk, (a, a)), 2 * a + 1).max(1); r = np.minimum(1, .9 / np.maximum(w, 1e-6)); r = np.minimum(r, np.convolve(np.pad(r, (a, a), mode='edge'), np.ones(2 * a + 1) / (2 * a + 1), 'valid')); out = np.clip(out * r[:, None], -.98, .98); sf.write(sys.argv[2], out, SR, subtype='PCM_24')

lo = np.where(np.minimum.reduceat(r, np.arange(0, N, 4800)) < .6)[0] / 10; print('pushed down hard at', list(lo)); print('loudest', round(float(np.abs(out).max()), 2), 'limiter down to', round(float(r.min()), 2))
