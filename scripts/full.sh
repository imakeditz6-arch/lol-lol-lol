#!/bin/bash
# full.sh STORY 720|1080: the full quality video. Only after the owner has seen the draft and said OK (touch stories/STORY/DRAFT_OK), and has chosen 720 or 1080.
cd "$(dirname "$0")/.."; D=stories/$1; case "$2" in 1080) K=1;; 720) K=.66667;; *) echo "STOP: ask the owner: 720p or 1080p?"; exit 1;; esac
[ -f $D/DRAFT_OK ] || { echo "STOP: no full quality yet. Show the draft, wait for the owner's OK, then: touch $D/DRAFT_OK"; exit 1; }; [ -s $D/mix2.wav ] || { echo "STOP: no sound yet (scripts/sound.sh $1)"; exit 1; }
bash scripts/render_all.sh $1 full$2 $K 4 0 59 || exit 1; mkdir -p $D/send; O=$D/send/$1_$2p.mp4
ffmpeg -v error -y -f concat -safe 0 -i $D/full$2/list.txt -i $D/mix2.wav -t $(python3 -c "print($(cat $D/full$2/frames.txt)/30)") -c:v copy -c:a aac -b:a 320k -movflags +faststart $O
ffmpeg -v error -y -i $O -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a copy -movflags +faststart $D/send/$1_$2p_phone.mp4; ls -la $D/send
