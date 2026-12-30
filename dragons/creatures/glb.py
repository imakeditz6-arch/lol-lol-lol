"""build/<name>.npz + textures + moves -> out/<name>.glb, and out/<name>.json with drag points for the page"""
import sys, io, json, struct, importlib, numpy as np, mesh as M, anim
from PIL import Image
n=sys.argv[1]; c=importlib.import_module(n).make(); d=np.load(f'build/{n}.npz'); nb=len(c.B)
TITLE=dict(gaunt='The Gaunt',ripjaw='Ripjaw',widow='Bonewidow',gorgeworm='Gorgeworm',drowner='The Drowner')
C=lambda v:np.stack([v[...,0],v[...,2],-v[...,1]],-1)                                        # z-up -> y-up
CQ=lambda q:np.stack([q[...,0],q[...,2],-q[...,1],q[...,3]],-1)
buf=bytearray(); views=[]; acc=[]
def view(b,target=None):
    while len(buf)%4: buf.append(0)
    v=dict(buffer=0,byteOffset=len(buf),byteLength=len(b)); 
    if target: v['target']=target
    buf.extend(b); views.append(v); return len(views)-1
def ac(a,ty,comp,target=None,norm=False,mm=False):
    a=np.ascontiguousarray(a); r=dict(bufferView=view(a.tobytes(),target),componentType=comp,count=len(a),type=ty)
    if norm: r['normalized']=True
    if mm: a2=a.reshape(len(a),-1); r['min']=[float(x) for x in a2.min(0)]; r['max']=[float(x) for x in a2.max(0)]
    acc.append(r); return len(acc)-1
F32=np.float32; AB,EB=34962,34963
def idx(F): m=F.max(); a=F.ravel().astype(np.uint16 if m<65535 else np.uint32); return ac(a,'SCALAR',5123 if m<65535 else 5125,EB)
def skin(J,W): w=np.round(W*255).astype(int); w[:,0]+=255-w.sum(1); return dict(JOINTS_0=ac(J.astype(np.uint8),'VEC4',5121,AB),WEIGHTS_0=ac(w.astype(np.uint8),'VEC4',5121,AB,True))
def uvf(u): return np.c_[u[:,0],1-u[:,1]].astype(F32)
prims=[]; V=C(d['V']).astype(F32); N=C(d['N']); N/=np.linalg.norm(N,axis=1,keepdims=True); T=np.c_[C(d['TA']),d['SG']]; T[:,:3]/=np.linalg.norm(T[:,:3],axis=1,keepdims=True)
prims.append(dict(attributes=dict(POSITION=ac(V,'VEC3',5126,AB,mm=True),NORMAL=ac(N.astype(F32),'VEC3',5126,AB),TANGENT=ac(T.astype(F32),'VEC4',5126,AB),TEXCOORD_0=ac(uvf(d['uv']),'VEC2',5126,AB),**skin(d['J'],d['W'])),indices=idx(d['F']),material=0))
def hard(sel,mat,color):
    vs,ns,us,fs,js,cs=[],[],[],[],[],[]; k=0
    for (m,b,v,nn,uv,f) in c.hard:
        if (m in('eye','dead'))!=sel: continue
        vs.append(v); ns.append(nn); us.append(uv); fs.append(f+k); k+=len(v); j=np.zeros((len(v),4),int); j[:,0]=b; js.append(j)
        if color: cs.append(M.hardcol(m,uv,c.pal[8]))
    if not vs: return
    V,N,U,F,J=map(np.concatenate,(vs,ns,us,fs,js)); W=np.zeros((len(V),4)); W[:,0]=1; at=dict(POSITION=ac(C(V).astype(F32),'VEC3',5126,AB,mm=True),NORMAL=ac(C(N).astype(F32),'VEC3',5126,AB),TEXCOORD_0=ac(uvf(U),'VEC2',5126,AB),**skin(J,W))
    if color: q=np.c_[np.concatenate(cs),np.ones(len(V))]; at['COLOR_0']=ac((np.clip(q,0,1)*65535).astype(np.uint16),'VEC4',5123,AB,True)
    prims.append(dict(attributes=at,indices=idx(F),material=mat))
