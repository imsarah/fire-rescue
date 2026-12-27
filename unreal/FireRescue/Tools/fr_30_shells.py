"""Blueprint shells: classes, components, tuning variables, function signatures. No logic."""
RESULT={}
CUBE=load('/Engine/BasicShapes/Cube'); CYL=load('/Engine/BasicShapes/Cylinder'); SPH=load('/Engine/BasicShapes/Sphere'); CONE=load('/Engine/BasicShapes/Cone')
MI=lambda n: load('Materials/MI_FR_'+n)
V=unreal.Vector; R=lambda p=0,y=0,r=0: unreal.Rotator(roll=r,pitch=p,yaw=y)
SM=unreal.StaticMeshComponent; SC=unreal.SceneComponent
def mesh(b,name,m,mat,loc,scale,rot=None,parent=None,coll='NoCollision',shadow=True,stencil=None,nav=False):
    c=component(b,SM,name,parent)
    c.set_editor_property('static_mesh',m); c.set_editor_property('override_materials',[mat])
    c.set_editor_property('relative_location',V(*loc)); c.set_editor_property('relative_scale3d',V(*scale)); c.set_editor_property('relative_rotation',rot or R())
    c.set_collision_profile_name(coll); c.set_editor_property('cast_shadow',shadow); c.set_editor_property('can_ever_affect_navigation',nav)
    c.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
    if stencil: c.set_editor_property('render_custom_depth',True); c.set_editor_property('custom_depth_stencil_value',stencil)
    return c
I=await bp('Core/BPI_FR_Interactable',unreal.Interface.static_class())
await fn(I,'Interact'); await fn(I,'AxeHit')
await dsl(I,'(fn `Interact` (params (Interactor :type "Actor Object Reference")))\n(fn `AxeHit` (params (HitPoint :type "Vector Structure")))')
RESULT['I']=await comp(I)

ACT=unreal.Actor.static_class()
GM=await bp('Core/BP_FR_GameMode',unreal.GameModeBase.static_class())
CH=await bp('Core/BP_FR_Character',unreal.Character.static_class())
FI=await bp('Blueprints/BP_FR_Fire',ACT)
BD=await bp('Blueprints/BP_FR_BreakableDoor',ACT)
DO=await bp('Blueprints/BP_FR_Door',ACT)
SU=await bp('Blueprints/BP_FR_Survivor',unreal.Character.static_class())
SP=await bp('Blueprints/BP_FR_SafePathMarker',ACT)
EZ=await bp('Blueprints/BP_FR_ExitZone',ACT)
for b in (BD,DO,SU):
    try: await CT('BlueprintToolsets.BlueprintToolset.AddInterface',blueprint=ref(b),interfaceClass=ref(cls('Core/BPI_FR_Interactable')))
    except Exception as e: RESULT['iface_'+b.get_name()]=str(e)[:300]

T=lambda n:'/Game/FireRescue/'+n+' Object Reference'
async def vs(b,cat,rows,edit=True):
    for r in rows: await var(b,r[0],r[1],r[2] if len(r)>2 else None,cat,r[3] if len(r)>3 else None,edit)
