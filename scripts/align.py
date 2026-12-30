"""align.py STORY RECORDING: the owner's own recording -> voice.wav (only the loudness is changed) + words.json (when every word is said). script.txt must have exactly the spoken words."""
import sys, os, json, subprocess, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from words import *
D = f'{ROOT}/stories/{sys.argv[1]}/'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sys.argv[2], '-ac', '1', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', D + 'voice.wav'], check=True)
a, sr = sf.read(D + 'voice.wav'); L = script(sys.argv[1])
try: W = align(a, sr, [w for l in L for w in l['words']])
except ValueError as e: h = listener()(a[:28 * sr], sr); sys.exit(f'{e}. I heard: {h}\nMake script.txt the same as what is said.')
k = 0; out = []
for l in L: out.append([[w, round(x, 3), round(y, 3)] for w, x, y in W[k:k + len(l['words'])]]); k += len(l['words'])
json.dump(out, open(D + 'words.json', 'w')); print(len(out), 'lines,', out[-1][-1][2], 'seconds'); [print(round(l[0][1], 2), ' '.join(w[0] for w in l)) for l in out]
