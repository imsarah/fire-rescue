"""Plaster ceiling panel 2 x 2 m: sagging, cracked, with peeling paint hanging down. SM_FR_CeilingBurnt has a patch fallen away to the lath and joists. Faces down, pivot at a corner, z=0 is the ceiling."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MC,MP,MJ,MR=slot('Ceiling',(.4,.38,.35)),slot('Paint',(.35,.33,.28)),slot('Char',(.03,.025,.02)),slot('Plaster',(.4,.38,.34))
def panel(name,burnt,seed,nf):
    N=Noise(seed); R=np.random.default_rng(seed); n=161; x,y=np.meshgrid(np.linspace(0,2,n),np.linspace(0,2,n),indexing='ij'); P=np.stack([x,y,x*0],-1); w=np.minimum(np.minimum(sst(0,.15,x),sst(2,1.85,x)),np.minimum(sst(0,.15,y),sst(2,1.85,y)))
    z=-((N(P,1.1,3)-.42)*.030+(N(P+4,7,3)-.5)*.004)*w; cr=np.exp(-((N(P+17,.9,4)-.5)/.004)**2)*w; z=z+cr*.005; c=N(P+8,2.6,4); ls=sst(.62,.626,c)*w; z+=ls*.004
    V=np.stack([x,y,z],-1).reshape(-1,3); keep=np.ones((n-1,n-1),bool); L=[]
    if burnt:
        q=((x-1.05)/.72)**2+((y-1.0)/.62)**2+(N(P+5,3.,4)-.5)*1.8; m=q<.7; keep=~(m[:-1,:-1]|m[1:,1:]|m[1:,:-1]|m[:-1,1:]); ragged_rim(V,[0,1],n,n,keep,lambda p:((p[:,0]-1.05)/.72)**2+((p[:,1]-1.0)/.62)**2+(N(np.stack([p[:,0],p[:,1],p[:,0]*0],-1)+5,3.,4)-.5)*1.8+(N(np.stack([p[:,0],p[:,1],p[:,0]*0],-1)+17,26,3)-.5)*.16,.7,w); V[:,2]-=np.where((q<1.05).ravel(),(1.05-q.ravel())*.05,0)
    F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1) if keep[i,j]]; o=obj('c',V,F,MC)
    if burnt:
        bm=bmesh.new(); bm.from_mesh(o.data); drop_islands(bm); bm.to_mesh(o.data); bm.free(); o.data.materials.append(MR); mod(o,'SOLIDIFY',thickness=.022,offset=-1,material_offset_rim=1)
        for k in range(36):
            yy=.12+k*.05+R.normal(0,.006); a,b=.2,1.9
            if R.random()<.55: (a,b)=(a,R.uniform(.5,1.2)) if R.random()<.5 else (R.uniform(.9,1.5),b)
            l=box(((a+b)/2,yy,.030),(b-a,.034,.007),MJ,.0015,euler(R.normal(0,5),R.normal(0,1.3),R.normal(0,1.1)),1,cuts=16); warp(l,k,6,(.003,.007,.010)); L.append(l)
        for xx in (.3,.72,1.14,1.56): s=box((xx,1,.13),(.05,1.96,.19),MJ,.006,None,1,cuts=60); warp(s,int(xx*90),13,.008,3); L.append(s)
        L.append(box((1,1,.235),(1.98,1.98,.006),MJ,0))
        for k in range(7): x0,y0=R.uniform(.5,1.6),R.uniform(.5,1.5); h=R.uniform(.12,.34); l=box((x0,y0,-h/2+.02),(.033,.007,h),MJ,.0015,euler(R.normal(0,16),R.normal(0,16),R.uniform(0,180)),1,cuts=8); warp(l,k+70,9,.004); L.append(l)
    for _ in range(nf):
        a,b=R.uniform(.12,1.88,2); i,j=int(a/2*(n-1)),int(b/2*(n-1))
        if burnt and not keep[min(i,n-2),min(j,n-2)]: continue
        L.append(flake(R,(a,b,V[i*n+j][2]),R.exponential(.028)+.016,MP,R.uniform(.7,2.4)))
    ship(name,[o]+L,tris=30000 if burnt else 15000,views=((30,-22),(200,-30),(90,-75)),res=360)
panel('Ceiling',False,2,70); panel('CeilingBurnt',True,14,60); done('Ceiling')
