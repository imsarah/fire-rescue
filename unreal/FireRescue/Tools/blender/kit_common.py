"""Plain material slots for kit pieces: Unreal gives them the shared world-space surface material, so no baking is needed."""
from fr_bl import *
def slot(n,c=(.4,.4,.4),r=.8): return mat(n,lambda:(c,r,0.,None))
def ship(name,parts,pv=True,tris=None,**kw):
    o=join(parts,'SM_FR_'+name)
    if tris: dec(o,tris)
    tri(o); unwrap(o,.002) if len(o.data.polygons)<60000 else None
    if pv: preview([o],name,sm=12,**kw)
    export(o); return o
def flake(R,c,size,mat,curl,down=True):
    """A curled chip of paint or plaster, attached along one edge."""
    a=R.uniform(0,6.28); w=size*R.uniform(.6,1.4); l=size; k=curl*R.uniform(.6,1.5); j=R.uniform(-.25,.25,(9,2))
    def f(u,v):
        t=v*k; r=l/max(k,.05); x=r*np.sin(t); z=r*(1-np.cos(t)); ww=(u-.5)*w*(1+j[(v*8).astype(int),0]*v)*(1-.35*v); return c[0]+x*math.cos(a)-ww*math.sin(a),c[1]+x*math.sin(a)+ww*math.cos(a),c[2]+(-z if down else z)-.001
    return sheet(5,9,f,mat,.0009)

def ragged_rim(V,ax,nx,nz,keep,qf,lvl,win):
    """The grid only finds a broken-out hole roughly: slide its rim onto the true outline (qf==lvl), so no stair steps are left. V is changed in place; ax = the two in-plane axes."""
    u=np.zeros((nx,nz),bool); dl=np.zeros((nx,nz),bool)
    for a in (slice(None,-1),slice(1,None)):
        for b in (slice(None,-1),slice(1,None)): u[a,b]|=keep; dl[a,b]|=~keep
    fix=u&dl; ri=np.where(fix.ravel())[0]; p=V[ri][:,ax].copy(); p0=p.copy(); e_=1e-3
    for _ in range(8):
        f0=qf(p)-lvl; gx=(qf(p+[e_,0])-lvl-f0)/e_; gz=(qf(p+[0,e_])-lvl-f0)/e_; g2=np.maximum(gx*gx+gz*gz,.25); p-=np.clip(np.stack([gx,gz],-1)*(f0/g2)[:,None],-.004,.004)
    d_=p-p0; ln=np.linalg.norm(d_,axis=1,keepdims=True); d_*=np.minimum(1,.022/np.maximum(ln,1e-6)); G=np.zeros((nx,nz,2)); G.reshape(-1,2)[ri]=d_
    for _ in range(6): q_=np.pad(G,((1,1),(1,1),(0,0)),'edge'); G=np.where(fix[...,None],G,(q_[:-2,1:-1]+q_[2:,1:-1]+q_[1:-1,:-2]+q_[1:-1,2:])/4)
    G=np.where(fix[...,None],G,G*win[...,None]).reshape(-1,2); V[:,ax[0]]+=G[:,0]; V[:,ax[1]]+=G[:,1]
def drop_islands(bm):
    """Keep only the largest connected part."""
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); seen=set(); G=[]
    for v0 in bm.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); g=[]
        while st:
            v=st.pop(); g.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        G.append(g)
    G.sort(key=len); bmesh.ops.delete(bm,geom=[v for g in G[:-1] for v in g],context='VERTS')
