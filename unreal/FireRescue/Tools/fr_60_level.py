"""Builds L_FR_Apartment from DA_FR_Layout. Re-running deletes and rebuilds only actors in the 'FR' outliner folder of this map."""
import math, asyncio
RESULT={}
MAP=ROOT+'/Maps/L_FR_Apartment'
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if EAL.does_asset_exist(MAP):
    if UES.get_editor_world().get_path_name().split('.')[0]!=MAP: LES.load_level(MAP)
else: LES.new_level(MAP,False)
if UES.get_editor_world().get_path_name().split('.')[0]!=MAP: raise Exception('wrong map open')
old=[a for a in EAS.get_all_level_actors() if str(a.get_folder_path()).startswith('FR')]
EAS.destroy_actors(old)
Y=load('Data/DA_FR_Layout'); g=lambda n: Y.get_editor_property(n)
HL,HW,HH,W,DW,DH=[g(n) for n in ('HallLength','HallWidth','HallHeight','WallThickness','DoorWidth','DoorHeight')]
BX,BW,BDp=g('BranchStartX'),g('BranchWidth'),g('BranchDepth'); LD,L0,L1=g('LivingDepth'),g('LivingMinY'),g('LivingMaxY'); RD,R0,R1,RY=g('BedroomDepth'),g('BedroomMinY'),g('BedroomMaxY'),g('BedroomDoorY'); CD,CW=g('ClosetDepth'),g('ClosetWidth'); XD,XW=g('ExteriorDepth'),g('ExteriorWidth')
hw=HW/2; dw=DW/2
CUBE=load('/Engine/BasicShapes/Cube'); CYL=load('/Engine/BasicShapes/Cylinder')
V=unreal.Vector
def rot(p=0,y=0,r=0): return unreal.Rotator(roll=r,pitch=p,yaw=y)
def box(n,x,y,z,mat,folder,r=None,mesh=CUBE,nav=True,coll=True,shadow=True):
    a=EAS.spawn_actor_from_object(mesh,V((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),r or rot())
    a.set_actor_scale3d(V((x[1]-x[0])/100,(y[1]-y[0])/100,(z[1]-z[0])/100)); a.set_actor_label('GB_'+n); a.set_folder_path('FR/'+folder)
    c=a.static_mesh_component; c.set_material(0,load('Materials/MI_FR_'+mat) if not mat.startswith('M_') else load('Materials/'+mat)); c.set_editor_property('can_ever_affect_navigation',nav); c.set_editor_property('cast_shadow',shadow)
    if not coll: c.set_collision_profile_name('NoCollision')
    return a
def wall_x(n,x,y0,y1,doors,folder,top=None,mat='Wall'):
    """Wall across X (normal along X) with door openings centred at the given Y values."""
    top=top or HH; c=y0
    for i,d in enumerate(sorted(doors)):
        box(n+'_%da'%i,(x,x+W),(c,d-dw),(0,top),mat,folder); box(n+'_%dh'%i,(x,x+W),(d-dw,d+dw),(DH,top),mat,folder); c=d+dw
        for s in (-1,1): box(n+'_Trim%d%d'%(i,s),(x-2,x+W+2),(d+s*dw-(7 if s<0 else 0),d+s*dw+(7 if s>0 else 0)),(0,DH+6),'Trim',folder,nav=False,coll=False)
        box(n+'_TrimT%d'%i,(x-2,x+W+2),(d-dw,d+dw),(DH,DH+6),'Trim',folder,nav=False,coll=False)
    box(n+'_end',(x,x+W),(c,y1),(0,top),mat,folder)
H='Hallway'
box('HallFloor',(0,HL+W),(-hw-W,hw+W),(-W,0),'Floor',H); box('HallCeil',(-W,HL+W),(-hw-W,hw+W),(HH,HH+W),'Ceiling',H)
box('HallWallL',(0,HL),(-hw-W,-hw),(0,HH),'Wall',H); box('HallWallR1',(0,BX),(hw,hw+W),(0,HH),'Wall',H); box('HallWallR2',(BX+BW,HL),(hw,hw+W),(0,HH),'Wall',H); box('HallWallRh',(BX,BX+BW),(hw,hw+W),(DH+20,HH),'Char',H)
wall_x('ExitWall',-W,-XW/2,XW/2,[0],H,top=620)
wall_x('AptWall',HL,min(L0,-hw)-W,L1+W,[0],H)
for i,(x,s) in enumerate([(300,-1),(480,1),(760,-1)]):
    y=s*hw; box('OtherDoor%d'%i,(x-48,x+48),(y-3 if s>0 else y-1,y+1 if s>0 else y+3),(0,DH),'DoorOther',H,nav=False)
    for q in (-1,1): box('OtherTrim%d%d'%(i,q),(x+q*52-4,x+q*52+4),(y-5,y+5),(0,DH+6),'Trim',H,nav=False,coll=False)
    box('OtherTrimT%d'%i,(x-56,x+56),(y-5,y+5),(DH,DH+8),'Trim',H,nav=False,coll=False)
for s in (-1,1): box('Skirt%d'%s,(0,BX if s>0 else HL),(s*hw-1.5,s*hw+1.5),(0,11),'Trim',H,nav=False,coll=False)
for i,(y,z,r_) in enumerate([(-82,252,9),(-70,257,5),(-61,259,4)]): box('Pipe%d'%i,(y-r_/2,y+r_/2),(y-r_/2,y+r_/2),(0,HL-8),'Metal',H,rot(90),CYL,False,False).set_actor_location(V(HL/2,y,z),False,False)
for i,x in enumerate((220,620,1160)): box('LightFit%d'%i,(x-60,x+60),(-7,7),(HH-9,HH),'Metal',H,rot(0,0,[0,3,-6][i]),nav=False,coll=False)
C='Clutter'
for i,(x,y,yaw) in enumerate([(238,-84,80),(252,-71,64),(700,-83,95),(708,-70,110),(1352,-78,20)]): box('Shoe%d'%i,(x-14,x+14),(y-5,y+5),(0,9),'Fabric',C,rot(0,yaw),nav=False,coll=False)
for i,(x,y,yaw) in enumerate([(1345,30,12),(1330,44,50),(330,-60,33),(520,72,-20)]): box('Mail%d'%i,(x-11,x+11),(y-6,y+6),(0,.6),'Paper',C,rot(0,yaw),nav=False,coll=False)
box('Extinguisher',(560,576),(-97,-81),(70,120),'Red',C,None,CYL,False,False); box('CableDrop',(840,842),(-60,-58),(150,268),'Char',C,rot(6,0,4),CYL,False,False)
B='BlockedBranch'
box('BrFloor',(BX-W,BX+BW+W),(hw+W,hw+W+BDp),(-W,0),'Char',B); box('BrCeil',(BX-W,BX+BW+W),(hw+W,hw+W+BDp),(HH,HH+W),'Char',B)
box('BrWallA',(BX-W,BX),(hw+W,hw+W+BDp),(0,HH),'Char',B); box('BrWallB',(BX+BW,BX+BW+W),(hw+W,hw+W+BDp),(0,HH),'Char',B); box('BrBack',(BX-W,BX+BW+W),(hw+W+BDp,hw+2*W+BDp),(0,HH),'Char',B)
for i,(x,y,z,sx,sy,sz,p,yw,r_) in enumerate([(930,225,60,14,190,16,0,24,-38),(1010,240,95,12,210,14,0,-32,30),(970,262,40,120,90,80,8,14,6),(1025,205,25,60,70,50,-6,35,9),(925,190,18,50,60,34,5,-20,4),(980,285,130,150,8,90,22,6,12),(960,132,8,70,26,14,0,28,3)]): box('Debris%d'%i,(x-sx/2,x+sx/2),(y-sy/2,y+sy/2),(z-sz/2,z+sz/2),'Char',B,rot(p,yw,r_))
A='Apartment'; x1=HL+W; x2=x1+LD; x3=x2+W; x4=x3+RD; x5=x4+W; x6=x5+CD
box('LivFloor',(x1,x2),(L0,L1),(-W,0),'Floor',A); box('LivCeil',(x1,x2),(L0-W,L1+W),(HH,HH+W),'Ceiling',A); box('LivWallA',(x1,x2),(L0-W,L0),(0,HH),'Wall',A); box('LivWallB',(x1,x2),(L1,L1+W),(0,HH),'Char',A)
wall_x('LivBed',x2,min(L0,R0)-W,max(L1,R1)+W,[RY],A)
box('LivBedSill',(x2,x3),(RY-dw,RY+dw),(-W,0),'Floor',A,nav=True)
box('BedFloor',(x3,x4),(R0,R1),(-W,0),'Floor',A); box('BedCeil',(x3,x4),(R0-W,R1+W),(HH,HH+W),'Ceiling',A); box('BedWallA',(x3,x4),(R0-W,R0),(0,HH),'Wall',A); box('BedWallB',(x3,x4),(R1,R1+W),(0,HH),'Wall',A)
wall_x('BedCloset',x4,R0-W,R1+W,[0],A); box('ClosetSill',(x4,x5),(-dw,dw),(-W,0),'Floor',A)
box('CloFloor',(x5,x6),(-CW/2,CW/2),(-W,0),'Floor',A); box('CloCeil',(x5,x6+W),(-CW/2-W,CW/2+W),(HH,HH+W),'Ceiling',A); box('CloA',(x5,x6),(-CW/2-W,-CW/2),(0,HH),'Wall',A); box('CloB',(x5,x6),(CW/2,CW/2+W),(0,HH),'Wall',A); box('CloBack',(x6,x6+W),(-CW/2-W,CW/2+W),(0,HH),'Wall',A)
box('SofaSeat',(1500,1600),(195,285),(0,42),'Char',A,rot(0,-7)); box('SofaBack',(1500,1600),(270,298),(0,88),'Char',A,rot(0,-7)); box('Table',(1470,1535),(-118,-62),(38,43),'Door',A,rot(0,9)); box('TableLeg',(1497,1507),(-95,-85),(0,38),'Metal',A)
box('Shelf',(1690,1765),(-126,-98),(0,190),'Door',A,rot(0,2,2)); box('Bed',(1840,2040),(-185,-85),(0,52),'Fabric',A,rot(0,2)); box('BedHead',(2050,2075),(-188,-80),(0,105),'Door',A); box('ClosetRail',(2143,2146),(-3,3),(0,CW),'Metal',A,rot(0,0,90),CYL,False,False).set_actor_location(V(2175,0,205),False,False)
X='Exterior'
box('OutFloor',(-XD,0),(-XW/2,XW/2),(-W,0),'Night',X)
for s in (-1,1): box('OutRail%d'%s,(-XD,-W),(s*XW/2-6,s*XW/2+6),(0,105),'Night',X)
box('OutRailF',(-XD-12,-XD),(-XW/2,XW/2),(0,105),'Night',X)
for i,(y,z) in enumerate([(-230,400),(60,400),(260,150)]): box('Window%d'%i,(-13,-9),(y-45,y+45),(z-60,z+60),'M_FR_FlameGB' if i!=2 else 'Night',X,nav=False,coll=False,shadow=False)
await asyncio.sleep(0)
def sp(k,loc,r,label,folder='Gameplay'):
    a=EAS.spawn_actor_from_class(cls(k) if isinstance(k,str) else k,V(*loc),r or rot()); a.set_actor_label(label); a.set_folder_path('FR/'+folder); return a
def sets(a,**k):
    for n,v in k.items(): a.set_editor_property(n,v)
    return a
fb=sets(sp('Blueprints/BP_FR_Fire',(985,hw+72,0),None,'Fire_Branch'),FireScale=1.25,LightRadius=1000.0,FlareRadius=290.0,ContactRadius=70.0)
sets(sp('Blueprints/BP_FR_Fire',(955,hw+190,30),None,'Fire_BranchBack_Fake'),bCastsShadows=False,bAutoFlare=False,FireScale=0.9,LightIntensity=900.0,LightRadius=500.0,ContactRadius=10.0)
fl=sets(sp('Blueprints/BP_FR_Fire',(1640,232,0),None,'Fire_Living'),bEnabled=False,FireScale=1.4,LightRadius=950.0,FlareRadius=340.0,ContactRadius=85.0,ActivationRadius=520.0,FlareIntervalMin=11.0,FlareIntervalMax=16.0)
door=sets(sp('Blueprints/BP_FR_BreakableDoor',(HL+5,0,0),None,'Door_Apartment'),LinkedFires=[fl])
sets(sp('Blueprints/BP_FR_Door',(x2+5,RY-dw,0),None,'Door_Bedroom'),bOpen=True)
sp('Blueprints/BP_FR_Door',(x4+5,-dw,0),None,'Door_Closet')
sets(sp('Blueprints/BP_FR_Survivor',(x5+62,0,90),rot(0,180),'Survivor_Closet'),Data=load('Data/DA_FR_Survivor_Closet'))
sp('Blueprints/BP_FR_ExitZone',(-420,0,0),None,'ExitZone')
pts=[(2110,0),(2010,30),(1880,80),(1775,90),(1660,50),(1540,5),(1405,0),(1290,-25),(1160,-50),(1010,-62),(860,-58),(700,-30),(520,0),(340,0),(160,0),(0,0),(-160,0),(-320,0)]; k=0
for (ax,ay),(bx_,by_) in zip(pts,pts[1:]):
    k+=1; sp('Blueprints/BP_FR_SafePathMarker',((ax+bx_)/2,(ay+by_)/2,0),rot(0,math.degrees(math.atan2(by_-ay,bx_-ax))),'SafePath_%02d'%k,'Gameplay/SafePath')
sp(unreal.PlayerStart,(70,0,92),rot(),'PlayerStart')
n=sp(unreal.NavMeshBoundsVolume,(750,55,130),None,'NavBounds'); n.set_actor_scale3d(V(16,5.6,2.2)); RESULT['nav_ext']=str(n.get_actor_bounds(False)[1])
m=sp(unreal.DirectionalLight,(-300,0,900),rot(-42,28),'Moon','Lighting'); lc=m.light_component; lc.set_mobility(unreal.ComponentMobility.MOVABLE); lc.set_intensity(0.06); lc.set_light_color(unreal.LinearColor(.55,.68,1,1))
pv=sp(unreal.PostProcessVolume,(0,0,0),None,'PP_FireRescue','Lighting'); pv.set_editor_property('unbound',True)
s=pv.get_editor_property('settings')
def pp(n,v): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
pp('auto_exposure_method',unreal.AutoExposureMethod.AEM_HISTOGRAM); pp('auto_exposure_min_brightness',-2.0); pp('auto_exposure_max_brightness',4.0); pp('auto_exposure_bias',-1.0); pp('auto_exposure_speed_up',1.6); pp('auto_exposure_speed_down',0.9); pp('bloom_intensity',0.6); pp('motion_blur_amount',0.25)
wb=unreal.WeightedBlendables(); arr=[]
for q in ('M_FR_PP_Smoke','M_FR_PP_Thermal'):
    b=unreal.WeightedBlendable(); b.set_editor_property('weight',1.0); b.set_editor_property('object',load('Materials/'+q)); arr.append(b)
wb.set_editor_property('array',arr); s.set_editor_property('weighted_blendables',wb); pv.set_editor_property('settings',s)
world=UES.get_editor_world(); world.get_world_settings().set_editor_property('default_game_mode',cls('Core/BP_FR_GameMode'))
CAMS=[('CAM_01_Entrance',(90,10,162),0,-1,'normal'),('CAM_02_MidHallway',(620,-25,162),7,-3,'normal'),('CAM_03_SmokeCeiling',(740,-35,162),14,32,'normal'),('CAM_04_Thermal',(1215,-10,162),0,-3,'thermal'),('CAM_05_DoorCloseup',(1318,8,150),-4,-8,'normal'),('CAM_06_DoorBreaking',(1250,-15,160),2,-4,'break+0.35s'),('CAM_07_Apartment',(1455,-60,162),36,-6,'door broken'),('CAM_08_Survivor',(1965,12,158),0,-8,'closet open')]
tr=[]
for n_,l,y,p,st in CAMS:
    a=sp(unreal.CameraActor,l,rot(p,y),n_,'ReviewCameras'); a.camera_component.set_editor_property('field_of_view',92.0); a.camera_component.set_editor_property('constrain_aspect_ratio',False); tr.append(a.get_actor_transform())
d=load('Data/DA_FR_ReviewCameras'); d.set_editor_property('CameraNames',[c[0] for c in CAMS]); d.set_editor_property('CameraTransforms',tr); d.set_editor_property('CameraStates',[c[4] for c in CAMS]); save(d)
RESULT['saved']=LES.save_current_level(); RESULT['n']=len(EAS.get_all_level_actors())
unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
