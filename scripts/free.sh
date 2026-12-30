#!/bin/bash
# free.sh STORY draft|720|1080: makes the video in small bits, for a small computer with a time limit for every command (free claude.ai chat).
# It stops by itself after SEC seconds (default 200). Start the same command again until it says FINISHED. Nothing is made twice.
cd "$(dirname "$0")/.."; S=$1; D=stories/$S; T0=$(date +%s); export UNTIL=$((T0+${SEC:-200})) BIT=20
case "$2" in draft) K=.35; export STEP=2;; 720) K=.66667;; 1080) K=1;; *) echo "STOP: draft, 720 or 1080?"; exit 1;; esac
[ $2 = draft ] || [ -f $D/DRAFT_OK ] || { echo "STOP: no full quality yet. Show the draft, wait for the owner's OK, then: touch $D/DRAFT_OK"; exit 1; }
export O=$D/free$2; mkdir -p $O $D/send; [ $D/story.json -nt $O/frames.txt ] && rm -f $O/*   # the story was changed: start fresh
export U="town.html?story=$S&base=cache/assets/&scale=$K&samples=1&aa=4"
[ -s $O/frames.txt ] || { node scripts/film.cjs "$U&only=0,.1" info | tail -1 | python3 -c "import json,sys; print(round(json.load(sys.stdin)['D']*30))" > $O/frames.txt || { rm $O/frames.txt; exit 1; }; }
F=$(cat $O/frames.txt); C=$(nproc); M=$(awk '/MemAvailable/{print int($2/1048576/2.6)}' /proc/meminfo); J=${JOBS:-$((C>2 ? C-1 : 1))}; [ $J -gt $M ] && J=$M; [ $J -lt 1 ] && J=1
one() { [ $(date +%s) -lt $((UNTIL-25)) ] && node scripts/film.cjs "$U" bits $1 $2 $O | grep -E "ERROR|MISSING"; exit 0; }; export -f one
for ((a=0; a<F; a+=60)); do b=$((a+60<F?a+60:F)); for ((i=a; i<b; i+=BIT)); do [ -s $O/$(printf %05d $i).mp4 ] || { echo $a $b; break; }; done; done | xargs -r -P $J -L 1 bash -c 'one $0 $1'
n=0; k=0; : > $O/list.txt; for ((i=0; i<F; i+=BIT)); do n=$((n+1)); f=$PWD/$O/$(printf %05d $i).mp4; [ -s $f ] && { k=$((k+1)); echo "file '$f'" >> $O/list.txt; }; done; echo "$k of $n bits done"
[ $k = $n ] || { echo "NOT FINISHED: run the same command again"; exit; }
[ $2 = draft ] && V=$D/send/${S}_DRAFT.mp4 || V=$D/send/${S}_$2p.mp4; ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -i $D/mix2.wav -t $(python3 -c "print($F/30)") -c:v copy -c:a aac -b:a 320k -movflags +faststart $V && echo "FINISHED $V $(du -h $V | cut -f1)"
