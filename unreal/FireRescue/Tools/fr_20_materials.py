"""Grey-box materials: smoke and thermal post-process, surface colours, flame, wisp."""
MEL=unreal.MaterialEditingLibrary
MP=unreal.MaterialProperty
RESULT={'blend':[x for x in dir(unreal.BlendableLocation) if x.startswith('BL')]}
mpc=load('Materials/MPC_FR_Global')
def newmat(n):
    p=ROOT+'/Materials/'+n
    if EAL.does_asset_exist(p):
        m=load(p); MEL.delete_all_material_expressions(m); return m
    return AT.create_asset(n,ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
def ex(m,c,x=-600,y=0,**p):
    e=MEL.create_material_expression(m,c,x,y)
    for k,v in p.items(): e.set_editor_property(k,v)
    return e
def coll(m,n,y):
    e=ex(m,unreal.MaterialExpressionCollectionParameter,-900,y)
    e.set_editor_property('collection',mpc); e.set_editor_property('parameter_name',n); return e
def custom(m,code,inputs,out):
    c=ex(m,unreal.MaterialExpressionCustom,-300,0,code=code,output_type=out)
    ins=[]
    for n,_,_ in inputs:
        i=unreal.CustomInput(); i.set_editor_property('input_name',n); ins.append(i)
    c.set_editor_property('inputs',ins)
    for n,e,pin in inputs:
        if not MEL.connect_material_expressions(e,pin,c,n): raise Exception('connect '+n)
    return c
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
ST=unreal.SceneTextureId
def st(m,i,y): return ex(m,unreal.MaterialExpressionSceneTexture,-900,y,scene_texture_id=i)

SMOKE="""
float3 Ray = WP - Cam;
float Len = min(length(Ray), 3000.0);
float3 Dir = normalize(Ray);
float OD = 0; float GlowAcc = 0;
const int N = 10;
float Step = Len / N;
for (int i = 0; i < N; i++)
{
    float3 P = Cam + Dir * Step * (i + 0.5);
    float Inside = step(0.0, P.x) * step(-400.0, P.y);
    float H = smoothstep(Bottom, Top, P.z);
    float W = 0.85 + 0.3 * sin(P.x * 0.013 + T * 0.35 + sin(P.y * 0.021 + T * 0.2) * 1.5) * sin(P.z * 0.03 - T * 0.25);
    float Rho = (0.35 + Boost * H) * W * Inside * 0.00082 * Density;
    float Vis = exp(-OD);
    float DG = length(P - GlowPos.xyz) / 100.0;
    GlowAcc += Vis * Rho * Step * (1.0 / (1.0 + DG * DG));
    OD += Rho * Step;
}
float Tr = exp(-OD);
float3 Scatter = SmokeCol.rgb * (1.0 - Tr) + GlowCol.rgb * GlowAcc * (0.6 + 5.0 * Flare);
return Scene.rgb * Tr + Scatter;
"""
m=newmat('M_FR_PP_Smoke')
m.set_editor_property('material_domain',unreal.MaterialDomain.MD_POST_PROCESS)
loc=[x for x in RESULT['blend'] if 'BEFORE_BLOOM' in x] or [x for x in RESULT['blend'] if 'BEFORE_TONEMAPPING' in x or 'BEFORE_DOF' in x]
m.set_editor_property('blendable_location',getattr(unreal.BlendableLocation,loc[0]))
RESULT['smokeloc']=loc
cam=ex(m,unreal.MaterialExpressionCameraPositionWS,-900,100)
wp=ex(m,unreal.MaterialExpressionWorldPosition,-900,180)
c=custom(m,SMOKE,[('Scene',st(m,ST.PPI_POST_PROCESS_INPUT0,0),'Color'),('Cam',cam,''),('WP',wp,''),('T',ex(m,unreal.MaterialExpressionTime,-900,260),''),
 ('Density',coll(m,'SmokeDensity',340),''),('Boost',coll(m,'SmokeCeilingBoost',420),''),('Bottom',coll(m,'SmokeLayerBottom',500),''),('Top',coll(m,'SmokeLayerTop',580),''),
 ('SmokeCol',coll(m,'SmokeColor',660),''),('GlowPos',coll(m,'GlowPos',740),''),('GlowCol',coll(m,'GlowColor',820),''),('Flare',coll(m,'FlareGlow',900),'')],F3)
MEL.connect_material_property(c,'',MP.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); save(m)

THERM="""
if (Amt < 0.001) return Scene.rgb;
float Lum = dot(Scene.rgb, float3(0.3, 0.6, 0.1));
float Shade = saturate(dot(Nrm.rgb, normalize(float3(-0.5, 0.35, 0.8))) * 0.5 + 0.5);
float Fade = exp(-Depth.r / 1800.0);
float V = 0.03 + 0.13 * Shade * Fade + 0.35 * Lum;
float S = Sten.r;
bool Hidden = CD.r > Depth.r + 4.0;
float3 Col = V.xxx * float3(0.85, 0.95, 1.1);
if (S > 2.5) Col = lerp(Col, float3(0.10, 0.42, 0.55), Hidden ? 0.0 : 0.85);
else if (S > 1.5) Col = lerp(Col, float3(1, 1, 1), Hidden ? 0.25 : 1.0);
else if (S > 0.5) Col = (Hidden ? 0.72 : 0.86).xxx * float3(1.0, 0.93, 0.8);
float Tq = floor(T * 9.0);
float2 Cell = floor(UV * float2(640, 360));
uint3 Q = uint3(uint2(Cell), uint(abs(Tq)) & 1023u) * uint3(1664525u, 1013904223u, 2246822519u);
uint Hs = (Q.x ^ (Q.y >> 3) ^ Q.z) * 1103515245u; Hs ^= Hs >> 15; Hs *= 2654435761u; Hs ^= Hs >> 13;
float R = float(Hs & 65535u) / 65535.0;
Col += (R - 0.5) * 2.0 * Noise;
return lerp(Scene.rgb, saturate(Col), Amt);
"""
m=newmat('M_FR_PP_Thermal')
m.set_editor_property('material_domain',unreal.MaterialDomain.MD_POST_PROCESS)
loc=[x for x in RESULT['blend'] if 'AFTER_TONEMAPPING' in x]
m.set_editor_property('blendable_location',getattr(unreal.BlendableLocation,loc[0]))
uv=ex(m,unreal.MaterialExpressionScreenPosition,-900,500)
c=custom(m,THERM,[('Scene',st(m,ST.PPI_POST_PROCESS_INPUT0,0),'Color'),('Depth',st(m,ST.PPI_SCENE_DEPTH,100),'Color'),('CD',st(m,ST.PPI_CUSTOM_DEPTH,200),'Color'),
 ('Sten',st(m,ST.PPI_CUSTOM_STENCIL,300),'Color'),('Nrm',st(m,ST.PPI_WORLD_NORMAL,400),'Color'),('UV',uv,'ViewportUV'),('T',ex(m,unreal.MaterialExpressionTime,-900,600),''),
 ('Amt',coll(m,'Thermal',700),''),('Noise',coll(m,'ThermalNoise',800),'')],F3)
MEL.connect_material_property(c,'',MP.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); save(m)

m=newmat('M_FR_Greybox')
col=ex(m,unreal.MaterialExpressionVectorParameter,-600,0,parameter_name='Color',default_value=unreal.LinearColor(0.3,0.29,0.27,1))
ro=ex(m,unreal.MaterialExpressionScalarParameter,-600,250,parameter_name='Roughness',default_value=0.8)
MEL.connect_material_property(col,'',MP.MP_BASE_COLOR); MEL.connect_material_property(ro,'',MP.MP_ROUGHNESS)
MEL.recompile_material(m); save(m)
m=newmat('M_FR_FlameGB')
m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('two_sided',True)
col=ex(m,unreal.MaterialExpressionVectorParameter,-600,0,parameter_name='Color',default_value=unreal.LinearColor(1.0,0.28,0.04,1))
pw=ex(m,unreal.MaterialExpressionScalarParameter,-600,250,parameter_name='Glow',default_value=6.0)
mu=ex(m,unreal.MaterialExpressionMultiply,-300,0)
MEL.connect_material_expressions(col,'',mu,'A'); MEL.connect_material_expressions(pw,'',mu,'B')
MEL.connect_material_property(mu,'',MP.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); save(m)
m=newmat('M_FR_WispGB')
m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
col=ex(m,unreal.MaterialExpressionVectorParameter,-600,0,parameter_name='Color',default_value=unreal.LinearColor(0.02,0.018,0.016,1))
op=ex(m,unreal.MaterialExpressionScalarParameter,-600,250,parameter_name='Opacity',default_value=0.35)
MEL.connect_material_property(col,'',MP.MP_EMISSIVE_COLOR); MEL.connect_material_property(op,'',MP.MP_OPACITY)
MEL.recompile_material(m); save(m)
for n,c,r in [('Wall',(0.33,0.30,0.25),.85),('Floor',(0.12,0.10,0.085),.7),('Ceiling',(0.36,0.35,0.33),.9),('Door',(0.20,0.11,0.06),.6),('DoorOther',(0.13,0.15,0.14),.6),('Trim',(0.22,0.2,0.17),.6),('Char',(0.018,0.016,0.015),.95),('Metal',(0.25,0.25,0.26),.35),('Red',(0.30,0.025,0.02),.4),('Blanket',(0.16,0.17,0.19),.55),('Glove',(0.09,0.075,0.05),.8),('Sleeve',(0.17,0.14,0.08),.9),('Fabric',(0.08,0.07,0.075),.95),('Night',(0.02,0.022,0.028),.9),('Paper',(0.5,0.47,0.4),.9)]:
    p=ROOT+'/Materials/MI_FR_'+n
    mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_FR_'+n,ROOT+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi,load('Materials/M_FR_Greybox'))
    MEL.set_material_instance_vector_parameter_value(mi,'Color',unreal.LinearColor(*c,1)); MEL.set_material_instance_scalar_parameter_value(mi,'Roughness',r)
    save(mi)
