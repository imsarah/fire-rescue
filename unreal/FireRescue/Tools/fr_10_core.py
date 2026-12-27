"""Input mappings, data asset classes, layout data, material parameter collection, savegame."""
imc=load('Input/IMC_FR_Default')
imc.unmap_all()
def key(n):
    k=unreal.Key(); k.import_text(n); return k
def mod(c,**p):
    m=unreal.new_object(c,imc)
    for a,v in p.items(): m.set_editor_property(a,v)
    return m
YXZ=unreal.InputAxisSwizzle.YXZ
neg=lambda:mod(unreal.InputModifierNegate)
sw=lambda:mod(unreal.InputModifierSwizzleAxis,order=YXZ)
plan=[('Move','W',[sw]),('Move','S',[neg,sw]),('Move','D',[]),('Move','A',[neg]),
 ('Look','Mouse2D',[lambda:mod(unreal.InputModifierNegate,x=False,y=True,z=False)]),
 ('Crouch','C',[]),('Crouch','LeftControl',[]),('Interact','E',[]),('Swing','LeftMouseButton',[]),('Thermal','T',[]),('Restart','R',[])]
for a,k,ms in plan: imc.map_key(load('Input/IA_FR_'+a),key(k))
km=imc.get_editor_property('default_key_mappings')
arr=list(km.get_editor_property('mappings'))
for m,(a,k,ms) in zip(arr,plan): m.set_editor_property('modifiers',[f() for f in ms])
km.set_editor_property('mappings',arr)
imc.set_editor_property('default_key_mappings',km)
save(imc)
RESULT={'map':[(m.action.get_name(),m.key.export_text(),[x.get_class().get_name() for x in m.modifiers]) for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')]}

PDA=unreal.PrimaryDataAsset.static_class()
L=await bp('Data/PDA_FR_Layout',PDA)
layout=[('HallLength',1400),('HallWidth',200),('HallHeight',270),('WallThickness',10),('DoorWidth',100),('DoorHeight',215),
 ('BranchStartX',900),('BranchWidth',160),('BranchDepth',260),
 ('LivingDepth',360),('LivingMinY',-130),('LivingMaxY',300),
 ('BedroomDepth',300),('BedroomMinY',-190),('BedroomMaxY',220),('BedroomDoorY',90),
 ('ClosetDepth',110),('ClosetWidth',150),('ExteriorDepth',700),('ExteriorWidth',900)]
for n,v in layout: await var(L,n,'Float',v,'Layout (cm)',edit=True)
RESULT['L']=await comp(L)
S=await bp('Data/PDA_FR_SurvivorData',PDA)
for n,t,v in [('SurvivorName','String','Neighbour'),('WalkSpeed','Float',210),('FollowDistance','Float',130),('KnockInterval','Float',4.5),('KnockVolume','Float',1.0),('BlanketColor','LinearColor',None),('BodyMesh','StaticMesh Object Reference',None)]:
    await var(S,n,t,v,'Survivor',edit=True)
RESULT['S']=await comp(S)
R=await bp('Data/PDA_FR_ReviewCameras',PDA)
for n,t in [('CameraNames','Array of Name'),('CameraTransforms','Array of Transform Structure'),('CameraStates','Array of String')]: await var(R,n,t,None,'Review',edit=True)
RESULT['R']=await comp(R)
G=await bp('Core/BP_FR_SaveGame',unreal.SaveGame.static_class())
await var(G,'BestTime','Float',0.0,'Save'); await var(G,'TotalSaved','Integer',0,'Save')
RESULT['G']=await comp(G)
def da(path,k):
    full=ROOT+'/'+path
    if EAL.does_asset_exist(full): return load(full)
    f=unreal.DataAssetFactory(); f.set_editor_property('data_asset_class',cls(k))
    folder,n=full.rsplit('/',1)
    return AT.create_asset(n,folder,None,f)
for a,k in [('Data/DA_FR_Layout','Data/PDA_FR_Layout'),('Data/DA_FR_Survivor_Closet','Data/PDA_FR_SurvivorData'),('Data/DA_FR_ReviewCameras','Data/PDA_FR_ReviewCameras')]:
    x=da(a,k); save(x); RESULT[a]=str(x)
load('Data/DA_FR_Survivor_Closet').set_editor_property('BlanketColor',unreal.LinearColor(0.16,0.17,0.19,1)); save(load('Data/DA_FR_Survivor_Closet'))
RESULT['hall']=load('Data/DA_FR_Layout').get_editor_property('HallLength')

mp=ROOT+'/Materials/MPC_FR_Global'
if not EAL.does_asset_exist(mp): AT.create_asset('MPC_FR_Global',ROOT+'/Materials',unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())
M=load(mp)
def sp(n,v):
    c=unreal.CollectionScalarParameter(); c.set_editor_property('parameter_name',n); c.set_editor_property('default_value',v); return c
def vp(n,v):
    c=unreal.CollectionVectorParameter(); c.set_editor_property('parameter_name',n); c.set_editor_property('default_value',unreal.LinearColor(*v)); return c
if not M.get_editor_property('scalar_parameters'):
    M.set_editor_property('scalar_parameters',[sp('SmokeDensity',1.0),sp('SmokeCeilingBoost',4.0),sp('SmokeLayerBottom',95.0),sp('SmokeLayerTop',235.0),sp('Thermal',0.0),sp('ThermalNoise',0.05),sp('FlareGlow',0.0),sp('LowAir',0.0),sp('MaskOn',1.0)])
    M.set_editor_property('vector_parameters',[vp('SmokeColor',(0.012,0.010,0.009,1)),vp('GlowPos',(950,130,60,0)),vp('GlowColor',(1.0,0.32,0.07,1))])
save(M)
RESULT['mpc']=[str(x.get_editor_property('parameter_name')) for x in M.get_editor_property('scalar_parameters')]
