import sys, glob, numpy as np
from PIL import Image
d, out, cols, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F=sorted(glob.glob(d+'/*.png')) if len(sys.argv)<6 else [f'{d}/b{int(x):04d}.png' for x in sys.argv[5].split(',')]
I=[np.asarray(Image.open(f).convert('RGB').resize((w,w*16//9),Image.LANCZOS)) for f in F]
while len(I)%cols: I.append(np.zeros_like(I[0]))
Image.fromarray(np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)])).save(out)
