# pack.sh <names...>: build out/<name>.glb and the copy the web page loads
cd /home/user/blender-on-claude-computer/dragons/creatures; for n in $*; do NUMBA_NUM_THREADS=1 /opt/blender53/venv/bin/python glb.py $n && /opt/blender53/venv/bin/python -c "
import base64,json; n='$n'; s=json.dumps([{'model':base64.b64encode(open(f'out/{n}.glb','rb').read()).decode()}]); open(f'page/creatures/{n}-model.json','w').write(s)
j=json.load(open(f'out/{n}.json')); j['bytes']=len(s); json.dump(j,open(f'page/creatures/{n}.json','w'))"; done
