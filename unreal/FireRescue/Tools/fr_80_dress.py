"""Stage 5: dresses L_FR_Apartment with the Blender kit and props. Only touches actors in the 'FRLook' folder; the grey boxes stay as hidden collision. Re-runnable after fr_60."""
import math
RESULT={}; EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); V=unreal.Vector; MEL=unreal.MaterialEditingLibrary
if LES.is_in_play_in_editor(): raise Exception('play session running')
if UES.get_editor_world().get_path_name().split('.')[0]!=ROOT+'/Maps/L_FR_Apartment': raise Exception('wrong map')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not getattr(__import__('builtins'),'FR_DIRTY_OK',False): raise Exception('the open map has unsaved changes that this script did not make')
allA=EAS.get_all_level_actors(); EAS.destroy_actors([a for a in allA if str(a.get_folder_path()).startswith('FRLook')]); A={a.get_actor_label():a for a in EAS.get_all_level_actors()}
FOLD={'Wall':'Kit','WallHole':'Kit','Floor':'Kit','Ceiling':'Kit','CeilingBurnt':'Kit','DoorFrame':'Kit','Pipes':'Kit','CableDrop':'Kit','DebrisPile':'Kit','DebrisScatter':'Kit','Doormat':'Mail','IntDoor':'Intdoor'}
M={}; cnt={}
def tint(base,n,col,ro=0.):
    p=ROOT+'/Props/'+FOLD.get(base,base)+'/MI_FR_%s_%s'%(base,n); mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_FR_%s_%s'%(base,n),ROOT+'/Props/'+FOLD.get(base,base),unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,load('Props/%s/MI_FR_%s'%(FOLD.get(base,base),base))); MEL.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(*col,1)); MEL.set_material_instance_scalar_parameter_value(mi,'RoughnessAdd',ro); save(mi); return mi
def put(n,x,y,z=0.,yaw=0.,s=(1,1,1),p=0.,r=0.,mat=None,sh=True,folder='Props'):
    if n not in M: M[n]=load('Props/%s/SM_FR_%s'%(FOLD.get(n,n),n))
    a=EAS.spawn_actor_from_object(M[n],V(x,y,z),unreal.Rotator(roll=r,pitch=p,yaw=yaw)); s=(s,s,s) if not isinstance(s,tuple) else s; a.set_actor_scale3d(V(*s)); cnt[n]=cnt.get(n,0)+1; a.set_actor_label('LK_%s_%02d'%(n,cnt[n])); a.set_folder_path('FRLook/'+folder); c=a.static_mesh_component; c.set_collision_profile_name('NoCollision'); c.set_editor_property('can_ever_affect_navigation',False); c.set_editor_property('cast_shadow',sh)
    if mat:
        for i in range(c.get_num_materials()): c.set_material(i,mat)
    return a
K='Kit'
# ---- walls. Face stands 1.5 cm proud of the hidden collision box.
def wall(x0,x1,y,side,kinds,folder=K):
    """side -1: wall at negative y looking to +y; +1: the opposite."""
    n=len(kinds); w=(x1-x0)/n
    for i,k in enumerate(kinds):
        f=i%2==1
        if side<0: put(k,x0+w*i+(w if f and k=='Wall' else 0),y+1.5,0,0,((-w if f and k=='Wall' else w)/200,1,1),folder=folder)
        else: put(k,x0+w*(i+1)-(w if f and k=='Wall' else 0),y-1.5,0,180,((-w if f and k=='Wall' else w)/200,1,1),folder=folder)
def wallx(x,y0,y1,kinds,face,folder=K):
    """Wall across X. face -1 looks to -x, +1 looks to +x."""
    n=len(kinds); w=(y1-y0)/n
    for i,k in enumerate(kinds): put(k,x+1.5*face,(y0+w*i) if face<0 else (y0+w*(i+1)),0,90 if face<0 else -90,(w/200,1,1),folder=folder)
wall(0,1400,-100,-1,['Wall','Wall','Wall','Wall','WallHole','Wall','Wall']); wall(0,900,100,1,['Wall']*4); wall(1060,1400,100,1,['Wall']*2)
wall(1410,1770,-130,-1,['Wall']*2); wall(1410,1770,300,1,['Wall','WallHole']); wallx(1770,-130,40,['Wall'],-1); wallx(1770,140,300,['Wall'],-1)
wall(1780,2080,-190,-1,['Wall']*2); wall(1780,2080,220,1,['Wall']*2); wallx(2080,-190,-50,['Wall'],-1); wallx(2080,50,220,['Wall'],-1)
# ---- floor: 30.5 cm tile grid shared with the material
g=30.5; top=g*(4-.23)
def fl(i,row,f): x=i*g; y=top+row*244.; put('Floor',x+(305 if f else 0),y-(244 if f else 0),.55,180 if f else 0,folder=K)
for i,row,f in [(0,0,0),(10,0,1),(20,0,0),(30,0,1),(40,0,0),(50,0,1),(60,0,0),(70,0,1),(45,1,1),(55,1,0),(65,1,1),(55,-1,0),(65,-1,1)]: fl(i,row,f)
# ---- ceilings
def ceil(x,y,w,d,k,f=0): put(k,x+(w if f else 0),y,268.6,0,((-w if f else w)/200,d/200,1),folder=K)
for i in range(7): ceil(i*200,100,200,200,'CeilingBurnt' if i==4 else 'Ceiling',i%2)
for i in range(2):
    for j in range(3): ceil(1410+180*i,300-143.4*j,180,143.4,'CeilingBurnt' if (i,j)==(1,0) else 'Ceiling',(i+j)%2)
