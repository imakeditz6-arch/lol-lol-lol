#!/bin/bash
# sound.sh STORY: sound_plan.py -> mix.wav -> mix2.wav (as loud as YouTube wants, -14) -> is every word still understood?
cd "$(dirname "$0")/.."; P=tools/py/bin/python; D=stories/$1; [ -s $D/voice.wav ] || ffmpeg -v error -i $D/voice.mp3 -ar 48000 $D/voice.wav; $P $D/sound_plan.py && $P scripts/mix.py $1 $D/mix.wav || exit 1
ffmpeg -v error -y -i $D/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 $D/mix2.wav; ffmpeg -nostats -hide_banner -i $D/mix2.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"; $P scripts/hear_mix.py $1 $D/mix2.wav
