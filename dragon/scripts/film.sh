#!/bin/bash
# film.sh <out dir> <frames>
# FILM_DIR holds py312/: numpy, scipy, numba, scikit-image, Pillow, imageio for Blender 4.0 (Python 3.12)
S=${FILM_DIR:-/tmp/claude-0/s/756880324909/scratchpad}; export PYTHONPATH=$S/py312:/home/user/blender-on-claude-computer/dragon/scripts; fb=$(mktemp -d $S/fbXXXX); mkdir -p $1
xvfb-run -a -s "-screen 0 1080x1920x24 +extension GLX -fbdir $fb" blender --factory-startup --python-use-system-env -noaudio --window-geometry 0 0 1080 1920 --python /home/user/blender-on-claude-computer/dragon/scripts/build_film.py -- /home/user/blender-on-claude-computer/dragon/build/window40.blend $1 $fb $2 2>&1 | grep --line-buffered -vE "^Info|^$|^Read|redraws|Draw window"
rm -rf "$fb"