# ---- door frames and the neighbours' doors
for x,y in ((1405,0),(-5,0),(1775,90),(2085,0)): put('DoorFrame',x,y,folder=K)
put('DoorFrame',980,104,0,90,(1.05,1.6,1.093),mat=load('Materials/MI_FR_Char'),folder=K)
DT=[tint('IntDoor','Green',(.26,.40,.33)),tint('IntDoor','Oxblood',(.50,.22,.17)),tint('IntDoor','Brown',(.50,.38,.25),.08)]
for i,(x,s) in enumerate([(300,-1),(480,1),(760,-1)]):
    put('IntDoor',x+s*49,s*98,.6,90*s,mat=DT[i]); put('DoorFrame',x,s*101.2,0,90*s,folder=K)
# ---- services
for i in range(4): put('Pipes',348*i,-98.,268.,0,(.87,1,1),folder=K)
put('CableDrop',842,-38,268,20,folder=K); put('CableDrop',1183,48,268,140,(1,1,.62),folder=K); put('CableDrop',1560,40,268,70,(1,1,.8),folder=K)
put('Light',220,8,267.5); put('Light',620,14,258,3,p=-9,r=4); put('Light',1160,2,267,-5); put('Light',1590,70,266,88)
# ---- fire damage: the branch is really blocked
B='Damage'
put('DebrisPile',980,214,0,0,(.84,.92,.95),folder=B); put('DebrisPile',975,310,0,172,(.86,1,1.12),folder=B); put('DebrisPile',1735,262,0,40,(.36,.36,.34),folder=B); put('DebrisPile',1640,236,0,95,(.42,.40,.26),folder=B)
for x,y,yaw,s in [(965,38,18,.9),(872,-52,205,.62),(1115,22,84,.66),(1010,-66,140,.55),(690,60,30,.42),(1290,58,250,.45),(1600,120,10,.95),(1500,-20,120,.62),(1705,60,200,.7),(1690,215,75,.8),(1860,40,40,.55),(1450,200,300,.6)]: put('DebrisScatter',x,y,.7,yaw,s,folder=B)
# ---- lived-in clutter
SH=[None,tint('Shoes','Brown',(1.6,.95,.55)),tint('Shoes','Black',(.32,.30,.30))]
put('Shoes',236,-70,.6,72); put('Shoes',704,-74,.6,104,.94,mat=SH[1]); put('Shoes',1352,-73,.6,24,1.04,mat=SH[2]); put('Shoes',436,78,.6,-110,.86,mat=SH[2]); put('Shoes',1822,176,.6,200,mat=SH[1])
put('Doormat',303,-70,.7,3); put('Doormat',477,71,.7,184,mat=tint('Doormat','Grey',(.62,.66,.70))); put('Doormat',1366,3,.7,93)
put('Mail',1326,58,.7,28,.92); put('Mail',812,-70,.7,190,.8); put('Mail',540,74,.7,75,.7)
put('Extinguisher',568,-97.5,72,90)
# ---- apartment
F='Apartment'
put('Sofa',1577,246,.5,-3,folder=F); put('Table',1503,-88,.6,9,folder=F); put('Shelf',1727,-114,.5,181.5,r=1.2,folder=F); put('Bed',1958,-133,.5,2,folder=F); put('Closet',2199,0,.5,0,folder=F)
put('Mail',1545,40,.7,210,.7,folder=F)
# ---- hide the grey boxes that now have a real model; keep them for collision
HIDE=('HallFloor','HallWallL','HallWallR1','HallWallR2','LivFloor','LivBedSill','BedFloor','ClosetSill','CloFloor','LivWallA','LivWallB','BedWallA','BedWallB','OtherDoor','OtherTrim','Skirt','Pipe','LightFit','Shoe','Mail','Extinguisher','CableDrop','Debris','Sofa','Table','Shelf','Bed','ClosetRail'); h=0
for n,a in A.items():
    if n.startswith('GB_'):
        q=n[3:]; hide=('Trim' in q or any(q==k or (q.startswith(k) and q[len(k):] and (q[len(k):][0].isdigit() or q[len(k):][0]=='-')) for k in HIDE) or q in('SofaSeat','SofaBack','TableLeg','BedHead')); ce=q in('HallCeil','LivCeil'); c=a.static_mesh_component
        c.set_editor_property('visible',not(hide or ce)); c.set_editor_property('cast_shadow',(not hide) or ce); c.set_editor_property('cast_hidden_shadow',ce); h+=hide or ce
