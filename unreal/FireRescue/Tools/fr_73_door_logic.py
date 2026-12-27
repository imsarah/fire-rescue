"""Stage 4: breakable door. Hit 1 cracks it along the grain, hit 2 knocks a hole, hit 3 brings it down. Swap your own model with DoorMeshOverride."""
RESULT={}
IF='/Game/FireRescue/Core/BPI_FR_Interactable'; MPC='"/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global"'
BD=load('Blueprints/BP_FR_BreakableDoor')
for n in ('SndHit2','SndHit3'): await var(BD,n,'SoundBase Object Reference',None,'Tuning|Door')
await comp(BD)
P=lambda i:'(`self.Piece%02d`)'%i
ALL=' '.join(P(i) for i in range(14))
mv=lambda i,x,y,z,p,w,r:'(`SceneComponent.K2_SetRelativeLocationAndRotation` @%s :`NewLocation` (%s %s %s) :`NewRotation` (struct :`Pitch` %s :`Yaw` %s :`Roll` %s))'%(P(i),float(x),float(y),float(z),float(p),float(w),float(r))
# the last blow: every piece gets its own push, scatter and spin, so the door tears apart instead of falling as a row of planks
KICK={2:.28,3:.45,4:1.25,6:1.75,7:1.45,9:1.55,10:.80,11:.32,13:.38}; SPREAD={2:.15,3:.25,4:.55,6:.50,7:.35,9:.70,10:.55,11:.20,13:.30}; SPIN={2:35.,3:70.,4:190.,6:260.,7:150.,9:310.,10:120.,11:45.,13:80.}
def wrench(i,cy,cz,roll,pitch,yaw,x,dz=0.):
    """the blow twists a piece about its own centre (cy, cz in cm), so no board starts its fall standing straight"""
    import math; r=math.radians(roll); return mv(i,x,cy-(cy*math.cos(r)+cz*math.sin(r)),cz-(-cy*math.sin(r)+cz*math.cos(r))+dz,pitch,yaw,roll)
WRENCH=' '.join([wrench(3,-26,165,11.,-3.,6.,3.,-3.),wrench(6,-9.5,174,-9.,-6.,-8.,7.,-5.),wrench(9,12,184,13.,-5.,10.,8.,-7.),wrench(11,25,145,-12.,-4.,-7.,4.,-4.),wrench(13,39,175,-19.,-8.,14.,9.,-9.)])
def fly(ids,k):
    l='(links %s)'%' '.join(P(i) for i in ids); o=['(`PrimitiveComponent.SetCollisionProfileName` @%s :`InCollisionProfileName` "PhysicsActor")'%l]
    for ch in('ECC_Pawn','ECC_Visibility','ECC_Camera'): o.append('(`PrimitiveComponent.SetCollisionResponseToChannel` @%s :`Channel` "%s" :`NewResponse` "ECR_Ignore")'%(l,ch))
    o.append('(`PrimitiveComponent.SetSimulatePhysics` @%s :`bSimulate` true)'%l)
    for i in ids:
        o.append('(`PrimitiveComponent.AddImpulse` @%s :`Impulse` (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.Add_VectorVector` (`Actor.GetActorForwardVector`) (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.RandomUnitVector`) %s)) (* (`self.BreakImpulse`) %s)) :`bVelChange` true)'%(P(i),SPREAD.get(i,.35),k*KICK.get(i,1.) if len(ids)>3 else k))
        o.append('(`PrimitiveComponent.AddAngularImpulseInDegrees` @%s :`Impulse` (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.RandomUnitVector`) %s) :`bVelChange` true)'%(P(i),SPIN.get(i,95.) if len(ids)>3 else 95.))
    return '\n      '.join(o)
