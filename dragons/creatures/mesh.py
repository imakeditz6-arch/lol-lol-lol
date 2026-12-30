"""creature -> mesh, weights, preview render"""
import sys, time, math, numpy as np, engine as E
def surface_nets(g,o,h):
    s=g<0; act=np.zeros(tuple(n-1 for n in g.shape),np.uint8)
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): act+=s[a:g.shape[0]-1+a,b:g.shape[1]-1+b,c:g.shape[2]-1+c]
    I=np.argwhere((act>0)&(act<8)); idx=np.full(act.shape,-1,np.int64); idx[tuple(I.T)]=np.arange(len(I)); acc=np.zeros((len(I),3)); cnt=np.zeros(len(I))
    for ax in range(3):
        u,v=[a for a in range(3) if a!=ax]
        for p in (0,1):
            for q in (0,1):
                A=I.copy(); A[:,u]+=p; A[:,v]+=q; B=A.copy(); B[:,ax]+=1; ga=g[tuple(A.T)]; gb=g[tuple(B.T)]; m=(ga<0)!=(gb<0); t=ga[m]/(ga[m]-gb[m]); pos=A[m].astype(float); pos[:,ax]+=t; acc[m]+=pos; cnt[m]+=1
    V=acc/cnt[:,None]*h+o; faces=[]
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3; lo=[slice(None)]*3; hi=[slice(None)]*3; lo[ax]=slice(0,-1); hi[ax]=slice(1,None); a,b=s[tuple(lo)],s[tuple(hi)]; Q=np.argwhere(a!=b); Q=Q[(Q[:,u]>0)&(Q[:,v]>0)&(Q[:,u]<g.shape[u]-1)&(Q[:,v]<g.shape[v]-1)]; flip=a[tuple(Q.T)]; c=[]
        for du,dv in ((-1,-1),(0,-1),(0,0),(-1,0)): C=Q.copy(); C[:,u]+=du; C[:,v]+=dv; c.append(idx[tuple(C.T)])
        f=np.stack(c,1); f[~flip]=f[~flip][:,::-1]; faces.append(f)
    return V,np.vstack(faces)
def body(c,h,tris=None):
    """voxel surface, small loose bits removed, simplified"""
    P=c.prims(); pos=P[P[:,1]>0]; lo=(pos[:,4:7]-pos[:,7:8]).min(0)-.06; hi=(pos[:,4:7]+pos[:,7:8]).max(0)+.06; n=np.ceil((hi-lo)/h).astype(int)+1
    g=E.grid(P,c.S,lo,h,*n); V,F=surface_nets(g,lo,h); T=np.vstack([F[:,:3],F[:,[0,2,3]]])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(V),)*2),False); cn=np.bincount(l); keep=cn[l]>=max(60,cn.max()*.004); T=T[keep[T[:,0]]]; u,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3); V=V[u]
    if tris and len(T)>tris:
        import fast_simplification as fs; V,T=fs.simplify(V.astype(np.float32),T.astype(np.int32),target_reduction=1-tris/len(T),agg=3); V=V.astype(float); u,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3); V=V[u]
    tr=V[T]; N=E.normals(P,c.S,V.copy(),.01,0)
    if (np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])*N[T].sum(1)).sum()<0: T=T[:,::-1]
    return P,V,T
def weights(c,P,V,T,soft=.055,it=6):
    nb=len(c.B); D=E.bonedist(P,V,nb); D[:,[i for i in range(nb) if not (P[P[:,1]>0][:,24]==i).any()]]=9; par=[b[1] for b in c.B]; near=np.zeros((nb,nb),bool)
    for i in range(nb):
        near[i,i]=True
        if par[i]>=0:
            near[i,par[i]]=near[par[i],i]=True; g=par[par[i]]
            if g>=0: near[i,g]=near[g,i]=True
    m=D.argmin(1); d=D-D.min(1)[:,None]; W=np.clip(1-d/soft,0,1)**2*near[m]
    from scipy.sparse import coo_matrix, diags; i=np.r_[T[:,0],T[:,1],T[:,2]]; j=np.r_[T[:,1],T[:,2],T[:,0]]; A=coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(len(V),)*2).tocsr(); A.data[:]=1; A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(it): W=.5*W+.5*(A@W)
    o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w[w<.02]=0; w/=w.sum(1,keepdims=True); return o,w