RESULT['hidden']=h
# ---- extra small fires: light only, no shadows, no flare
def sets(a,**k):
    for n,v in k.items(): a.set_editor_property(n,v)
    return a
def fire(n,x,y,z,**k):
    a=EAS.spawn_actor_from_class(cls('Blueprints/BP_FR_Fire'),V(x,y,z)); a.set_actor_label(n); a.set_folder_path('FRLook/Fire'); return sets(a,bCastsShadows=False,bAutoFlare=False,ContactRadius=8.0,RumbleVolume=0.0,**k)
fire('Fire_LivingShelf_Fake',1735,268,40,FireScale=.55,LightIntensity=700.0,LightRadius=360.0); fire('Fire_BranchFloor_Fake',928,150,8,FireScale=.42,LightIntensity=450.0,LightRadius=300.0)
sets(A['Fire_Branch'],LightIntensity=8200.0,LightRadius=1250.0,FireScale=1.25); sets(A['Fire_Living'],LightIntensity=9000.0,LightRadius=1200.0); sets(A['Fire_BranchBack_Fake'],LightIntensity=1300.0,RumbleVolume=0.0)
pv=A['PP_FireRescue']; s=pv.get_editor_property('settings')
for n,v in dict(auto_exposure_bias=-.35,auto_exposure_min_brightness=-1.6,auto_exposure_max_brightness=3.2).items(): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
pv.set_editor_property('settings',s)
# ---- outside: brick front, two burning windows upstairs, a cool street light falling in through the entrance
for n,a in A.items():
    if n.startswith('GB_ExitWall_') and 'Trim' not in n: a.static_mesh_component.set_material(0,load('Materials/MI_FR_Brick'))
    if n.startswith('GB_Window'): a.static_mesh_component.set_material(0,load('Materials/MI_FR_Char'))
for y0,y1 in ((-100,-52),(52,100)): wallx(0,y0,y1,['Wall'],1)
for i,(y,z) in enumerate(((-230,340),(60,340),(260,90))):
    put('DoorFrame',-12,y,z,0,(1,.9,.56),folder='Outside')
    if i<2: sets(fire('Fire_Window%d_Fake'%i,-34,y,z+2,FireScale=.62,LightIntensity=1500.0,LightRadius=430.0),bCastsShadows=True)
sl=EAS.spawn_actor_from_class(unreal.SpotLight,V(-430,70,330),unreal.MathLibrary.find_look_at_rotation(V(-430,70,330),V(110,-6,30))); sl.set_actor_label('LK_StreetLight'); sl.set_folder_path('FRLook/Outside'); lc=sl.spot_light_component; lc.set_mobility(unreal.ComponentMobility.MOVABLE); lc.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); lc.set_intensity(14.0); lc.set_light_color(unreal.LinearColor(.62,.78,1,1)); lc.set_editor_property('attenuation_radius',1100.0); lc.set_outer_cone_angle(34.0); lc.set_inner_cone_angle(12.0); lc.set_editor_property('source_radius',9.0)
# soft street spill through the open entrance, so both walls near the start read (no shadows: it stands in for bounce)
rl=EAS.spawn_actor_from_class(unreal.RectLight,V(-12,0,125),unreal.Rotator(roll=0,pitch=-4,yaw=0)); rl.set_actor_label('LK_EntranceFill'); rl.set_folder_path('FRLook/Outside'); rc=rl.get_component_by_class(unreal.RectLightComponent); rc.set_mobility(unreal.ComponentMobility.MOVABLE); rc.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); rc.set_intensity(.8); rc.set_light_color(unreal.LinearColor(.60,.76,1,1)); rc.set_editor_property('source_width',95.0); rc.set_editor_property('source_height',195.0); rc.set_editor_property('attenuation_radius',650.0); rc.set_cast_shadows(False); rc.set_editor_property('specular_scale',.4)
# closet: a thin warm rim from the burnt gap above the shelf, and what the helmet lamp would bounce off the floor (no shadows)
for n,at,cd,col,sh,rad in (('LK_ClosetRim',(2180,-40,158),.22,(1,.46,.17),True,150.),('LK_ClosetBounce',(2098,6,34),.13,(1,.86,.70),False,150.)):
    a=EAS.spawn_actor_from_class(unreal.PointLight,V(*at)); a.set_actor_label(n); a.set_folder_path('FRLook/Closet'); c=a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); c.set_intensity(cd); c.set_light_color(unreal.LinearColor(*col,1)); c.set_editor_property('attenuation_radius',rad); c.set_cast_shadows(sh); c.set_editor_property('source_radius',6.0); c.set_editor_property('specular_scale',.3)
# ---- the survivor in the level: make sure the placed actor carries the real mesh
sv=A['Survivor_Closet'].get_editor_property('mesh'); sk=load('Props/Human/SK_FR_Human'); sv.set_skinned_asset_and_update(sk); sv.set_editor_property('override_materials',[]); RESULT['surv']=str(sv.get_skinned_asset())
RESULT['save']=LES.save_current_level(); RESULT['n']=len(EAS.get_all_level_actors()); RESULT['count']=cnt
