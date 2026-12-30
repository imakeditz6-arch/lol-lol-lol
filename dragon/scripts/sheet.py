"""usage: sheet.py <prefix> <columns> <view,view,...>  -> <prefix>sheet.png"""
import sys, numpy as np
from skimage import io
p, n, v = sys.argv[-3:]; n = int(n); im = [io.imread(f'{p}{x}.png')[...,:3] for x in v.split(',')]
while len(im) % n: im.append(np.zeros_like(im[0]))
io.imsave(p+'sheet.png', np.vstack([np.hstack(im[i:i+n]) for i in range(0, len(im), n)]), check_contrast=False)
