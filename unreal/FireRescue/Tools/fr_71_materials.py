"""Stage 4 look: reusable char/soot layer, hallway surfaces, door, flames, embers, chips, lamp dirt, raymarched smoke."""
MEL=unreal.MaterialEditingLibrary; MP=unreal.MaterialProperty; RESULT={}
O=unreal.CustomMaterialOutputType; F1,F2,F3,F4=O.CMOT_FLOAT1,O.CMOT_FLOAT2,O.CMOT_FLOAT3,O.CMOT_FLOAT4
E_=lambda n:getattr(unreal,'MaterialExpression'+n)
ST=unreal.SceneTextureId; SMT=unreal.MaterialSamplerType
mpc=load('Materials/MPC_FR_Global')
# ---- shared parameters
def addp(kind,rows):
    k=kind+'_parameters'; have=[p for p in mpc.get_editor_property(k) if str(p.get_editor_property('parameter_name'))!='BodyHead']; names=[str(p.get_editor_property('parameter_name')) for p in have]
    for n,v in rows:
        if n in names: have[names.index(n)].set_editor_property('default_value',v if kind=='scalar' else unreal.LinearColor(*v)); continue
        p=(unreal.CollectionScalarParameter if kind=='scalar' else unreal.CollectionVectorParameter)(); p.set_editor_property('parameter_name',n); p.set_editor_property('default_value',v if kind=='scalar' else unreal.LinearColor(*v)); have.append(p)
    mpc.set_editor_property(k,have)
addp('scalar',[('PullA',0.0),('PullB',0.0),('DoorOpen',0.0),('LampScatter',0.0),('SmokeSpeed',1.0),('ThermalNoise',.055),('ThermalZoom',1.75),('SmokeGlow',1.15),('HeatHaze',1.0),('SmokeDensity',1.25),('SmokeCeilingBoost',9.0),('SmokeLayerBottom',158.0),('SmokeLayerTop',206.0)])
addp('vector',[('FireA',(985,172,90,1)),('FireB',(1640,232,90,.35)),('BodyRoot',(2152,0,2,0)),('BodyDir',(-1,0,0,0)),*[('Joint%d'%i,(2152,0,60,1)) for i in range(13)],('SmokeColor',(.020,.0165,.014,1)),('GlowColor',(1.0,.40,.13,1))])
save(mpc)
class G:
    """Small graph helper for a Material or MaterialFunction."""
    def __init__(s,n,folder='Materials',fn=False,**p):
        path=ROOT+'/'+folder+'/'+n; s.fn=fn; s.y=0
        if EAL.does_asset_exist(path): s.m=load(path)
        else: s.m=AT.create_asset(n,ROOT+'/'+folder,unreal.MaterialFunction if fn else unreal.Material,unreal.MaterialFunctionFactoryNew() if fn else unreal.MaterialFactoryNew())
        (MEL.delete_all_material_expressions_in_function if fn else MEL.delete_all_material_expressions)(s.m)
        for k,v in p.items(): s.m.set_editor_property(k,v)
    def ex(s,c,x=-900,**p):
        s.y+=90; e=(MEL.create_material_expression_in_function if s.fn else MEL.create_material_expression)(s.m,E_(c),x,s.y)
        for k,v in p.items(): e.set_editor_property(k,v)
        return e
    def col(s,n): return s.ex('CollectionParameter',collection=mpc,parameter_name=n)
    def sc(s,n,v,g='Look'): return s.ex('ScalarParameter',parameter_name=n,default_value=v,group=g)
    def vec(s,n,v): return s.ex('VectorParameter',parameter_name=n,default_value=unreal.LinearColor(*v,1))
    def tex(s,n,t,st): return s.ex('TextureObjectParameter',parameter_name=n,texture=load(t),sampler_type=st)
    def smp(s,n,t,st): return s.ex('TextureSampleParameter2D',parameter_name=n,texture=load(t),sampler_type=st)
    def cu(s,code,ins,out,extra=()):
        c=s.ex('Custom',-300,code=code,output_type=out); l=[]
        for n in ins: i=unreal.CustomInput(); i.set_editor_property('input_name',n); l.append(i)
        c.set_editor_property('inputs',l); a=[]
        for n,t in extra: q=unreal.CustomOutput(); q.set_editor_property('output_name',n); q.set_editor_property('output_type',t); a.append(q)
        if a: c.set_editor_property('additional_outputs',a)
        for n,(e,pin) in {k:(v if isinstance(v,tuple) else (v,'')) for k,v in ins.items()}.items():
            if not MEL.connect_material_expressions(e,pin,c,n): raise Exception('connect '+n+' '+pin)
        return c
    def link(s,e,pin,prop):
        if not MEL.connect_material_property(e,pin,getattr(MP,'MP_'+prop)): raise Exception('prop '+prop)
    def done(s):
        if s.fn: MEL.update_material_function(s.m)
        else: MEL.recompile_material(s.m)
        save(s.m); return s.m
VT='FX/VT_FR_Noise'; LC=SMT.SAMPLERTYPE_LINEAR_COLOR; MK=SMT.SAMPLERTYPE_MASKS; NM=SMT.SAMPLERTYPE_NORMAL; VLC=LC

