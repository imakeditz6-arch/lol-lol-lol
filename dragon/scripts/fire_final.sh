#!/bin/bash
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python
$B scripts/fire_render.py build/fire.blend build/ef/ 720 10 2 1:2 > build/x1.log 2>&1 & $B scripts/fire_render.py build/fire.blend build/ef/ 720 10 2 2:2 > build/x2.log 2>&1 & wait
grep -h Error build/x?.log; echo "exr: $(ls build/ef | wc -l)"; rm -f build/ff/*.png
for k in 1 2 3 4; do NUMBA_NUM_THREADS=1 $B scripts/flames.py build/fire_motion.npz build/ef/ build/ff/ 1080 $k:4 > build/y$k.log 2>&1 & done; wait
grep -h Error build/y?.log; echo "frames: $(ls build/ff | wc -l)"
ffmpeg -y -v error -framerate 24 -i build/ff/%04d.png -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -movflags +faststart cartoon_dragon_fire.mp4
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 cartoon_dragon_fire.mp4
