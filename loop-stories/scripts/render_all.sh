#!/bin/bash
# render_all.sh STORY FOLDER SCALE SAMPLES AA PIECE [STEP]: renders in pieces. A finished piece is never made again, so it is safe to start it again.
cd "$(dirname "$0")/.."; S=$1; O=stories/$S/$2; P=$6; export STEP=${7:-1}; mkdir -p $O
U="town.html?story=$S&base=cache/assets/&scale=$3&samples=$4&aa=$5"; F=$(node scripts/film.cjs "$U&only=0,.1" info | tail -1 | python3 -c "import json,sys; print(round(json.load(sys.stdin)['D']*30))") || exit 1
M=$(awk '/MemAvailable/{print int($2/1048576/4)}' /proc/meminfo); C=$(nproc); J=${JOBS:-$(( M<C-1 ? M : C-1 ))}; [ -s cache/gpu.json ] && J=${JOBS:-2}; [ $J -lt 1 ] && J=1; [ $J -gt 6 ] && J=6   # one browser needs about 4 GB and 1 processor
echo "$F frames, $J at a time"; echo $F > $O/frames.txt
one() { f=$O/$(printf %05d $1).mp4; [ -s $f ] && exit 0; for k in 1 2 3; do node scripts/film.cjs "$U" part $1 $2 $f | grep -v 404 && [ -s $f ] && exit 0; done; echo "FAILED $1"; }
export -f one; export U O
for ((a=0; a<F; a+=P)); do echo $a $((a+P<F?a+P:F)); done | xargs -P $J -L 1 bash -c 'one $0 $1'
for ((a=0; a<F; a+=P)); do f=$PWD/$O/$(printf %05d $a).mp4; [ -s $f ] || { echo "NOT COMPLETE, start it again"; exit 1; }; echo "file '$f'"; done > $O/list.txt; echo ALL DONE
