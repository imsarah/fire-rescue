"""Survivor: import the MakeHuman person (own skeleton, blanket bones, 4 clips), build materials and the animation Blueprint, put it on BP_FR_Survivor. Runs fr_41 at the end. The A1 sculpt stays in Props/Survivor as a fallback."""
import os
W=TOOLS+'/../Saved/FR_Work/props/human/'; D='/Props/Human'; RESULT={}; MEL=unreal.MaterialEditingLibrary; TC=unreal.TextureCompressionSettings; FT=unreal.FBXImportType; MP=unreal.MaterialProperty; SMT=unreal.MaterialSamplerType
CLIPS=('Shelter','Rise','Idle','Follow')
def task(f,skel=None,anim=False):
    t=unreal.AssetImportTask(); t.filename=os.path.abspath(W+f); t.destination_path=ROOT+D; t.automated=True; t.replace_existing=True; t.save=False
    if f.endswith('.fbx'):
        o=unreal.FbxImportUI(); o.import_materials=False; o.import_textures=False; o.automated_import_should_detect_type=False; o.import_as_skeletal=True; o.create_physics_asset=False; o.mesh_type_to_import=FT.FBXIT_ANIMATION if anim else FT.FBXIT_SKELETAL_MESH; o.import_mesh=not anim; o.import_animations=anim
        if skel: o.skeleton=skel
        if anim: o.anim_sequence_import_data.set_editor_property('import_uniform_scale',100.0)     # clips without a mesh arrive in metres
        t.options=o
    return t
T=[f for f in sorted(os.listdir(W)) if f.startswith('T_') and f.endswith('.png')]; AT.import_asset_tasks([task(f) for f in T])
for f in T:
    a=load('Props/Human/'+f[:-4]); n=a.get_name(); a.set_editor_property('srgb',n.endswith('_BC')); a.set_editor_property('compression_settings',TC.TC_NORMALMAP if n.endswith('_N') else TC.TC_DEFAULT if n.endswith('_BC') else TC.TC_MASKS); save(a)
AT.import_asset_tasks([task('SK_FR_Human.fbx')]); sk=load('Props/Human/SK_FR_Human'); skel=sk.get_editor_property('skeleton'); save(skel)
AT.import_asset_tasks([task('A_FR_Human_%s.fbx'%k,skel,True) for k in CLIPS])
L=[x.split('.')[0] for x in EAL.list_assets(ROOT+D)]; clip={}
for x in L:
    a=load(x)
    if isinstance(a,unreal.AnimSequence):
        k=[c for c in CLIPS if c in a.get_name()][0]; clip[k]=a; save(a)
RESULT['clips']={k:[a.get_path_name(),round(a.get_play_length(),2)] for k,a in clip.items()}
# ---- hair, brows and lashes: masked cards
p=ROOT+D+'/M_FR_HumanHair'; m=load(p) if EAL.does_asset_exist(p) else AT.create_asset('M_FR_HumanHair',ROOT+D,unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m)
def ex(c,y,**k): e=MEL.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),-600,y); [e.set_editor_property(a,b) for a,b in k.items()]; return e
t=ex('TextureSampleParameter2D',0,parameter_name='BaseColor',texture=load('Props/Human/T_FR_HumanHair_BC'),sampler_type=SMT.SAMPLERTYPE_COLOR); r=ex('ScalarParameter',300,parameter_name='Roughness',default_value=.72); s=ex('ScalarParameter',400,parameter_name='Specular',default_value=.22)
m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value',.38); m.set_editor_property('two_sided',True); m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('dithered_lod_transition',False)
for e,pn,q in ((t,'RGB',MP.MP_BASE_COLOR),(t,'A',MP.MP_OPACITY_MASK),(r,'',MP.MP_ROUGHNESS),(s,'',MP.MP_SPECULAR)):
    if not MEL.connect_material_property(e,pn,q): raise Exception(str(q))
MEL.recompile_material(m); save(m)
def inst(n,parent,tex,**k):
    p=ROOT+D+'/MI_FR_Human'+n; mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_FR_Human'+n,ROOT+D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,parent)
    for a,b in tex.items(): MEL.set_material_instance_texture_parameter_value(mi,a,load('Props/Human/T_FR_Human'+b))
    for a,v in k.items(): MEL.set_material_instance_vector_parameter_value(mi,a,unreal.LinearColor(*v,1)) if isinstance(v,tuple) else MEL.set_material_instance_scalar_parameter_value(mi,a,v)
    save(mi); return mi
PM=load('Props/M_FR_Prop'); MI={}; TINT={'Sweater':(.28,.62,1.3),'Trousers':(.42,.37,.31)}      # dull rust and slate, never pure red or blue
for n,nm,ash in (('Skin','Skin_N',0.),('Sweater','Sweater_N',.10),('Trousers','Trousers_N',.06),('Shoes','Shoes_N',.08),('Eyes','Flat_N',0.),('Blanket','Blanket_N',.12)): MI[n]=inst(n,PM,{'BaseColor':n+'_BC','ORM':n+'_ORM','Normal':nm},CharSootAmount=0.,AshAmount=ash,Tint=TINT.get(n,(1.,1.,1.)))
MI['Wrap']=inst('Wrap',PM,{'BaseColor':'Wrap_BC','ORM':'Blanket_ORM','Normal':'Blanket_N'},CharSootAmount=0.,AshAmount=.05)
for n in ('Hair','Brows','Lashes'): MI[n]=inst(n,m,{'BaseColor':n+'_BC'})
ms=sk.get_editor_property('materials'); RESULT['slots']=[]
for i in range(len(ms)):
    q=ms[i]; k=str(q.get_editor_property('material_slot_name')).replace('M_','').split('.')[0]; RESULT['slots'].append(k); q.set_editor_property('material_interface',MI[k]); ms[i]=q
