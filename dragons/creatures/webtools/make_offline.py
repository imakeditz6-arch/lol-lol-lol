"""Builds monster_studio_offline.html: the whole studio in one file that needs no internet.
Run "npm install" in this folder first, then: python3 make_offline.py"""
import base64,glob,json,os,re,subprocess
W=os.path.dirname(os.path.abspath(__file__))+'/'; C=os.path.dirname(W[:-1])+'/'; P=C+'page/'; OUT=os.path.dirname(C[:-1])+'/monster_studio_offline.html'
NAMES=('gaunt','ripjaw','widow','gorgeworm','drowner'); b64=lambda f:base64.b64encode(open(f,'rb').read()).decode()
subprocess.run([W+'node_modules/.bin/esbuild',P+'app.js','--bundle','--format=iife','--minify-whitespace','--alias:three/addons=three/examples/jsm','--target=es2021','--outfile='+C+'build/offline.js','--log-level=warning'],check=True,cwd=W,env={**os.environ,'NODE_PATH':W+'node_modules'})
js=open(C+'build/offline.js').read(); h=open(P+'index.html').read(); css=open(W+'fonts/f.css').read()
css='\n'.join(re.findall(r'/\* latin \*/\s*(@font-face \{.*?\})',css,re.S)); css=re.sub(r'https://[^)]*/([^/)]+\.woff2)',lambda m:'data:font/woff2;base64,'+b64(W+'fonts/'+m[1]),css)
h=re.sub(r'<link rel="stylesheet"[^>]*>',lambda m:'<style>'+css+'</style>',h); h=re.sub(r'<script type="importmap">.*?</script>\n?','',h,flags=re.S); h=h.replace('<claude-share></claude-share>',''); h=re.sub(r'<meta name="claude:search"[^>]*>\n?','',h)
F={f'creatures/{n}.json':b64(P+f'creatures/{n}.json') for n in NAMES}; F.update({'snd/'+os.path.basename(f):b64(f) for f in sorted(glob.glob(P+'snd/*.mp3'))}); I={n:'data:image/jpeg;base64,'+b64(P+f'img/{n}.jpg') for n in NAMES}
models=''.join(f'<script type="text/plain" id="model-{n}">{b64(C+"out/"+n+".glb")}</script>\n' for n in NAMES)
shim='const F='+json.dumps(F)+',I='+json.dumps(I)+""",un=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};window.fetch=async u=>{const m=/creatures\\/(\\w+)-model/.exec(u);return new Response(m?JSON.stringify([{model:document.getElementById('model-'+m[1]).textContent}]):un(F[u]))};"""
a='img/${k}.jpg'; assert js.count(a)==1; js=js.replace(a,'${I[k]}').replace('</script','<\\/script'); t='<script type="module" src="app.js"></script>'; assert h.count(t)==1
h=h.replace(t,models+'<script>'+shim+'</script><script>'+js+'</script>'); open(OUT,'w').write(h); print('%.1f MB'%(os.path.getsize(OUT)/1e6),OUT)
