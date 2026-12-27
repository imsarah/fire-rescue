"""Stage 4: components and tuning variables for the fire, breakable door and helmet lamp. Run before fr_40, fr_41, fr_42 and fr_73."""
RESULT={}
V=unreal.Vector; SM=unreal.StaticMeshComponent
def mesh(b,name,m,mat,loc,scale,parent=None,shadow=True,stencil=None,vis=True):
    c=component(b,SM,name,parent); c.set_editor_property('static_mesh',m); c.set_editor_property('override_materials',[mat] if mat else [])
    c.set_editor_property('relative_location',V(*loc)); c.set_editor_property('relative_scale3d',V(*scale)); c.set_editor_property('relative_rotation',unreal.Rotator()); c.set_collision_profile_name('NoCollision')
    c.set_editor_property('cast_shadow',shadow); c.set_editor_property('can_ever_affect_navigation',False); c.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE); c.set_editor_property('visible',vis)
    if stencil: c.set_editor_property('render_custom_depth',True); c.set_editor_property('custom_depth_stencil_value',stencil)
    return c
async def vs(b,cat,rows,edit=True):
    for n,t,v,tip in rows: await var(b,n,t,v,cat,tip,edit)
FI=load('Blueprints/BP_FR_Fire'); BD=load('Blueprints/BP_FR_BreakableDoor'); CH=load('Core/BP_FR_Character')
await vs(FI,'Tuning|Look',[('GlowSlot','Name','None','Shared smoke light this fire drives: FireA, FireB or None'),('PullSlot','Name','None','Shared smoke pull this fire drives: PullA, PullB or None'),('SmokeGlowAmount','Float',1.0,'How strongly this fire lights the smoke'),('LightWander','Float',9.0,'cm the light moves, makes shadows dance')])
CARD=load('FX/SM_FR_FlameCard')
for i,(x,y,m,ph) in enumerate([(0,0,'A',.0),(24,20,'B',.37),(-26,12,'A',.61),(8,-24,'B',.83)]):
    c=mesh(FI,'Flame%d'%i,CARD,load('FX/MI_FR_Flame'+m),(x,y,2),(1,1,1),shadow=False,stencil=2); c.set_default_custom_primitive_data_float(0,ph); c.set_editor_property('bounds_scale',2.0); c.set_editor_property('translucency_sort_priority',i)
c=mesh(FI,'Embers',load('FX/SM_FR_Embers'),load('FX/M_FR_Embers'),(0,0,0),(1,1,1),shadow=False); c.set_editor_property('bounds_scale',3.0)
L=components(FI)['FireLight'][1]; L.set_editor_property('light_color',unreal.Color(r=255,g=163,b=88)); L.set_editor_property('source_radius',22.0); L.set_editor_property('volumetric_scattering_intensity',0.0)
RESULT['FI']=await comp(FI)
c=components(BD)
c=mesh(BD,'SwapMesh',load('Props/Door/SM_FR_Door'),None,(0,0,0),(1,1,1))
for i in range(14): mesh(BD,'Piece%02d'%i,load('Props/Door/SM_FR_DoorPiece_%02d'%i),None,(0,0,0),(1,1,1),vis=False)
mesh(BD,'Gash',load('Props/Door/SM_FR_DoorGash'),None,(-2.4,0,130),(1,1,1),vis=False,shadow=False)
c=mesh(BD,'Chips',load('Props/Door/SM_FR_DoorChips'),None,(-4,0,130),(1,1,1),vis=False,shadow=False); c.set_editor_property('bounds_scale',12.0)
await vs(BD,'Tuning|Door',[('SmokeOpenAfterHit2','Float',.22,'How much light and smoke the axe hole lets through, 0-1')]); await vs(BD,'State',[('LocalHit','Vector Structure',None,None)],False)
RESULT['BD']=await comp(BD)
s=component(CH,unreal.SpotLightComponent,'HelmetLamp','Camera',relative_location=V(6,-9,13),relative_rotation=unreal.Rotator(roll=0,pitch=-3,yaw=1.5),inner_cone_angle=1.0,outer_cone_angle=30.0,attenuation_radius=900.0,source_radius=1.6,light_color=unreal.Color(r=255,g=232,b=202),volumetric_scattering_intensity=0.0,light_function_material=load('Materials/M_FR_LF_HelmetLens'))
s.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); s.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE); s.set_editor_property('indirect_lighting_intensity',.6)
await vs(CH,'Tuning|Lamp',[('HelmetLampIntensity','Float',3.2,'Candela. Keep it weak: fire is the hero light'),('HelmetLampScatter','Float',.05,'Glow of the beam in smoke')])
RESULT['CH']=await comp(CH)
