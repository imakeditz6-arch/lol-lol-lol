#!/bin/bash
# draft.sh STORY: the whole story in low quality with the real voice and sound. ALWAYS first. -> stories/STORY/send/STORY_DRAFT.mp4
cd "$(dirname "$0")/.."; D=stories/$1; rm -rf $D/draft $D/DRAFT_OK; mkdir -p $D/send; bash scripts/render_all.sh $1 draft .35 1 4 120 2 || exit 1
A=(); [ -s $D/mix2.wav ] && A=(-i $D/mix2.wav); [ -s $D/mix2.wav ] || { [ -s $D/voice.wav ] && A=(-i $D/voice.wav); }
ffmpeg -v error -y -f concat -safe 0 -i $D/draft/list.txt "${A[@]}" -c:v copy -c:a aac -b:a 192k -movflags +faststart -t $(python3 -c "print($(cat $D/draft/frames.txt)/30)") $D/send/$1_DRAFT.mp4 && ls -la $D/send/$1_DRAFT.mp4
