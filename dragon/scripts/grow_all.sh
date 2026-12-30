#!/bin/bash
cd "$(dirname "$0")/.."; for k in 0 1 2; do NUMBA_NUM_THREADS=1 /opt/blender53/venv/bin/python scripts/grow.py .016 build/grow $k:3 & done; wait; ls build/grow | wc -l
