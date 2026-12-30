#!/bin/bash
# check.sh: can THIS Claude make videos? Run it first.
ok=1; say() { echo "$1"; }; M=$(awk '/MemTotal/{print int($2/1048576)}' /proc/meminfo); C=$(nproc); say "memory $M GB, $C processors"
[ $M -lt 3 ] && { say "NO: too little memory (one render needs about 2.5 GB)"; ok=0; }
command -v node >/dev/null && command -v ffmpeg >/dev/null || { say "NO: node or ffmpeg is missing"; ok=0; }
node -e "let p;try{p=require('playwright')}catch{p=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')};p.chromium.launch({args:['--no-sandbox']}).then(b=>b.close()).then(()=>console.log('browser ok'),e=>{console.log('NO: no browser',e.message.split('\n')[0]);process.exit(1)})" 2>/dev/null || { say "NO: no Chromium with Playwright"; ok=0; }
R=$(python3 -c "import json;c=json.load(open('$(dirname "$0")/../config.json'));print(c['assets_repo'],c['branch'])"); set -- $R
if curl -fsIL -m 15 -o /dev/null "https://raw.githubusercontent.com/$1/$2/manifest.json"; then say "asset repo ok"; raw=1; elif GIT_TERMINAL_PROMPT=0 timeout 30 git ls-remote "https://github.com/$1" HEAD >/dev/null 2>&1; then say "asset repo ok (with git)"; raw=0; else say "NO: the asset repo cannot be reached"; ok=0; fi
if [ $ok = 0 ]; then say "NOT READY: here only the story, the script and the scenes can be made"; elif [ $raw = 1 ] && [ $M -ge 12 ] && [ $C -ge 4 ]; then say "READY: this Claude can render"; else say "SMALL: this Claude can render in small bits (setup.sh free, then free.sh)"; fi