# ---- MF_FR_CharSoot: one reusable layer. Put it on top of any material; it knows where the fires are.
g=G('MF_FR_CharSoot',fn=True)
def fin(n,t,pv,i): return g.ex('FunctionInput',input_name=n,input_type=getattr(unreal.FunctionInputType,'FUNCTION_INPUT_'+t),preview_value=unreal.Vector4f(*pv,0) if hasattr(unreal,'Vector4f') else unreal.Vector4(*pv,0),use_preview_value_as_default=True,sort_priority=i)
ib=fin('BaseColor','VECTOR3',(.3,.3,.3),0); ir=fin('Roughness','SCALAR',(.6,0,0),1); ia=fin('Amount','SCALAR',(1,0,0),2)
wp=g.ex('WorldPosition'); nt=g.ex('TextureObject',texture=load(VT),sampler_type=VLC); gm=g.ex('TextureObject',texture=load('FX/T_FR_Grime'),sampler_type=LC); vn=g.ex('VertexNormalWS')
SOOT="""
float n = N3.SampleLevel(N3Sampler, P / 310.0, 0).r;
float3 m = N3.SampleLevel(N3Sampler, P / 83.0, 0).rgb;
float3 f = N3.SampleLevel(N3Sampler, P / 23.0, 0).rgb;
float3 f2 = N3.SampleLevel(N3Sampler, float3(P.y * 0.8 + P.z * 0.6, P.x * 0.94 - P.y * 0.34, P.z * 0.8 - P.x * 0.6) / 41.7 + m * 0.35, 0).rgb;
f = saturate((lerp(f, f2, smoothstep(0.35, 0.65, m.g)) * 0.62 + f2.brg * 0.38 - 0.5) * 1.3 + 0.5);
float w = (n - 0.5) * 1.6 + (m.r - 0.5) * 0.9 + (f.b - 0.5) * 0.25;
bool hall = P.x < 1412.0; bool side_ = P.y > 101.0 && hall;
float vert = abs(VN.z) < 0.5 ? 1.0 : 0.0; float along = abs(VN.x) > 0.6 ? P.y : P.x;
// SMOKE LINE: hot smoke banks down from the ceiling and stops at a fairly sharp, slightly wavy level
float nearA = exp(-abs(P.x - 985.0) / 380.0);
float L = hall ? lerp(lerp(196.0, 168.0, saturate(P.x / 700.0)), 139.0, nearA) : (P.x < 1772.0 ? 128.0 : (P.x < 2110.0 ? 166.0 : 206.0));
L += (n - 0.5) * 34.0 + (m.r - 0.5) * 11.0 + (f.r - 0.5) * 4.0;
float d = P.z - L;
float edge = smoothstep(-13.0, 10.0, d + (m.b - 0.5) * 16.0); float full = saturate(d / 95.0);
float band = edge * lerp(0.86, 1.0, smoothstep(0.0, 0.75, full)) + 0.20 * smoothstep(-46.0, 0.0, d) * (1 - edge);
// second, older tide mark a little lower
band = max(band, 0.16 * smoothstep(-19.0 + (m.g - 0.5) * 9.0, -16.0 + (m.g - 0.5) * 9.0, d));
// water runs: a few groups of drips that wander, thin out and stop at different heights (never full-height straight lines)
float al = along + (N3.SampleLevel(N3Sampler, float3(along / 140.0, P.z / 95.0, 0.13), 0).r - 0.5) * 13.0 + (N3.SampleLevel(N3Sampler, float3(along / 60.0, P.z / 31.0, 0.61), 0).g - 0.5) * 4.0;
float pres = smoothstep(0.56, 0.70, N3.SampleLevel(N3Sampler, float3(along / 290.0, 0.45, 0.87), 0).g);
float c1 = N3.SampleLevel(N3Sampler, float3(al / 27.0, 0.31, 0.7), 0).b, c2 = N3.SampleLevel(N3Sampler, float3(al / 41.0, 0.77, 0.2), 0).r;
float len_ = 10.0 + 95.0 * saturate(c2 * 2.2 - 0.75); float run = saturate(-d / len_);
float drip = pres * smoothstep(0.69 + 0.10 * run, 0.77 + 0.10 * run, c1) * smoothstep(1.0, 0.55, run) * (1 - edge) * vert;
float wash = pres * smoothstep(0.72, 0.82, N3.SampleLevel(N3Sampler, float3(al / 47.0 + 0.4, P.z / 700.0, 0.45), 0).b) * vert * edge * (1 - full);
// V plume over the burning opening, on its wall and on the ceiling
float vx = abs(P.x - 980.0) - 78.0 - max(P.z - 70.0, 0.0) * 0.42;
float plume = hall ? smoothstep(75.0, -25.0, vx + w * 95.0) * smoothstep(20.0, 190.0, P.z + w * 60.0) * smoothstep(-40.0, 60.0, P.y) : 0;
float ceilA = hall ? smoothstep(330.0, 90.0, length((P.xy - float2(985, 70)) * float2(0.7, 1.0)) + w * 150.0) * step(262.0, P.z) : 0;
float face_ = hall ? smoothstep(170.0, 40.0, length((P - float3(985, -100, 205)) * float3(0.75, 1, 1.0)) + w * 95.0) : 0;
// heat leaking round the apartment door
float vy = abs(P.y) - 46.0 - max(P.z - 200.0, 0.0) * 0.55;
float doorB = smoothstep(1300.0, 1395.0, P.x) * (hall ? 1 : 0) * smoothstep(38.0, -14.0, vy + w * 48.0) * smoothstep(150.0, 222.0, P.z + w * 40.0);
float room = hall ? 0 : smoothstep(240.0, 70.0, length(P - float3(1640, 270, 110)) + w * 110.0);
float soot = saturate(band * (1 - 0.30 * wash) + 0.46 * drip * (0.4 + m.g) + plume * 0.95 + ceilA + face_ * 0.6 + doorB * 0.9 + room * 0.9);
soot = saturate(soot * (0.92 + 0.16 * n)); if (side_) soot = max(soot, 0.85);
float ch = smoothstep(0.80, 1.02, max(max(max(plume, ceilA * 0.9), face_ * 0.86), room * 0.95) + (f.b - 0.5) * 0.35 + (m.r - 0.5) * 0.55);
soot *= Amt; ch *= Amt;
float cell = smoothstep(0.20, 0.34, f.g);
float3 c = lerp(B, float3(0.0125, 0.0110, 0.0100), soot * 0.97);
c = lerp(c, lerp(float3(0.034, 0.030, 0.027), float3(0.011, 0.010, 0.0095), cell), ch);
// blistered paint edge: scorched ring where the coat lifts
float ring = saturate(1.0 - abs(ch - 0.35) * 3.2) * smoothstep(0.45, 0.62, f.b) * Amt;
c = lerp(c, float3(0.19, 0.125, 0.07), ring * 0.30 * (1 - soot * 0.6));
Rough = lerp(lerp(R, 0.92, soot), 0.60 + 0.35 * f.b, ch);
Height = -ch * (1.0 - cell) * 0.55 + ring * 0.22 + ch * f.b * 0.25;
Char = ch;
// soot and cloth barely reflect: without this the black areas shine brown next to a fire
Spec = 0.5 * lerp(1.0, 0.24, smoothstep(0.60, 0.94, R)) * lerp(1.0, 0.16, soot);
return c;
"""
c=g.cu(SOOT,{'B':ib,'R':ir,'Amt':ia,'P':wp,'N3':nt,'VN':vn},F3,[('Rough',F1),('Height',F1),('Char',F1),('Spec',F1)])
for i,(pin,n) in enumerate([('return','BaseColor'),('Rough','Roughness'),('Height','Height'),('Char','Char'),('Spec','Specular')]):
    o=g.ex('FunctionOutput',0,output_name=n,sort_priority=i)
    if not (MEL.connect_material_expressions(c,pin,o,'') or MEL.connect_material_expressions(c,'',o,'')): raise Exception('fo '+n)
MF=g.done()
def soot(g,b,bp,r,rp,amt):
    f=g.ex('MaterialFunctionCall',-150); f.set_material_function(MF)
    for e,p,i in ((b,bp,'BaseColor'),(r,rp,'Roughness'),(amt,'','Amount')):
        if not MEL.connect_material_expressions(e,p,f,i): raise Exception('soot '+i)
    return f
