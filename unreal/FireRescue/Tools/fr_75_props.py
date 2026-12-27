"""Stage 5: import the Blender props (Saved/FR_Work/props), build the shared prop material and one instance per texture set. builtins.FR_ONLY = [folder,...] limits it."""
import os,builtins
W=TOOLS+'/../Saved/FR_Work/props/'; RESULT={}; MEL=unreal.MaterialEditingLibrary; MP=unreal.MaterialProperty; SMT=unreal.MaterialSamplerType; TC=unreal.TextureCompressionSettings
only_=getattr(builtins,'FR_ONLY',None); dirs=[d for d in sorted(os.listdir(W)) if d not in ('survivor','human') and (not only_ or d in only_)]
def task(f,dest,mesh):
    t=unreal.AssetImportTask(); t.filename=os.path.abspath(f); t.destination_path=ROOT+dest; t.automated=True; t.replace_existing=True; t.save=False
    if mesh:
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_materials=False; o.import_textures=False; o.import_as_skeletal=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type=False
        d=o.static_mesh_import_data; d.set_editor_property('combine_meshes',True); d.set_editor_property('auto_generate_collision',False); t.options=o
    return t
def master():
    p=ROOT+'/Props/M_FR_Prop'; m=load(p) if EAL.does_asset_exist(p) else AT.create_asset('M_FR_Prop',ROOT+'/Props',unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); Y=[0]
    def ex(c,**k):
        Y[0]+=140; e=MEL.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),-900,Y[0]); [e.set_editor_property(a,b) for a,b in k.items()]; return e
    def tx(n,t,s): return ex('TextureSampleParameter2D',parameter_name=n,texture=load(t),sampler_type=s)
    b,o,n=tx('BaseColor','Props/Door/T_FR_Door_BC',SMT.SAMPLERTYPE_COLOR),tx('ORM','Props/Door/T_FR_Door_ORM',SMT.SAMPLERTYPE_MASKS),tx('Normal','Props/Door/T_FR_Door_N',SMT.SAMPLERTYPE_NORMAL)
    c=ex('Custom',code="float3 c = B * Tint; float a = smoothstep(0.35, 0.9, N.z) * smoothstep(0.42, 0.66, N3.SampleLevel(N3Sampler, P / 41.0, 0).r * 0.6 + N3.SampleLevel(N3Sampler, P / 9.0, 0).b * 0.4) * Ash; Rough = lerp(saturate(R + RoughAdd), 0.95, a); return lerp(c, float3(0.085, 0.080, 0.075), a * 0.8);",output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins=[('B',(b,'RGB')),('R',(o,'G')),('Tint',(ex('VectorParameter',parameter_name='Tint',default_value=unreal.LinearColor(1,1,1,1)),'')),('N',(ex('VertexNormalWS'),'')),('P',(ex('WorldPosition'),'')),('N3',(ex('TextureObjectParameter',parameter_name='Noise',texture=load('FX/VT_FR_Noise'),sampler_type=SMT.SAMPLERTYPE_LINEAR_COLOR),'')),('Ash',(ex('ScalarParameter',parameter_name='AshAmount',default_value=.6),'')),('RoughAdd',(ex('ScalarParameter',parameter_name='RoughnessAdd',default_value=0.),''))]
    l=[]
    for k,_ in ins: i=unreal.CustomInput(); i.set_editor_property('input_name',k); l.append(i)
    c.set_editor_property('inputs',l); q=unreal.CustomOutput(); q.set_editor_property('output_name','Rough'); q.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT1); c.set_editor_property('additional_outputs',[q])
    for k,(e,pn) in ins:
        if not MEL.connect_material_expressions(e,pn,c,k): raise Exception('pin '+k)
    f=ex('MaterialFunctionCall'); f.set_material_function(load('Materials/MF_FR_CharSoot'))
    for e,pn,i in ((c,'return','BaseColor'),(c,'Rough','Roughness'),(ex('ScalarParameter',parameter_name='CharSootAmount',default_value=.8),'','Amount')):
        if not MEL.connect_material_expressions(e,pn,f,i): raise Exception('soot '+i)
    for e,pn,pr in ((f,'BaseColor',MP.MP_BASE_COLOR),(f,'Roughness',MP.MP_ROUGHNESS),(f,'Specular',MP.MP_SPECULAR),(o,'B',MP.MP_METALLIC),(o,'R',MP.MP_AMBIENT_OCCLUSION),(n,'RGB',MP.MP_NORMAL)):
        if not MEL.connect_material_property(e,pn,pr): raise Exception(str(pr))
    m.set_editor_property('two_sided',True); m.set_editor_property('used_with_nanite',True); m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('used_with_morph_targets',True); MEL.recompile_material(m); save(m); return m
