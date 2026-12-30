"""creature -> build/<name>.npz (mesh, weights) + textures"""
import sys, time, importlib, numpy as np, engine as E, mesh as M, xatlas
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
n=sys.argv[1]; Q=dict(gaunt=(.0065,30000),ripjaw=(.0075,30000),widow=(.0085,34000),gorgeworm=(.0085,32000),drowner=(.0085,34000))[n]; SZ=int(sys.argv[2]) if len(sys.argv)>2 else 2048
t0=time.time(); c=importlib.import_module(n).make(); P,V,T=M.body(c,*Q); V=E.snap(P,c.S,V.copy(),2,0); J,W=M.weights(c,P,V,T); N=E.normals(P,c.S,V,.008,0); print(n,'bones',len(c.B),'verts',len(V),'tris',len(T),'hard tris',sum(len(h[5]) for h in c.hard),'%.0fs'%(time.time()-t0),flush=True)
from scipy.sparse import coo_matrix, diags
i=np.r_[T[:,0],T[:,1],T[:,2]]; j=np.r_[T[:,1],T[:,2],T[:,0]]; Aj=coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(len(V),)*2).tocsr(); Aj.data[:]=1; Aj=diags(1/np.maximum(np.asarray(Aj.sum(1)).ravel(),1))@Aj; VS=V.copy()
for _ in range(7): VS=.4*VS+.6*(Aj@VS)
at=xatlas.Atlas(); at.add_mesh(VS.astype(np.float32),T.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=7.; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.resolution=SZ; po.padding=5; po.bilinear=True; at.generate(co,po); vm,F,uv=at[0]; F=F.astype(np.int64); print('charts',at.chart_count,'atlases',at.atlas_count,'use %.2f'%at.utilization,at.width,at.height,'%.0fs'%(time.time()-t0),flush=True)
uv=np.c_[uv[:,0],1-uv[:,1]] ; V2,N2,J2,W2=V[vm],N[vm],J[vm],W[vm]                            # uv here: v up
tr=V2[F]; e1=tr[:,1]-tr[:,0]; e2=tr[:,2]-tr[:,0]; u=uv[F]; d1=u[:,1]-u[:,0]; d2=u[:,2]-u[:,0]; det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; sg=np.sign(det); sg[sg==0]=1; tn=(e1*d2[:,1:2]-e2*d1[:,1:2])*sg[:,None]; TA=np.zeros_like(V2); SG=np.zeros(len(V2))
for k in range(3): np.add.at(TA,F[:,k],tn); np.add.at(SG,F[:,k],sg)
SG=np.where(SG<0,-1.,1.); TA-=N2*(TA*N2).sum(1,keepdims=True); l=np.linalg.norm(TA,axis=1,keepdims=True); bad=l[:,0]<1e-12; TA[bad]=np.cross(N2[bad],[.3,.5,.8]); TA/=np.linalg.norm(TA,axis=1,keepdims=True)+1e-12; print('mirrored',(SG<0).mean())
f=F.ravel(); A,B,C,G,K=E.raster(F,uv[f],V2[f],N2[f],TA[f],SG[f],SZ,SZ); print('covered %.2f'%(K>0).mean(),flush=True)
col,nm,orm,em=E.bake(P,c.S,c.pal,A,B,C,G,K); print('baked %.0fs'%(time.time()-t0),flush=True)
ix=distance_transform_edt(K==0,return_distances=False,return_indices=True); col,nm,orm,em=(x[tuple(ix)] for x in (col,nm,orm,em))
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055); im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); b=f'build/{n}'
im(srgb(np.clip(col,0,1))).save(b+'_col.jpg',quality=88,subsampling=0); im(nm*.5+.5).save(b+'_nor.jpg',quality=88,subsampling=0); im(orm).resize((SZ//2,)*2,Image.LANCZOS).save(b+'_orm.jpg',quality=84)
g=np.array(c.pal[8]); im(srgb(em[...,None]*g)).resize((SZ//2,)*2,Image.LANCZOS).save(b+'_emi.jpg',quality=84)
np.savez(b+'.npz',V=V2,N=N2,TA=TA,SG=SG,J=J2,W=W2,F=F,uv=uv,glow=float(em.max())); print(n,'done %.0fs'%(time.time()-t0),flush=True)
