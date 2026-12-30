#!/bin/bash
# rebuild everything, check the meshes, render zoomed regions in parallel
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python
$B scripts/sculpt.py ${1:-0.007} build/skin_hi.npz | grep -E "pieces|repair|Error"
rm -f build/dragon.blend build/r/*.png; $B scripts/build_scene.py build/skin_hi.npz build/dragon.blend 2>&1 | grep -E "Error|error|line|objects"
[ -f build/dragon.blend ] || { echo BUILD FAILED; exit 1; }
$B scripts/check.py build/dragon.blend | grep -E "BAD|total"
(timeout 110 $B scripts/region.py build/dragon.blend build/r/ 18 2 ear:200,600,620,960 turn:0,0,10,10 2>&1 | grep -E "Error") & (timeout 110 $B scripts/region.py build/dragon.blend build/r/ 18 2 face:540,640,1500,1360 2>&1 | grep -E "Error") &
wait; ls build/r
