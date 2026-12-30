#!/bin/bash
# fire_test.sh <six frames>  : re-rig, quick renders, composite, contact sheet
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python; a=($@); rm -f build/e/* build/f/*
$B scripts/fire_rig.py build/anim_base.blend build/skin_anim.npz build/fire.blend build/fire_motion.npz 2>&1 | grep -E "Error|error|line"
$B scripts/fire_render.py build/fire.blend build/e/ 360 5 2 ${a[0]},${a[2]},${a[4]} > build/t1.log 2>&1 & $B scripts/fire_render.py build/fire.blend build/e/ 360 5 2 ${a[1]},${a[3]},${a[5]} > build/t2.log 2>&1 & wait
for i in 0 1 2; do $B scripts/flames.py build/fire_motion.npz build/e/ build/f/ 540 ${a[$i]},${a[$((i+3))]} > build/c$i.log 2>&1 & done; wait; grep -h Error build/t?.log build/c?.log
$B scripts/sheet.py build/f/ 3 $(printf "%04d," $@ | sed 's/,$//')
