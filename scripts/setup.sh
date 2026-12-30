#!/bin/bash
# setup.sh free: small setup (free claude.ai chat), for small computers, no speech checker. setup.sh [grandpa]: voice and sound tools into tools/ (about 350 MB; the grandpa voice needs 200 MB more). Safe to run again.
set -e; cd "$(dirname "$0")/.."; mkdir -p tools; [ -x tools/py/bin/pip ] || { rm -rf tools/py; python3 -m venv tools/py 2>/dev/null; } || { rm -rf tools/py; { python3 -m pip install -q --break-system-packages virtualenv || python3 -m pip install -q virtualenv; } && python3 -m virtualenv -q tools/py; }; tools/py/bin/pip install -q numpy scipy soundfile pillow pocketsphinx praat-parselmouth sherpa-onnx
U=https://github.com/k2-fsa/sherpa-onnx/releases/download; get() { [ -d tools/$2 ] || { curl -fsSL --retry 2 --connect-timeout 15 "$U/$1/$3.tar.bz2" -o tools/$2.tar.bz2 && mkdir -p tools/$2.part && tar xjf tools/$2.tar.bz2 -C tools/$2.part --strip-components=1 && rm tools/$2.tar.bz2 && mv tools/$2.part tools/$2; }; }
get tts-models supertonic sherpa-onnx-supertonic-3-tts-int8-2026-05-11 2>/dev/null || tools/py/bin/python scripts/voice_files.py; [ "$1" = free ] && { echo SETUP DONE; exit; }
get asr-models whisper sherpa-onnx-whisper-base.en
[ "$1" != grandpa ] || get tts-models pocket sherpa-onnx-pocket-tts-2026-01-26; ls tools; echo SETUP DONE
