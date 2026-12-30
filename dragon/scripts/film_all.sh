#!/bin/bash
cd /home/user/blender-on-claude-computer/dragon; O=build/film; mkdir -p $O
scripts/film.sh $O 336-376 > build/f4.log 2>&1 & scripts/film.sh $O 298-335 > build/f3.log 2>&1 & scripts/film.sh $O 1-150 > build/f1.log 2>&1 & scripts/film.sh $O 151-297 > build/f2.log 2>&1 & wait
grep -hE "Error|WARN" build/f?.log; echo "window frames: $(ls $O | grep -c '^b.*png')"
