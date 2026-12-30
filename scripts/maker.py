"""maker.py: the free video maker (Loop_Stories.ipynb) has 2 buttons: easy() = paste the story code, voice, sound, draft; full() = the good video"""
import os, subprocess, json, glob, time, base64, sys, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NOW = ROOT + '/cache/now.txt'
try: from google.colab import files, output; COLAB = True
except ImportError: COLAB = False
class Stop(Exception):
    def _render_traceback_(s): return ['STOP: ' + str(s)]   # a short text in place of a long red error
def sh(c, show=lambda l: True, must=True):
    p = subprocess.Popen(['bash', '-c', c], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); last = []
    for l in p.stdout:
        l = l.rstrip(); last = (last + [l])[-12:]
        if l and show(l): print(l, flush=True)
    if p.wait() and must: raise Stop('this did not work. Send a picture of this to Claude:\n' + '\n'.join(last))
    return last
def name():
    if not os.path.exists(NOW): raise Stop('press button 1 first')
    return open(NOW).read().strip()
def start():
    t = time.time(); print('Getting everything ready (3 to 6 minutes, only the first time)...', flush=True)
    if not shutil.which('node'): sh('apt-get update -qq; apt-get install -y -qq nodejs npm', lambda l: False)
    if not shutil.which('ffmpeg'): sh('apt-get update -qq; apt-get install -y -qq ffmpeg', lambda l: False)
    if subprocess.run(['bash', '-c', 'NODE_PATH=$(npm root -g) node -e "require(\'playwright\').chromium.launch({args:[\'--no-sandbox\']}).then(b=>b.close()).then(()=>process.exit(0),()=>process.exit(1))"'], capture_output=True).returncode: sh('npm install -g playwright && $(npm root -g)/playwright/cli.js install --with-deps chromium', lambda l: False)
    print('1 of 3: browser ready', flush=True); sh('bash scripts/setup.sh grandpa', lambda l: False); print('2 of 3: voice and sounds ready', flush=True)
    if shutil.which('nvidia-smi'):
        ok = lambda: 'GRAPHICS CARD OK' in '\n'.join(sh('node scripts/gpu.cjs', lambda l: False, False))
        if not ok():   # the browser needs the Vulkan files of the card
            lib = next(iter(glob.glob('/usr/lib64-nvidia/libGLX_nvidia.so.0') + glob.glob('/usr/lib/x86_64-linux-gnu/libGLX_nvidia.so.0')), None)
            if lib:
                os.makedirs('/usr/share/vulkan/icd.d', exist_ok=True); json.dump({'file_format_version': '1.0.0', 'ICD': {'library_path': lib, 'api_version': '1.3.0'}}, open('/usr/share/vulkan/icd.d/nvidia_icd.json', 'w')); os.makedirs('/usr/share/glvnd/egl_vendor.d', exist_ok=True); json.dump({'file_format_version': '1.0.0', 'ICD': {'library_path': lib.replace('GLX', 'EGL')}}, open('/usr/share/glvnd/egl_vendor.d/10_nvidia.json', 'w')); sh('apt-get install -y -qq libvulkan1 vulkan-tools', lambda l: False, False)
            if not ok(): sh('V=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | cut -d. -f1); apt-get install -y -qq libnvidia-gl-$V || apt-get install -y -qq libnvidia-gl-$V-server', lambda l: False, False); ok()
    g = ROOT + '/cache/gpu.json'; print('3 of 3:', 'graphics card ready: ' + json.load(open(g))['card'] if os.path.exists(g) else 'no graphics card this time. It works, but the full video takes hours. Better: Runtime > Change runtime type > T4 GPU, then press button 1 again'); open(ROOT + '/cache/ready.txt', 'w').close(); print(f'READY ({(time.time() - t) / 60:.0f} minutes)')