F='Float'; B='Boolean'; N='Integer'
SND='SoundBase Object Reference'
await vs(GM,'State',[('RunState',N,0,'0 playing, 1 saved, 2 failed'),('RunTime',F,0.0),('BestTime',F,0.0),('SurvivorsSaved',N,0),('SurvivorsTotal',N,1),('bLeading',B,'false'),('bNewBest',B,'false'),('EndTime',F,0.0)],False)
await vs(CH,'Tuning|Air',[('AirMax',F,120.0,'Seconds of air at normal drain'),('FireDrainMultiplier',F,6.0,'Air drain while touching fire'),('LowAirSeconds',F,30.0)])
await vs(CH,'Tuning|Thermal',[('ThermalBatteryMax',F,12.0),('ThermalRechargePerSecond',F,0.6),('ThermalMinToStart',F,2.0),('ThermalFadeSpeed',F,7.0,'Lower = more lag')])
await vs(CH,'Tuning|Move',[('WalkSpeed',F,260.0),('CrouchSpeed',F,150.0),('LookSensitivity',F,0.7),('StandEyeHeight',F,162.0),('CrouchEyeHeight',F,82.0),('EyeHeightSpeed',F,7.0)])
await vs(CH,'Tuning|Camera',[('StrideLength',F,150.0,'cm per full stride (two steps)'),('BobHeight',F,2.4),('BobSway',F,1.5),('StepUnevenness',F,0.35),('BreathHeight',F,0.7),('BreathRate',F,0.32),('TurnSettle',F,0.012),('MaxRoll',F,0.9)])
await vs(CH,'Tuning|Axe',[('SwingDuration',F,0.75),('SwingHitTime',F,0.34),('AxeReach',F,210.0),('InteractReach',F,220.0),('AxeStowDelay',F,1.6)])
await vs(CH,'Tuning|Opening',[('BlackTime',F,1.2),('FadeTime',F,1.8),('ControlTime',F,1.5),('GoalShowTime',F,7.0)])
await vs(CH,'Audio',[('SndBreath',SND),('SndSwing',SND),('SndMask',SND),('SndThermal',SND)])
await vs(CH,'State',[('Air',F,120.0),('ThermalBattery',F,12.0),('bThermalOn',B,'false'),('ThermalAmount',F,0.0),('PlayTime',F,0.0),('bTouchingFire',B,'false'),('bSwinging',B,'false'),('SwingT',F,0.0),('bSwingHitDone',B,'false'),('AxeShown',F,0.0),('AxeHold',F,0.0),('EyeHeight',F,162.0),('StridePhase',F,0.0),('BobBlend',F,0.0),('LastYaw',F,0.0),('TurnRoll',F,0.0),('SettleZ',F,0.0),('bEnding',B,'false'),('EndingT',F,0.0),('FlareKick',F,0.0),('ThermalUses',N,0),('SwingUses',N,0),('InteractUses',N,0),('CrouchUses',N,0),('HintText','String'),('LookActor','Actor Object Reference'),('LookPoint','Vector Structure'),('bInputReady',B,'false'),('bWarned',B,'false'),('Fires','Array of BP_FR_Fire Object Reference'.replace('BP_FR_Fire','/Game/FireRescue/Blueprints/BP_FR_Fire')),('HUD','UserWidget Object Reference'),('GM',T('Core/BP_FR_GameMode'))],False)
await vs(FI,'Tuning|Fire',[('bEnabled',B,'true'),('bAutoFlare',B,'true'),('bCastsShadows',B,'true','Only for fires near the player path'),('FireScale',F,1.0),('LightIntensity',F,2600.0),('LightRadius',F,900.0),('ContactRadius',F,75.0),('LowFireScale',F,1.0,'Resting flame size 0-1')])
await vs(FI,'Tuning|Flare',[('FlareRadius',F,300.0),('FlareAirLoss',F,35.0),('SafeHeadHeight',F,110.0,'Head below this survives the roll-over'),('WarnDuration',F,2.2),('FlareDuration',F,1.4),('FlareIntervalMin',F,9.0),('FlareIntervalMax',F,14.0),('ActivationRadius',F,750.0),('FlareLightScale',F,4.0)])
await vs(FI,'Audio',[('SndRumble',SND),('SndWarn',SND),('SndFlare',SND)])
await vs(FI,'State',[('FireState',N,0,'0 idle, 1 warning, 2 flare'),('StateTime',F,0.0),('NextFlareIn',F,6.0),('FlareAmount',F,0.0),('WarnAmount',F,0.0),('bHitThisFlare',B,'false'),('CurWarn',F,2.2),('Seed',F,0.0),('FlareCount',N,0)],False)
await vs(BD,'Tuning|Door',[('HitsToBreak',N,3),('BreakImpulse',F,260.0),('BreakFlareWarn',F,0.7),('LinkedFires','Array of /Game/FireRescue/Blueprints/BP_FR_Fire Object Reference'),('DoorMeshOverride','StaticMesh Object Reference',None,'Set to swap in your own door model'),('SndHit',SND),('SndBreak',SND)])
await vs(BD,'State',[('Hits',N,0),('bBroken',B,'false')],False)
await vs(DO,'Tuning|Door',[('bOpen',B,'false'),('OpenAngle',F,96.0),('SwingSpeed',F,5.0),('SndCreak',SND)])
await vs(DO,'State',[('Angle',F,0.0)],False)
await vs(SU,'Tuning|Survivor',[('Data',T('Data/PDA_FR_SurvivorData')),('SndKnock',SND)])
await vs(SU,'State',[('SurvivorState',N,0,'0 hiding, 1 following, 2 saved'),('KnockT',F,2.0),('RepathT',F,0.0),('WalkPhase',F,0.0),('KnockCount',N,0)],False)

