#!/bin/bash
# whole clip in low quality, to judge the motion
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python; mkdir -p build/me build/mf; rm -f build/me/* build/mf/*
$B scripts/fire_rig.py build/anim_base.blend build/skin_anim.npz build/fire.blend build/fire_motion.npz 2>&1 | grep -E "Error|error|line"
for k in 1 2 3 4; do ($B scripts/fire_render.py build/fire.blend build/me/ 216 3 1 $k:4 > build/m$k.log 2>&1; NUMBA_NUM_THREADS=1 $B scripts/flames.py build/fire_motion.npz build/me/ build/mf/ 360 $k:4 >> build/m$k.log 2>&1) & done; wait
grep -h Error build/m?.log; ls build/mf | wc -l
$B scripts/sheet.py build/mf/ 8 $(seq -s, -f %04g 2 3 71)
$B - <<'P'
import numpy as np; from skimage import io
F=[io.imread(f'build/mf/{i:04d}.png')[...,:3].astype(np.int16) for i in range(1,73)]; d=np.array([np.abs(F[(i+1)%72]-F[i]).mean() for i in range(72)])
print('frame-to-frame change:',' '.join(f'{x:.0f}' for x in d)); print('loop seam 72->1',round(d[-1],2))
P