hard(False,1,True); hard(True,2,False)
# eye picture: centre of the eye at the top row
kind=[h[0] for h in c.hard if h[0] in('eye','dead')][0]; r=(np.arange(128)+.5)/128; ey=M.hardcol(kind,np.c_[r*0,1-r],c.pal[8]); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055); pic=Image.fromarray((np.clip(srgb(ey),0,1)[:,None].repeat(8,1)*255).astype(np.uint8)); b=io.BytesIO(); pic.save(b,'PNG')
imgs=[(open(f'build/{n}_{k}.jpg','rb').read(),'image/jpeg') for k in('col','orm','nor','emi')]+[(b.getvalue(),'image/png')]; glow=float(d['glow'])>.05
mats=[dict(name='Skin',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=2),occlusionTexture=dict(index=1,strength=.9),**(dict(emissiveTexture=dict(index=3),emissiveFactor=[1,1,1],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=3.))) if glow else {})),
 dict(name='Bone and claw',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.34),doubleSided=True),
 dict(name='Eyes',pbrMetallicRoughness=dict(baseColorTexture=dict(index=4),metallicFactor=0,roughnessFactor=.12),**(dict(emissiveTexture=dict(index=4),emissiveFactor=[1,1,1],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=4.))) if kind=='eye' else dict(emissiveTexture=dict(index=4),emissiveFactor=[.12,.12,.12])))]
iv=[view(b_) for b_,_ in imgs]
rest=C(np.array([b_[2] for b_ in c.B])); par=[b_[1] for b_ in c.B]; nodes=[dict(name=c.B[k][0],translation=[float(x) for x in rest[k]-(rest[par[k]] if par[k]>=0 else 0)]) for k in range(nb)]
for k,p in enumerate(par):
    if p>=0: nodes[p].setdefault('children',[]).append(k)
nodes+= [dict(name=n+'_body',mesh=0,skin=0),dict(name=TITLE[n],children=[0,nb])]
ib=np.tile(np.eye(4,dtype=F32),(nb,1,1)); ib[:,:3,3]=-rest; IB=ac(ib.transpose(0,2,1).reshape(nb,16),'MAT4',5126)
an=[]
for clip in anim.CLIPS[n]:
    t,q,m=anim.sample(c,clip); q=CQ(q); m=C(m); ti=ac(t.astype(F32),'SCALAR',5126,mm=True); S=[];CH=[]
    for k in range(nb):
        for path,arr,ty,idle in (('rotation',q[:,k],'VEC4',np.abs(np.abs(q[:,k,3])-1).max()<1e-7),('translation',m[:,k],'VEC3',k and np.abs(m[:,k]-m[0,k]).max()<1e-6 and np.abs(m[0,k]-np.array(nodes[k]['translation'])).max()<1e-6)):
            if idle or (path=='translation' and np.abs(m[:,k]-np.array(nodes[k]['translation'])).max()<1e-6): continue
            S.append(dict(input=ti,output=ac(arr.astype(F32),ty,5126),interpolation='LINEAR')); CH.append(dict(sampler=len(S)-1,target=dict(node=k,path=path)))
    an.append(dict(name=clip,samplers=S,channels=CH))
J=dict(asset=dict(version='2.0',generator='creature kit'),extensionsUsed=['KHR_materials_emissive_strength'],scene=0,scenes=[dict(name=TITLE[n],nodes=[nb+1])],nodes=nodes,meshes=[dict(name=n,primitives=prims)],skins=[dict(joints=list(range(nb)),inverseBindMatrices=IB,skeleton=0)],materials=mats,textures=[dict(source=i,sampler=0) for i in range(5)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=[dict(bufferView=iv[i],mimeType=imgs[i][1]) for i in range(5)],animations=an,accessors=acc,bufferViews=views)
while len(buf)%4: buf.append(0)
J['buffers']=[dict(byteLength=len(buf))]; js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); open(f'out/{n}.glb','wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+8+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
# drag points: where the far end of every bone is
P=c.prims(); tips={}
for k in range(nb):
    kid=[j for j in range(nb) if par[j]==k]; pts=[]
    for r_ in P[(P[:,24]==k)&(P[:,1]>0)]: pts+= [r_[8:11],r_[12:15]] if r_[0]==0 else [r_[8:11]]
    for h in c.hard:
        if h[1]==k: pts.append(h[2][-1])
    p=c.B[k][2]; 
    if pts: pts=np.array(pts); D=np.linalg.norm(pts-p,axis=1); far=pts[D>=np.quantile(D,.8)].mean(0)
    else: far=p+[0,0,.1]
    tips[c.B[k][0]]=[round(float(x),3) for x in C(np.array(c.B[kid[0]][2] if len(kid)==1 else far)-p)]
eyes=[(h[1],C(h[2].mean(0)+(h[2][0]-h[2].mean(0))*1.9)-rest[h[1]],float(np.ptp(h[2][:,0]))/2) for h in c.hard if h[0]=='eye']; json.dump(dict(tips=tips,eyes=[[c.B[a][0],[round(float(x),4) for x in b_],round(r_,4)] for a,b_,r_ in eyes],glow=[float(x) for x in c.pal[8]],box=[[float(x) for x in V.min(0)],[float(x) for x in V.max(0)]]),open(f'out/{n}.json','w'))
print(n,'%.2f MB'%((len(buf)+len(js))/1e6),'tris',sum(acc[p['indices']]['count'] for p in prims)//3,'bones',nb,'moves',[a['name'] for a in an],'glow',glow)