# --- components
cam=component(CH,unreal.CameraComponent,'Camera','CapsuleComponent' if 'CapsuleComponent' in components(CH) else list(components(CH))[1])
cam.set_editor_property('relative_location',V(0,0,74)); cam.set_editor_property('use_pawn_control_rotation',False); cam.set_editor_property('field_of_view',92.0)
component(CH,SC,'HandsRoot','Camera',relative_location=V(46,10,-26),relative_rotation=R(0,0,-28))
k=dict(parent='HandsRoot',shadow=False)
mesh(CH,'AxeHandle',CYL,MI('Door'),(0,0,0),(.035,.045,.85),**k)
mesh(CH,'AxeHead',CUBE,MI('Red'),(9,0,36),(.20,.03,.12),**k)
mesh(CH,'AxePick',CUBE,MI('Metal'),(-9,0,38),(.14,.025,.04),**k)
mesh(CH,'RightGlove',SPH,MI('Glove'),(0,0,8),(.11,.12,.13),**k)
mesh(CH,'LeftGlove',SPH,MI('Glove'),(0,0,-24),(.11,.12,.13),**k)
mesh(CH,'RightSleeve',CYL,MI('Sleeve'),(-17,12,0),(.12,.12,.38),R(-60,-35,0),**k)
mesh(CH,'LeftSleeve',CYL,MI('Sleeve'),(-17,-12,-32),(.12,.12,.38),R(-60,35,0),**k)
component(CH,unreal.AudioComponent,'BreathAudio','Camera')

for i,(x,y,s,h) in enumerate([(0,0,.55,1.0),(28,14,.38,.7),(-26,18,.42,.8),(6,-26,.34,.6)]):
    mesh(FI,'Flame%d'%i,CONE,load('Materials/M_FR_FlameGB'),(x,y,h*50),(s,s,h),shadow=False,stencil=2)
mesh(FI,'Bed',CUBE,MI('Char'),(0,0,6),(.9,.8,.14),R(0,12,0))
for i in range(3): mesh(FI,'Wisp%d'%i,SPH,load('Materials/M_FR_WispGB'),(0,0,220),(.9,.5,.16),shadow=False)
L=component(FI,unreal.PointLightComponent,'FireLight',None,relative_location=V(0,0,85),light_color=unreal.Color(r=255,g=132,b=48),intensity=2600.0,attenuation_radius=900.0,source_radius=18.0)
L.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
component(FI,unreal.AudioComponent,'RumbleAudio')

for i in range(5): mesh(BD,'Plank%d'%i,CUBE,MI('Door'),(0,-40+20*i,107.5),(.045,.196,2.13))
mesh(BD,'SwapMesh',CUBE,MI('Door'),(0,0,107.5),(.045,.98,2.13)).set_editor_property('visible',False)
mesh(BD,'Handle',CYL,MI('Metal'),(-5,38,102),(.03,.03,.12),R(0,0,90))
bx=component(BD,unreal.BoxComponent,'Blocker',None,relative_location=V(0,0,107.5),box_extent=V(4,50,107.5)); bx.set_collision_profile_name('BlockAll'); bx.set_editor_property('can_ever_affect_navigation',False)
component(DO,SC,'Hinge')
mesh(DO,'DoorMesh',CUBE,MI('DoorOther'),(0,50,107.5),(.045,.98,2.13),parent='Hinge',coll='BlockAll')
mesh(DO,'Knob',SPH,MI('Metal'),(-5,90,100),(.06,.06,.06),parent='Hinge')

mesh(SU,'Body',CONE,MI('Blanket'),(0,0,-22),(.62,.55,1.35),stencil=1)
mesh(SU,'Shoulders',SPH,MI('Blanket'),(0,0,28),(.46,.54,.42),stencil=1)
mesh(SU,'HoodHead',SPH,MI('Blanket'),(4,0,60),(.27,.27,.33),stencil=1)
mesh(SU,'FootL',SPH,MI('Fabric'),(6,-10,-82),(.26,.11,.12),stencil=1)
mesh(SU,'FootR',SPH,MI('Fabric'),(6,10,-82),(.26,.11,.12),stencil=1)
a=component(SU,unreal.AudioComponent,'KnockAudio'); a.set_editor_property('auto_activate',False)

m=mesh(SP,'Marker',CUBE,MI('Night'),(0,0,1.5),(.55,.22,.01),shadow=False,stencil=3); m.set_editor_property('render_in_main_pass',False); m.set_editor_property('render_custom_depth',False)
z=component(EZ,unreal.BoxComponent,'Zone',None,box_extent=V(120,180,130),relative_location=V(0,0,130)); z.set_collision_profile_name('OverlapAll'); z.set_editor_property('can_ever_affect_navigation',False)
for b in (GM,CH,FI,BD,DO,SU,SP,EZ): RESULT[b.get_name()]=[await comp(b),[n for n in components(b)]]
