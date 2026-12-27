"""Survivor made with MakeHuman (MPFB2 add-on, CC0 output): ordinary adult in a knitted sweater, wool trousers and shoes, under a cloth-simulated blanket.
Purely skeletal: the blanket simulation is converted to blanket bones (no morph targets).
Needs MPFB2 installed in Blender and the CC0 packs system/shirts01/pants01 unpacked in Saved/FR_Work/mh (see CREDITS.md).
Faces +X, stands on z=0. Modes: 'pose' = figure and key poses only; 'quick' = coarse blanket; default = full."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
import addon_utils,importlib
POSE='pose' in A; MH=os.path.abspath(OUT+'/../../mh')+'/'
addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
HS=importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService; TS=importlib.import_module('bl_ext.user_default.mpfb.services.targetservice').TargetService
bpy.context.preferences.view.show_splash=False
# ---------------- the person
bm_=HS.create_human(macro_detail_dict={'gender':.08,'age':.66,'muscle':.42,'weight':.58,'proportions':.42,'height':.64,'cupsize':.45,'firmness':.35,'race':{'asian':.12,'caucasian':.80,'african':.08}})
rig=HS.add_builtin_rig(bm_,'game_engine')
PARTS={'Skin':bm_}
for nm,f,t in (('Sweater','shirts01/clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo','Clothes'),('Trousers','pants01/clothes/toigo_wool_pants/toigo_wool_pants.mhclo','Clothes'),('Shoes','system/clothes/shoes05/shoes05.mhclo','Clothes'),
    ('Hair','system/hair/bob01/bob01.mhclo','Hair'),('Eyes','system/eyes/low-poly/low-poly.mhclo','Eyes'),('Brows','system/eyebrows/eyebrow001/eyebrow001.mhclo','Eyebrows'),('Lashes','system/eyelashes/eyelashes01/eyelashes01.mhclo','Eyelashes')):
    PARTS[nm]=HS.add_mhclo_asset(MH+f,bm_,asset_type=t,subdiv_levels=0,material_type='MAKESKIN')
TS.bake_targets(bm_)
if bm_.data.shape_keys: only(bm_); bm_.shape_key_clear()
TEX={'Skin':'system/skins/middleage_caucasian_female/middleage_lightskinned_female_diffuse.png','Sweater':'shirts01/clothes/toigo_fisherman_sweater/shirt-knit.png','Trousers':'pants01/clothes/toigo_wool_pants/Pants_wool.png','Shoes':'system/clothes/shoes05/shoes05_diffuse.png','Hair':'system/hair/bob01/bob01_diffuse.png','Eyes':'system/eyes/materials/brown_eye.png','Brows':'system/eyebrows/eyebrow001/eyebrow001.png','Lashes':'system/eyelashes/eyelashes01/eyelashes01.png'}
def gmat(n,path):
    m=bpy.data.materials.new('M_'+n); m.use_nodes=True; p=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; i=m.node_tree.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); m.node_tree.links.new(i.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value={'Skin':.5,'Eyes':.12,'Hair':.55}.get(n,.85)
    if n in('Hair','Brows','Lashes'): m.node_tree.links.new(i.outputs[1],p.inputs['Alpha'])
    return m
RZ=Matrix.Rotation(math.radians(90),4,'Z')
for n,o in PARTS.items():
    only(o)
    for m in list(o.modifiers):
        if m.type=='ARMATURE': o.modifiers.remove(m)
        else:
            try: bpy.ops.object.modifier_apply(modifier=m.name)
            except Exception as e: log('mod',n,m.name,e); o.modifiers.remove(m)
    W=o.matrix_world.copy(); o.parent=None; o.data.transform(RZ@W); o.matrix_world=Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(gmat(n,MH+TEX[n])); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),int)); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    v=verts(o); log(n,'tris',ntri(o),'uv',[l.name for l in o.data.uv_layers],'min',v.min(0).round(3).tolist(),'max',v.max(0).round(3).tolist())
def drop(o,f):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[q for q in b.faces if f(q.calc_center_median())],context='FACES'); b.to_mesh(o.data); b.free()
ZS=float(verts(PARTS['Skin'])[:,2].max())/1.604; log('height scale',round(ZS,3))      # the cut lines below were measured on a 1.604 m high mesh
drop(PARTS['Skin'],lambda c:((c.z<(1.325+0.02*(c.x>.05))*ZS and abs(c.y)<.395*ZS) or (.070*ZS<abs(c.y)<.395*ZS and c.z<1.46*ZS)) and not c.z<.13)
drop(PARTS['Trousers'],lambda c:c.z>.945*ZS)
EZ=float(verts(PARTS['Eyes'])[:,2].mean()); EX=float(verts(PARTS['Eyes'])[:,0].max()); log('eyes at',round(EZ,3),round(EX,3)); drop(PARTS['Hair'],lambda c:c.x<.070 or c.z<EZ+.018)      # only the fringe and the sides ever show under the hood
o=PARTS['Sweater']; mod(o,'SUBSURF',levels=1,render_levels=1); v=verts(o); n_=norms(o); Nw=Noise(12); setv(o,v+n_*(.0065+.010*sst(.98,.86,v[:,2]/ZS)+(Nw(v,9,3)-.5)*.016*sst(.42,.36,np.abs(v[:,1])/ZS)-.020*sst(1.08,1.18,v[:,2]/ZS)*sst(.075,.035,v[:,0])*sst(.36,.30,np.abs(v[:,1])))[:,None])
def leg(P):      # height above the floor, angle round the leg (0 = front) and side, in the rest pose
    z=P[...,2]/ZS*1.1; sd=np.where(P[...,1]<0,-1.,1.); cx=np.interp(z,(.09,.50,.94),(.021,.048,.017)); cy=np.interp(z,(.09,.50,.94),(.187,.143,.106)); return z,np.arctan2(P[...,1]*sd-cy,P[...,0]-cx),sd
def ridge(a,p=1.5): return (.5+.5*np.sin(a))**p      # round crests, narrow valleys
SHIN=True
def folds(P,Nq):     # metres outwards: cloth stacked on the shoe, bunched behind the knee, dragged down from the kneecap, pulled from the crotch
    z,ph,sd=leg(P); Q=P*np.array((1.,1.,1.))+np.array((0,0,3.)); n1=Nq(Q*[1,1,.7],6,2)-.5; n2=Nq(Q+7,11,2); br=sst(.36,.56,n2); bk=sst(.25,-.55,np.cos(ph)); fr=1-bk
    h=.0125*ridge(z*2*np.pi/.046+1.5*np.sin(ph+sd*.8)+n1*7)*sst(.31,.13,z)*(.35+.65*br)
    h=h+.0115*ridge(z*2*np.pi/.052+1.3*np.cos(ph*1.+sd*.5)+n1*7)*sst(.36,.45,z)*sst(.66,.55,z)*bk*(.4+.6*br)
    h=h+.0065*ridge(ph*3.2+sd*(z-.45)*26+n1*8)*sst(.22,.32,z)*sst(.52,.42,z)*fr*(.2+.8*br)
    if SHIN: n3=Nq(Q*[1,1,.8]+19,4.5,2)-.5; h=h+.0145*ridge((z+.045*np.sin(ph+sd*.7)+n3*.13)*2*np.pi/.088,1.8)*sst(.09,.17,z)*sst(.50,.42,z)*sst(.36,.56,Nq(Q+29,8,2))*(.45+.55*fr)      # loose cloth hanging in broad slanting folds over the shin
    h=h+.0085*ridge((z*1.+sd*0+.10*np.cos(ph))*2*np.pi/.075+ph*1.4+n1*8)*sst(.56,.70,z)*sst(1.0,.90,z)*(.2+.8*br)
    return h
o=PARTS['Trousers']; mod(o,'SUBSURF',levels=2,render_levels=2); v=verts(o); n_=norms(o); NF=Noise(71); setv(o,v+n_*(.004+.009*sst(.62,.30,leg(v)[0])+(Nw(v,8,3)-.5)*.018+folds(v,NF))[:,None]); dec(o,8200)
W=rig.matrix_world.copy(); rig.parent=None; rig.data.transform(RZ@W); rig.matrix_world=Matrix.Identity(4); rig.name='Armature'; rig.data.name='Root'; ad=rig.data; ar=rig
# a folded wet cloth tied over nose and mouth: grown from the skin of the lower face, so it moves with the head (no visible face)
# a sheet, not a second skin: every height gets the convex outline of the head, below the nose tip the cloth hangs from what is above it, folds only push outwards - the face can never poke through
AX=EX-.085; S_=np.concatenate([q_[np.abs(q_[:,1])<w_] for q_,w_ in ((verts(PARTS['Skin']),.10),(verts(PARTS['Sweater']),.065))]); S_=S_[(S_[:,2]>EZ-.235)&(S_[:,2]<EZ+.01)&(S_[:,0]>AX-.06)]
na,nr=121,64; A_=np.radians(np.linspace(-104,104,na)); PH=np.radians(np.arange(-180,180,3.)); ZR=np.linspace(EZ-.004,EZ-.215,72); HU=np.zeros((72,na))
for k,z_ in enumerate(ZR):
    p_=S_[np.abs(S_[:,2]-z_)<.0065]; h_=((p_[:,0]-AX)[:,None]*np.cos(PH)+p_[:,1][:,None]*np.sin(PH)).max(0); c_=np.cos(A_[:,None]-PH); HU[k]=np.where(c_>.12,h_/np.maximum(c_,.12),9.).min(1)
dz_=ZR[0]-ZR[1]; H0_=HU.copy(); kn=int(np.argmax(HU[:40,na//2]))      # kn = height of the nose tip
for k in range(1,72): HU[k]=np.maximum(HU[k],HU[k-1]-(.20+.26*np.abs(np.sin(A_))**2)*dz_)      # hangs almost straight down in front, falls in towards the neck at the sides
for k in range(72):      # the ridge under the nose opens out: wider and flatter the further down, but never inside the real face
    sg=1.2+max(0,k-kn+4)*.42; x_=np.arange(-40,41); g_=np.exp(-.5*(x_/sg)**2); HU[k]=np.maximum(H0_[k],np.convolve(np.pad(HU[k],40,'edge'),g_/g_.sum(),'valid'))
H1=HU.copy()
for _ in range(5): H1=(np.pad(H1,((1,1),(1,1)),'edge')[:-2,1:-1]+np.pad(H1,((1,1),(1,1)),'edge')[2:,1:-1]+np.pad(H1,((1,1),(1,1)),'edge')[1:-1,:-2]+np.pad(H1,((1,1),(1,1)),'edge')[1:-1,2:])/4
HU=np.maximum(HU,H1); Nk=Noise(41); T_=np.linspace(0,1,nr)[:,None]; aa=np.broadcast_to(A_,(nr,na)); s_=np.abs(np.sin(A_)); wb=(Nk(np.stack([A_*2.2,A_*0,A_*0],-1),1.,3)-.5)
zt=EZ-.0165-.010*np.exp(-((np.abs(A_)-.75)/.30)**2)+.004*wb+.002*np.sin(A_*3+1); zb=EZ-.190+.085*s_**1.6+.026*wb+.010*np.sin(A_*2.+.6)          # lopsided hem, longest in front
Z_=zt+(zb-zt)*T_; fz_=np.clip((ZR[0]-Z_)/dz_,0,70.999); k0=fz_.astype(int); fr_=fz_-k0; ix=np.arange(na)[None]; R_=HU[k0,ix]*(1-fr_)+HU[k0+1,ix]*fr_
q3=np.stack([aa*1.1,T_*np.ones(na)*.55,aa*0],-1); n1=Nk(q3,3.,3); n2=Nk(q3+5,1.6,2); lo_=sst(.18,.95,T_)
hang=np.clip(np.sin(aa*7.5+n1*8+T_*1.6),0,1)**1.4*(.35+1.3*sst(.35,.65,n2))*.0125*lo_                       # loose folds that open towards the hem
pull=np.clip(np.sin((T_*30-np.abs(aa)*9.5)+n1*9),0,1)**2*.0034*sst(.12,.5,np.abs(aa))*sst(1.0,.35,T_)*sst(0.,.10,T_)   # tension creases from the nose to the ears
roll=.0032*np.exp(-((T_-.035)/.035)**2)*(1+.6*np.sin(aa*5+n2*6))                                          # folded-over top edge
R_=R_+.0035+hang+pull+roll+(Nk(q3+9,9.,2)*.0022)
V_=np.stack([AX+R_*np.cos(aa),R_*np.sin(aa),Z_],-1).reshape(-1,3); K_=obj('wrap',V_,[(r*na+c,r*na+c+1,(r+1)*na+c+1,(r+1)*na+c) for r in range(nr-1) for c in range(na-1)])
bm=bmesh.new(); bm.from_mesh(K_.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(K_.data); bm.free(); ul=K_.data.uv_layers.new(name='UVMap'); li=np.zeros(len(K_.data.loops),int); K_.data.loops.foreach_get('vertex_index',li)
ul.data.foreach_set('uv',np.stack([.255+(aa*.095+.1)*.55,.12+(Z_-EZ+.19)*.55],-1).reshape(-1,2)[li].astype(np.float32).ravel()); dec(K_,4000); mod(K_,'SOLIDIFY',thickness=.0022,offset=1); K_.vertex_groups.new(name='head').add(list(range(len(K_.data.vertices))),1.,'REPLACE'); log('face cloth',ntri(K_),'tris','x max',V_[:,0].max().round(3),'eyes x',round(EX,3))
K_.data.materials.clear(); K_.data.materials.append(gmat('Wrap',OUT+'/T_FR_HumanBlanket_BC.png')); PARTS['Wrap']=K_
_t=dup(PARTS['Skin']); drop(_t,lambda c:c.z<EZ-.24 or abs(c.y)>.2); preview([K_,_t]+[PARTS[n] for n in ('Hair','Eyes','Brows') if n in PARTS],'Human_0face',views=((-5,-8),(-48,8),(70,-5)),res=560,zoom=1.25,sm=14); bpy.data.objects.remove(_t)
if 'face' in sys.argv: log('DONE'); sys.stdout.flush(); os._exit(0)      # only the face cloth, for quick looks
z0=min(verts(o)[:,2].min() for o in PARTS.values())
for o in PARTS.values(): o.data.transform(Matrix.Translation((0,0,-z0)))
ad.transform(Matrix.Translation((0,0,-z0)))
for o in PARTS.values(): m=o.modifiers.new('Armature','ARMATURE'); m.object=ar; o.parent=ar
only(ar); bpy.ops.object.mode_set(mode='POSE'); 
for b in ar.pose.bones:
    for c_ in list(b.constraints): b.constraints.remove(c_)
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------- own forward / inverse kinematics: every bone gets a world rotation relative to its rest pose
BN=[b.name for b in ad.bones]; H0={b.name:np.array(b.head_local) for b in ad.bones}; T0_={b.name:np.array(b.tail_local) for b in ad.bones}; R0={b.name:np.array(b.matrix_local.to_3x3()) for b in ad.bones}; PA={b.name:(b.parent.name if b.parent else None) for b in ad.bones}
log({k:H0[k].round(3).tolist() for k in ('pelvis','spine_01','spine_02','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l','middle_01_l','thigh_l','calf_l','foot_l','ball_l')})
def eul(p,r=0,y=0): return rotm('Z',y)@rotm('X',r)@rotm('Y',p)
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def minrot(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/max(1+c,1e-6)
def frame(f,n): f=unit(f); n=unit(np.asarray(n,float)-f*(f@np.asarray(n,float))); return np.stack([f,n,np.cross(f,n)],1)
def axis(a,d): return np.array(Matrix.Rotation(math.radians(d),3,Vector(a)))
def ik(S,T,L1,L2,pole):
    d=T-S; D=np.linalg.norm(d); D_=min(max(D,abs(L1-L2)+.01),(L1+L2)*.998); u=unit(d); T=S+u*D_; a=(L1*L1-L2*L2+D_*D_)/(2*D_); h_=math.sqrt(max(L1*L1-a*a,0)); p=np.asarray(pole,float); p=unit(p-u*(u@p)); return S+u*a+p*h_,T
HB={'l':'spine_03','r':'head'}      # what each hand moves with: the left holds the blanket at the chest, the right presses the wet cloth to the mouth
def solve(q):
    """q: numbers describing a pose -> {bone: world rotation delta}, {bone: head position}"""
    D={'Root':np.eye(3)}; X={'Root':np.zeros(3)}; g=lambda k:np.asarray(q[k],float)
    def put(b,R): D[b]=R; X[b]=X[PA[b]]+D[PA[b]]@(H0[b]-H0[PA[b]])
    D['pelvis']=eul(*g('pr')); X['pelvis']=g('pel')
    for i,b in enumerate(('spine_01','spine_02','spine_03')): t=(i+1)/3.; put(b,eul(*(g('pr')*(1-t)+g('sp')*t)))
    put('neck_01',eul(*(g('sp')*.5+g('hd')*.5))); put('head',eul(*g('hd')))
    for s,y in (('l',1),('r',-1)):
        T=g('h'+s); cw=q['c'+s]; hb=HB[s]; T=T*(1-cw)+(X[hb]+D[hb]@T)*cw
        cl='clavicle_'+s; ua,la,ha=['%s_%s'%(b,s) for b in('upperarm','lowerarm','hand')]
        S_=X['spine_03']+D['spine_03']@(H0[ua]-H0['spine_03']); lift=eul(0,0,0); put(cl,D['spine_03']@axis((1,0,0),y*q.get('shrug',6))@axis((0,0,1),-y*q.get('round',10))); put(ua,np.eye(3)); S_=X[ua]
        E,T=ik(S_,T,np.linalg.norm(H0[la]-H0[ua]),np.linalg.norm(H0[ha]-H0[la]),g('e'+s))
        D[ua]=minrot(D[cl]@(H0[la]-H0[ua]),E-S_)@D[cl]; X[la]=E
        R=minrot(D[ua]@(H0[ha]-H0[la]),T-E)@D[ua]; fi='middle_01_'+s; fr0=H0[fi]-H0[ha]; ac=H0['index_01_'+s]-H0['pinky_01_'+s]; n0=np.cross(fr0,ac)*y   # palm normal at rest
        fd,pn=g('f'+s),g('n'+s); 
        fd,pn=fd*(1-cw)+(D[hb]@fd)*cw,pn*(1-cw)+(D[hb]@pn)*cw
        Hd=frame(fd,pn)@frame(fr0,n0).T
        # half of the forearm twist goes into the forearm bone, as in a real arm
        rel=Matrix((R.T@Hd).tolist()).to_quaternion(); ax0=unit(H0[ha]-H0[la]); tw=2*math.atan2(Vector(rel.axis*math.sin(rel.angle/2))@Vector(ax0),math.cos(rel.angle/2)); tw=(tw+math.pi)%(2*math.pi)-math.pi; D[la]=R@axis(ax0,math.degrees(tw)*.5); X[ha]=T; D[ha]=Hd
        cu=q['k'+s]
        for f in ('index','middle','ring','pinky'):
            b1=f+'_01_'+s; dr=unit(H0[f+'_02_'+s]-H0[b1]); axc=unit(np.cross(dr,n0)); 
            for j in range(3): put('%s_0%d_%s'%(f,j+1,s),Hd@axis(axc,sum(cu[:j+1])*(1+.06*('index','middle','ring','pinky').index(f))))
        for j in range(3): put('thumb_0%d_%s'%(j+1,s),Hd@axis(unit(fr0),-y*q.get('thumb',18)*(j+1)*.5)@axis(unit(np.cross(unit(H0['thumb_03_'+s]-H0['thumb_01_'+s]),n0)),10*(j+1)))
        th,ca,fo='thigh_'+s,'calf_'+s,'foot_'+s; put(th,np.eye(3)); E,T=ik(X[th],g('a'+s),np.linalg.norm(H0[ca]-H0[th]),np.linalg.norm(H0[fo]-H0[ca]),g('kn'+s)); D[th]=minrot(D['pelvis']@(H0[ca]-H0[th]),E-X[th])@D['pelvis']; X[ca]=E; D[ca]=minrot(D[th]@(H0[fo]-H0[ca]),T-E)@D[th]; X[fo]=T; p,yw=q['ft'+s]; D[fo]=eul(p,0,yw); put('ball_'+s,D[fo]@eul(-max(p,0)*.8))
    for b in BN:
        if b not in D: put(b,D[PA[b]])
    return D,X
for b_ in ar.pose.bones: b_.rotation_mode='QUATERNION'
LQ={}
def key(fr,q):
    D,X=solve(q)
    for b in BN:
        pb=ar.pose.bones[b]; p=PA[b]; DP=D[p] if p else np.eye(3); Q=Matrix((R0[b].T@DP.T@D[b]@R0[b]).tolist()).to_quaternion()
        if b in LQ and LQ[b].dot(Q)<0: Q.negate()
        LQ[b]=Q.copy(); pb.rotation_quaternion=Q; pb.keyframe_insert('rotation_quaternion',frame=fr)
        if b=='pelvis': pb.location=Vector((R0[b].T@(X[b]-H0[b])).tolist()); pb.keyframe_insert('location',frame=fr)
    return D,X
# ---------------- the poses
ZP=H0['pelvis'][2]; ZA=H0['foot_l'][2]; c3=H0['spine_03']; YH=abs(H0['thigh_l'][1]); mo=np.array((.112,0,-.030))      # mouth, seen from the head joint
HY=26.; SEAT=.41      # heading of the seated body (turned away from the closet door) and height of the two stacked cases
def turn(v,o=(0,0,0),a=HY): v=np.asarray(v,float); q=rotm('Z',a)@v; return tuple(q+np.asarray(o,float))
# the left fist holds both edges of the blanket shut; the right hand presses the cloth over nose and mouth (given in head space)
FISTS=dict(hl=(.291,.026,-.050),cl=1.,fl=(-.25,-.80,.42),nl=(-1,.25,0),kl=(62,80,45),el=(-.1,1,-.75),hr=(.150,-.072,-.112),cr=1.,fr=(-.10,.70,.70),nr=(-1,-.12,.05),kr=(16,24,16),er=(.15,-1,-.8))
PS=(-.215,0,SEAT+.118)
SIT=dict(pel=PS,pr=(-6,0,HY),sp=(33,-5,HY+9),hd=(41,-7,HY+15),al=turn((.330,.105,0),(PS[0],0,ZA)),knl=turn((1,.22,.75)),ftl=(0,HY+15),ar=turn((.465,-.115,0),(PS[0],0,ZA)),knr=turn((1,-.12,.75)),ftr=(-6,HY-9),shrug=13,round=20,**FISTS)
LOOK=dict(SIT,hd=(15,3,10),sp=(27,-2,HY-2))      # lifts the head towards the light, the hood keeps the face in shadow
PUSH=dict(LOOK,pel=(-.115,.015,SEAT+.150),pr=(26,0,15),sp=(52,-4,12),hd=(14,3,4),al=(.050,.165,ZA),knl=(1,.30,.6),ftl=(0,20),ar=(.095,-.080,ZA),knr=(1,-.15,.6),ftr=(0,0))
HALF=dict(PUSH,pel=(-.055,0,.715),pr=(31,0,5),sp=(47,0,4),hd=(16,0,0),al=(.055,.130,ZA),knl=(1,.2,.4),ftl=(0,12),ar=(.050,-.110,ZA),knr=(1,-.2,.4),ftr=(0,-5))
STAND=dict(HALF,pel=(-.030,0,ZP-.045),pr=(9,0,0),sp=(25,0,0),hd=(22,0,0),al=(.045,.105,ZA),knl=(1,.10,0),ftl=(0,7),ar=(-.020,-.105,ZA),knr=(1,-.10,0),ftr=(0,-9),shrug=11,round=18)
def lerp(a,b,t): return {k:(np.asarray(a[k],float)*(1-t)+np.asarray(b[k],float)*t if k not in('cl','cr','shrug','round') else a[k]*(1-t)+b[k]*t) for k in a}
def add(q,**k): q=dict(q); [q.__setitem__(a,np.asarray(q[a],float)+np.asarray(b,float)) for a,b in k.items()]; return q
def chain(K,t):
    """K: [(time,pose)], eased between keys"""
    for (t0,a),(t1,b) in zip(K,K[1:]):
        if t<=t1: return lerp(a,b,float(sst(t0,t1,t)))
    return K[-1][1]
def shelter(t):       # 4 s loop: shallow breathing, shivers in two bursts, one cough
    p=2*math.pi*t/4.; br=math.sin(2*p); sh=(max(0,math.sin(p))**3+.35)*math.sin(2*math.pi*8.5*t)*.55; co=max(0,math.sin(p-2.4))**14
    return add(SIT,pel=(0,sh*.0012,0),sp=(1.8*br+4.5*co,sh*.5,.4*sh),hd=(-1.2*br+6*co,sh*.8+1.4*math.sin(p),2*math.sin(p+.6)),hl=(.002*br,.0015*sh,0))
def rise(t): return chain([(0,SIT),(.12,SIT),(.55,LOOK),(.95,LOOK),(1.50,PUSH),(2.10,HALF),(2.75,STAND),(3.,STAND)],t)
def idle(t): p=2*math.pi*t/3.; co=max(0,math.sin(p-1.))**12; return add(STAND,pel=(0,.006*math.sin(p),-.002-.003*co),sp=(1.5*math.sin(2*p)+4*co,.9*math.sin(p),0),hd=(-.8*math.sin(2*p)+5*co,-.9*math.sin(p),4*math.sin(p+.5)))
WT=25/30.; WS=1.50                              # one walk cycle in seconds, ground speed in m/s that fits it
def walk(t):
    p=2*math.pi*t/WT; q=add(STAND,pel=(.03,.017*math.sin(p),-.022+.014*math.cos(2*p+.5)),pr=(3,2.2*math.sin(p),5*math.cos(p)),sp=(5+1.6*math.sin(2*p),-2*math.sin(p),-5*math.cos(p)),hd=(3-1.2*math.sin(2*p+.6),.8*math.sin(p),0)); du=.56; R=WS*WT*du/2
    for s,ph,y in (('l',0.,1),('r',.5,-1)):
        u=(t/WT+ph)%1.
        if u<du: k=u/du; x=R*(1-2*k); z=0; pt=-14*(1-min(k/.18,1)) if k<.18 else 30*max(0,(k-.62)/.38)**1.6; lift=.075*max(0,(k-.62)/.38)**1.6
        else: k=(u-du)/(1-du); x=-R+2*R*(k*k*(3-2*k)); pt=30*(1-min(k/.55,1))**1.2-14*max(0,(k-.6)/.4); lift=.075*(1-k)**2+.058*math.sin(math.pi*k)
        q['a'+s]=(x-.01,y*.085,ZA+lift); q['ft'+s]=(pt,y*6)
    return q
# ---------------- textures: tinted, sooted copies of the CC0 maps
def img(path): i=bpy.data.images.load(path,check_existing=True); w,h_=i.size; a=np.zeros(w*h_*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h_,w,4)
def fit(a,mx_): 
    while a.shape[0]>mx_: a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    return a
def put_png(a,name,nc): h_,w=a.shape[:2]; i=bpy.data.images.new(name,w,h_,alpha=True); i.colorspace_settings.name='Non-Color' if nc else 'sRGB'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=OUT+'/'+name+'.png'; i.file_format='PNG'; i.save(); return i
def grime(shape,sc,seed): h_,w=shape; y,x=np.meshgrid(np.arange(h_)/h_,np.arange(w)/w,indexing='ij'); return Noise(seed)(np.stack([x*1.,y*1.,x*0],-1),sc,5)
LOOKS={'Skin':((1,.90,.84),.80,.50,.85,2048),'Sweater':((1.0,.50,.30),.10,.60,.60,1024),'Trousers':((.62,.74,1.0),.35,.62,.60,1024),'Shoes':((.62,.50,.40),.5,.40,.90,1024),'Hair':((.95,.78,.62),.7,.85,.25,1024),'Eyes':((1,.96,.93),1,.92,0,512),'Brows':((1,.9,.8),.8,.8,0,512),'Lashes':((1,1,1),1,1,0,512)}
def uvpos(o,N):      # rest-pose position of every texel
    me=o.data; me.calc_loop_triangles(); uv=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)*N; V=verts(o); M=np.zeros((N,N,3)); K=np.zeros((N,N),bool)
    for t in me.loop_triangles:
        a,b,c=uv[list(t.loops)]; A_3=V[list(t.vertices)]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int).clip(0,N-1); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int).clip(0,N-1); d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        y,x=np.mgrid[y0:y1+1,x0:x1+1]; w0=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/d; w1=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/d; w2=1-w0-w1; i=(w0>=-.02)&(w1>=-.02)&(w2>=-.02); M[y[i],x[i]]=w0[i][:,None]*A_3[0]+w1[i][:,None]*A_3[1]+w2[i][:,None]*A_3[2]; K[y[i],x[i]]=True
    return M,K
def spread(a,K,n=6):     # bleed the islands outwards
    a=a.copy(); K=K.copy()
    for _ in range(n):
        for ax,s_ in ((0,1),(0,-1),(1,1),(1,-1)): r=np.roll(a,s_,ax); k=np.roll(K,s_,ax)&~K; a[k]=r[k]; K|=k
    return a
def trouser_maps():
    o=PARTS['Trousers']; N=2048; M,K=uvpos(o,N); Mk=M[K]; Nt=Noise(83); z,ph,sd=leg(Mk); n1=Nt(Mk+3,9,3)-.5; n2=Nt(Mk+9,16,2); br=sst(.40,.58,n2)
    fine=2.2*ridge(z*2*np.pi/.017+2*np.sin(ph+sd)+n1*15,2)*(sst(.33,.12,z)+sst(.38,.46,z)*sst(.64,.56,z)*.8)*br+1.6*ridge(ph*7+z*55*sd+n1*14,2)*br*sst(.15,.3,z)+1.2*(Nt(Mk*[1,1,.3]+5,38,3)-.5)      # mm
    seam=np.exp(-((np.abs(ph)-np.pi/2)/.035)**2); fine=fine+1.3*seam; wx=Nt(Mk*[1,1,.8]+41,5,3)-.5; wy=Nt(Mk+53,11,2); on_=sst(.42,.60,wy); ang=ph+sd*.6      # broken, slanting creases that start and stop, warped so that no two run parallel
    cre=lambda q,w:np.exp(-(((q+.5)%1.-.5)/w)**2)
    wr=3.4*cre((z+.030*np.sin(ang)+wx*.10)/.047,.20)*sst(.30,.14,z)*on_+3.0*cre((z-.035*np.cos(ang*1.2)+wx*.12)/.060,.19)*sst(.38,.45,z)*sst(.66,.56,z)*(.35+.65*sst(.2,-.5,np.cos(ph)))*on_
    wr=wr+2.6*cre((ph*.55+sd*(z-.45)*4.2+wx*2.2)/.85,.13)*sst(.20,.30,z)*sst(.56,.46,z)*sst(.38,.55,Nt(Mk+61,8,2))+3.2*cre((z+.09*np.cos(ph)+wx*.14)/.085,.17)*sst(.60,.72,z)*on_+5.5*(Nt(Mk*[1,1,.7]+71,9,2)-.5)
    H_=np.zeros((N,N)); H_[K]=(fine+2.1*wr)*.001; yy,xx=np.mgrid[:N,:N]; n3=Nt(Mk*[1,1,.45]+31,24,3); worn=np.clip(sst(.50,.66,n2)*.60+sst(.54,.68,n3)*.35+np.exp(-((z-.505)/.085)**2)*sst(.0,.8,np.cos(ph))*.8+sst(.30,.16,z)*sst(.46,.60,n3)*.6,0,1); wale=ridge(ph*84+5.*n1+1.5*(n3-.5),.8)*(.70+.6*np.clip(n3,0,1)); H_[K]+=.00085*wale*(1-.75*worn)      # worn corduroy: ribs down the leg, rubbed flat on the knee and in patches
    du=np.linalg.norm(np.gradient(M,axis=1),axis=-1); dv=np.linalg.norm(np.gradient(M,axis=0),axis=-1); ok=K&(du<4*np.median(du[K]))&(dv<4*np.median(dv[K]))
    for ax,s_ in ((0,1),(0,-1),(1,1),(1,-1)): ok&=np.roll(K,s_,ax)
    gu=np.where(ok,np.gradient(H_,axis=1)/np.maximum(du,1e-5),0).clip(-1.2,1.2); gv=np.where(ok,np.gradient(H_,axis=0)/np.maximum(dv,1e-5),0).clip(-1.2,1.2); l_=np.sqrt(gu*gu+gv*gv+1); q=np.ones((N,N,4),np.float32); q[...,0]=.5-.5*gu/l_; q[...,1]=.5+.5*gv/l_; q[...,2]=.5+.5/l_; put_png(q,'T_FR_HumanTrousers_N',True)
    a=fit(img(MH+TEX['Trousers']).copy(),N); l=a[...,:3].mean(-1)
    if l.shape!=(N,N): i=(np.arange(N)*l.shape[0]//N); l=l[i][:,i]
    l=(l/max(l[K].mean(),.01))[K]; globals().__setitem__('SHIN',False); fo=folds(Mk,NF)*1000; globals().__setitem__('SHIN',True); val=sst(1.,7.,fo); knee=np.exp(-((z-.505)/.075)**2)*sst(.1,.8,np.cos(ph)); g=sst(.46,.60,Nt(Mk+1,7,4)); g2=sst(.50,.62,Nt(Mk+13,19,3)); hem=sst(.30,.09,z+.10*n1)
    c=np.array((.215,.208,.205))*(.55+.45*l)[:,None]*(.88+.16*val*(.3+.7*n2))[:,None]                       # charcoal wool; the valleys hold the dirt
    k=(knee*(.45+.55*n2))[:,None]*.75; c=c*(1-k)+np.array((.36,.335,.295))*k                       # knees rubbed pale and dusty from crawling
    k=(hem*(.35+.65*g2))[:,None]*.70; c=c*(1-k)+np.array((.33,.30,.255))*k                      # plaster dust on the hems
    k=(g*.62)[:,None]; c=c*(1-k)+np.array((.075,.069,.063))*k; c=c*((1-.35*seam)*(.66+.42*wale*(1-worn)+.34*worn))[:,None]
    B=np.ones((N,N,4),np.float32); B[...,:3]=.1; t=np.zeros((N,N,3)); t[K]=c; B[...,:3]=np.where((spread(K*1.,K,8)>0)[...,None],spread(t,K,8),.09); put_png(np.sqrt(B) if False else B,'T_FR_HumanTrousers_BC',False); log('trouser maps, texels used',round(float(K.mean()),2))
def shoe_maps():
    """Worn leather work shoes painted from the rest-pose position of every texel: stitched toe cap, eyelet facings, laces that cross over a dark tongue, walking creases, welt with stitching, separate rubber sole."""
    o=PARTS['Shoes']; N=1024; M,K=uvpos(o,N); P=M[K]; Nt=Noise(47); x,z=P[:,0],P[:,2]; sd=np.where(P[:,1]<0,-1.,1.); y=np.abs(P[:,1])-np.interp(x,(-.04,.0,.06,.12,.16,.20,.224),(.189,.188,.194,.196,.193,.188,.183)); n1=Nt(P+3,30,4)-.5; n2=Nt(P*1.+sd[:,None]*.7+9,14,4); n3=Nt(P+21,160,2)-.5
    line=lambda d,w:np.exp(-(d/w)**2); hgt=np.zeros(len(x)); solt=np.interp(x,(-.04,.03,.12,.17,.224),(.034,.030,.021,.021,.026))+n1*.002; sole=sst(.0012,-.0012,z-solt); welt=sst(.0012,-.0012,z-solt-.0055)*(1-sole)
    capx=.176+.35*(y*y)/.05+n1*.003; cap=line(x-capx,.0011); st1=line(np.abs(x-capx+.0040)-.0012,.0006)*(np.sin((y+z)*2*np.pi/.0042)>-.3)
    wf=.013+.10*np.clip(.148-x,0,.08); av=sst(.150,.146,x)*(1-sole)*(z>.045); fac=(np.abs(y)-wf); tongue=sst(.001,-.001,fac)*av; edge_=line(fac,.0012)*av; st2=line(np.abs(fac-.0045)-.0011,.0006)*av*(np.sin((x-z)*2*np.pi/.0042)>-.3); throat=line(x-.150,.0012)*(np.abs(y)<.030)*(z>.045)
    s=np.where(x>.078,.143-x,.065+np.maximum(z-.118,0)); lace=np.zeros(len(x)); shade=np.zeros(len(x)); eye=np.zeros(len(x)); under=np.zeros(len(x))
    for k in range(12):
        s0=.004+k*.0145; w=np.interp(s0,(0,.08),(.013,.021))+.0065
        for g_,sg in enumerate((1,-1)):
            d=np.abs(s-s0-(y*sg/w*.5+.5)*.0125-.0010*np.sin(k*2.1+g_)); m=sst(.0031,.0022,d)*(np.abs(y)<w+.001)
            up=(k+g_)%2; lace=np.maximum(lace,m*(1. if up else .82)*np.sqrt(np.clip(1-(d/.0034)**2,0,1))); shade=np.maximum(shade,line(np.maximum(d-.0024,0),.0022)*(np.abs(y)<w+.002))
        for e_ in (-1,1): q=np.hypot(s-s0,y-e_*(w+.0005)); eye=np.maximum(eye,sst(.0036,.0028,q)); under=np.maximum(under,sst(.0019,.0012,q))
    sock=sst(.081,.077,x)*sst(.100,.106,z); av=av*(1-sock); edge_*=1-sock; st2=st2*(1-sock)
    lace*=av; shade*=av*(1-np.clip(lace*3,0,1)); eye*=av; under*=av
    cr=np.zeros(len(x))
    for c_,a_ in ((.1555,.9),(.1625,1.),(.1690,.6),(.1500,.5)): cr=np.maximum(cr,a_*line(x-c_-n1*.010-.10*y*sd*(c_-.15)*8,.0011)*sst(.012,.024,np.abs(y))*sst(.030,.040,z))
    scuff=np.clip(sst(.50,.66,n2)*.55+sst(.188,.214,x)*(.35+.9*n2)+line(z-solt-.012,.006)*n2*.8,0,1)*(1-sole)
    c=np.array((.086,.048,.029))*(.80+.9*(n2-.3))[:,None]*(1+.5*n3)[:,None]; c=c*(1-.45*tongue)[:,None]
    k=(scuff*.55)[:,None]; c=c*(1-k)+np.array((.235,.190,.145))*k
    k=(np.clip(cap+edge_+throat+cr*.9+shade*.85,0,1)*.85)[:,None]; c=c*(1-k)+np.array((.018,.013,.010))*k
    k=(np.clip(st1+st2,0,1)*(1-sole)*.8)[:,None]; c=c*(1-k)+np.array((.33,.27,.18))*k
    c=np.where((welt>.5)[:,None],np.array((.115,.080,.050))*(.8+.5*n2)[:,None],c); ws=welt*line(z-solt-.0030,.0009)*(np.sin((x+y*1.2)*2*np.pi/.0060)>-.1); c=c*(1-ws*.8)[:,None]+np.array((.30,.25,.18))*(ws*.8)[:,None]
    so=np.array((.040,.037,.034))*(.7+.9*n2)[:,None]; dust=sst(.45,.62,Nt(P+5,22,4))[:,None]*.55; so=so*(1-dust)+np.array((.20,.18,.15))*dust; c=c*(1-sole[:,None])+so*sole[:,None]; c=c*(1-.85*line(z-solt,.0012))[:,None]
    k=(eye*.9)[:,None]; c=c*(1-k)+np.array((.21,.16,.085))*k; k=under[:,None]; c=c*(1-k)+np.array((.01,.01,.01))*k
    k=np.clip(lace*2.2,0,1)[:,None]; tw=.78+.22*np.sin((y*1.6+s*np.sign(y+1e-9))*2*np.pi/.0021); c=c*(1-k)+np.array((.35,.31,.245))*(tw*(.62+.5*n2))[:,None]*k
    k=sock[:,None]; c=c*(1-k)+np.array((.050,.050,.055))*(.75+.35*np.sin(np.arctan2(y,x-.02)*70))[:,None]*k
    g=(sst(.50,.66,Nt(P+33,18,4))*.45)[:,None]; c=c*(1-g)+np.array((.055,.048,.042))*g
    c=c*np.array((.30,.285,.27))*(1+.9*np.clip(lace*2.2,0,1)+.25*sole)[:,None]      # old, dark, sooty leather; brighter than this it looks like a bare foot in the helmet lamp
    hgt=.0026*lace+.0010*eye-.0012*(cap+throat)*(1-sole)-.0013*edge_+.0010*(fac>0)*av-.0016*cr+.0014*welt-.0016*line(z-solt,.0013)-.0007*sole*(np.sin(x*2*np.pi/.0085)>.55)*(z<solt-.006)+.0005*(st1+st2)+.0004*n3+.0016*n1
    H_=np.zeros((N,N)); H_[K]=hgt; du=np.linalg.norm(np.gradient(M,axis=1),axis=-1); dv=np.linalg.norm(np.gradient(M,axis=0),axis=-1); ok=K&(du<4*np.median(du[K]))&(dv<4*np.median(dv[K]))
    for ax,s_ in ((0,1),(0,-1),(1,1),(1,-1)): ok&=np.roll(K,s_,ax)
    gu=np.where(ok,np.gradient(H_,axis=1)/np.maximum(du,1e-5),0).clip(-1.4,1.4); gv=np.where(ok,np.gradient(H_,axis=0)/np.maximum(dv,1e-5),0).clip(-1.4,1.4); l_=np.sqrt(gu*gu+gv*gv+1); q=np.ones((N,N,4),np.float32); q[...,0]=.5-.5*gu/l_; q[...,1]=.5+.5*gv/l_; q[...,2]=.5+.5/l_; put_png(q,'T_FR_HumanShoes_N',True)
    B=np.ones((N,N,4),np.float32); t=np.zeros((N,N,3)); t[K]=np.clip(c,0,1)**(1/2.2); B[...,:3]=np.where((spread(K*1.,K,8)>0)[...,None],spread(t,K,8),.15); put_png(B,'T_FR_HumanShoes_BC',False); log('shoe maps, texels used',round(float(K.mean()),2))
def textures():
    for n,(tint,sat,gain,soot,mx_) in LOOKS.items():
        a=fit(img(MH+TEX[n]).copy(),mx_); c=a[...,:3]; l=c@np.array((.3,.6,.1),np.float32); c=l[...,None]*(1-sat)+c*sat
        if n=='Sweater': c=np.clip((c-c.mean())*1.0+.36,.02,1)
        g=np.clip((grime(a.shape[:2],7,31)-.50)/.16,0,1)*soot; g=g*g*(3-2*g); c=c*np.array(tint)*gain; c=c*(1-g[...,None]*.72)+np.array((.075,.066,.058))*g[...,None]*.72
        a[...,:3]=c; put_png(a,'T_FR_Human%s_BC'%n,False)
        ro={'Skin':.50,'Eyes':.10,'Hair':.62,'Brows':.7,'Lashes':.7}.get(n,.90); o_=np.ones((256,256,4),np.float32); o_[...,1]=ro; o_[...,2]=0; put_png(o_,'T_FR_Human%s_ORM'%n,True) if n not in('Brows','Lashes') else None
    # skin: creases, knuckles and nail edges lifted from the skin map itself, pores on top; soot settles in the lines
    a=fit(img(MH+TEX['Skin']).copy(),2048); l=a[...,:3].mean(-1); hh,ww=l.shape
    def blur(q,r):
        for ax in (0,1): c_=np.cumsum(np.concatenate([np.take(q,range(-r-1,0),ax),q,np.take(q,range(0,r),ax)],ax),ax); q=(np.take(c_,range(2*r+1,2*r+1+q.shape[ax]),ax)-np.take(c_,range(0,q.shape[ax]),ax))/(2*r+1)
        return q
    hp=blur(l,1)-blur(l,9); hp=np.clip(hp/(hp.std()*3+1e-6),-1,1); fi=np.random.default_rng(6).random((hh,ww)); fi=blur(fi,1)-.5; H_=hp*1.5+fi*1.0; gu,gv=np.gradient(H_,axis=1),np.gradient(H_,axis=0); l_=np.sqrt(gu*gu+gv*gv+1); q=np.ones((hh,ww,4),np.float32); q[...,0]=.5-.5*gu/l_; q[...,1]=.5+.5*gv/l_; q[...,2]=.5+.5/l_; put_png(q,'T_FR_HumanSkin_N',True)
    c=img(OUT+'/T_FR_HumanSkin_BC.png').copy(); k=np.clip(-hp*1.6,0,1)[...,None]*.55; g=sst(.46,.62,grime((hh,ww),16,77))[...,None]*.38; c[...,:3]=c[...,:3]*(1-k)*(1-g)+np.array((.050,.040,.034))*(k+g*(1-k)); put_png(c,'T_FR_HumanSkin_BC',False)
    o_=np.ones((512,512,4),np.float32); o_[...,1]=.62+.16*(grime((512,512),30,78)-.5)*2; o_[...,2]=0; put_png(o_,'T_FR_HumanSkin_ORM',True)
    # shoes: seams, laces and creases as relief from their own map; raised edges scuffed pale, dull leather
    a=fit(img(MH+TEX['Shoes']).copy(),1024); l=a[...,:3].mean(-1); hh,ww=l.shape; hp=blur(l,1)-blur(l,8); hp=np.clip(hp/(hp.std()*3+1e-6),-1,1); fi=np.random.default_rng(8).random((hh,ww)); fi=blur(fi,1)-.5; H_=hp*2.2+fi*1.6; gu,gv=np.gradient(H_,axis=1),np.gradient(H_,axis=0); l_=np.sqrt(gu*gu+gv*gv+1); q=np.ones((hh,ww,4),np.float32); q[...,0]=.5-.5*gu/l_; q[...,1]=.5+.5*gv/l_; q[...,2]=.5+.5/l_; put_png(q,'T_FR_HumanShoes_N',True)
    c=img(OUT+'/T_FR_HumanShoes_BC.png').copy(); k=(np.clip(hp,0,1)*sst(.45,.62,grime((hh,ww),14,79)))[...,None]*.5; d=np.clip(-hp*1.4,0,1)[...,None]*.6; c[...,:3]=c[...,:3]*(1-d)*(1-k)+np.array((.34,.30,.25))*k; put_png(c,'T_FR_HumanShoes_BC',False)
    a=fit(img(MH+'shirts01/clothes/toigo_fisherman_sweater/shirt-knit-NORM.png').copy(),1024); a[...,3]=1; put_png(a,'T_FR_HumanSweater_N',True)
    f=np.zeros((64,64,4),np.float32); f[...]=(.5,.5,1,1); put_png(f,'T_FR_HumanFlat_N',True)
    trouser_maps(); shoe_maps()
    import shutil
    for k in('BC','N','ORM'): shutil.copyfile(OUT+'/../survivor/T_FR_Survivor_%s.png'%k,OUT+'/T_FR_HumanBlanket_%s.png'%k)
    # wet, sooty wool: yellowed, with big tide marks; the face cloth is a separate unbleached linen tea towel, grubby where it was held
    b=img(OUT+'/../survivor/T_FR_Survivor_BC.png').copy(); g1=np.clip((grime(b.shape[:2],3.2,44)-.47)/.15,0,1)[...,None]; g2=np.clip((grime(b.shape[:2],11,45)-.52)/.14,0,1)[...,None]
    # woven cross-bands (it is a plaid travel rug), a slubby twill, felted wear, crumple creases; u<.62 is the blanket, 2.10 x 1.46 m
    hh,ww=b.shape[:2]; vv_,uu_=np.meshgrid((np.arange(hh)+.5)/hh,(np.arange(ww)+.5)/ww,indexing='ij'); X_=uu_/.62*2.10; Y_=vv_*1.46; Nq=Noise(61); P2=np.stack([X_,Y_,X_*0],-1)
    def low(sc,off,fr,oc):      # broad patterns at quarter resolution, bilinear back up
        a_=Nq(P2[::4,::4]*sc+off,fr,oc); yq=np.clip((np.arange(hh)-1.5)/4,0,a_.shape[0]-1.001); xq=np.clip((np.arange(ww)-1.5)/4,0,a_.shape[1]-1.001); yi,xi=yq.astype(int),xq.astype(int); fy,fx=(yq-yi)[:,None],(xq-xi)[None]
        return (a_[yi][:,xi]*(1-fx)+a_[yi][:,xi+1]*fx)*(1-fy)+(a_[yi+1][:,xi]*(1-fx)+a_[yi+1][:,xi+1]*fx)*fy
    rg=np.random.default_rng(17)
    def yarn(rx,ry):      # single threads, thick and thin, never repeating
        q=rg.random((hh,ww)).astype(np.float32)
        for ax,r_ in ((1,rx),(0,ry)): c_=np.cumsum(np.concatenate([np.take(q,range(-r_-1,0),ax),q,np.take(q,range(0,r_),ax)],ax,dtype=np.float64),ax); q=(np.take(c_,range(2*r_+1,2*r_+1+hh if ax==0 else 2*r_+1+ww),ax)-np.take(c_,range(0,hh if ax==0 else ww),ax))/(2*r_+1)
        q=q-q.mean(); return np.clip(q/q.std()*.16,-.5,.5)
    slub=yarn(1,70); slub2=yarn(32,2); felt=low(1,3,7,4); tw=np.sin(2*np.pi*(X_/.0070+Y_/.0062)); thr=np.sin(2*np.pi*Y_/.0057)
    cr=low(1,11,5.5,2); cr2=low(np.array([1,.7,1]),23,13,2); hgt=(.02*tw+.06*thr)*(1-.55*np.clip((felt-.45)/.2,0,1))+.22*slub+.22*slub2+9.*(sst(.35,.65,cr)-.5)+2.6*(sst(.35,.65,cr2)-.5)      # mm
    rh=np.hypot(X_-1.05,(Y_-.10)*.95); an=np.arctan2(Y_-.10,X_-1.05); wn=low(1,51,4,2)-.5; ring=sst(.155,.20,rh)*sst(.40,.30,rh)*sst(-.02,.05,Y_); ring=ring*(.12+.88*sst(.40,.62,low(1,57,6,2))); rf=ridge(rh*2*np.pi/.066+2.2*np.sin(an*2+1)+1.3*np.sin(an*5)+wn*24,1.2); bind=sst(.049,.046,Y_+.004*wn)+sst(1.411,1.414,Y_); sti=np.exp(-((Y_-.0425)/.0012)**2)*(np.sin(X_*2*np.pi/.008)>-.2)
    sh=sst(.22,.30,rh)*sst(.80,.50,rh)*sst(.03,.09,Y_); sf=ridge(an*8+wn*13+rh*3,1.6)*(.35+.65*sst(.40,.60,low(1,67,3,2)))      # drape: folds running down from the neck over the shoulders
    hgt=hgt*(1-.8*bind)+15.*sh*sf+10.*ring*rf+2.6*bind-1.2*sti+.9*bind*ridge(X_*2*np.pi/.031+wn*16,2)      # neck: the hood slumps in rings; edges: sewn-on ribbon, slightly puckered
    gu=np.gradient(hgt,axis=1)/(2100/.62/ww); gv=np.gradient(hgt,axis=0)/(1460/hh); l_=np.sqrt(gu*gu+gv*gv+1); nn_=np.ones((hh,ww,4),np.float32); nn_[...,0]=.5-.5*gu/l_; nn_[...,1]=.5+.5*gv/l_; nn_[...,2]=.5+.5/l_; put_png(nn_,'T_FR_HumanBlanket_N',True)
    band=np.zeros((hh,ww)); cream=np.zeros((hh,ww)); wob=(low(np.array([1,.1,1]),31,5,2)-.5)*.012
    for y0 in (.13,.40,1.27):
        d_=np.abs(Y_+wob-y0); band=np.maximum(band,sst(.034,.031,d_)); cream=np.maximum(cream,sst(.006,.004,np.abs(d_-.043)))
    keep=.62+.20*thr*.5+.25*(slub2*2)       # wool of the other direction shows through, so a band is never solid
    bb=b.copy(); lum=b[...,:3].mean(-1,keepdims=True); bb[...,:3]=b[...,:3]*(1-(band*keep)[...,None])+(np.array((.30,.085,.065))*(.45+1.3*lum))*(band*keep)[...,None]; bb[...,:3]=bb[...,:3]*(1-.55*cream[...,None])+np.array((.52,.46,.35))*(.4+1.1*lum)*.55*cream[...,None]
    bb[...,:3]*=(1+.55*slub+.45*slub2+.03*tw)[...,None]*(1-.12*sst(.6,.4,cr2))[...,None]; pale=np.clip((felt-.56)/.16,0,1)[...,None]*.30; bb[...,:3]=bb[...,:3]*(1-pale)+(bb[...,:3].mean(-1,keepdims=True)*np.array((1.25,1.18,1.05))+.03)*pale
    b=bb; w=b.copy(); w[...,:3]=b[...,:3]*np.array((.92,.80,.62))*(1-.42*g1)*(1-.45*g2); hood=sst(.205,.165,rh)[...,None]; w[...,:3]=w[...,:3]*(1+.75*hood)+.018*hood; w[...,:3]*=(1-.40*ring*(1-rf)+sh*(.35+.95*sf))[...,None]; w[...,:3]+=.020*(sh*sf)[...,None]; rb=np.array((.33,.275,.195))*(1-.38*g1)*(1-.40*g2)*(.86+.25*slub2)[...,None]*(1-.45*sti)[...,None]; w[...,:3]=w[...,:3]*(1-bind[...,None])+rb*bind[...,None]; w[...,:3]*=(1-.5*np.exp(-((Y_-.0505)/.0022)**2))[...,None]; put_png(w,'T_FR_HumanBlanket_BC',False)
    l=(b[...,:3]@np.array((.3,.6,.1),np.float32))[...,None]; l=.80+(l-l.mean())*.8; t=b.copy(); t[...,:3]=l*np.array((.58,.53,.43))*(1-.30*g1)*(1-.50*g2); put_png(t,'T_FR_HumanWrap_BC',False)
    log('textures')
def look(n,o):
    i=bpy.data.images.load(OUT+'/T_FR_Human%s_BC.png'%n,check_existing=False); [setattr(x,'image',i) for x in o.data.materials[0].node_tree.nodes if x.type=='TEX_IMAGE']
def posed(fr,name,views,res=440,objs=None):
    SC.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get(); L=[]
    for o in (objs or PARTS.values()): w=bpy.data.objects.new('p',bpy.data.meshes.new_from_object(o.evaluated_get(dg))); SC.collection.objects.link(w); L.append(w)
    preview(L,name,views=views,res=res,zoom=1.2,sm=14)
    for w in L: bpy.data.objects.remove(w)
if 'shoe' in sys.argv: shoe_maps(); log('DONE'); sys.stdout.flush(); os._exit(0)      # shoes' maps only
if 'trou' in sys.argv: trouser_maps(); log('DONE'); sys.stdout.flush(); os._exit(0)      # trousers' maps only
textures() if 'notex' not in sys.argv else None; [look(n,o) for n,o in PARTS.items()]
if 'tex' in sys.argv: log('DONE'); sys.stdout.flush(); os._exit(0)      # textures only: the exported mesh and clips stay as they are
if POSE:
    for i,(q,nm,vw) in enumerate(((SIT,'Human_1sit',((-5,12),(-60,10),(60,14))),(PUSH,'Human_2push',((-5,12),(-60,10),(60,14))),(STAND,'Human_3stand',((-5,8),(-60,8),(60,8))),(walk(.1),'Human_4walk',((-5,8),(-90,5),(90,5))))): key(i+1,q); posed(i+1,nm,vw)
    log('DONE'); sys.stdout.flush(); os._exit(0)
# ---------------- one continuous take: stand, sit down, shelter loop, get up, idle loop, walk loop
FPS=30.; SC.render.fps=30; SC.render.fps_base=1.; XF=10; fS=110; nS=120; fR=fS+nS+XF; nR=90; fI=fR+nR; nI=90; fW0=fI+nI+XF; nW=25; fW=fW0+10+2*nW; FE=fW+nW+XF
def take(f):
    if f<=40: return STAND
    if f<85: return rise(.12+(2.75-.12)*(1-(f-40)/45.))
    if f<fS: return SIT
    if f<fR: q=shelter((f-fS)/FPS); w=min((f-fS+12)/12.,1); return q
    if f<fI: t=(f-fR)/FPS; a=shelter((f-fS)/FPS); w=float(sst(0,.35,t)); return lerp(a,rise(t),w)
    if f<fW0: return idle((f-fI)/FPS)
    t=(f-fW)/FPS; w=float(sst(fW0,fW0+10,f)); q=walk(t%WT+0.); return lerp(idle((f-fI)/FPS),q,w) if w<1 else q
XB={}
for f in range(1,FE+1): XB[f]=key(f,take(f))
SC.frame_start,SC.frame_end=1,FE; log('take',FE,'frames')
BU,BV=2.10,1.46; h=.034 if QUICK else .0225; nu,nv=int(BU/h)+1,int(BV/h)+1; uu,vv=np.meshgrid(np.linspace(-.5,.5,nu),np.linspace(0,1,nv),indexing='ij'); FQ=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
SIM=OUT+'/sim_%d_%d.npy'%(nu,nv)
if 'fit' in A and os.path.exists(SIM): CO=np.load(SIM); log('sim from cache')
else:
    X1=XB[1][1]; cx,sz=X1['spine_03'][0]+.035,X1['head'][2]+.16; th=uu*BU/.365; V=np.stack([cx-.325*np.cos(th),.385*np.sin(th),sz+.075-vv*BV+(Noise(9)(np.stack([uu*BU,vv*BV,uu*0],-1),4,2)-.5)*.01],-1).reshape(-1,3); c=obj('cloth',V,FQ); S2=np.stack([uu*BU,vv*BV],-1).reshape(-1,2)
    def on(b,off): return lambda f:XB[f][1][b]+XB[f][0][b]@np.asarray(off,float)
    PINS=[('brow',(0,.012),.040,on('head',(.168,0,.106)),30),('crown',(0,.145),.045,on('head',(-.030,0,.205)),24),('teml',(.082,.045),.034,on('head',(.088,.122,.040)),30),('temr',(-.082,.045),.034,on('head',(.088,-.122,.040)),30),('shl',(.150,.385),.036,on('spine_03',(H0['upperarm_l']-c3)*np.array((1,.72,1))+(-.012,0,.092)),25),('shr',(-.150,.385),.036,on('spine_03',(H0['upperarm_r']-c3)*np.array((1,.72,1))+(-.012,0,.092)),25),
      ('dl',(.250,.425),.034,on('upperarm_l',(H0['lowerarm_l']-H0['upperarm_l'])*.22+(-.004,.040,.066)),27),('dr',(-.250,.425),.034,on('upperarm_r',(H0['lowerarm_r']-H0['upperarm_r'])*.22+(-.004,-.040,.066)),27),
      ('hl',(.385,.035),.036,on('spine_03',(.262,.020,-.030)),34),('hr',(-.350,.035),.036,on('spine_03',(.272,-.012,-.085)),34)]
    g=c.vertex_groups.new(name='pin')
    for n_,(pu,pv_),r_,tg,fe in PINS:
        ids=[int(i) for i in np.where(np.hypot(S2[:,0]-pu,S2[:,1]-pv_)<max(r_,h*1.05))[0]]; g.add(ids,1.,'REPLACE'); gg=c.vertex_groups.new(name=n_); gg.add(ids,1.,'REPLACE'); st=V[ids].mean(0); e=bpy.data.objects.new(n_,None); SC.collection.objects.link(e)
        for f in range(1,FE+1): t=float(sst(2,fe,f)); e.location=st*(1-t)+tg(f)*t; e.keyframe_insert('location',frame=f)
        SC.frame_set(1); m=c.modifiers.new(n_,'HOOK'); m.object=e; m.vertex_group=n_; m.strength=1; bpy.context.view_layer.update(); m.matrix_inverse=e.matrix_world.inverted()@c.matrix_world
    CL=[]
    for n,t in (('Sweater',3200),('Trousers',2400),('Shoes',500),('Hair',900),('Skin',2600)):
        w=dup(PARTS[n]); [w.modifiers.remove(m) for m in list(w.modifiers)]; dec(w,t); w.parent=None; m=w.modifiers.new('Armature','ARMATURE'); m.object=ar; CL.append(w)
    q=join(CL,'coll'); fl=box((0,0,-.05),(5,5,.1),None,0) if False else obj('floor',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)])
    seat=box((0,0,SEAT/2-.004),(.40,.68,SEAT),None,.02); seat.location=(-.265,0,-.55)
    for f_,z_ in ((38,-.55),(74,0),(fR+50,0),(fR+72,-.55)): seat.location=(-.265,0,z_); seat.keyframe_insert('location',frame=f_)
    for o,t in ((q,.011),(fl,.006),(seat,.008)): m=o.modifiers.new('Collision','COLLISION'); o.collision.thickness_outer=t; o.collision.thickness_inner=.03; o.collision.cloth_friction=22; o.collision.damping=.6; o.collision.use_culling=False
    cm=c.modifiers.new('Cloth','CLOTH'); q=cm.settings; q.quality=6; q.mass=.30*(h/.03)**2*2.4; q.air_damping=1.3; q.tension_stiffness=24; q.compression_stiffness=16; q.shear_stiffness=5; q.bending_model='ANGULAR'; q.bending_stiffness=.8; q.tension_damping=q.compression_damping=9; q.shear_damping=6; q.bending_damping=.6; q.vertex_group_mass='pin'; q.pin_stiffness=1.
    k=cm.collision_settings; k.collision_quality=2; k.distance_min=.006; k.use_self_collision=True; k.self_distance_min=.006; k.self_friction=8; cm.point_cache.frame_start=1; cm.point_cache.frame_end=FE
    for o in PARTS.values(): o.hide_viewport=True
    CO=np.zeros((FE+1,len(V),3),np.float32)
    for f in range(1,FE+1):
        SC.frame_set(f); d=c.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=d.to_mesh(); a=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); d.to_mesh_clear(); CO[f]=a.reshape(-1,3)
        if f%75==0: log('sim',f,CO[f].min(0).round(2).tolist(),CO[f].max(0).round(2).tolist())
    np.save(SIM,CO); c.hide_viewport=True
    for o in PARTS.values(): o.hide_viewport=False
# ---------------- simulated cloth -> blanket bones (smooth skinning decomposition)
G_=CO.reshape(FE+1,nu,nv,3).astype(np.float32)
for _ in range(1 if QUICK else 2):
    a=G_.copy(); a[:,1:-1]=.5*G_[:,1:-1]+.25*(G_[:,:-2]+G_[:,2:]); b=a.copy(); b[:,:,1:-1]=.5*a[:,:,1:-1]+.25*(a[:,:,:-2]+a[:,:,2:]); G_=b
CO=G_.reshape(FE+1,-1,3)
# keep the cloth outside the hair and the upper arms: ellipsoid round the head, capsules on the arms
EC,ER=np.array((.004,0,.040)),np.array((.142,.124,.138)); FOLD=1+.16*(Noise(5)(np.stack([uu*BU*1.6,vv*BV*.55,uu*0],-1).reshape(-1,3),13,3)-.42)
for f in range(1,FE+1):
    D_,X_=XB[f]; v=CO[f].astype(np.float64); l=(v-X_['head'])@D_['head']-EC; q=np.linalg.norm(l/ER,axis=1)/FOLD; i=q<1.; l[i]/=np.maximum(q[i],.05)[:,None]; v[i]=(l[i]+EC)@D_['head'].T+X_['head']
    for a,b,R_ in [(X_['neck_01'],X_['upperarm_l'],.082),(X_['neck_01'],X_['upperarm_r'],.082),(X_['spine_02'],X_['neck_01'],.112)]:
        ab=b-a; t=np.clip((v-a)@ab/(ab@ab),0,1); d=v-(a+t[:,None]*ab); n_=np.linalg.norm(d,axis=1); i=n_<R_; v[i]+=d[i]/np.maximum(n_[i],1e-4)[:,None]*(R_-n_[i])[:,None]
    for s_ in 'lr':
        a,b=X_['upperarm_'+s_],X_['lowerarm_'+s_]; ab=b-a; t=np.clip((v-a)@ab/(ab@ab),0,.75); d=v-(a+t[:,None]*ab); n_=np.linalg.norm(d,axis=1); i=n_<.080; v[i]+=d[i]/np.maximum(n_[i],1e-4)[:,None]*(.080-n_[i])[:,None]
        a=X_['lowerarm_'+s_]; ab=(X_['hand_'+s_]-a)*.45; t=np.clip((v-a)@ab/(ab@ab),0,1); d=v-(a+t[:,None]*ab); n_=np.linalg.norm(d,axis=1); i=n_<.066; v[i]+=d[i]/np.maximum(n_[i],1e-4)[:,None]*(.066-n_[i])[:,None]
    CO[f]=v

# the cloth must lie on top of the sweater everywhere: push it out of the real, posed surface
from mathutils.bvhtree import BVHTree
SW=dup(PARTS['Sweater']); [SW.modifiers.remove(m) for m in list(SW.modifiers)]; dec(SW,3000); SW.parent=None; m=SW.modifiers.new('Armature','ARMATURE'); m.object=ar
for o in PARTS.values(): o.hide_viewport=True
ng=np.array([0])
for f in range(fS,FE+1):
    SC.frame_set(f); e_=SW.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e_.to_mesh(); T_=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(q.vertices) for q in me.polygons]); a=verts(e_) if False else np.array([v.co for v in me.vertices]); e_.to_mesh_clear(); lo,hi=a.min(0)-.02,a.max(0)+.02
    for k_ in range(2):
        v=CO[f]; dsp=np.zeros((len(v),3)); I_=np.where(((v>lo)&(v<hi)).all(1))[0]
        for i in I_:
            p_,n_,_,d=T_.find_nearest(Vector(v[i].tolist()))
            sd=(Vector(v[i].tolist())-p_).dot(n_)
            if sd<.015 and d<.14: dsp[i]=np.array(n_)*(.015-sd) if sd<0 or d>1e-5 else 0; ng[0]+=1
        g_=dsp.reshape(nu,nv,3)
        if k_==0:
            for _ in range(2): q_=np.pad(g_,((1,1),(1,1),(0,0)),'edge'); g2=(q_[1:-1,1:-1]*2+q_[:-2,1:-1]+q_[2:,1:-1]+q_[1:-1,:-2]+q_[1:-1,2:])/6; g_=np.where(np.linalg.norm(g2,axis=-1,keepdims=True)>np.linalg.norm(g_,axis=-1,keepdims=True),g2,g_)
        CO[f]=v+g_.reshape(-1,3)
bpy.data.objects.remove(SW); [setattr(o,'hide_viewport',False) for o in PARTS.values()]; log('pushed out of the sweater',int(ng[0]))
RESTF=fS+40; P0=CO[RESTF].astype(np.float64); nn=len(P0); KU,KV=(12,8); K=KU*KV; U2=np.stack([uu,vv],-1).reshape(-1,2); cu=np.stack(np.meshgrid((np.arange(KU)+.5)/KU-.5,(np.arange(KV)+.5)/KV,indexing='ij'),-1).reshape(-1,2)
dd=np.stack([(U2[:,None,0]-cu[None,:,0])*KU,(U2[:,None,1]-cu[None,:,1])*KV],-1); dist=np.linalg.norm(dd,axis=-1); cand=np.argsort(dist,1)[:,:6]; Wt=np.zeros((nn,K)); np.put_along_axis(Wt,cand,np.exp(-np.take_along_axis(dist,cand,1)**2*1.6),1); Wt/=Wt.sum(1,keepdims=True)
FF=np.arange(fS,FE+1); FT=FF[::6]; Vt=CO[FT].astype(np.float64)
NL=.045; SB=np.arange(0,nn,2)
def nrm(V):      # cloth normals, (frames, vertices, 3)
    g=np.asarray(V,np.float64).reshape(-1,nu,nv,3); c=np.cross(np.gradient(g,axis=1),np.gradient(g,axis=2)); return (c/(np.linalg.norm(c,axis=-1,keepdims=True)+1e-9)).reshape(-1,nn,3)
PX=np.concatenate([P0[SB],P0[SB]+nrm(P0)[0][SB]*NL])      # points on the cloth and points a little off it: the bones then follow the facing direction as well, so skinned lighting is right
def bones(Vq,Rk,Tk,it):
    Vq=np.concatenate([Vq[:,SB],Vq[:,SB]+nrm(Vq)[:,SB]*NL],1); WX=np.concatenate([Wt[SB],Wt[SB]]); h_=len(SB)
    for _ in range(it):
        cur=np.einsum('vk,fkvc->fvc',WX,np.einsum('fkcd,vd->fkvc',Rk,PX)+Tk[:,:,None]) if len(Vq)<120 else np.concatenate([np.einsum('vk,fkvc->fvc',WX,np.einsum('fkcd,vd->fkvc',Rk[a:a+60],PX)+Tk[a:a+60][:,:,None]) for a in range(0,len(Vq),60)])
        for k in range(K):
            i=np.where(WX[:,k]>1e-4)[0]; w=WX[i,k]; p=PX[i]; own=(np.einsum('fcd,vd->fvc',Rk[:,k],p)+Tk[:,k][:,None])*w[None,:,None]; q=Vq[:,i]-cur[:,i]+own; s2=(w*w).sum(); ps=(w[:,None]**2*p).sum(0)/s2; qs=(w[None,:,None]*q).sum(1)/s2
            Pm=w[:,None]*(p-ps); Qm=q-w[None,:,None]*qs[:,None]; H=np.einsum('vc,fvd->fcd',Pm,Qm); u,_,vt=np.linalg.svd(H); dt=np.sign(np.linalg.det(np.einsum('fdc,fed->fce',vt,u))); vt=vt.copy(); vt[:,2]*=dt[:,None]; R=np.einsum('fdc,fed->fce',vt,u); t=qs-np.einsum('fcd,d->fc',R,ps)
            cur[:,i]+=(np.einsum('fcd,vd->fvc',R,p)+t[:,None])*w[None,:,None]-own; Rk[:,k]=R; Tk[:,k]=t
    e=np.sqrt(((cur-Vq)**2).sum(-1))[:,:h_]; a=cur[:,h_:]-cur[:,:h_]; a/=np.linalg.norm(a,axis=-1,keepdims=True)+1e-9; b=(Vq[:,h_:]-Vq[:,:h_])/NL; c=(a*b).sum(-1); log('   facing: mean cos',round(float(c.mean()),3),'flipped',round(float((c<0).mean()*100),2),'%')
    return Rk,Tk,float(e.mean()),float(np.quantile(e,.99))
FITF=OUT+'/fit2_%d_%d_%d.npz'%(nu,nv,K)
if 'fit' in A and os.path.exists(FITF): z=np.load(FITF); Wt[:],Rk,Tk=z['W'],z['R'],z['T']; log('fit from cache')
else:
    Rk=np.tile(np.eye(3),(len(FT),K,1,1)); Tk=np.zeros((len(FT),K,3)); Rk,Tk,e1,e2=bones(Vt,Rk,Tk,3); log('fit',round(e1*1000,1),'mm mean',round(e2*1000,1),'mm p99')
    for it in range(4):
        Z=np.einsum('fkcd,vd->vkfc',Rk,P0)+Tk.transpose(1,0,2)[None]; C=np.take_along_axis(Z.reshape(nn,K,-1),cand[:,:,None],1); y_=Vt.transpose(1,0,2).reshape(nn,-1); G=np.einsum('vai,vbi->vab',C,C); b_=np.einsum('vai,vi->va',C,y_); lam=len(FT)*2e-4; w0=np.take_along_axis(Wt,cand,1); G=G+np.eye(6)*lam; b_=b_+lam*w0; act=np.ones((nn,6),bool)
        for _ in range(5):
            M_=np.zeros((nn,7,7)); M_[:,:6,:6]=np.where(act[:,:,None]&act[:,None,:],G,np.eye(6)); M_[:,:6,6]=act; M_[:,6,:6]=act; rh=np.concatenate([np.where(act,b_,0),np.ones((nn,1))],1); w=np.linalg.solve(M_,rh[...,None])[:,:6,0]; neg=(w<.005)&act
            if not neg.any(): break
            act&=~neg
        w=np.clip(w,0,None); o4=np.argsort(w,1)[:,:2]; np.put_along_axis(w,o4,0,1); w/=w.sum(1,keepdims=True); Wt[:]=0; np.put_along_axis(Wt,cand,w,1); Rk,Tk,e1,e2=bones(Vt,Rk,Tk,2); log('fit',it,round(e1*1000,1),'mm mean',round(e2*1000,1),'mm p99')
    g_=Wt.reshape(nu,nv,K)
    for _ in range(2): g2=np.pad(g_,((1,1),(1,1),(0,0)),'edge'); g_=(g2[1:-1,1:-1]*2+g2[:-2,1:-1]+g2[2:,1:-1]+g2[1:-1,:-2]+g2[1:-1,2:])/6
    Wt=g_.reshape(nn,K).copy(); o6=np.argsort(Wt,1)[:,:-6]; np.put_along_axis(Wt,o6,0,1); Wt/=Wt.sum(1,keepdims=True)
    ix=np.clip(((FF-fS)/6.).round().astype(int),0,len(FT)-1); Rk,Tk,e1,e2=bones(CO[FF].astype(np.float64),Rk[ix].copy(),Tk[ix].copy(),3); log('all frames',round(e1*1000,1),'mm mean',round(e2*1000,1),'mm p99')
    np.savez(FITF,W=Wt,R=Rk,T=Tk)
CEN=np.array([(Wt[:,k,None]*P0).sum(0)/Wt[:,k].sum() for k in range(K)]); XK=np.einsum('fkcd,kd->fkc',Rk,CEN)+Tk
QK=np.array([[list(Matrix(m.tolist()).to_quaternion()) for m in a] for a in Rk])
def bk(f):      # rotation and position of every blanket bone at take frame f
    return QK[f-fS],XK[f-fS]
def bk_loop(f0,n,i):    # loops: the first frames are cross-faded with what follows the end
    q,x=bk(f0+i)
    if i<XF: a=(i+1)/(XF+1.); q2,x2=bk(f0+n+i); q=q*np.sign((q*q2).sum(-1,keepdims=True)+1e-9)*a+q2*(1-a); q=q/np.linalg.norm(q,axis=-1,keepdims=True); x=x*a+x2*(1-a)
    return q,x
only(ar); bpy.ops.object.mode_set(mode='EDIT')
for k in range(K): e=ad.edit_bones.new('blanket_%02d'%k); e.head=CEN[k]; e.tail=CEN[k]+np.array((0,0,.06)); e.roll=0; e.parent=ad.edit_bones['Root']
bpy.ops.object.mode_set(mode='OBJECT'); RB=[np.array(ad.bones['blanket_%02d'%k].matrix_local.to_3x3()) for k in range(K)]
for k in range(K): ar.pose.bones['blanket_%02d'%k].rotation_mode='QUATERNION'
LB={}
def key_bk(fr,qx):
    for k in range(K):
        pb=ar.pose.bones['blanket_%02d'%k]; R=np.array(Quaternion_(qx[0][k]).to_matrix()); Q=Matrix((RB[k].T@R@RB[k]).tolist()).to_quaternion()
        if k in LB and LB[k].dot(Q)<0: Q.negate()
        LB[k]=Q.copy(); pb.rotation_quaternion=Q; pb.location=Vector((RB[k].T@(qx[1][k]-CEN[k])).tolist()); pb.keyframe_insert('rotation_quaternion',frame=fr); pb.keyframe_insert('location',frame=fr)
from mathutils import Quaternion as _Q
def Quaternion_(a): return _Q([float(z) for z in a])
# blanket mesh: outer and inner layer share the weights
g_=P0.reshape(nu,nv,3); a=np.gradient(g_,axis=0); b=np.gradient(g_,axis=1); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
if n[nu//2,nv//2,0]>0: n=-n                                                       # outside at the back points away from the body (-X)
n=n.reshape(-1,3); TH=.0085; rim=[i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)]
FR_=[(rim[i],rim[(i+1)%len(rim)],rim[(i+1)%len(rim)]+nn,rim[i]+nn) for i in range(len(rim))]; rr=np.hypot(uu*BU,(vv*BV-.10)*.95).ravel(); nk=np.cos(2*np.pi*(rr-.155)/.115+.6*np.sin(uu.ravel()*BU*14))*sst(.10,.155,rr)*sst(.36,.29,rr); nk=np.where(nk>0,.017,.007)*nk; an_=np.arctan2(vv*BV-.10,uu*BU).ravel(); nk=nk+.013*(.5+.5*np.sin(an_*8+3*np.sin(rr*9)))**1.6*sst(.22,.32,rr)*sst(.78,.50,rr)*sst(.05,.14,(vv*BV).ravel()); tk=(TH*(.5+.55*sst(.058,.030,vv*BV)).ravel())[:,None]; Nf=Noise(29); Xf,Yf=(uu*BU).ravel(),(vv*BV).ravel(); w1=Nf(np.stack([Xf,Yf*.45,Xf*0],-1)+2,3.1,2)-.5; w2=Nf(np.stack([Xf,Yf,Xf*0],-1)+6,4.3,2)
hangf=.0150*(ridge(Xf*2*np.pi/.145+w1*9+Yf*1.7*np.sign(Xf),1.5)-.30)*sst(.36,.56,w2)*sst(.34,.52,rr)      # folds that hang from the shoulders and break over the lap: start and stop, never evenly spaced
nk=(nk+hangf)[:,None]
bl=obj('blanket',np.concatenate([P0+n*(.008+tk+nk),P0+n*(.008-TH*.5+np.maximum(nk,0))]),FQ+[tuple(k+nn for k in f[::-1]) for f in FQ]+FR_)
b=bmesh.new(); b.from_mesh(bl.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(bl.data); b.free()
uvb=np.concatenate([np.stack([(uu+.5)*.62,vv],-1).reshape(-1,2)]*2); ul=bl.data.uv_layers.new(name='UVMap'); li=np.zeros(len(bl.data.loops),int); bl.data.loops.foreach_get('vertex_index',li); ul.data.foreach_set('uv',uvb[li].astype(np.float32).ravel())
W2=np.concatenate([Wt,Wt])
for k in range(K):
    vg=bl.vertex_groups.new(name='blanket_%02d'%k); w=np.round(W2[:,k],3)
    for lv in np.unique(w[w>.002]): vg.add([int(i) for i in np.where(w==lv)[0]],float(lv),'REPLACE')
bl.data.materials.append(gmat('Blanket',OUT+'/T_FR_HumanBlanket_BC.png')); m=bl.modifiers.new('Armature','ARMATURE'); m.object=ar; bl.parent=ar; PARTS['Blanket']=bl
for f in range(fS,FE+1): key_bk(f,bk(f))
log('blanket',ntri(bl),'tris',K,'bones')
SV=((-5,14),(-60,12),(60,14)); UV_=((-5,8),(-60,8),(150,10))
posed(fS+40,'Human_1sit',SV); posed(fR+40,'Human_2push',SV); 
if QUICK: posed(fR+62,'Human_2up',SV)
posed(fI+5,'Human_3stand',UV_); posed(fW+6,'Human_4walk',UV_)
if QUICK: log('DONE'); sys.stdout.flush(); os._exit(0)
# ---------------- export
for n,o in PARTS.items(): tri(o)
o=join(list(PARTS.values()),'SK_FR_Human'); ar.animation_data_clear()
for pb in ar.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
only(ar); o.select_set(True); bpy.ops.export_scene.fbx(filepath=OUT+'/SK_FR_Human.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE'); log('EXPORT mesh tris',ntri(o),'slots',[m.name for m in o.data.materials],'bones',len(ad.bones))
JT=('head','neck_01','pelvis','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r','calf_l','foot_l','calf_r','foot_r')
for nm,q in (('Sit',SIT),('Up',STAND)): D,X=solve(q); log('JOINTS',nm,[(X[k]*100).round(0).astype(int).tolist() for k in JT])
def clip(name,n,body,cloth):
    ar.animation_data_clear(); LQ.clear(); LB.clear(); ar.animation_data_create(); ar.animation_data.action=bpy.data.actions.new(name); SC.frame_start,SC.frame_end=0,n
    for i in range(n+1): key(i,body(i)); key_bk(i,cloth(i))
    only(ar); bpy.ops.export_scene.fbx(filepath=OUT+'/'+name+'.fbx',use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0); log('EXPORT',name,n)
clip('A_FR_Human_Shelter',nS,lambda i:shelter((i%nS)/FPS),lambda i:bk_loop(fS,nS,i%nS)); clip('A_FR_Human_Rise',nR,lambda i:take(fR+i) if i<nR else idle(0),lambda i:bk(fR+i))
clip('A_FR_Human_Idle',nI,lambda i:idle((i%nI)/FPS),lambda i:bk_loop(fI,nI,i%nI)); clip('A_FR_Human_Follow',nW,lambda i:walk((i%nW)/FPS),lambda i:bk_loop(fW,nW,i%nW))
done('Human')
