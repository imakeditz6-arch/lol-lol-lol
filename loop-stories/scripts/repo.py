"""repo.py: gets one file from the owner's asset repo (config.json) into cache/assets, only once. Works with a normal download, or with git where only git may go out."""
import json, os, subprocess, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = json.load(open(R + '/config.json')); U = C['assets_repo']
def get(p):
    f = f'{R}/cache/assets/{p}'; r = R + '/cache/repo'
    if os.path.exists(f): return f
    os.makedirs(os.path.dirname(f), exist_ok=True); t = f'{f}.{os.getpid()}'
    if os.path.exists(r) or subprocess.run(['curl', '-fsSL', '--retry', '3', '--connect-timeout', '15', '-o', t, f"https://raw.githubusercontent.com/{U}/{C['branch']}/" + urllib.parse.quote(p)]).returncode:
        if not os.path.exists(r): subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', C['branch'], '--filter=blob:none', '--no-checkout', f'https://github.com/{U}', r], check=True)
        open(t, 'wb').write(subprocess.run(['git', '-C', r, 'cat-file', 'blob', 'HEAD:' + p], capture_output=True, check=True).stdout)
    os.replace(t, f); return f
def many(P):   # all missing files in one go: much faster with git
    P = [p for p in dict.fromkeys(P) if not os.path.exists(f'{R}/cache/assets/{p}')]
    from concurrent.futures import ThreadPoolExecutor
    if P: get(P[0]); list(ThreadPoolExecutor(1 if os.path.exists(R + '/cache/repo') else 8).map(get, P[1:]))
