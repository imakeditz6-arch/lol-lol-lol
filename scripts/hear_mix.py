"""hear_mix.py STORY MIX: is every line still understood in the full mix? (speech recognition, 3 at a time)"""
import os, sys
if not os.path.exists('tools/whisper'): sys.exit(print('words not checked (small setup)'))
import json, glob, re, numpy as np, soundfile as sf, sherpa_onnx as s
from scipy.signal import resample_poly
W = 'tools/whisper/base.en-'
R = s.OfflineRecognizer.from_whisper(encoder=W + 'encoder.int8.onnx', decoder=W + 'decoder.int8.onnx', tokens=W + 'tokens.txt', num_threads=4)
D = json.load(open(f'stories/{sys.argv[1]}/words.json')); x, sr = sf.read(sys.argv[2], always_2d=True); x = x.mean(1); n = lambda t: re.sub('[^a-z ]', '', t.lower().replace('300', 'three hundred').replace('10', 'ten').replace('-', ' ')).split(); bad = 0
for i in range(0, len(D), 3):
    L = D[i:i + 3]; a = max(0, L[0][0][1] - .15); b = L[-1][-1][2] + .2; q = R.create_stream(); q.accept_waveform(16000, np.concatenate([np.zeros(4000), resample_poly(x[int(a * sr):int(b * sr)], 1, 3), np.zeros(6000)]).astype('float32')); R.decode_stream(q); want = n(' '.join(w[0] for l in L for w in l)); got = n(q.result.text); miss = [w for w in want if w not in got]; bad += len(miss); print(i, q.result.text.strip(), '| MISSED ' + str(miss) if miss else '')
print('words missed', bad)