BUMP="""
float3 dx = DDX(P), dy = DDY(P); float3 r1 = cross(dy, VN), r2 = cross(VN, dx); float det = dot(dx, r1);
float hx = DDX(H), hy = DDY(H); float3 gr = sign(det) * (hx * r1 + hy * r2);
float3 n = normalize(abs(det) * VN + 1e-6 * VN - gr * Str);
return normalize(n + TN * DS);
"""
# ---- hallway surfaces (Kind 0 wall, 1 floor, 2 ceiling, 3 plain). Same parameters as the grey-box material, so instances just re-parent.
g=G('M_FR_Surface',tangent_space_normal=False)
wp=g.ex('WorldPosition'); vn=g.ex('VertexNormalWS'); nt=g.tex('Noise',VT,VLC); gm=g.tex('Grime','FX/T_FR_Grime',LC); dt=g.tex('Detail','FX/T_FR_Detail',LC)
SURF="""
Emi = 0; float3 a = abs(VN); float2 uv = a.z > 0.6 ? P.xy : (a.x > 0.6 ? P.yz : P.xz);
float n = N3.SampleLevel(N3Sampler, P / 370.0, 0).r; float3 m = N3.SampleLevel(N3Sampler, P / 97.0, 0).rgb; float3 f = N3.SampleLevel(N3Sampler, P / 19.0, 0).rgb;
float3 m2 = N3.SampleLevel(N3Sampler, (P.zxy + P.yzx * 0.37) / 141.0, 0).rgb; float3 d = Texture2DSample(Dt, DtSampler, uv / 92.0).rgb; float2 dn = (d.xy * 2 - 1);
float3 gA = Texture2DSample(Gr, GrSampler, uv * float2(1, -1) / 173.0).rgb; float3 gB = Texture2DSample(Gr, GrSampler, (uv.yx + 31) / 263.0).rgb;
float3 col = C.rgb; float r = R; float h = 0; float det = 0.55;
if (Kind < 0.5) {
  // two-tone landlord paint, glossier dado, wandering brush line, patched repair, chips to plaster
  float dado = P.x < 1412.0 ? smoothstep(0.35, -0.35, P.z - 121.0 - (f.r - 0.5) * 0.22 - (m.g - 0.5) * 1.1 - (n - 0.5) * 4.2 - 2.4 * smoothstep(0.60, 0.74, m2.b) * smoothstep(0.50, 0.62, f.g)) : 0;
  col = lerp(col, Low.rgb, dado); r = lerp(r, 0.42, dado);
  col *= 0.90 + 0.20 * n; det = 0.26;
  float2 q = float2(P.x - 1180.0, P.z - 78.0); float patch_ = smoothstep(2.0, -2.0, max(abs(q.x) - 34.0, abs(q.y) - 26.0) + (m.b - 0.5) * 9.0);
  col = lerp(col, col * 1.28 + 0.02, patch_ * step(0.6, a.y)); r = lerp(r, 0.8, patch_);
  float stain = smoothstep(0.60, 0.74, N3.SampleLevel(N3Sampler, P / 260.0 + 0.37, 0).g); col = lerp(col, col * float3(0.80, 0.72, 0.58), stain * 0.55);
  float scuff = saturate(gA.g * smoothstep(125.0, 60.0, P.z) + gB.g * 0.5) * smoothstep(0.56, 0.72, m.r);
  col = lerp(col, col * 0.50, scuff * 0.45);
  float3 m3 = N3.SampleLevel(N3Sampler, (P.yzx + P.zxy * 0.41) / 205.0, 0).rgb; float3 zn = N3.SampleLevel(N3Sampler, (P.zxy * 0.9 + P.yzx * 0.3) / 1250.0 + 0.23, 0).rgb; float zone = smoothstep(0.46, 0.60, zn.r);
  /* paint comes off in a few bad zones; in between the wall is only dirty. Small flakes gather round the big losses. */
  float cv = m3.b * 0.62 + m2.b * 0.26 + f.b * 0.12 + 0.05 * smoothstep(30.0, 4.0, P.z) + zone * 0.085 - 0.075; float chip = smoothstep(0.700, 0.705, cv);
  chip = max(chip, smoothstep(0.640, 0.650, f.g * 0.45 + m2.r * 0.55) * smoothstep(0.650, 0.690, cv)); float lift = smoothstep(0.676, 0.698, cv) * (1 - chip) * smoothstep(0.42, 0.55, m.g);
  // a few long hairline cracks
  float ck = abs(N3.SampleLevel(N3Sampler, (P + m * 26.0) / 230.0, 0).r - 0.5); col *= 1 - 0.55 * smoothstep(0.0035, 0.0008, ck) * smoothstep(0.50, 0.60, m2.g);
  col = lerp(col, float3(0.40, 0.37, 0.32) * (0.75 + 0.4 * f.b), chip); r = lerp(r, 0.93, chip); h += 0.13 * lift - 0.10 * chip; col *= 1 - 0.18 * lift; col *= 1 - 0.40 * chip * smoothstep(0.728, 0.703, cv);
  col *= 1 - 0.55 * smoothstep(26.0, 0.0, P.z + (m.r - 0.5) * 18.0);
} else if (Kind < 1.5) {
  // old vinyl tiles: mismatched replacements, dirty joints, worn walking line, damp ash film
  float2 t = P.xy / 30.5; t.y += 0.23; float2 id = floor(t); float2 fr = frac(t); float rn = frac(sin(dot(id, float2(12.98, 78.23))) * 43758.5); float rn2 = frac(rn * 17.31);
  // the fine noise repeats every 19 cm, which read as a stamped flower on every tile: each tile now gets its own spot and direction in the noise, at two scales
  float ta = rn * 6.283; float2 lp = (fr - 0.5) * 30.5; float2 rp = float2(cos(ta) * lp.x - sin(ta) * lp.y, sin(ta) * lp.x + cos(ta) * lp.y);
  float3 f1 = N3.SampleLevel(N3Sampler, float3(rp / 47.0 + float2(rn, rn2), rn * 3.7), 0).rgb, f3 = N3.SampleLevel(N3Sampler, float3(rp.yx / 29.0 + float2(rn2, rn) * 5.0, rn2 * 2.3), 0).rgb; f = saturate((f1 * 0.55 + f3 * 0.45 - 0.5) * 1.35 + 0.5);
  float3 fw = N3.SampleLevel(N3Sampler, (P.yxz * float3(0.83, 1.1, 1.0) + m * 40.0) / 71.0, 0).rgb;   // continuous across tiles: ash and damp do not stop at a joint
  float e = min(min(fr.x, 1 - fr.x), min(fr.y, 1 - fr.y)) * 30.5; float joint = smoothstep(0.32 + 0.35 * f.b, 0.02, e);
  col *= lerp(0.62, 1.25, fmod(abs(id.x + id.y), 2.0)) * (0.82 + 0.36 * rn); col = lerp(col, float3(0.17, 0.13, 0.085), step(0.955, rn2) * 0.8);
  float chipT = smoothstep(0.60, 0.63, m.r * 0.6 + f.r * 0.4 + 0.10 * smoothstep(3.0, 0.0, e)); col = lerp(col, float3(0.085, 0.075, 0.062), chipT); 
  col *= 0.72 + 0.5 * f.r; col = lerp(col, float3(0.02, 0.017, 0.014), joint * 0.85);
  float path = smoothstep(75.0, 20.0, abs(P.y + 12.0 * sin(P.x * 0.006)) + (n - 0.5) * 60.0);
  float dirt = saturate(0.75 - 0.45 * path + (m.r - 0.5) * 1.3 + 0.35 * smoothstep(70.0, 98.0, abs(P.y)));
  col = lerp(col, float3(0.030, 0.026, 0.021), dirt * 0.62); col = lerp(col, col * 1.8, gA.g * 0.35);
  float damp = smoothstep(0.50, 0.62, n * 0.7 + m.r * 0.3); r = lerp(0.62 + 0.2 * dirt, 0.20 + 0.22 * fw.b, damp * 0.85); col *= 1 - 0.35 * damp;
  float ash = smoothstep(0.50, 0.70, fw.b * 0.45 + fw.r * 0.35 + f.b * 0.20) * smoothstep(420.0, 120.0, length(P.xy - float2(985, 90))); col = lerp(col, float3(0.075, 0.070, 0.066), ash * 0.8); r = lerp(r, 0.95, ash);
  h = -0.12 * joint - 0.08 * chipT + 0.05 * rn * (1 - joint) + 0.12 * ash; det = 0.22 * (1 - 0.7 * damp);
} else if (Kind < 2.5) {
  col *= 0.75 + 0.5 * n; float st = smoothstep(0.02, 0.0, abs(m.r - 0.56)) + 0.4 * smoothstep(0.56, 0.60, m.r); col = lerp(col, float3(0.20, 0.13, 0.065), st * 0.45 * smoothstep(0.45, 0.6, n)); det = 0.8;
} else if (Kind > 6.5) {
  /* plaster rubble: old paint still on some faces, chalky broken sides, trodden dust and soot on everything */
  float3 k = N3.SampleLevel(N3Sampler, (P.yzx + 3.0) / 53.0, 0).rgb; float side = 1.0 - smoothstep(0.35, 0.75, a.z); float painted = smoothstep(0.50, 0.53, k.r * 0.7 + m.b * 0.3) * (1 - side);
  col = lerp(col, lerp(float3(0.27, 0.245, 0.19), float3(0.060, 0.078, 0.066), smoothstep(0.52, 0.55, m2.g)), painted); col *= 0.62 + 0.55 * f.r; col *= 1.0 + 0.25 * side;
  float dirt = smoothstep(0.34, 0.62, f.g * 0.45 + m.r * 0.55); col = lerp(col, float3(0.058, 0.052, 0.045), dirt * 0.80 * (1 - 0.45 * side)); col = lerp(col, float3(0.018, 0.016, 0.0145), smoothstep(0.56, 0.70, k.g * 0.6 + f.b * 0.4) * 0.85);
  r = 0.95; h = 0.16 * f.b * (0.4 + side) - 0.05 * painted; det = 0.9;
} else if (Kind > 5.5) {
  // burning timber: black alligator char, pale ash on top, glowing cracks where a live fire is close
  float dA = length((P - FA.xyz + float3(0, 0, 30)) * float3(0.75, 0.75, 0.8)), dB = length((P - FB.xyz + float3(0, 0, 30)) * float3(0.8, 0.8, 0.8));
  float hot = saturate(max(FA.w * smoothstep(150.0, 45.0, dA), FB.w * smoothstep(120.0, 35.0, dB)) * 1.1);
  hot *= lerp(1.0, smoothstep(95.0, 60.0, min(dA, dB)), smoothstep(24.0, 8.0, P.z));   // scraps on the floor only glow right beside the fire
  float3 k = N3.SampleLevel(N3Sampler, (P + (f - 0.5) * 3.0 + (m - 0.5) * 9.0) / 37.0, 0).rgb; float3 k2 = N3.SampleLevel(N3Sampler, (P.yzx + 7.0) / 17.0, 0).rgb;
  float crack = 1.0 - smoothstep(0.006, 0.050, min(abs(k.r - 0.5), abs(k2.g - 0.5) * 0.8 + 0.008));
  col *= 0.70 + 0.35 * m.r + 0.35 * f.r; col = lerp(col, col * float3(0.10, 0.095, 0.09), saturate(hot * 1.6)); col *= 1.0 - 0.6 * crack;
  float ash = max(smoothstep(0.15, 0.75, VN.z) * smoothstep(0.42, 0.62, f.r * 0.55 + k.b * 0.45), 0.5 * smoothstep(0.58, 0.72, f.b * 0.5 + k2.r * 0.5)); col = lerp(col, lerp(float3(0.050, 0.048, 0.046), float3(0.034, 0.033, 0.032), saturate(hot * 1.6)), ash * 0.85);
  float under = lerp(0.12, 1.0, smoothstep(0.45, -0.55, VN.z + (m.g - 0.5) * 0.9)); float live = smoothstep(0.53, 0.72, m2.r * 0.55 + k.g * 0.45 + 0.07 * hot) * under; /* most of the beam is dead char, the glow sits underneath and in a few spots */ float pulse = 0.72 + 0.28 * sin(Tm * (1.3 + 2.0 * m.g) + m.b * 40.0);
  float rim = 0.55 * smoothstep(0.52, 0.72, k2.b * 0.6 + f.r * 0.4); float g_ = hot * live * (crack * (0.35 + 0.9 * f.b) + rim) * (1.0 - 0.9 * ash) * pulse;
  Emi = lerp(float3(0.75, 0.045, 0.003), float3(1.0, 0.26, 0.030), saturate(g_ * 1.3)) * g_ * 1.25;
  r = 0.95; h = -0.30 * crack + 0.10 * f.b; det = 0.5;
} else if (Kind > 4.5) {
  // wet concrete landing
  col *= 0.65 + 0.7 * n + 0.25 * (f.r - 0.5); float wet = smoothstep(0.47, 0.60, n * 0.6 + m.r * 0.4) * step(0.6, VN.z); col *= 1 - 0.45 * wet; r = lerp(0.88, 0.14 + 0.1 * f.b, wet); h = 0.05 * f.r * (1 - wet); det = 0.5 * (1 - wet);
} else if (Kind > 3.5) {
  // outside brickwork, running bond, soot fans over the door and the burning windows
  if (VN.x < -0.5) {
    float2 b = float2(P.y / 22.5, P.z / 7.5); b.x += 0.5 * fmod(floor(b.y) + 100.0, 2.0); float2 bi = floor(b), bf = frac(b); float bn = frac(sin(dot(bi, float2(12.98, 78.23))) * 43758.5);
    float be = min(min(bf.x, 1 - bf.x) * 22.5, min(bf.y, 1 - bf.y) * 7.5) + (f.b - 0.5) * 0.35; float mort = smoothstep(0.62, 0.35, be);
    col *= (0.62 + 0.65 * bn) * (0.75 + 0.5 * f.r); col = lerp(col, float3(0.17, 0.16, 0.145), mort); col *= 0.7 + 0.5 * n; r = 0.9; h = -0.35 * mort + 0.08 * f.b; det = 0.4;
    float sf = 0; float3 wn[3] = {float3(0, 212, 58), float3(-230, 455, 52), float3(60, 455, 52)};
    for (int i = 0; i < 3; i++) { float up = P.z - wn[i].y; sf = max(sf, smoothstep(34.0, -22.0, abs(P.y - wn[i].x) - wn[i].z - up * 0.16 + (m.r - 0.5) * 60.0) * smoothstep(-16.0, 18.0, up + (f.r - 0.5) * 16.0) * smoothstep(190.0, 30.0, up + (n - 0.5) * 90.0)); }
    col = lerp(col, float3(0.012, 0.011, 0.010), sf * 0.96);
  }
} else {
  col *= 0.72 + 0.35 * m.r + 0.35 * f.r; float w = smoothstep(0.76, 0.79, m.r * 0.4 + f.r * 0.4 + f.b * 0.2); col = lerp(col, col * 0.45 + 0.03, w); r = saturate(r + 0.25 * (m.r - 0.5) + 0.12 * w); h = -0.05 * w; det = 0.35;
}
float3 T = a.z > 0.6 ? float3(1, 0, 0) : (a.x > 0.6 ? float3(0, 1, 0) : float3(1, 0, 0)); float3 Bt = a.z > 0.6 ? float3(0, 1, 0) : float3(0, 0, 1);
TN = (T * dn.x + Bt * dn.y) * det; Rough = saturate(r + (d.z - 0.5) * 0.10); Height = h;
return saturate(col);
"""
s=g.cu(SURF,{'P':wp,'VN':vn,'N3':nt,'Gr':gm,'Dt':dt,'C':g.vec('Color',(.33,.30,.25)),'Low':g.vec('LowerColor',(.105,.12,.095)),'R':g.sc('Roughness',.8),'Kind':g.sc('Kind',0.0),'FA':g.col('FireA'),'FB':g.col('FireB'),'Tm':g.ex('Time')},F3,[('Rough',F1),('Height',F1),('TN',F3),('Emi',F3)])
f=soot(g,s,'return',s,'Rough',g.sc('CharSootAmount',1.0))
ad=g.ex('Add',-100); MEL.connect_material_expressions(s,'Height',ad,'A'); MEL.connect_material_expressions(f,'Height',ad,'B')
n=g.cu(BUMP,{'P':wp,'VN':vn,'H':ad,'TN':(s,'TN'),'Str':g.sc('BumpStrength',1.0),'DS':g.sc('DetailNormal',1.0)},F3)
g.link(f,'BaseColor','BASE_COLOR'); g.link(f,'Roughness','ROUGHNESS'); g.link(f,'Specular','SPECULAR'); g.link(n,'','NORMAL'); g.link(s,'Emi','EMISSIVE_COLOR'); SF=g.done()
for nme,kind,colr,ro in [('Wall',0,(.36,.325,.25),.72),('Floor',1,(.125,.108,.082),.6),('Ceiling',2,(.40,.385,.35),.9),('Trim',3,(.20,.185,.15),.5),('DoorOther',3,(.085,.105,.10),.5),('Char',3,(.022,.019,.017),.92),('Timber',6,(.020,.0175,.016),.92),('Metal',3,(.20,.195,.19),.5),('Rubble',7,(.225,.21,.18),.95),('Night',5,(.115,.115,.112),.9),('Brick',4,(.20,.092,.062),.9)]:
    mi=load('Materials/MI_FR_'+nme) if EAL.does_asset_exist(ROOT+'/Materials/MI_FR_'+nme) else AT.create_asset('MI_FR_'+nme,ROOT+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,SF); MEL.set_material_instance_vector_parameter_value(mi,'Color',unreal.LinearColor(*colr,1)); MEL.set_material_instance_scalar_parameter_value(mi,'Roughness',ro); MEL.set_material_instance_scalar_parameter_value(mi,'Kind',float(kind)); MEL.set_material_instance_scalar_parameter_value(mi,'CharSootAmount',0.0 if nme in('Brick','Night','Timber') else 1.0); save(mi)
