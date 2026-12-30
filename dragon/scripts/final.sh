#!/bin/bash
cd "$(dirname "$0")/.."; B=/opt/blender53/venv/bin/python; mkdir -p build/final build/spin; rm -f build/spin/*.png
$B scripts/render.py build/dragon.blend build/final/ 2160 32 4 Hero 2>&1 | grep -E "^done|Error"
$B scripts/spin.py build/dragon.blend build/spin/ 640 12 2 1 2 > build/spin1.log 2>&1 & 
$B scripts/spin.py build/dragon.blend build/spin/ 640 12 2 2 2 > build/spin2.log 2>&1 &
wait; grep -h Error build/spin?.log; ls build/spin | wc -l
