#!/bin/bash
# preview.sh <skin.npz> <columns> <width> <samples> <views>
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python; rm -f build/p/*.png
rm -f build/wip.blend; $B scripts/build_scene.py $1 build/wip.blend 2>&1 | grep -E "Error|error|line|objects"
[ -f build/wip.blend ] || { echo BUILD FAILED; exit 1; }
timeout 170 $B scripts/render.py build/wip.blend build/p/ $3 $4 4 $5 2>&1 | grep -E "^done|Error"
$B scripts/sheet.py build/p/ $2 $5
