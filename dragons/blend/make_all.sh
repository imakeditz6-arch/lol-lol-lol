# makes every file in ../../monsters/ again (needs ../build/d1.npz and d2.npz from scripts/dbuild.py)
cd /home/user/blender-on-claude-computer/dragons/blend
for n in 1 2; do /opt/blender53/venv/bin/python dragon_data.py $n && blender -b --python big_dragons.py -- $n; done
for n in ripjaw gaunt widow gorgeworm drowner; do blender -b --python monsters.py -- $n; done
