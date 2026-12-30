#!/bin/bash
# stills.sh STORY [t1,t2,... | shots]: fast pictures to check a scene -> stories/STORY/stills.jpg
cd "$(dirname "$0")/.."; O=stories/$1/stills; rm -rf $O; node scripts/film.cjs "town.html?story=$1&base=cache/assets/&samples=1&scale=.5" stills $O ${2:-shots} | grep -v 404; tools/py/bin/python scripts/sheet3.py stories/$1/stills.jpg 8 $O/*.jpg