PASTE = '''new Promise(ok => { const d = document.createElement('div'), t = document.createElement('textarea'), b = document.createElement('button'); t.placeholder = 'Paste the STORY CODE here'; t.style = 'width:96%;height:220px;font-size:15px'; b.textContent = 'USE THIS STORY'; b.style = 'font-size:18px;padding:12px 24px;margin-top:8px'; d.append(t, document.createElement('br'), b); document.querySelector('#output-area').appendChild(d); google.colab.output.setIframeHeight(330, true); b.onclick = () => { b.disabled = true; b.textContent = 'OK'; ok(t.value); }; })'''
def story(text=None):
    if text is None:
        if not COLAB: raise Stop('no text')
        text = output.eval_js(PASTE, timeout_sec=3600)
    os.makedirs(ROOT + '/cache', exist_ok=True); f = ROOT + '/cache/code.txt'; open(f, 'w', encoding='utf-8').write(text); n = sh(f'python3 scripts/story_code.py open {f}', lambda l: False)[-1]; print('Story:', n); sh(f'rm -f stories/{n}/words.json stories/{n}/voice.* stories/{n}/mix*.wav; python3 scripts/story_code.py check {n}'); open(NOW, 'w').write(n)
def voice(own=False, path=None):
    n = name(); D = f'{ROOT}/stories/{n}/'
    if own:
        if not path: up = files.upload(); path = ROOT + '/cache/' + 'own_voice'; open(path, 'wb').write(next(iter(up.values())))
        sh(f'tools/py/bin/python scripts/align.py {n} "{path}" && ffmpeg -y -v error -i {D}voice.wav -b:a 192k {D}voice.mp3')
    else: print('Making the voice...'); sh(f'tools/py/bin/python scripts/voice.py {n}', lambda l: 'heard' in l or 'seconds' in l or 'could not' in l)
    if COLAB: from IPython.display import Audio, display; display(Audio(D + 'voice.mp3'))
def scenes(n):
    sh(f'tools/py/bin/python stories/{n}/scenes.py')
    for p in sorted({p['name'] for s in json.load(open(f'{ROOT}/stories/{n}/story.json'))['shots'] for p in s.get('powers', [])}): sh(f'python3 scripts/power.py {n} {p}')
def bar(l):
    if l.startswith('part'): bar.k += 1; print(f'part {bar.k} of {bar.n} done, {(time.time() - bar.t) / 60:.0f} minutes', flush=True)
    elif 'frames,' in l: bar.n = -(-int(l.split()[0]) // bar.p); print(bar.n, 'parts to make', flush=True)
    return any(w in l for w in ('ERROR', 'MISSING', 'FAILED', 'STOP'))
def make(c, piece, f):
    bar.k, bar.n, bar.p, bar.t = 0, '?', piece, time.time(); sh(c, bar); print(f'DONE in {(time.time() - bar.t) / 60:.0f} minutes,', round(os.path.getsize(f) / 1e6), 'MB')
def draft():
    n = name()
    if not os.path.exists(f'{ROOT}/stories/{n}/words.json'): raise Stop('press button 1 first')
    scenes(n); print('Mixing the sound...'); sh(f'bash scripts/sound.sh {n}', lambda l: 'missed' in l); f = f'{ROOT}/stories/{n}/send/{n}_DRAFT.mp4'; make(f'bash scripts/draft.sh {n}', 120, f)
    if COLAB: from IPython.display import HTML, display; display(HTML('<video controls playsinline width=300 src="data:video/mp4;base64,' + base64.b64encode(open(f, 'rb').read()).decode() + '"></video>'))
    print('This is only the DRAFT. Good? Press button 2. Something wrong? Tell Claude, then press button 1 again and paste the new code.')
def easy(own=False, text=None, path=None):
    print('Paste your STORY CODE from Claude:'); story(text)
    if own and not path:
        print('Now choose your voice recording:'); up = files.upload(); path = ROOT + '/cache/own_voice'; open(path, 'wb').write(next(iter(up.values())))
    print('Now just wait. Everything else goes by itself.')
    if not os.path.exists(ROOT + '/cache/ready.txt'): start()
    voice(own, path); draft()
def full(quality):
    n = name(); D = f'{ROOT}/stories/{n}/'
    if not os.path.exists(f'{D}send/{n}_DRAFT.mp4'): raise Stop('press button 1 first and look at the draft')
    open(D + 'DRAFT_OK', 'w').close(); q = quality.replace('p', ''); f = f'{D}send/{n}_{q}p_phone.mp4'; print('Keep this page open. If it stops, press button 2 again: finished parts are kept.'); make(f'bash scripts/full.sh {n} {q}', 59, f)
    if COLAB: files.download(f)
