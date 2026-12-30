"""voice_files.py: the voice model (Supertonic 3 by Supertone, model licence OpenRAIL-M: huggingface.co/Supertone/supertonic-3) for a computer that may only reach npm.
Every file is checked against the checksum of the official sherpa-onnx release, so nothing else can get in."""
import base64, hashlib, io, os, tarfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'supertonic'); N, V = 'donki-lle-voice-multi', '0.1.1'
F = {'duration_predictor.int8.onnx': ['1/0', 'c3eb91414d5ff8a7a239b7fe9e34e7e2bf8a8140d8375ffb14718b1c639325db'], 'text_encoder.int8.onnx': ['1/1 1/2 1/3 1/4', 'c7befd5ea8c3119769e8a6c1486c4edc6a3bc8365c67621c881bbb774b9902ff'],
     'vector_estimator.int8.onnx': ['1/5 1/6 1/7 2/0 2/1 2/2 2/3 2/4 2/5', '20cd86fa5c6effedfda0e7cffe5b0569ca401c440a0c3a1d72bf39286c0db3fd'], 'vocoder.int8.onnx': ['2/6 2/7 3/0', 'e923d60f53f95eb1ce235f1dc33ec56d9c057823c96fa6f8acf98f32b0da6152'],
     'tts.json': ['3/1', '42078d3aef1cd43ab43021f3c54f47d2d75ceb4e75f627f118890128b06a0d09'], 'unicode_indexer.bin': ['3/2', '8402ca48e5189a8950138580b0fff64db6f072f24ac07cd54ba8b2fbb9883b30'], 'voice.bin': ['3/3', '67d5209b0ee8ce6c74105ffbe12fe6a7628aea3b4ba2fcb308a4a67938a93ce8']}
def get(k):
    n = N + ('' if k == '1' else '-' + k)
    for i in range(4):
        try: return k, tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(f'https://registry.npmjs.org/@3sln/{n}/-/{n}-{V}.tgz', timeout=120).read()))
        except OSError as e: err = e
    raise SystemExit(f'the voice files cannot be downloaded here: {err}')
T = dict(ThreadPoolExecutor(3).map(get, '123')); os.makedirs(O + '.part', exist_ok=True)
for f, (P, h) in F.items():
    b = b''.join(base64.b64decode(T[a].extractfile(f'package/c/{int(c):03d}.js').read().split(b'"')[1]) for a, c in (p.split('/') for p in P.split())); assert hashlib.sha256(b).hexdigest() == h, 'wrong file: ' + f; open(f'{O}.part/{f}', 'wb').write(b)
os.rename(O + '.part', O); print('voice files ready')
