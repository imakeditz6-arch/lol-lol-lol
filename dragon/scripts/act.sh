#!/bin/bash
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python; mkdir -p build/a; rm -f build/a/*.png
$B scripts/fire_rig.py build/anim_base.blend build/skin_anim.npz build/fire.blend build/fire_motion.npz 2>&1 | grep -E "Error|error|line|rigged"
$B scripts/fire_preview.py build/fire.blend build/a/ 270 6 2 1,13,24,50,63 >build/a1.log 2>&1 &
$B scripts/fire_preview.py build/fire.blend build/a/ 270 6 2 8,20,30,58,70 >build/a2.log 2>&1 &
wait; grep -hE "Error" build/a?.log; $B scripts/sheet.py build/a/ 5 0001,0008,0013,0020,0024,0030,0050,0058,0063,0070
