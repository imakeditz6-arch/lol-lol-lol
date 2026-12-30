"""window frames -> zoom out of the Blender window into the finished clip -> mp4 with sound"""
import subprocess, sys, numpy as np
from PIL import Image
NW = 376; out = sys.argv[1]
p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i','build/build.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out], stdin=subprocess.PIPE)
flash = lambda a, k: np.clip(a+(np.array([255,246,232.])-a)*k, 0, 255)
for f in range(1, NW+1):
    im = Image.open(f'build/film/b{f:04d}.png').convert('RGB'); u = np.clip((f-(NW-9))/9, 0, 1); u = u*u*(3-2*u)
    if u > 0: x0, y0, w = 150*u, 82*u, 1080-300*u; im = im.resize((1080,1920), Image.LANCZOS, box=(x0, y0, x0+w, y0+w*16/9))
    a = np.asarray(im, float); k = np.clip((f-(NW-3))/3, 0, 1)*.85; p.stdin.write((flash(a, k) if k > 0 else a).astype(np.uint8).tobytes())
for f in range(1, 73):
    a = np.asarray(Image.open(f'build/ff/{f:04d}.png').convert('RGB'), float); k = .85*np.clip(1-f/6, 0, 1)**1.5; p.stdin.write(flash(a, k).astype(np.uint8).tobytes())
p.stdin.close(); sys.exit(p.wait())
