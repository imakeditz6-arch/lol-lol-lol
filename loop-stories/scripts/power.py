"""power.py STORY POWER [MAX_FRAMES]: gets one of the owner's power effects (light on black) and cuts it into pictures for the engine"""
import sys, os, json, subprocess, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = json.load(open(R + '/config.json')); P = json.load(open(R + '/library.json'))['powers']; st, n = sys.argv[1:3]
if n not in P: sys.exit('powers: ' + ' '.join(P))
import repo; f = repo.get(P[n])
o = f'{R}/stories/{st}/powers/{n}'; os.makedirs(o, exist_ok=True); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-vf', 'fps=30,scale=512:-2', '-frames:v', sys.argv[3] if len(sys.argv) > 3 else '90', '-q:v', '3', o + '/%03d.jpg'], check=True)
k = len(glob.glob(o + '/*.jpg')); json.dump({'n': k}, open(o + '/n.json', 'w')); print(n, k, 'pictures')