PM=master() if (not only_ or not EAL.does_asset_exist(ROOT+'/Props/M_FR_Prop') or getattr(builtins,'FR_MASTER',False)) else load('Props/M_FR_Prop')
def instance(n,tex,folder,**k):
    p=ROOT+'/Props/'+folder+'/MI_FR_'+n; mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_FR_'+n,ROOT+'/Props/'+folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,PM)
    for a,s in (('BaseColor','BC'),('ORM','ORM'),('Normal','N')): MEL.set_material_instance_texture_parameter_value(mi,a,load('Props/%s/T_FR_%s_%s'%(folder,tex,s)))
    for a,v in k.items():
        if isinstance(v,tuple): MEL.set_material_instance_vector_parameter_value(mi,a,unreal.LinearColor(*v,1))
        else: MEL.set_material_instance_scalar_parameter_value(mi,a,v)
    save(mi); return mi
SLOT={'Wall':'MI_FR_Wall','Trim':'MI_FR_Trim','Plaster':'MI_FR_Plaster','Rubble':'MI_FR_Rubble','Char':'MI_FR_Timber','Floor':'MI_FR_Floor','Screed':'MI_FR_Screed','Ceiling':'MI_FR_Ceiling','Paint':'MI_FR_Plaster','Metal':'MI_FR_Metal','Cable':'MI_FR_Cable','Ash':'MI_FR_Ash','Lath':'MI_FR_Lath','Void':'M_FR_Void'}
if not EAL.does_asset_exist(ROOT+'/Materials/M_FR_Void'):      # the dark behind a hole: gives back no light at all
    vm=AT.create_asset('M_FR_Void',ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew()); vm.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT); vm.set_editor_property('used_with_nanite',True); MEL.recompile_material(vm); save(vm)
for n,col,ro in (('Plaster',(.36,.335,.285),.93),('Screed',(.085,.078,.066),.9),('Cable',(.018,.017,.016),.55),('Ash',(.075,.070,.064),.97),('Lath',(.150,.100,.058),.92)):
    p=ROOT+'/Materials/MI_FR_'+n; mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_FR_'+n,ROOT+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,load('Materials/M_FR_Surface')); MEL.set_material_instance_vector_parameter_value(mi,'Color',unreal.LinearColor(*col,1)); MEL.set_material_instance_scalar_parameter_value(mi,'Roughness',ro); MEL.set_material_instance_scalar_parameter_value(mi,'Kind',3.); save(mi)
PARAM={'Axe':dict(Tint=(.50,.49,.48),CharSootAmount=0.,AshAmount=.0),'Glove':dict(Tint=(.34,.40,.50),CharSootAmount=0.,AshAmount=.0),'Sofa':dict(CharSootAmount=.06,AshAmount=.06),'Bed':dict(CharSootAmount=.25,AshAmount=.15),'Doormat':dict(AshAmount=.25),'Closet':dict(Tint=(1.7,1.7,1.7),CharSootAmount=.5),'Light':dict(CharSootAmount=.72)}
SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for d in dirs:
    fs=sorted(os.listdir(W+d)); folder='Kit' if d in('wall','floor','ceiling','trim','pipes','debris') else d.capitalize()
    ts=[task(W+d+'/'+f,'/Props/'+folder,f.endswith('.fbx')) for f in fs if (f.startswith('SM_') and f.endswith('.fbx')) or (f.startswith('T_') and f.endswith('.png'))]; AT.import_asset_tasks(ts)
    for f in fs:
        if f.startswith('T_') and f.endswith('.png'):
            a=load('Props/%s/%s'%(folder,f[:-4])); n=a.get_name(); a.set_editor_property('srgb',n.endswith('_BC')); a.set_editor_property('compression_settings',TC.TC_NORMALMAP if n.endswith('_N') else TC.TC_DEFAULT if n.endswith('_BC') else TC.TC_MASKS); save(a)
    for f in fs:
        if f.startswith('SM_') and f.endswith('.fbx'):
            a=load('Props/%s/%s'%(folder,f[:-4])); key=f[6:-4]; mi=None
            if folder!='Kit': mi=instance(key,key,folder,**PARAM.get(key,{}))
            for i,s in enumerate(a.static_materials):
                k=str(s.material_slot_name).split('.')[0]; a.set_material(i,mi or load('Materials/'+SLOT[k]))
            ns=a.get_editor_property('nanite_settings'); ns.set_editor_property('enabled',a.get_num_triangles(0)>2500 and key not in('Glove','Axe')); a.set_editor_property('nanite_settings',ns); a.post_edit_change() if hasattr(a,'post_edit_change') else None
            if key=='IntDoor': SMS.remove_collisions(a); SMS.add_simple_collisions(a,unreal.ScriptCollisionShapeType.BOX)
            b=a.get_bounds(); RESULT[key]=[a.get_num_triangles(0),[round(2*q) for q in b.box_extent.to_tuple()],[round(q) for q in b.origin.to_tuple()],[str(s.material_slot_name) for s in a.static_materials]]; save(a)
