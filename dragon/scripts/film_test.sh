#!/bin/bash
# film_test.sh <list1> <list2> <list3> : quick stills from the build sequence
cd /home/user/blender-on-claude-computer/dragon; rm -rf build/bt; i=0; for l in "$@"; do i=$((i+1)); timeout 230 scripts/film.sh build/bt $l > build/bt$i.log & done; wait
grep -hE "Error|line|enum" build/bt?.log | cut -c1-260; grep -hE "^F" build/bt?.log | tr '\n' ' '; echo; ls build/bt | wc -l; /opt/blender53/venv/bin/python scripts/uisheet.py build/bt build/bt_sheet.png 6 370