openp=lambda v:'(`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` %s :`ParameterName` "DoorOpen" :`ParameterValue` %s)'%(MPC,v)
await dsl(BD,"""
(event `self.ReceiveBeginPlay`
  %s
  ; Optional swap-in door model
  (if (`KismetSystemLibrary.IsValid` (`self.DoorMeshOverride`))
    (`StaticMeshComponent.SetStaticMesh` @(`self.SwapMesh`) :`NewMesh` (`self.DoorMeshOverride`))))
(event `%s.AxeHit` (params (HitPoint))
  (if (not (`self.bBroken`))
    (set `self.Hits` (+ (`self.Hits`) 1))
    (`GameplayStatics.PlaySoundAtLocation` :`Sound` (select `bool` (== (`self.Hits`) 1) :`false` (select `bool` (== (`self.Hits`) 2) :`false` (`self.SndHit3`) :`true` (`self.SndHit2`)) :`true` (`self.SndHit`)) :`Location` HitPoint)
    ; Splinters burst from the point of impact
    (set `self.LocalHit` (`KismetMathLibrary.InverseTransformLocation` (`Actor.GetTransform`) HitPoint))
    (`SceneComponent.K2_SetRelativeLocation` @(`self.Chips`) :`NewLocation` (`KismetMathLibrary.MakeVector` -4.0 (.y (`self.LocalHit`)) (.z (`self.LocalHit`))))
    (`PrimitiveComponent.SetCustomPrimitiveDataFloat` @(`self.Chips`) :`DataIndex` 0 :`Value` (`GameplayStatics.GetTimeSeconds`))
    (`SceneComponent.SetVisibility` @(`self.Chips`) :`bNewVisibility` true)
    (if (>= (`self.Hits`) (`self.HitsToBreak`))
      (`self.BreakDoor`)
     (elif (== (`self.Hits`) 1)
      ; First hit: the slab splits along the grain, an axe gash opens
      (`SceneComponent.SetVisibility` @(`self.SwapMesh`) :`bNewVisibility` false)
      (`SceneComponent.SetVisibility` @(links %s) :`bNewVisibility` true)
      (`SceneComponent.K2_SetRelativeLocation` @(`self.Gash`) :`NewLocation` (`KismetMathLibrary.MakeVector` -1.9 (`KismetMathLibrary.FClamp` (.y (`self.LocalHit`)) -13.0 12.0) (`KismetMathLibrary.FClamp` (.z (`self.LocalHit`)) 116.0 142.0)))
      (`SceneComponent.SetVisibility` @(`self.Gash`) :`bNewVisibility` true)
      (`SceneComponent.K2_AttachToComponent` @(`self.Gash`) :`Parent` (select `bool` (< (.y (`self.LocalHit`)) 0.0) :`false` (`self.Piece08`) :`true` (`self.Piece05`)) :`LocationRule` "KeepWorld" :`RotationRule` "KeepWorld" :`ScaleRule` "KeepWorld")
      %s
     (else
      ; Second hit: the middle is knocked through, firelight and smoke come out
      %s
      %s
      %s
      (for _fire (`self.LinkedFires`)
        (`/Game/FireRescue/Blueprints/BP_FR_Fire.WakeUp` :`self` _fire)))))))
(event `BreakDoor`
  (set `self.bBroken` true)
  (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`self.SndBreak`) :`Location` (`Actor.K2_GetActorLocation`))
  (`PrimitiveComponent.SetCollisionEnabled` @(`self.Blocker`) :`NewType` "NoCollision")
  (`SceneComponent.SetVisibility` @(`self.SwapMesh`) :`bNewVisibility` false)
  (`SceneComponent.SetVisibility` @(links %s) :`bNewVisibility` true)
  ; Splintered strips stay on the hinges and round the latch, the rest falls into the room
  %s
  %s
  %s
  ; Fresh air reaches the fire: the room draws breath, then flares. The hallway fire holds off meanwhile
  (bind _hf (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Game/FireRescue/Blueprints/BP_FR_Fire.BP_FR_Fire_C"))
  (for _ho _hf (`/Game/FireRescue/Blueprints/BP_FR_Fire.HoldOff` :`self` _ho))
  (for _fire (`self.LinkedFires`)
    (`/Game/FireRescue/Blueprints/BP_FR_Fire.TriggerFlare` :`self` _fire :`Warn` (`self.BreakFlareWarn`))))
"""%(openp('0.0'),IF,ALL,'\n      '.join([mv(5,1.6,-.2,0,-.5,0,.3),mv(8,2.2,.3,0,-.7,.6,-.5),mv(4,.5,0,-.1,.2,0,.2),mv(7,.9,.3,0,-.3,-.5,-.25),mv(6,.7,-.2,.1,-.2,.4,0),mv(9,.5,.2,0,-.15,-.4,.1)]),
 fly([5,8],.55),'\n      '.join([mv(4,2.6,-.6,-.4,-1.4,1.2,.9),mv(7,3.4,.8,-.3,-1.9,-1.5,-1.0),mv(6,2.4,-.5,.2,-.6,1.6,.5),mv(9,2.9,.6,.1,-.8,-1.8,-.6),mv(3,1.0,0,0,-.3,.6,.2),mv(10,1.2,.2,0,-.5,-.6,-.3),mv(11,.8,.2,0,-.2,-.5,-.2),mv(2,.8,-.1,0,-.3,.4,.2)]),openp('(`self.SmokeOpenAfterHit2`)'),
 ALL,mv(0,1.5,-1.0,0,-.8,3.5,1.2)+' '+mv(1,.8,-.6,0,-.4,2.0,-.6)+' '+mv(12,2.0,.9,0,-1.0,-4.0,-1.5),WRENCH+'\n  '+fly([2,3,4,6,7,9,10,11,13],1.0),openp('1.0')),'EventGraph')
RESULT['BD']=await comp(BD)
S=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); c=components(BD); pl=[c[n][0] for n in c if n.startswith('Plank') or n=='Handle']
if pl: S.delete_subobjects(S.k2_gather_subobject_data_for_blueprint(BD)[0],pl,BD); RESULT['BD2']=await comp(BD)
# as long as every other warning; 0.7 was hidden under the crash of the door (Loop B)
unreal.get_default_object(cls('Blueprints/BP_FR_BreakableDoor')).set_editor_property('BreakFlareWarn',2.2); save(BD)
RESULT['c']=list(components(BD))
FI=load('Blueprints/BP_FR_Fire'); c=components(FI)
# the grey-box fuel block: real debris sits under every fire now
c['Bed'][1].set_editor_property('visible',False); c['Bed'][1].set_editor_property('cast_shadow',False); w=[c[n][0] for n in c if n.startswith('Wisp')]
if w: S.delete_subobjects(S.k2_gather_subobject_data_for_blueprint(FI)[0],w,FI)
RESULT['FI']=await comp(FI)
