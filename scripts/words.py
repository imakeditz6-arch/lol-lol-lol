"""shared: reads script.txt and finds when every word is said"""
import re, os, json, numpy as np
from scipy.signal import resample_poly
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = re.compile(r'\[([^\]]+)\]')
def script(story):
    """one line per row. 'grandpa: text' = another speaker. Tags: [pause] [pause 0.8] [long pause] [slow] [fast] [quiet] [loud]"""
    out = []
    for l in open(f'{ROOT}/stories/{story}/script.txt', encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        m = re.match(r'^([A-Za-z][\w ]{0,20}):\s+(.*)$', l); who, l = (m[1].strip().lower(), m[2]) if m else ('storyteller', l); q = dict(who=who, before=0, gap=.16, speed=1, db=0); seen = 0
        for p in re.split(r'(\[[^\]]+\])', l):
            t = p[1:-1].lower().strip() if p.startswith('[') else None
            if t is None: seen |= bool(p.strip()); continue
            k = re.match(r'(long |short )?pause ?([\d.]+)?', t)
            if k: s = float(k[2]) if k[2] else {'long ': .9, 'short ': .28}.get(k[1], .5); q['gap' if seen else 'before'] = s
            elif t in ('slow', 'fast'): q['speed'] = {'slow': .88, 'fast': 1.12}[t]
            elif t in ('quiet', 'loud', 'whisper', 'shout'): q['db'] = {'quiet': -4, 'whisper': -5, 'loud': 2, 'shout': 2.5}[t]
        q['text'] = re.sub(r'\s+', ' ', TAG.sub(' ', l)).strip(); assert not re.search(r'\d', q['text']), 'write numbers as words: ' + q['text']; q['words'] = [w for w in q['text'].split() if re.search('[A-Za-z]', w)]; out.append(q)
    return out
clean = lambda w: re.sub(r"[^a-z']", '', w.lower().replace('’', "'")).strip("'")
def align(a, sr, words):
    """[[word, start, end], ...] in seconds"""
    from pocketsphinx import Decoder
    x = resample_poly(a, 16000, sr) if sr != 16000 else a; pcm = (x / (np.abs(x).max() + 1e-9) * 20000).astype(np.int16).tobytes(); d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL', beam=1e-80, wbeam=1e-60, pbeam=1e-80)
    P = dict(zip('abcdefghijklmnopqrstuvwxyz', 'AE B K D EH F G HH IH JH K L M N AA P K R S T AH V W K Y Z'.split())); W = [[p for p in re.split(r'[-—]', w) if clean(p)] for w in words]; flat = [clean(p) for w in W for p in w]
    for w in set(flat):
        if d.lookup_word(w) is None: d.add_word(w, ' '.join(P[c] for c in w if c in P), True)
    d.set_align_text(' '.join(flat)); d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt(); s = [q for q in d.seg() if q.word[0] not in '<[']
    if len(s) != len(flat): raise ValueError('the words do not match the voice')
    out, i = [], 0
    for w, p in zip(words, W): out.append([w, s[i].start_frame / 100, (s[i + len(p) - 1].end_frame + 1) / 100]); i += len(p)
    return out
def listener(threads=3):
    import sherpa_onnx as s; W = ROOT + '/tools/whisper/base.en-'; R = s.OfflineRecognizer.from_whisper(encoder=W + 'encoder.int8.onnx', decoder=W + 'decoder.int8.onnx', tokens=W + 'tokens.txt', num_threads=threads)
    def hear(a, sr): q = R.create_stream(); x = resample_poly(a, 16000, sr) if sr != 16000 else a; q.accept_waveform(16000, np.concatenate([np.zeros(4000), x, np.zeros(6000)]).astype('float32')); R.decode_stream(q); return q.result.text
    return hear
NUM = dict(zip('1 2 3 4 5 6 7 8 9 10 11 12 20 30 50 100 200 300 500 1000'.split(), 'one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|fifty|one hundred|two hundred|three hundred|five hundred|one thousand'.split('|')))
def norm(t): t = re.sub(r'(\d),(\d)', r'\1\2', t.lower()); t = re.sub(r'\d+', lambda m: ' ' + NUM.get(m[0], m[0]) + ' ', t); return re.sub(r"[^a-z ]", '', t.replace('-', ' ')).split()