sk.set_editor_property('materials',ms); save(sk); b=sk.get_bounds(); RESULT['bounds']=[str(b.origin),str(b.box_extent)]
# ---- animation Blueprint: shelter -> get up -> idle <-> follow, all cross-faded
ap=ROOT+'/Blueprints/ABP_FR_Survivor'
if EAL.does_asset_exist(ap): ab=load(ap)
else: f=unreal.AnimBlueprintFactory(); f.set_editor_property('target_skeleton',skel); f.set_editor_property('parent_class',unreal.AnimInstance); ab=AT.create_asset('ABP_FR_Survivor',ROOT+'/Blueprints',None,f)
await var(ab,'RiseTime','Float',0.0,'State','Seconds into the getting-up clip; set by BP_FR_Survivor'); await var(ab,'Speed','Float',0.0,'State','Ground speed in cm/s; set by BP_FR_Survivor'); await var(ab,'FollowRate','Float',1.0,'State','Play rate of the walk; set by BP_FR_Survivor'); await comp(ab)
c={k:a.get_path_name() for k,a in clip.items()}
# clip seconds as designed; the rate corrects a file that was exported at another frame rate
for k,t_ in (('Shelter',4.),('Rise',3.),('Idle',3.),('Follow',25/30.)): c['r'+k]='%.4f'%(clip[k].get_play_length()/t_)
RESULT['rates']={k:v for k,v in c.items() if k[0]=='r'}
r=await CT('AnimBlueprintToolset.AnimBlueprintDslToolset.Write',assetPath=ab.get_path_name(),dsl="""
(animgraph `AnimGraph`
  (bind Body (`StateMachine` :`Machine` `Survivor`))
  (bind Output (`Root` :`Result` Body)))
(statemachine `Survivor`
  (entry `Shelter`)
  (state `Shelter` (bind Clip (`SequencePlayer` :`Sequence` "%(Shelter)s" :`PlayRate` %(rShelter)s)) (bind Out (`StateResult` :`Result` Clip)))
  (state `Rise` (bind Clip (`SequenceEvaluator` :`Sequence` "%(Rise)s" :`ExplicitTime` (* (`self.RiseTime`) %(rRise)s))) (bind Out (`StateResult` :`Result` Clip)))
  (state `Idle` (bind Clip (`SequencePlayer` :`Sequence` "%(Idle)s" :`PlayRate` %(rIdle)s)) (bind Out (`StateResult` :`Result` Clip)))
  (state `Follow` (bind Clip (`SequencePlayer` :`Sequence` "%(Follow)s" :`PlayRate` (* (`self.FollowRate`) %(rFollow)s))) (bind Out (`StateResult` :`Result` Clip)))
  (transition `Shelter` `Rise` :`CrossfadeDuration` 0.3 (rule (> (`self.RiseTime`) 0.01)))
  (transition `Rise` `Idle` :`CrossfadeDuration` 0.2 (rule (> (`self.RiseTime`) 2.95)))
  (transition `Idle` `Follow` :`CrossfadeDuration` 0.3 (rule (> (`self.Speed`) 12.0)))
  (transition `Follow` `Idle` :`CrossfadeDuration` 0.35 (rule (<= (`self.Speed`) 12.0))))
"""%c); RESULT['abp']=str(r)[:600]; RESULT['abpc']=str(await comp(ab))[:400]
# ---- on the survivor Blueprint
SU=load('Blueprints/BP_FR_Survivor')
await var(SU,'NoticeDistance','Float',300.0,'Tuning|Survivor','Looks up when the player is this close (cm) and in plain view',True); await var(SU,'FollowClipSpeed','Float',150.0,'Tuning|Survivor','Ground speed in cm/s at which the walk clip matches the feet',True); await comp(SU)
await fr_lib.run('fr_41_world_logic.py',call_tool)
def dress(m):
    m.set_skinned_asset_and_update(sk); m.set_editor_property('animation_mode',unreal.AnimationMode.ANIMATION_BLUEPRINT); m.set_anim_instance_class(cls('Blueprints/ABP_FR_Survivor')); m.set_editor_property('override_materials',[]); m.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
do=unreal.get_default_object(cls('Blueprints/BP_FR_Survivor')); do.set_editor_property('RiseSeconds',2.6); m_=do.get_editor_property('mesh'); dress(m_); m_.set_editor_property('render_custom_depth',True); m_.set_editor_property('custom_depth_stencil_value',1); RESULT['c2']=str(await comp(SU))[:300]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label()=='Survivor_Closet': dress(a.get_editor_property('mesh')); a.set_editor_property('RiseSeconds',2.6); RESULT['placed']=[str(a.get_actor_location()),str(a.get_actor_rotation()),str(a.get_editor_property('mesh').get_skinned_asset().get_name())]