# ---- door set
RIM="""
float a = N3.SampleLevel(N3Sampler, float3(UV * float2(1.3, 1.1), 0.31), 0).r, b = N3.SampleLevel(N3Sampler, float3(UV * float2(7.0, 3.2), 0.67), 0).r;
float k = smoothstep(0.40, 0.62, a * 0.65 + b * 0.35), d = smoothstep(0.30, 0.55, b);
float3 c = B * lerp(float3(0.16, 0.13, 0.115), float3(0.70, 0.62, 0.54), k); return c * lerp(0.55, 1.0, d);
"""
for nme,t,orm in (('M_FR_Door','T_FR_Door',1),('M_FR_Splinter','T_FR_Splinter',0),('M_FR_DoorMetal','T_FR_DoorMetal',2)):
    g=G(nme,'Props/Door'); b=g.smp('BaseColor','Props/Door/'+t+'_BC',SMT.SAMPLERTYPE_COLOR); ro=g.sc('Roughness',.88)
    if orm: o=g.smp('ORM','Props/Door/'+t+'_ORM',MK)
    if orm==1:
        f=soot(g,b,'RGB',o,'G',g.sc('CharSootAmount',.7)); g.link(f,'BaseColor','BASE_COLOR'); g.link(f,'Roughness','ROUGHNESS'); g.link(f,'Specular','SPECULAR'); g.link(o,'R','AMBIENT_OCCLUSION')
    else:
        if orm: g.link(b,'RGB','BASE_COLOR')
        else:      # torn wood: raw only in places, the rest scorched, dirty or still carrying old glue and paint dust, so a rim is never one even pale line
            q=g.cu(RIM,{'B':(b,'RGB'),'UV':g.ex('TextureCoordinate'),'N3':g.tex('Noise',VT,VLC)},F3); g.link(q,'','BASE_COLOR')
        g.link(*((o,'G') if orm else (ro,'')),'ROUGHNESS')
        if orm: g.link(o,'B','METALLIC')
    if orm<2: g.link(g.smp('Normal','Props/Door/'+t+'_N',NM),'RGB','NORMAL')
    if t=='T_FR_Splinter': g.m.set_editor_property('two_sided',True)
    g.done()
SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for p in EAL.list_assets(ROOT+'/Props/Door'):
    a=load(p.split('.')[0])
    if isinstance(a,unreal.StaticMesh):
        for i,sl in enumerate(a.static_materials):
            k=str(sl.material_slot_name); a.set_material(i,load('Props/Door/'+('M_FR_Splinter' if 'Splinter' in k else 'M_FR_DoorMetal' if 'Metal' in k else 'M_FR_Door')))
        save(a)
# ---- flames: 64-frame loop from our own fluid simulation, turned to face the camera about Z
PDi=lambda g,n,i,v:g.ex('ScalarParameter',parameter_name=n,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
FACE="""
float3 L = P - O; float2 d = normalize(Cam.xy - O.xy + 1e-3); return float3(float2(-d.y, d.x) * L.y, L.z) - L;
"""
FL="""
float fr = frac(T * Fps / 64.0 + Ph) * 64.0; float i0 = floor(fr), a = fr - i0; float i1 = fmod(i0 + 1, 64.0);
float2 wv = (N3.SampleLevel(N3Sampler, float3(UV * float2(0.55, 0.9) - float2(0, T * 0.8), Ph + T * 0.1), 0).rb - 0.5) * smoothstep(1.0, 0.55, UV.y); float2 u = saturate(UV + wv * float2(0.05, 0.03)); if (Ph > 0.5) u.x = 1 - u.x; u = u * float2(0.992, 0.996) + float2(0.004, 0.002);
float2 g0 = (float2(fmod(i0, 8.0), floor(i0 / 8.0)) + u) / 8.0, g1 = (float2(fmod(i1, 8.0), floor(i1 / 8.0)) + u) / 8.0;
float2 dx = DDX(u) / 8.0, dy = DDY(u) / 8.0;
float3 s = lerp(Fl.SampleGrad(FlSampler, g0, dx, dy).rgb, Fl.SampleGrad(FlSampler, g1, dx, dy).rgb, a); s *= s;
float I = s.r, H = s.g;
float2 lv = UV + wv * float2(0.55, 0.35); float n1 = N3.SampleLevel(N3Sampler, float3(lv.x * 1.7 + Ph, lv.y * 1.25 + T * 1.05, Ph * 3.1 + T * 0.17), 0).r, n2 = N3.SampleLevel(N3Sampler, float3(lv.x * 4.2 - Ph, lv.y * 3.1 + T * 1.7, 0.37 + T * 0.25), 0).g;
float lick = smoothstep(0.30, 0.68, n1 * 0.66 + n2 * 0.34);
float t = saturate(pow(I, 0.7) * lerp(0.60, 0.94, lick) + H * 0.18 - 0.06);
float3 c = lerp(float3(0.50, 0.035, 0.002), float3(1.0, 0.17, 0.014), smoothstep(0.05, 0.32, t)); c = lerp(c, float3(1.0, 0.38, 0.060), smoothstep(0.32, 0.68, t)); c = lerp(c, float3(1.0, 0.54, 0.145), smoothstep(0.80, 1.0, t));
float e = pow(I, 1.15) * (0.45 + 1.35 * t) * lerp(0.62, 1.0, lick);
float hgt = 1 - UV.y; float root = smoothstep(0.42, 0.04, hgt); // near the fuel the flame is thin: deep orange tongues with dark gaps, not a pale sheet
float gap = smoothstep(0.34, 0.62, N3.SampleLevel(N3Sampler, float3(lv.x * 2.9 + Ph * 5.3, lv.y * 0.75 + T * 0.62, Ph * 1.7 + T * 0.11), 0).r); c = lerp(c, c * float3(0.95, 0.62, 0.36), root); e *= lerp(1.0, 0.16 + 0.62 * gap, root);
Op = saturate((pow(I, 0.6) * 1.05 * lerp(1.0, 0.45 + 0.55 * gap, root) + s.b * 0.30) * Fade); float foot = smoothstep(0.015, 0.15, hgt - 0.20 * saturate(n2 * 1.5 - 0.35) - 0.10 * saturate(n1 * 1.4 - 0.4)); Op *= foot; return c * e * Gain * Fade * foot;
"""
g=G('M_FR_Flame','FX',blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True,allow_translucent_custom_depth_writes=True,opacity_mask_clip_value=.10)
T=g.ex('Time'); uv=g.ex('TextureCoordinate'); one=g.ex('Constant',r=1.0); df=g.ex('DepthFade',fade_distance_default=14.0); MEL.connect_material_expressions(one,'',df,'InOpacity') or MEL.connect_material_expressions(one,'',df,'Opacity')
c=g.cu(FL,{'T':T,'UV':uv,'Ph':PDi(g,'Phase',0,.0),'Fps':g.sc('FramesPerSecond',34.0),'Gain':g.sc('FlameBrightness',1.15),'Fl':g.tex('Flipbook','FX/T_FR_FlameA',LC),'N3':g.tex('Noise',VT,VLC),'Fade':df},F3,[('Op',F1)])
g.link(c,'return','EMISSIVE_COLOR'); g.link(c,'Op','OPACITY')
w=g.cu(FACE,{'P':g.ex('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),'O':g.ex('ObjectPositionWS'),'Cam':g.ex('CameraPositionWS')},F3); g.link(w,'','WORLD_POSITION_OFFSET'); FM=g.done()
def inst(n,parent,folder='FX',tex=(),sc=()):
    p=ROOT+'/'+folder+'/'+n; mi=load(p) if EAL.does_asset_exist(p) else AT.create_asset(n,ROOT+'/'+folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi,parent)
    for k,v in tex: MEL.set_material_instance_texture_parameter_value(mi,k,load(v))
    for k,v in sc: MEL.set_material_instance_scalar_parameter_value(mi,k,v)
    save(mi)
inst('MI_FR_FlameA',FM); inst('MI_FR_FlameB',FM,tex=[('Flipbook','FX/T_FR_FlameB')],sc=[('FramesPerSecond',39.0)])
# ---- embers and flying chips (all motion in the vertex shader)
EMB="""
float t = frac(T * (0.16 + 0.22 * C.r) + C.g + C.b * 7.0); float a = C.b * 6.283 + T * (0.6 + C.r); float3 q = float3(C.r - 0.5, frac(C.g * 5.3) - 0.5, 0) * 60.0;
q.xy += float2(cos(a), sin(a * 1.3)) * (8 + 60 * t * C.g) + float2(-40, -60) * t * t * C.b; q.z = 25 + t * (120 + 130 * C.g);
float s = (0.10 + 0.34 * C.b * C.b) * (1 - t * 0.6); float3 cr = ResolvedView.ViewRight, cu = ResolvedView.ViewUp; float2 k = (UV - 0.5) * 2 * s;
Life = 1 - t; return (O + q + cr * k.x + cu * k.y * (1 + 1.6 * C.g)) - P;
"""
g=G('M_FR_Embers','FX',blend_mode=unreal.BlendMode.BLEND_ADDITIVE,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True)
T=g.ex('Time'); vc=g.ex('VertexColor'); uv=g.ex('TextureCoordinate'); w=g.cu(EMB,{'T':T,'C':vc,'UV':uv,'P':g.ex('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),'O':g.ex('ObjectPositionWS')},F3,[('Life',F1)])
g.link(w,'return','WORLD_POSITION_OFFSET'); c=g.cu("float t = frac(T * (0.16 + 0.22 * C.r) + C.g + C.b * 7.0); float m = smoothstep(1.0, 0.3, length(UV - 0.5) * 2); return lerp(float3(1, 0.42, 0.09), float3(0.9, 0.10, 0.01), t) * m * (1 - t) * (0.6 + 0.4 * sin(T * 23 + C.b * 60)) * Gain;",{'T':T,'C':vc,'UV':uv,'Gain':g.sc('EmberBrightness',26.0)},F3); g.link(c,'','EMISSIVE_COLOR'); g.done()
g=G('M_FR_DoorChips','Props/Door',two_sided=True); b=g.smp('BaseColor','Props/Door/T_FR_Splinter_BC',SMT.SAMPLERTYPE_COLOR); g.link(b,'RGB','BASE_COLOR'); g.link(g.sc('Roughness',.9),'','ROUGHNESS')
CH="""
float t = max(T - T0, 0.0); float3 v = float3(-60 - 210 * C.r, (C.g - 0.5) * 260, (C.b - 0.25) * 260); float3 L = P - O; float z = v.z * t - 490 * t * t; float land = (v.z + sqrt(v.z * v.z + 1960 * max(O.z - 2, 1))) / 980.0; float tt = min(t, land);
float an = tt * (C.g * 18 - 9); float3 q = float3(L.x * cos(an) - L.z * sin(an), L.y, L.x * sin(an) + L.z * cos(an)); return q - L + v * tt - float3(0, 0, 490 * tt * tt);
"""
w=g.cu(CH,{'T':g.ex('Time'),'T0':PDi(g,'StartTime',0,0.0),'C':g.ex('VertexColor'),'P':g.ex('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),'O':g.ex('ObjectPositionWS')},F3); g.link(w,'','WORLD_POSITION_OFFSET'); cm=g.done(); a=load('Props/Door/SM_FR_DoorChips'); a.set_material(0,cm); save(a)
# ---- dirty helmet lens
g=G('M_FR_LF_HelmetLens','Materials',material_domain=unreal.MaterialDomain.MD_LIGHT_FUNCTION)
c=g.cu("float2 q = UV - 0.5; float r = length(q) * 2; float d = Gr.SampleLevel(GrSampler, UV * 0.8 + 0.1, 0).b; float s = Gr.SampleLevel(GrSampler, UV * 1.7, 0).r; float ring = 0.05 * smoothstep(0.10, 0.0, abs(r - 0.55)); return saturate((pow(saturate(1.0 - r), 1.25) + ring) * (0.62 + 0.75 * d) * (0.8 + 0.4 * s));",{'UV':g.ex('TextureCoordinate'),'Gr':g.tex('Grime','FX/T_FR_Grime',LC)},F1); g.link(c,'','EMISSIVE_COLOR'); g.done()
# ---- smoke: raymarched ceiling layer lit by the two real fires, with light shafts cut by the doorways
SMOKE="""
float3 Ray = WP - Cam; float Len = min(length(Ray), 2600.0); float3 Dir = normalize(Ray);
// heat haze: bend the picture where the view passes close to a fire column
float2 suv = GetDefaultSceneTextureUV(Parameters, 14); float2 fa = FA.xy - Cam.xy; float along = dot(fa, normalize(Dir.xy + 1e-4)); float side_ = length(fa - normalize(Dir.xy + 1e-4) * along); float zAt = Cam.z + Dir.z / max(length(Dir.xy), 0.05) * along;
float hz = Haze * step(0, along) * step(along, Len + 60) * smoothstep(120, 30, side_) * smoothstep(60, 160, zAt) * saturate(300 / (along + 80));
float2 hn = N3.SampleLevel(N3Sampler, float3(suv * float2(6, 4) + float2(0, T * 0.9), T * 0.25), 0).rb - 0.5; float3 Sc = SceneTextureLookup(suv + hn * 0.0055 * hz, 14, false).rgb;
const int N = 22; float Step = Len / N; float jit = frac(52.9829189 * frac(dot(Parameters.SvPosition.xy + 5.588238 * ResolvedView.StateFrameIndexMod8, float2(0.06711056, 0.00583715))));
float OD = 0; float3 Acc = 0; float2 LA = 0;
for (int i = 0; i < N; i++) {
  float3 P = Cam + Dir * Step * (i + jit); if (P.x < 0 || P.y < -400) continue;
  float3 tA = FA.xyz - P; float rA = length(tA) + 1; float3 tB = FB.xyz - P; float rB = length(tB) + 1; float3 pullv = tA / rA * PullA * exp(-rA / 420.0) + tB / rB * PullB * exp(-rB / 420.0) * (P.x > 1405 ? 1 : Open);
  // three noise layers drift at different, constant speeds, so billows form and roll over each other but never smear into streaks
  float3 Pp = P - pullv * 230.0; float lo = N3.SampleLevel(N3Sampler, (Pp * float3(1, 1, 1.4) + T * Speed * float3(38, 3, 0)) / 760.0, 0).r;
  float3 q = (Pp + T * Speed * float3(30, 4, -6)) / 330.0; float3 a = N3.SampleLevel(N3Sampler, q, 0).rgb; float3 b = N3.SampleLevel(N3Sampler, (Pp + T * Speed * float3(52, -5, 9)) / 118.0 + a * 0.12, 0).rgb;
  float nz = a.g * 0.60 + b.g * 0.40; float under = P.z + (lo - 0.5) * 120.0 + (a.g - 0.5) * 62.0 + (b.g - 0.5) * 30.0; float H = smoothstep(Bottom, Top, under);
  float rho = 0.15 + 0.20 * a.r + Boost * H * (0.35 + 0.65 * smoothstep(0.22, 0.70, nz));
  float3 dA = P - float3(985, 95, 218); rho += 5.0 * exp(-dot(dA * float3(1, 1.1, 1.8), dA) / 7000.0) * smoothstep(0.35, 0.7, nz);
  float3 dD = P - float3(1396, 0, 222); rho += (3.0 + 5.0 * Open) * exp(-dot(dD * float3(1.6, 0.8, 2.2), dD) / 1800.0) * smoothstep(0.35, 0.7, nz);
  rho *= 0.00078 * Dens; float Vis = exp(-OD - rho * Step * 0.5);
  // fire A sits in the side opening: only smoke with a clear line through the doorway is lit
  float sh = 1; if (P.y < 100) { float k = (105 - P.y) / max(tA.y, 1); float cx = P.x + tA.x * k, cz = P.z + tA.z * k; sh = smoothstep(-9, 9, 80 - abs(cx - 980)) * smoothstep(236, 218, cz); }
  float3 q2 = q + tA / rA * 0.075; float self_ = saturate(0.30 + 4.2 * (nz - N3.SampleLevel(N3Sampler, q2, 0).g)); float cA = dot(Dir, tA / rA); float ph = 0.55 + 0.9 * pow(saturate(cA * 0.5 + 0.5), 4);
  float lit = FA.w * sh * ph * self_ * exp(-rA * 0.0016) / (1 + rA * rA * 0.00016);
  // fire B is behind the apartment door
  float shB = 1; if (P.x < 1400) { float k = (1405 - P.x) / max(tB.x, 1); float cy = P.y + tB.y * k, cz = P.z + tB.z * k; shB = smoothstep(-6, 6, 48 - abs(cy)) * smoothstep(222, 208, cz) * Open; }
  lit += FB.w * shB * ph * self_ * exp(-rB * 0.0016) / (1 + rB * rB * 0.00016);
  float amb = 0.10 * (FA.w / (1 + rA * rA * 0.00005) * (P.x < 1405 ? 1 : 0.1) + FB.w * (P.x < 1405 ? Open : 1) / (1 + rB * rB * 0.00005)) * (1 - 0.35 * H);
  // the helmet lamp catches a little smoke right in front of the mask
  float dl = Step * (i + jit); float cone = smoothstep(0.945, 0.992, dot(Dir, ResolvedView.ViewForward)) * Lamp / (1 + dl * dl * 0.00025);
  Acc += Vis * rho * Step * (GCol.rgb * (lit + amb) * Glow + float3(1, 0.86, 0.68) * cone + SmokeCol.rgb * 0.35 * (lit + amb)); OD += rho * Step;
}
return Sc * exp(-OD) + Acc;
"""
g=G('M_FR_PP_Smoke',material_domain=unreal.MaterialDomain.MD_POST_PROCESS,blendable_location=unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
c=g.cu(SMOKE,{'Scene':(g.ex('SceneTexture',scene_texture_id=ST.PPI_POST_PROCESS_INPUT0),'Color'),'Cam':g.ex('CameraPositionWS'),'WP':g.ex('WorldPosition'),'T':g.ex('Time'),'N3':g.tex('Noise',VT,VLC),'Dens':g.col('SmokeDensity'),'Boost':g.col('SmokeCeilingBoost'),'Bottom':g.col('SmokeLayerBottom'),'Top':g.col('SmokeLayerTop'),'SmokeCol':g.col('SmokeColor'),'GCol':g.col('GlowColor'),'FA':g.col('FireA'),'FB':g.col('FireB'),'Open':g.col('DoorOpen'),'Lamp':g.col('LampScatter'),'Speed':g.col('SmokeSpeed'),'Glow':g.col('SmokeGlow'),'Haze':g.col('HeatHaze'),'PullA':g.col('PullA'),'PullB':g.col('PullB')},F3)
g.link(c,'','EMISSIVE_COLOR'); g.done()
# ---- thermal camera: white-hot, with surface heat, hot ceiling layer, edge detail and a little sensor noise
THERM="""
if (Amt < 0.001) return Scene.rgb;
// the sensor has a narrower lens than the eye, so the picture is enlarged about its centre
float Z = lerp(1.0, Zoom, Amt); float2 vu = (UV - 0.5) / Z + 0.5; float2 q = ViewportUVToSceneTextureUV(vu, 14); float2 px = (ViewportUVToSceneTextureUV(vu + float2(1.0 / 1920.0, 1.0 / 1080.0), 14) - q);
float2 nd = float2(vu.x * 2 - 1, 1 - vu.y * 2); float3 Ray = ResolvedView.ViewForward + ResolvedView.ViewRight * nd.x / ResolvedView.ViewToClip[0][0] + ResolvedView.ViewUp * nd.y / ResolvedView.ViewToClip[1][1];
float D0 = SceneTextureLookup(q, 1, false).r; float3 P = Cam + Ray * D0; float3 Nn = SceneTextureLookup(q, 8, false).rgb; float3 Sc = SceneTextureLookup(q, 14, false).rgb; { float3 n_ = Nn, s_ = Sc; float w_ = 1; for (int t_ = 0; t_ < 6; t_++) { float2 o_ = float2(cos(t_ * 1.047), sin(t_ * 1.047)) * (t_ % 2 ? 2.2 : 4.5) * px * Z; float dd = SceneTextureLookup(q + o_, 1, false).r; if (abs(dd - D0) < 0.06 * D0) { n_ += SceneTextureLookup(q + o_, 8, false).rgb; s_ += SceneTextureLookup(q + o_, 14, false).rgb; w_ += 1; } } Nn = n_ / w_; Sc = s_ / w_; }
float S0 = SceneTextureLookup(q, 25, false).r; float C0 = SceneTextureLookup(q, 13, false).r;
// ---- surface temperature: cold walls, heat round the fires, a hot layer under the ceiling
bool inA = P.x > 1405.0; float rA = length(P - FA.xyz), rB = length(P - FB.xyz);
float hot = 0.74 * saturate(FA.w * 1.2) * exp(-rA / 165.0) * (inA ? 0.0 : 1.0) + 0.74 * saturate(FB.w * 1.9) * exp(-rB / 185.0) * (inA ? 1.0 : Open);
float nz = N3.SampleLevel(N3Sampler, P / 210.0, 0).r - 0.5, nf = N3.SampleLevel(N3Sampler, P / 47.0, 0).g - 0.5;
float up = smoothstep(120.0, 262.0, P.z + nz * 60.0); hot += up * (0.09 + 0.20 * exp(-abs(P.x - 985.0) / 420.0) + (inA && P.x < 1775.0 ? 0.20 : 0.0));
// the shut door: warm leaf, hot gas leaking through the gaps, hottest at the top
if (P.x > 1380.0 && P.x < 1412.0 && P.z < 232.0) {
  // leakage is patchy: wide where the leaf has warped, pinched off at the hinges and the latch, smeared up the wall above
  float dy = abs(P.y) - 47.0, dz = P.z - 209.0; float s1 = N3.SampleLevel(N3Sampler, float3(P.y > 0 ? 0.31 : 0.77, 0.4, P.z / 118.0), 0).r, s2 = N3.SampleLevel(N3Sampler, float3(P.y / 96.0, 0.13, 0.62), 0).r;
  float p1 = smoothstep(0.36, 0.66, s1), p2 = smoothstep(0.30, 0.62, s2); float hz = min(min(abs(P.z - 28.0), abs(P.z - 106.0)), abs(P.z - 184.0)); float pinch = P.y > 0 ? smoothstep(3.0, 11.0, hz) : smoothstep(4.0, 13.0, abs(P.z - 98.0));
  float side = exp(-abs(dy) / (1.1 + 3.6 * p1)) * step(dz, 3.0) * (0.05 + 0.95 * smoothstep(55.0, 215.0, P.z)) * (0.10 + 1.00 * p1) * (0.12 + 0.88 * pinch); float top = exp(-abs(dz) / (1.6 + 4.4 * p2)) * step(dy, 3.0) * (0.28 + 0.85 * p2);
  float gap = max(side, top) + 0.40 * exp(-max(P.z, 0.0) / (2.0 + 5.0 * p2)) * step(dy, 0.0) * (0.3 + p2);
  float plume = step(0.0, dz) * exp(-max(dz, 0.0) / (9.0 + 30.0 * p2)) * smoothstep(16.0, -10.0, dy) * (0.35 + 0.9 * p2) + step(dz, 0.0) * exp(-max(dy, 0.0) / 9.0) * p1 * smoothstep(110.0, 215.0, P.z) * step(0.0, dy); float leaf = step(dy, 0.0) * step(dz, 0.0);
  hot += (1.0 - Open) * (gap * (0.50 + 0.25 * nf + 0.3 * nz) + 0.24 * plume + leaf * (0.01 + 0.15 * smoothstep(95.0, 215.0, P.z + nz * 90.0) + 0.09 * nz + 0.02 * smoothstep(-45.0, 45.0, P.y)));
}
float sh = saturate(dot(Nn, normalize(float3(-0.55, 0.35, 0.75))) * 0.5 + 0.5); float lum = dot(Sc, float3(0.3, 0.6, 0.1));
float V = 0.055 + 0.060 * sh * sh + 0.030 * nz + 0.012 * nf + hot * (0.85 + 0.15 * sh) + 0.035 * lum;
if (D0 < 105.0) V = 0.10 + 0.15 * sh * sh + 0.30 * lum + 0.05 * nf;     // own glove and axe: barely above room temperature
// ---- body and flames: gathered over a soft disc, so nothing has a cut-out edge
float cb = 0, cb2 = 0, cf = 0, cf2 = 0; float ja = frac(52.9829189 * frac(dot(floor(Parameters.SvPosition.xy) + 5.588238 * ResolvedView.StateFrameIndexMod8, float2(0.06711056, 0.00583715)))) * 6.283;
for (int i = 0; i < 28; i++) {
  float k = (i + 0.5) / 28.0; float an = i * 2.39996 + ja; bool wide = i >= 14; float rr = wide ? 7.0 + 27.0 * (k - 0.5) * 2 : 3.4 * sqrt(k * 2.0); float2 uu = q + float2(cos(an), sin(an)) * rr * px * Z;
  float st = SceneTextureLookup(uu, 25, false).r; if (st < 0.5 || st > 2.5) continue; float cd = SceneTextureLookup(uu, 13, false).r; float sd = SceneTextureLookup(uu, 1, false).r; bool hid = cd > sd + 6.0;
  if (st > 1.5) { if (!hid) { if (wide) cf2 += 1.0 / 14.0; else cf += 1.0 / 14.0; } continue; }
  if (hid && sd < 105.0) continue;                          // never paint anything over the player's own hands
  if (wide) cb2 += 1.0 / 14.0; else cb += 1.0 / 14.0;
}
bool plain = S0 > 0.5 && S0 < 1.5 && C0 < D0 + 6.0; bool behind = !plain && dot(J2.xyz - Cam, Ray) > D0 + 45.0 && D0 > 105.0; if (cb > 0 || behind) {
  // the wet blanket is cool; the body under it is not. The 13 joints are the real bone positions, sent every frame by BP_FR_Survivor
  const int4 Bone[11] = {int4(0,0,0,0), int4(5,5,1,0), int4(8,8,1,0), int4(1,2,2,0), int4(3,4,3,0), int4(4,5,3,0), int4(6,7,3,0), int4(7,8,3,0), int4(2,9,4,0), int4(2,11,4,0), int4(9,10,5,0)};
  const float2 Heat[6] = {float2(12.0, 0.64), float2(7.0, 0.54), float2(18.5, 0.43), float2(8.0, 0.36), float2(12.0, 0.38), float2(9.0, 0.29)};
  float3 J[13] = {J0.xyz, J1.xyz, J2.xyz, J3.xyz, J4.xyz, J5.xyz, J6.xyz, J7.xyz, J8.xyz, J9.xyz, J10.xyz, J11.xyz, J12.xyz}; J[0] += normalize(J[0] - J[1] + float3(0, 0, 0.01)) * 9.0;     // the head joint sits at the base of the skull
  float3 rd = normalize(Ray); float best = 0, sum = 0, near = 1e4, s3 = 0;
  // the leaf conducts unevenly, so the outline of what is behind it wanders by a few centimetres
  if (behind) rd = normalize(rd + 0.011 * (float3(0, N3.SampleLevel(N3Sampler, P / 31.0, 0).r, N3.SampleLevel(N3Sampler, P / 31.0 + 0.37, 0).r) - float3(0, 0.5, 0.5)));
  for (int b_ = 0; b_ < 12; b_++) {
    int4 bn = b_ < 11 ? Bone[b_] : int4(11, 12, 5, 0); float3 A = J[bn.x] - Cam, E = J[bn.y] - J[bn.x]; float3 Ap = A - rd * dot(A, rd), Ep = E - rd * dot(E, rd); float tt = saturate(-dot(Ap, Ep) / max(dot(Ep, Ep), 0.01)); float d = length(Ap + Ep * tt); float2 H = Heat[bn.z]; if (behind) { const float2 Soft[6] = {float2(1.00, 0.97), float2(1.90, 0.66), float2(1.45, 0.93), float2(1.95, 0.62), float2(1.60, 0.78), float2(1.75, 0.66)}; H *= Soft[bn.z]; } float w = H.y * exp(-d * d / (H.x * H.x)); best = max(best, w); sum += w; s3 += w * w * w; near = min(near, d);
  }
  float body = 0.16 + 0.94 * best + 0.10 * saturate(sum - best);
  if (S0 > 0.5 && S0 < 1.5 && C0 < D0 + 6.0) body += 0.42 * (sh - 0.62) + 0.16 * (lum - 0.2);     // folds only when in plain view
  // through a shut door only the warmth of the body itself comes across: head, arms, trunk and legs, never the cold blanket or its outline
  // trunk, arms and lap melt into one huddled warm shape (soft union, not separate tubes); only the bare head stands out
  if (behind) { float soft = pow(s3 + 1e-6, 0.3333); V += 1.02 * soft * smoothstep(0.03, 0.34, soft) * (1.0 + 1.5 * nz + 1.0 * nf); }
  else V = lerp(V, body, smoothstep(0.0, 1.0, cb));
}
if (!behind) V += 0.09 * cb2 * (1 - cb); 
// flames keep the soft shape they really have; the stencil only says where to look
float gate = smoothstep(0.0, 0.85, cf * 0.5 + cf2 * 0.7), fl = gate * smoothstep(0.20, 0.78, lum); V = lerp(V, 0.85 + 0.45 * lum, fl); V += 0.42 * cf2 * cf2 + 0.16 * cf2;
// ---- sensor: soft roll-off, faint cold tint, column pattern and grain
V = V < 0.75 ? V : 0.75 + 0.25 * (1 - exp(-(V - 0.75) * 4.0)); float3 Col = lerp(float3(0.74, 0.90, 1.14), float3(1.04, 1.0, 0.94), smoothstep(0.08, 0.60, V)) * V;
if (S0 > 2.5) Col = lerp(Col, float3(0.10, 0.42, 0.55), C0 > D0 + 4.0 ? 0.0 : 0.85);
float Tq = floor(T * 25.0); uint3 Q = uint3(uint2(floor(UV * float2(640, 360))), uint(abs(Tq)) & 1023u) * uint3(1664525u, 1013904223u, 2246822519u); uint Hs = (Q.x ^ (Q.y >> 3) ^ Q.z) * 1103515245u; Hs ^= Hs >> 15; Hs *= 2654435761u; Hs ^= Hs >> 13; float R = float(Hs & 65535u) / 65535.0;
float colm = frac(sin(floor(UV.x * 320.0) * 91.7) * 4375.5) - 0.5; Col += (R - 0.5) * Noise * (0.45 + 0.5 * V) + colm * 0.007;
// spot marker in the middle and a grey scale at the right edge, as on a hand-held camera
float2 m = abs((UV - 0.5) * float2(1920, 1080)); float mk = (m.x < 1.1 && m.y > 9 && m.y < 21) || (m.y < 1.1 && m.x > 9 && m.x < 21) ? 1 : 0; Col = lerp(Col, 0.85.xxx, mk * 0.75);
float2 b = (UV - float2(0.9365, 0.40)) * float2(1920, 1080); if (abs(b.x) < 5 && abs(b.y) < 105) Col = lerp(Col, (abs(b.x) > 3.6 || abs(b.y) > 103.6) ? 0.45.xxx : (0.5 - b.y / 210.0).xxx, 0.8);
return lerp(Scene.rgb, saturate(Col), Amt);
"""
g=G('M_FR_PP_Thermal'); STx=lambda i:(g.ex('SceneTexture',scene_texture_id=i),'Color')
c=g.cu(THERM,{'Scene':STx(ST.PPI_POST_PROCESS_INPUT0),'Depth':STx(ST.PPI_SCENE_DEPTH),'CD':STx(ST.PPI_CUSTOM_DEPTH),'Sten':STx(ST.PPI_CUSTOM_STENCIL),'Nrm':STx(ST.PPI_WORLD_NORMAL),'UV':(g.ex('ScreenPosition'),'ViewportUV'),'WP':g.ex('WorldPosition'),'T':g.ex('Time'),'Amt':g.col('Thermal'),'Noise':g.col('ThermalNoise'),'FA':g.col('FireA'),'FB':g.col('FireB'),'Open':g.col('DoorOpen'),**{'J%d'%i:g.col('Joint%d'%i) for i in range(13)},'Zoom':g.col('ThermalZoom'),'Cam':g.ex('CameraPositionWS'),'N3':g.tex('Noise',VT,VLC)},F3); g.link(c,'','EMISSIVE_COLOR'); g.done()
for n in ('Materials/M_FR_Surface','Materials/M_FR_PP_Smoke','FX/M_FR_Flame','FX/M_FR_Embers','Props/Door/M_FR_Door','Props/Door/M_FR_DoorChips','Materials/M_FR_LF_HelmetLens','Materials/M_FR_PP_Thermal'):
    s=MEL.get_statistics(load(n)); RESULT[n]=[s.num_pixel_shader_instructions,s.num_vertex_shader_instructions]
# Rebuilding MF_FR_CharSoot above cuts it out of the shared prop material (every prop turns glossy black), so always rebuild that one too.
import builtins; keep_=(getattr(builtins,'FR_ONLY',None),getattr(builtins,'FR_MASTER',False)); builtins.FR_ONLY,builtins.FR_MASTER=['-none-'],True
await fr_lib.run('fr_75_props.py',call_tool); builtins.FR_ONLY,builtins.FR_MASTER=keep_
s=MEL.get_statistics(load('Props/M_FR_Prop')); RESULT['Props/M_FR_Prop']=[s.num_pixel_shader_instructions,s.num_texture_samples if hasattr(s,'num_texture_samples') else str(s.num_samplers)]