HARD=dict(bone=((.10,.055,.028),(.62,.50,.33)),claw=((.012,.010,.010),(.09,.075,.065)),tooth=((.16,.075,.035),(.80,.70,.50)),glass=((.10,.14,.15),(.62,.78,.78)),eye=None,dead=None)
def hardcol(mat,uv,eye):
    if mat=='dead': r=1-uv[:,1:2]; v=np.clip((r-.22)/.25,0,1); f=np.clip((r-.10)/.10,0,1); return (np.array([.30,.35,.33])*(1-f)+f*np.array([.62,.68,.62]))*(1-v)+v*np.array([.16,.05,.05])
    if mat=='eye': r=1-uv[:,1:2]; e=np.array(eye); hot=np.clip((.20-r)/.09,0,1); ring=np.clip((.40-r)/.20,0,1)**1.5; return np.array([.006,.004,.004])+ring*e*.30+hot*(e*.75+.06)
    a,b=map(np.array,HARD[mat]); t=np.clip(uv[:,1:2]*1.25,0,1)**.7; return a*(1-t)+b*t
def preview(c,out,views=((25,8),(-60,8)),h=.02,w=620,H=820,spp=20,zoom=1.,head=None):
    import bpy; t0=time.time(); P,V,T=body(c,h); V=E.snap(P,c.S,V.copy(),2,1); print(c.name,'verts',len(V),'%.1fs'%(time.time()-t0),flush=True)
    N=E.normals(P,c.S,V,.004,1); col=np.zeros((len(V),4)); ro=np.zeros(len(V)); o=np.zeros(9)
    @E.njit(parallel=True)
    def pv(P,S,pal,V,N,col,ro):
        for n in E.prange(len(V)):
            t=np.zeros(9); x,y,z=V[n]; E.full(P,S,x,y,z,t,1); ao=0.; tot=0.; w=1.
            for q in (.03,.07,.15,.30): ao+=w*min(max(E.full(P,S,x+N[n,0]*q,y+N[n,1]*q,z+N[n,2]*q,np.zeros(9),0)/q,0.),1.); tot+=w; w*=.8
            r=E.paint(S,pal,x,y,z,t,ao/tot,0.,N[n,2]); col[n,0]=r[0]; col[n,1]=r[1]; col[n,2]=r[2]; col[n,3]=r[4]; ro[n]=r[3]
    pv(P,c.S,c.pal,V,N,col,ro); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    def mat(n,eye=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; t.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; b.inputs['Specular IOR Level'].default_value=.6
        t.links.new(a.outputs[0],b.inputs['Emission Color']); 
        if eye: b.inputs['Emission Strength'].default_value=eye
        else: q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=2.2; t.links.new(a.outputs['Alpha'],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Emission Strength'])
        return m
    def add(V,T,C,m):
        me=bpy.data.meshes.new('m'); me.from_pydata(V.tolist(),[],T.tolist()); me.shade_smooth(); a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.astype(np.float32).ravel()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('m',me))
    add(V,T,col,mat('skin')); hm=mat('hard'); em=mat('eye',6)
    for (k,b,v,n,uv,f) in c.hard: add(v,f,np.c_[hardcol(k,uv,c.pal[8]),np.zeros(len(v))],em if k=='eye' else hm)
    me=bpy.data.meshes.new('g'); me.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)]); gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.05,.05,.055,1); me.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g',me))
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.15,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.9
    from mathutils import Vector
    lo,hi=V.min(0),V.max(0); ce=(lo+hi)/2; R=np.linalg.norm(hi-lo)/2
    if head is not None: ce=np.array(head[0],float); R=head[1]
    def lamp(d,e,s,cl): l=bpy.data.lights.new('l','AREA'); l.energy=e*(R/1.5)**2; l.size=s*R; l.color=cl; ob=bpy.data.objects.new('l',l); ob.location=Vector(ce+np.array(d)*R*2.2); ob.rotation_euler=(Vector(ce)-ob.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(ob)
    lamp((.7,-.9,.9),420,.9,(1,.93,.84)); lamp((-1,.5,.8),520,.6,(.65,.8,1)); lamp((-.8,-.9,.1),70,1.2,(1,.8,.7))
    ca=bpy.data.cameras.new('c'); ca.lens=70; co=bpy.data.objects.new('c',ca); sc.collection.objects.link(co); sc.camera=co; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; r.resolution_x=w; r.resolution_y=H; sc.view_settings.view_transform='AgX'; r.image_settings.file_format='PNG'
    from PIL import Image; ims=[]
    for i,(a,e) in enumerate(views):
        a,e=math.radians(a),math.radians(e); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); co.location=Vector(ce+d*R*3.35*max(1,H/w*.78)/zoom); co.rotation_euler=(Vector(ce)-co.location).to_track_quat('-Z','Y').to_euler(); r.filepath=f'{out}_{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(r.filepath).convert('RGB'))
    S=Image.new('RGB',(w*len(ims),H)); [S.paste(m,(i*w,0)) for i,m in enumerate(ims)]; S.save(f'{out}.png'); print('%.1fs'%(time.time()-t0))
