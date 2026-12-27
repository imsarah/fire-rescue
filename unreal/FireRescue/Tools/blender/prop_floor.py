"""Vinyl tile floor, 10 x 8 tiles of 30.5 cm: every tile sits a little differently, corners curl, some are cracked or gone. Pivot at a tile corner, top at z=0. Matches the tile grid in M_FR_Surface."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MF,MS=slot('Floor',(.13,.11,.08)),slot('Screed',(.10,.09,.075)); R=np.random.default_rng(6); N=Noise(6); T=.305; L=[]; n=8; V=[];F=[]
gone={(2,1),(2,2),(7,6)}
for i in range(10):
    for j in range(8):
        if (i,j) in gone: continue
        g=.0004; u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n),indexing='ij'); x=i*T+g+u*(T-2*g); y=j*T+g+v*(T-2*g); z=-.0003+R.normal(0,.00025)+(u-.5)*R.normal(0,.0006)+(v-.5)*R.normal(0,.0006)
        for cu in (0,1):
            for cv in (0,1):
                near=any((i+(1 if cu else -1),j) in gone or (i,j+(1 if cv else -1)) in gone for _ in [0]); a=(.010 if near else .0045)*max(0,R.random()-(.25 if near else .74))/.5; z=z+a*np.exp(-((u-cu)**2+(v-cv)**2)/.05)
        b=len(V); V+=np.stack([x,y,z],-1).reshape(-1,3).tolist(); q=lambda a,c:b+a*n+c; F+=[(q(a,c),q(a+1,c),q(a+1,c+1),q(a,c+1)) for a in range(n-1) for c in range(n-1)]
        ed=[q(a,0) for a in range(n)]+[q(n-1,c) for c in range(1,n)]+[q(a,n-1) for a in range(n-2,-1,-1)]+[q(0,c) for c in range(n-2,0,-1)]; e0=len(V); V+=[[V[k][0],V[k][1],-.0045] for k in ed]; m=len(ed); F+=[(ed[(k+1)%m],ed[k],e0+k,e0+(k+1)%m) for k in range(m)]
o=obj('tiles',V,F,MF)
s=sheet(80,64,lambda u,v:(u*10*T,v*8*T,-.0034+(N(np.stack([u*3,v*2.4,u*0],-1),9,3)-.5)*.0012),MS)
if s.data.polygons[0].normal.z<0: s.data.flip_normals()
ship('Floor',[o,s],views=((30,18),(200,35),(90,70)),res=360); done('Floor')
