"""dragon_data.py <1|2> : everything Blender needs for one big dragon (shape, skeleton, skin weights, poses)  -> ../build/blend/d<n>.npz"""
import os, sys, numpy as np
n=sys.argv[1]; os.environ['DRAGON']=n; H='/home/user/blender-on-claude-computer/dragons/'; sys.path.insert(0,H+'scripts')
import drig, dp, poses
D=drig.Dragon(f'{H}build/d{n}.npz'); d=D.d; D.fk({}); mem,bon=D.wings(); NS,NT,NB,MB=drig.NS,drig.NTT,drig.NB,drig.MB
names=list(D.B); par=[int(p) for p in D.par]; head=[np.array(j,float) for j in D.J]; tail=[None]*len(names)
FC=mem.reshape(2,5,NS,NT,3)                                                # wing skin: side, panel, along the finger, across
FN=[]                                                                      # three bones for each of the four wing fingers
for s,c in enumerate('LR'):
    for f in range(4):
        C=FC[s,f,:,0]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; L/=L[-1]; at=lambda q: np.array([np.interp(q,L,C[:,k]) for k in range(3)]); p=names.index(f'w{c}h')
        for k,(a,b) in enumerate(((0,.36),(.36,.69),(.69,1.))): names.append(f'finger{c}{f+1}_{k+1}'); par.append(p if k==0 else len(names)-2); head.append(at(a)); tail.append(at(b))
nb=len(names); I={b:i for i,b in enumerate(names)}
NEXT={**{f'n{i}':f'n{i+1}' for i in range(1,7)},'n7':'head','pelvis':'sp1','sp1':'sp2','sp2':'chest','chest':'n1',**{f't{i}':f't{i+1}' for i in range(1,13)}}
for k in ('fL','fR','hL','hR'): NEXT.update({k+'u':k+'l',k+'l':k+'m',k+'m':k+'t'})
for c in 'LR': NEXT.update({f'w{c}u':f'w{c}l',f'w{c}l':f'w{c}h'})
V=d['skin_V']; ix=d['skin_ix']; w=d['skin_w']
for i,b in enumerate(D.B):
    nx=NEXT.get(b)
    if nx in I and np.linalg.norm(head[I[nx]]-head[i])>.03: tail[i]=head[I[nx]].copy(); continue
    own=(w*(ix==i)).sum(1)>.5; q=V[own] if own.sum()>20 else None
    if q is None: tail[i]=head[i]+(head[i]-head[par[i]] if par[i]>=0 else np.array([0,0,.3]))*.6; continue
    r=np.linalg.norm(q-head[i],axis=1); tail[i]=q[r>=np.quantile(r,.9)].mean(0)
# --- skin weights of the wings, so that they follow the new finger bones
def seg(q):                                                               # soft hand-over between the three bones of a finger
    a=np.clip((q-.36)/.10+.5,0,1); b=np.clip((q-.69)/.10+.5,0,1); a=a*a*(3-2*a); b=b*b*(3-2*b); return np.stack([1-a,a*(1-b),a*b],-1)
WM=np.zeros((2,5,NS,NT,nb),np.float32); q=np.linspace(0,1,NS); t=np.linspace(0,1,NT)[None,:,None]
def near(P,chain,p=6):                                                     # weight by distance to a few bones
    o=np.zeros((len(P),nb),np.float32)
    for b in chain: i=I[b]; a,e=head[i],tail[i]; u=np.clip(((P-a)@(e-a))/((e-a)@(e-a)),0,1); o[:,i]=1/(np.linalg.norm(P-a-u[:,None]*(e-a),axis=1)+.05)**p
    return o/o.sum(1,keepdims=True)
for s,c in enumerate('LR'):
    F=[]
    for f in range(4): o=np.zeros((NS,nb),np.float32); o[:,I[f'finger{c}{f+1}_1']:I[f'finger{c}{f+1}_1']+3]=seg(q); F.append(o)
    B=near(FC[s,3,:,-1],[f'w{c}u',f'w{c}l','chest','sp1','sp2','pelvis']); A4=near(FC[s,4,:,0],[f'w{c}u',f'w{c}l']); B4=near(FC[s,4,:,-1],[f'w{c}u',f'w{c}l','chest'])
    for p in range(5): a=F[p] if p<4 else A4; b=(F[p+1] if p<3 else B) if p<4 else B4; WM[s,p]=a[:,None]*(1-t)+b[:,None]*t
WM=WM.reshape(-1,nb); wb=np.zeros((2,4,NB,MB,nb),np.float32); sq=seg(np.linspace(0,1,NB))
for s,c in enumerate('LR'):
    for f in range(4): k=I[f'finger{c}{f+1}_1']; wb[s,f,:,:,k:k+3]=sq[:,None]
wb=wb.reshape(-1,nb)
def top(W,k=5): o=np.argsort(-W,1)[:,:k]; v=np.take_along_axis(W,o,1); return o.astype(np.int32),(v/v.sum(1,keepdims=True)).astype(np.float32)
O=dict(var=D.var,names=names,par=par,head=np.array(head),tail=np.array(tail),SPINE=dp.SPINE,mV=mem,mF=D.mF,mUV=D.mUV,bV=bon,bF=D.bF,bS=D.bS,eye_c=d['eye_c'],eye_f=d['eye_f'],eye_u=d['eye_u'],eye_r=d['eye_r'])
O['mem_ix'],O['mem_w']=top(WM); O['bone_ix'],O['bone_w']=top(wb)
for k in d:
    if k.split('_')[0] in ('skin','horn','tooth','claw','tongue'): O[k]=d[k]
# --- poses: one 4x4 per bone, and the true shape of each pose to compare with
O['poses']=np.array(['stand','threat','rear','prowl'])
for ps in O['poses']:
    P,kw=poses.get(ps,D); D.fk(P,**kw.pop('fk',{})); kw.pop('heat',0); M=np.array(D.M); kw['spread']=(1,1); m=D.mesh(**kw); M=np.concatenate([M,[M[D.I['wLh']]]*12,[M[D.I['wRh']]]*12]); O[f'M_{ps}']=M
    for k in ('skin','mem','bone'): O[f'true_{ps}_{k}']=m[k][::37]
os.makedirs(f'{H}build/blend',exist_ok=True); np.savez(f'{H}build/blend/d{n}.npz',**O); print(n,'bones',nb,'length of bones',np.round(np.linalg.norm(O['tail']-O['head'],axis=1).min(),3),'eye',float(d['eye_r']))
