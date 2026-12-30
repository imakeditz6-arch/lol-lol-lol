#!/bin/bash
# check.sh: can THIS Claude make videos? Run it first.
ok=1; say() { echo "$1"; }; M=$(awk '/MemTotal/{print int($2/1048576)}' /proc/meminfo); C=$(nproc); say "memory $M GB, $C processors"
[ $M -lt 6 ] && { say "NO: too little memory (one render needs about 4 GB)"; ok=0; }
command -v node >/dev/null && command -v ffmpeg >/dev/null || { say "NO: node or ffmpeg is missing"; ok=0; }
node -e "let p;try{p=require('playwright')}catch{p=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')};p.chromium.launch({args:['--no-sandbox']}).then(b=>b.close()).then(()=>console.log('browser ok'),e=>{console.log('NO: no browser',e.message.split('\n')[0]);process.exit(1)})" 2>/dev/null || { say "NO: no Chromium with Playwright"; ok=0; }
curl -fsIL -o /dev/null "https://raw.githubusercontent.com/$(python3 -c "import json;c=json.load(open('$(dirname "$0")/../config.json'));print(c['assets_repo']+'/'+c['branch'])")/manifest.json" && say "asset repo ok" || { say "NO: the asset repo cannot be reached"; ok=0; }
[ $ok = 1 ] && say "READY: this Claude can render" || say "NOT READY: here only the story, the script and the shot plan can be made"
