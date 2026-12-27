"""Logic: the firefighter (input, camera, air, thermal, axe, hints)."""
RESULT={}
P='/Game/FireRescue/'
GMR=P+'Core/BP_FR_GameMode'; FIR=P+'Blueprints/BP_FR_Fire'; SUR=P+'Blueprints/BP_FR_Survivor'; BDR=P+'Blueprints/BP_FR_BreakableDoor'; IFC=P+'Core/BPI_FR_Interactable'
MPC='"/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global"'
IA=lambda n:'EnhancedInput|/Game/FireRescue/Input/IA_FR_'+n
CH=load('Core/BP_FR_Character')
await var(CH,'NearDist','Float',99999.0,'State'); await var(CH,'NearFire','/Game/FireRescue/Blueprints/BP_FR_Fire Object Reference',None,'State'); await var(CH,'bNearDoor','Boolean','false','State'); await var(CH,'FlaresTaken','Integer',0,'State')
await var(CH,'LampNear','Float',1.0,'State'); await var(CH,'LampCloseDim','Float',.22,'Tuning|Lamp','Lamp brightness when something is right in front of the mask, 0-1',True); await var(CH,'bBreathing','Boolean','false','State'); component(CH,unreal.AudioComponent,'BreathAudio').set_editor_property('auto_activate',False); await fn(CH,'CanAct',True)
for n in ('SndThermalOff','SndLowAir'): await var(CH,n,'SoundBase Object Reference',None,'Audio')
await var(CH,'SndSteps','Array of SoundBase Object Reference',None,'Audio')
await var(CH,'StepVolume','Float',1.0,'Tuning|Audio','Loudness of your own boots; crouching halves it',True)
await var(CH,'LowAirGapShort','Float',.9,'Tuning|Audio','Seconds between low-air buzzes when the air is nearly gone',True); await var(CH,'LowAirGapLong','Float',5.0,'Tuning|Audio','Seconds between low-air buzzes when the warning starts (at LowAirSeconds)',True)
await var(CH,'HintDelay','Float',.35,'Tuning|Hints','Seconds something must stay in view before its hint shows, so a passing glance never flashes one; the crouch warning is instant',True); await var(CH,'bWarnNear','Boolean','false','State'); await var(CH,'WarnHintRange','Float',480.0,'Tuning|Hints','A fire warning closer than this shows the crouch hint, cm',True); await var(CH,'EndingTurnDelay','Float',.35,'Tuning|Opening','Seconds between winning and turning to look back',True); await var(CH,'HintWant','String','','State'); await var(CH,'HintPrev','String','','State'); await var(CH,'HintHold','Float',0.0,'State')
await var(CH,'AlarmT','Float',0.0,'State'); await var(CH,'StepCount','Integer',0,'State'); await comp(CH)
await dsl(CH,'(fn `CanAct` (returns (bCan :type Boolean)) (return (and (`self.bInputReady`) (not (`self.bEnding`)) (== (`%s.RunState` (`self.GM`)) 0))))'%GMR)
RESULT['fn']=await comp(CH)
sp=lambda n,v:'(`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` %s :`ParameterName` "%s" :`ParameterValue` %s)'%(MPC,n,v)
mr=lambda v,a,b,c,d:'(`KismetMathLibrary.MapRangeClamped` %s %s %s %s %s)'%(v,a,b,c,d)
graph="""
(event `self.ReceiveBeginPlay`
  (bind _pc (cast `PlayerController` (`Pawn.GetController`)))
  (`EnhancedInputSubsystemInterface.AddMappingContext` @(pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc) :`MappingContext` "/Game/FireRescue/Input/IMC_FR_Default.IMC_FR_Default" :`Priority` 0)
  (bind _gm (cast `%(GMR)s` (`GameplayStatics.GetGameMode`)))
  (set `self.GM` _gm)
  (bind _fires (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%(FIR)s.BP_FR_Fire_C"))
  (set `self.Fires` _fires)
  (set `self.Air` (`self.AirMax`))
  (set `self.ThermalBattery` (`self.ThermalBatteryMax`))
  (set `self.EyeHeight` (`self.StandEyeHeight`))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.WalkSpeed`))
  (set `CharacterMovementComponent.MaxWalkSpeedCrouched` (`self.CharacterMovement`) (`self.CrouchSpeed`))
  (bind _hud (`|CreateWidget` :`Class` "/Game/FireRescue/UI/WBP_FR_HUD.WBP_FR_HUD_C" :`OwningPlayer` _pc))
  (set `self.HUD` _hud)
  (`UserWidget.AddToViewport` :`self` _hud :`ZOrder` 0)
  (`WidgetBlueprintLibrary.SetInputMode_GameOnly` :`PlayerController` _pc)
  (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndMask`))
  (`AudioComponent.SetSound` @(`self.BreathAudio`) :`NewSound` (`self.SndBreath`))
)

(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.PlayTime` (+ (`self.PlayTime`) DeltaSeconds))
  (if (> (`self.PlayTime`) (`self.ControlTime`)) (set `self.bInputReady` true))
  ; Breathing starts after the mask-seal sound, not on top of it
  (if (and (not (`self.bBreathing`)) (> (`self.PlayTime`) 1.0)) (set `self.bBreathing` true) (`AudioComponent.FadeIn` @(`self.BreathAudio`) :`FadeInDuration` 0.3 :`FadeVolumeLevel` 1.0))
  (if (`KismetSystemLibrary.IsValid` (`self.GM`))
    (`self.UpdateLook`)
    (`self.UpdateLamp` DeltaSeconds)
    (`self.UpdateAir` DeltaSeconds)
    (`self.UpdateThermal` DeltaSeconds)
    (`self.UpdateAxe` DeltaSeconds)
    (`self.UpdateHint`)
    (`self.UpdateEnding` DeltaSeconds)
    (`self.UpdateCamera` DeltaSeconds)))

(event `%(mv)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Triggered`
    (if (`self.CanAct`)
      (bind _yaw (`KismetMathLibrary.MakeRotator` :`Yaw` (.yaw (`Pawn.GetControlRotation`))))
      (bind (_mx _my) (`KismetMathLibrary.BreakVector2D` ActionValue))
      (`Pawn.AddMovementInput` :`WorldDirection` (`KismetMathLibrary.GetForwardVector` _yaw) :`ScaleValue` _my)
      (`Pawn.AddMovementInput` :`WorldDirection` (`KismetMathLibrary.GetRightVector` _yaw) :`ScaleValue` _mx))))
(event `%(lk)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Triggered`
    (if (`self.CanAct`)
      (bind (_lx _ly) (`KismetMathLibrary.BreakVector2D` ActionValue))
      (`Pawn.AddControllerYawInput` (* _lx (`self.LookSensitivity`)))
      (`Pawn.AddControllerPitchInput` (* _ly (`self.LookSensitivity`))))))
(event `%(cr)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Started`
    (if (`self.CanAct`)
      (if (`self.bIsCrouched`) (`self.UnCrouch`)
       (else (`self.Crouch`) (set `self.CrouchUses` (+ (`self.CrouchUses`) 1)))))))
(event `%(it)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Started`
    (if (and (`self.CanAct`) (`KismetSystemLibrary.DoesImplementInterface` (`self.LookActor`) "%(IFC)s.BPI_FR_Interactable_C") (not (`self.bNearDoor`)))
      (set `self.InteractUses` (+ (`self.InteractUses`) 1))
      (message `%(IFC)s.Interact` :`self` (`self.LookActor`) :`Interactor` self))))
(event `%(sw)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Started`
    (if (and (`self.CanAct`) (not (`self.bSwinging`)))
      (set `self.bSwinging` true) (set `self.SwingT` 0.0) (set `self.bSwingHitDone` false)
      (set `self.SwingUses` (+ (`self.SwingUses`) 1))
      (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndSwing`)))))
(event `%(th)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Started`
    (if (`self.CanAct`)
      (if (`self.bThermalOn`) (set `self.bThermalOn` false) (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndThermalOff`))
       (elif (> (`self.ThermalBattery`) (`self.ThermalMinToStart`))
        (set `self.bThermalOn` true)
        (set `self.ThermalUses` (+ (`self.ThermalUses`) 1))
        (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndThermal`)))))))
(event `%(rs)s`
  (params (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
  (:`Started`
    (if (and (`KismetSystemLibrary.IsValid` (`self.GM`)) (!= (`%(GMR)s.RunState` (`self.GM`)) 0) (> (`%(GMR)s.EndTime` (`self.GM`)) 0.6))
      (`%(GMR)s.RestartRun` :`self` (`self.GM`)))))

(event `FlareHit` (params (AirLoss :type Float))
  (if (`self.CanAct`)
    (set `self.Air` (- (`self.Air`) AirLoss))
    (set `self.FlaresTaken` (+ (`self.FlaresTaken`) 1))
    (set `self.FlareKick` 1.0)))

(event `UpdateLook`
  ; What is the player looking at, within reach
  (bind _ls (`SceneComponent.K2_GetComponentLocation` @(`self.Camera`)))
  (bind (_lhit _lok) (`KismetSystemLibrary.LineTraceSingle` :`Start` _ls :`End` (`KismetMathLibrary.Add_VectorVector` _ls (`KismetMathLibrary.Multiply_VectorFloat` (`SceneComponent.GetForwardVector` @(`self.Camera`)) (`self.InteractReach`))) :`TraceChannel` "TraceTypeQuery1" :`bIgnoreSelf` true))
  (bind (_b1 _b2 _b3 _b4 _b5 _ip _b7 _b8 _b9 _ha) (`GameplayStatics.BreakHitResult` _lhit))
  (set `self.LookActor` _ha)
  (set `self.LookPoint` _ip)
  (set `self.bNearDoor` false)
  (cast `%(BDR)s` (`self.LookActor`)
    (:`then` (bind _bd (cast `%(BDR)s` (`self.LookActor`) :!pure true)) (set `self.bNearDoor` (not (`%(BDR)s.bBroken` _bd))))
    (:`CastFailed`)))

(event `UpdateLamp` (params (Dt :type Float))
  ; The lamp eases off when a surface is close, so it never burns a hot disc into the door
  (bind _ps (`SceneComponent.K2_GetComponentLocation` @(`self.Camera`)))
  (bind (_phit _pok) (`KismetSystemLibrary.LineTraceSingle` :`Start` _ps :`End` (`KismetMathLibrary.Add_VectorVector` _ps (`KismetMathLibrary.Multiply_VectorFloat` (`SceneComponent.GetForwardVector` @(`self.Camera`)) 420.0)) :`TraceChannel` "TraceTypeQuery1" :`bIgnoreSelf` true))
  (bind (_p1 _p2 _p3 _pd _p5 _pp _p7 _p8 _p9 _pa) (`GameplayStatics.BreakHitResult` _phit))
  (bind _pdist (select `bool` _pok :`false` 420.0 :`true` (`KismetMathLibrary.Vector_Distance` _ps _pp)))
  (set `self.LampNear` (`KismetMathLibrary.FInterpTo` (`self.LampNear`) (`KismetMathLibrary.MapRangeClamped` _pdist 70.0 380.0 (`self.LampCloseDim`) 1.0) Dt 5.0)))

(event `UpdateAir` (params (Dt :type Float))
  ; Nearest fire drives smoke glow, contact damage and the flare hint
  (set `self.NearDist` 99999.0)
  (set `self.bWarnNear` false)
  (for _f (`self.Fires`)
    (bind _d (`KismetMathLibrary.VSizeXY` (`KismetMathLibrary.Subtract_VectorVector` (`Actor.K2_GetActorLocation` :`self` _f) (`Actor.K2_GetActorLocation`))))
    (if (and (< _d (`self.WarnHintRange`)) (== (`%(FIR)s.FireState` _f) 1)) (set `self.bWarnNear` true))
    (if (< _d (`self.NearDist`)) (set `self.NearDist` _d) (set `self.NearFire` _f)))
  (if (`KismetSystemLibrary.IsValid` (`self.NearFire`))
    (bind _fl (`Actor.K2_GetActorLocation` @(`self.NearFire`)))
    (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` %(MPC)s :`ParameterName` "GlowPos" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _fl) (.y _fl) (+ (.z _fl) 80.0) 0.0))
    %(glow)s
    (set `self.bTouchingFire` (< (`self.NearDist`) (`%(FIR)s.ContactRadius` (`self.NearFire`)))))
  (if (`self.CanAct`)
    (set `self.Air` (`KismetMathLibrary.FMax` 0.0 (- (`self.Air`) (* Dt (select `bool` (`self.bTouchingFire`) :`false` 1.0 :`true` (`self.FireDrainMultiplier`))))))
    ; Low-air buzzer: slow at first, almost continuous at the end
    (if (< (`self.Air`) (`self.LowAirSeconds`))
      (set `self.AlarmT` (- (`self.AlarmT`) Dt))
      (if (<= (`self.AlarmT`) 0.0)
        (set `self.AlarmT` (`KismetMathLibrary.MapRangeClamped` (`self.Air`) 0.0 (`self.LowAirSeconds`) (`self.LowAirGapShort`) (`self.LowAirGapLong`)))
        (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndLowAir`))))
    (if (<= (`self.Air`) 0.0) (`%(GMR)s.Fail` :`self` (`self.GM`))))
  %(low)s
  (`AudioComponent.SetPitchMultiplier` @(`self.BreathAudio`) :`NewPitchMultiplier` %(pitch)s))

(event `UpdateThermal` (params (Dt :type Float))
  ; Short battery that recharges; fade speed gives the camera its lag
  (if (`self.bThermalOn`)
    (set `self.ThermalBattery` (- (`self.ThermalBattery`) Dt))
    (if (or (<= (`self.ThermalBattery`) 0.0) (not (`self.CanAct`))) (set `self.bThermalOn` false) (`GameplayStatics.PlaySound2D` :`Sound` (`self.SndThermalOff`)))
   (else
    (set `self.ThermalBattery` (`KismetMathLibrary.FMin` (`self.ThermalBatteryMax`) (+ (`self.ThermalBattery`) (* Dt (`self.ThermalRechargePerSecond`)))))))
  (set `self.ThermalAmount` (`KismetMathLibrary.FInterpTo` (`self.ThermalAmount`) (select `bool` (`self.bThermalOn`) :`false` 0.0 :`true` 1.0) Dt (`self.ThermalFadeSpeed`)))
  %(therm)s
  ; Weak helmet lamp, off while the thermal picture is up
  (`LightComponent.SetIntensity` @(`self.HelmetLamp`) :`NewIntensity` (* (`self.HelmetLampIntensity`) (* (`self.LampNear`) (- 1.0 (`self.ThermalAmount`)))))
  %(lamp)s)

(event `UpdateAxe` (params (Dt :type Float))
  (set `self.AxeHold` (- (`self.AxeHold`) Dt))
  (if (`self.bSwinging`)
    (set `self.AxeHold` (`self.AxeStowDelay`))
    (set `self.SwingT` (+ (`self.SwingT`) Dt))
    (if (and (not (`self.bSwingHitDone`)) (>= (`self.SwingT`) (`self.SwingHitTime`)))
      (set `self.bSwingHitDone` true)
      (`self.AxeStrike`))
    (if (>= (`self.SwingT`) (`self.SwingDuration`)) (set `self.bSwinging` false) (set `self.SwingT` 0.0)))
  ; Axe is only in frame when it is useful
  (set `self.AxeShown` (`KismetMathLibrary.FInterpTo` (`self.AxeShown`) (select `bool` (and (or (`self.bNearDoor`) (> (`self.AxeHold`) 0.0)) (not (`self.bEnding`))) :`false` 0.0 :`true` 1.0) Dt 9.0))
  (`SceneComponent.SetVisibility` @(`self.HandsRoot`) :`bNewVisibility` (> (`self.AxeShown`) 0.03) :`bPropagateToChildren` true)
  (bind _sw (/ (`self.SwingT`) (`self.SwingDuration`)))
  (`SceneComponent.K2_SetRelativeLocationAndRotation` @(`self.HandsRoot`)
    :`NewLocation` (`KismetMathLibrary.MakeVector` (+ 46.0 %(sx1)s %(sx2)s) (+ 34.0 %(sy1)s %(sy2)s) (+ -96.0 (* 58.0 (`self.AxeShown`)) %(sz1)s %(sz2)s))
    :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` -24.0 :`Pitch` (+ %(sp1)s %(sp2)s %(sp3)s) :`Yaw` (+ -46.0 %(sw1)s %(sw2)s))))
(event `AxeStrike`
  (bind _as (`SceneComponent.K2_GetComponentLocation` @(`self.Camera`)))
  (bind (_ahit _aok) (`KismetSystemLibrary.LineTraceSingle` :`Start` _as :`End` (`KismetMathLibrary.Add_VectorVector` _as (`KismetMathLibrary.Multiply_VectorFloat` (`SceneComponent.GetForwardVector` @(`self.Camera`)) (`self.AxeReach`))) :`TraceChannel` "TraceTypeQuery1" :`bIgnoreSelf` true))
  (bind (_a1 _a2 _a3 _a4 _a5 _aip _a7 _a8 _a9 _aha) (`GameplayStatics.BreakHitResult` _ahit))
  (if (`KismetSystemLibrary.DoesImplementInterface` _aha "%(IFC)s.BPI_FR_Interactable_C")
    (set `self.FlareKick` 0.35)
    (message `%(IFC)s.AxeHit` :`self` _aha :`HitPoint` _aip)))

(event `UpdateHint`
  ; One hint at a time; each stops after the action has been done twice
  (set `self.HintWant` "")
  (if (and (`self.CanAct`) (> (`self.PlayTime`) (`self.GoalShowTime`)))
    (if (and (< (`self.CrouchUses`) 2) (not (`self.bIsCrouched`)) (`self.bWarnNear`))
      (set `self.HintWant` "C   get low")
     (elif (and (`self.bNearDoor`) (< (`self.SwingUses`) 2))
      (set `self.HintWant` "LMB   swing axe")
     (elif (and (not (`self.bNearDoor`)) (< (`self.InteractUses`) 2) (`KismetSystemLibrary.DoesImplementInterface` (`self.LookActor`) "%(IFC)s.BPI_FR_Interactable_C"))
      (cast `%(SUR)s` (`self.LookActor`)
        (:`then` (bind _sv (cast `%(SUR)s` (`self.LookActor`) :!pure true)) (if (== (`%(SUR)s.SurvivorState` _sv) 0) (set `self.HintWant` "E   take hold")))
        (:`CastFailed` (bind _brk (cast `%(BDR)s` (`self.LookActor`) :!pure true)) (bind _dr (cast `/Game/FireRescue/Blueprints/BP_FR_Door` (`self.LookActor`) :!pure true)) (if (and (not (`KismetSystemLibrary.IsValid` _brk)) (not (`/Game/FireRescue/Blueprints/BP_FR_Door.bOpen` _dr))) (set `self.HintWant` "E   door"))))
     (elif (and (< (`self.ThermalUses`) 2) (not (`self.bThermalOn`)) (> (`self.PlayTime`) 11.0) (> (`self.ThermalBattery`) (`self.ThermalMinToStart`)))
      (set `self.HintWant` "T   thermal"))))))
  ; Show it only when it has been wanted for a moment; clearing and the crouch warning are instant
  (if (!= (`self.HintWant`) (`self.HintPrev`)) (set `self.HintPrev` (`self.HintWant`)) (set `self.HintHold` 0.0))
  (set `self.HintHold` (+ (`self.HintHold`) (`GameplayStatics.GetWorldDeltaSeconds`)))
  (if (or (== (`self.HintWant`) "") (== (`self.HintWant`) "C   get low") (> (`self.HintHold`) (`self.HintDelay`))) (set `self.HintText` (`self.HintWant`))))

(event `UpdateEnding` (params (Dt :type Float))
  (if (== (`%(GMR)s.RunState` (`self.GM`)) 1)
    ; Mask off, look back at the building
    (set `self.bEnding` true)
    (set `self.EndingT` (+ (`self.EndingT`) Dt))
    (if (> (`self.EndingT`) (`self.EndingTurnDelay`))
      (`Controller.SetControlRotation` @(`Pawn.GetController`) :`NewRotation` (`KismetMathLibrary.RInterpTo` (`Pawn.GetControlRotation`) (struct :`Pitch` 9.0) Dt 1.5)))))

(event `UpdateCamera` (params (Dt :type Float))
  (set `self.EyeHeight` (`KismetMathLibrary.FInterpTo` (`self.EyeHeight`) (select `bool` (`self.bIsCrouched`) :`false` (`self.StandEyeHeight`) :`true` (`self.CrouchEyeHeight`)) Dt (`self.EyeHeightSpeed`)))
  (bind _spd (`KismetMathLibrary.VSizeXY` (`Actor.GetVelocity`)))
  (set `self.StridePhase` (+ (`self.StridePhase`) (/ (* _spd Dt) (`self.StrideLength`))))
  (set `self.BobBlend` (`KismetMathLibrary.FInterpTo` (`self.BobBlend`) (`KismetMathLibrary.FClamp` (/ _spd (`self.WalkSpeed`)) 0.0 1.0) Dt 6.0))
  ; A boot lands at the bottom of every bob
  (bind _foot (`KismetMathLibrary.FFloor` (+ 0.25 (* 2.0 (`self.StridePhase`)))))
  (if (> _foot (`self.StepCount`))
    (set `self.StepCount` _foot)
    (if (> (`self.BobBlend`) 0.2)
      (bind (_stp _sti) (`KismetArrayLibrary.Array_Random` :`TargetArray` (`self.SndSteps`)))
      (`GameplayStatics.PlaySound2D` :`Sound` _stp :`VolumeMultiplier` (* (`self.StepVolume`) (select `bool` (`self.bIsCrouched`) :`false` 1.0 :`true` 0.5)) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.93 1.06))))
  ; Small settle after turning
  (bind _cr (`Pawn.GetControlRotation`))
  (set `self.TurnRoll` (`KismetMathLibrary.FInterpTo` (`self.TurnRoll`) (`KismetMathLibrary.FClamp` (* (`KismetMathLibrary.SafeDivide` (`KismetMathLibrary.NormalizeAxis` (- (.yaw _cr) (`self.LastYaw`))) Dt) (`self.TurnSettle`)) (- (`self.MaxRoll`)) (`self.MaxRoll`)) Dt 5.0))
  (set `self.LastYaw` (.yaw _cr))
  (set `self.FlareKick` (`KismetMathLibrary.FInterpTo` (`self.FlareKick`) 0.0 Dt 5.0))
  ; Two vertical bobs per stride, one side sway, uneven steps, breathing at rest
  (bind _ph (* 6.28318 (`self.StridePhase`)))
  (bind _bob (* (* (`self.BobHeight`) (`self.BobBlend`)) (* (`KismetMathLibrary.Sin` (* 2.0 _ph)) (+ 1.0 (* (`self.StepUnevenness`) (`KismetMathLibrary.Sin` _ph))))))
  (bind _breath (* (`self.BreathHeight`) (`KismetMathLibrary.Sin` (* 6.28318 (* (`self.BreathRate`) (`self.PlayTime`))))))
  (`SceneComponent.K2_SetRelativeLocation` @(`self.Camera`) :`NewLocation` (`KismetMathLibrary.MakeVector` 8.0 (* (* (`self.BobSway`) (`self.BobBlend`)) (`KismetMathLibrary.Sin` _ph)) (+ (- (`self.EyeHeight`) (`CapsuleComponent.GetScaledCapsuleHalfHeight` @(`self.CapsuleComponent`))) _bob _breath)))
  (`SceneComponent.K2_SetWorldRotation` @(`self.Camera`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` (`self.TurnRoll`) :`Pitch` (- (.pitch _cr) (* 2.2 (`self.FlareKick`))) :`Yaw` (.yaw _cr))))
"""%dict(GMR=GMR,FIR=FIR,SUR=SUR,BDR=BDR,IFC=IFC,MPC=MPC,mv=IA('Move'),lk=IA('Look'),cr=IA('Crouch'),it=IA('Interact'),sw=IA('Swing'),th=IA('Thermal'),rs=IA('Restart'),
 glow=sp('FlareGlow','(+ (`%s.FlareAmount` (`self.NearFire`)) (* 0.3 (`%s.WarnAmount` (`self.NearFire`))))'%(FIR,FIR)),
 low=sp('LowAir',mr('(`self.Air`)','0.0','(`self.LowAirSeconds`)','1.0','0.0')), pitch=mr('(`self.Air`)','0.0','60.0','1.45','1.0'),
 lamp=sp('LampScatter','(* (`self.HelmetLampScatter`) (- 1.0 (`self.ThermalAmount`)))'),
 therm=sp('Thermal','(`self.ThermalAmount`)'),
 sx1=mr('_sw','.28','.45','0.0','24.0'),sx2=mr('_sw','.55','1.0','0.0','-24.0'),sy1=mr('_sw','.1','.45','0.0','-32.0'),sy2=mr('_sw','.55','1.0','0.0','32.0'),
 sz1=mr('_sw','0.0','.28','0.0','16.0'),sz2=mr('_sw','.3','.45','0.0','-16.0'),
 sw1=mr('_sw','0.0','.28','0.0','44.0'),sw2=mr('_sw','.55','1.0','0.0','-44.0'),
 sp1=mr('_sw','0.0','.28','0.0','38.0'),sp2=mr('_sw','.28','.45','0.0','-104.0'),sp3=mr('_sw','.55','1.0','0.0','66.0'))
graph=graph.replace('.28 .45','0.28 0.45').replace('.55 1.0','0.55 1.0').replace(' .1 .45',' 0.1 0.45').replace(' .3 .45',' 0.3 0.45').replace('0.0 .28','0.0 0.28')
WS=unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)
if not EAL.does_asset_exist(P+'UI/WBP_FR_HUD'):
    f=unreal.WidgetBlueprintFactory(); f.set_editor_property('parent_class',unreal.UserWidget)
    w=AT.create_asset('WBP_FR_HUD',P+'UI',None,f); save(w)
await dsl(CH,graph,'EventGraph')
RESULT['CH']=await comp(CH)
# class defaults
do=unreal.get_default_object(cls('Core/BP_FR_Character'))
mv=do.get_editor_property('character_movement'); na=mv.get_editor_property('nav_agent_props'); na.set_editor_property('can_crouch',True); mv.set_editor_property('nav_agent_props',na)
mv.set_editor_property('max_acceleration',1400.0); mv.set_editor_property('braking_deceleration_walking',1300.0)
ds=unreal.get_default_object(cls('Blueprints/BP_FR_Survivor'))
ds.set_editor_property('auto_possess_ai',unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); ds.set_editor_property('use_controller_rotation_yaw',False)
mv=ds.get_editor_property('character_movement'); mv.set_editor_property('orient_rotation_to_movement',True); mv.set_editor_property('max_walk_speed',210.0)
cap=ds.get_editor_property('capsule_component'); cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,unreal.CollisionResponseType.ECR_IGNORE); cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
ds.set_editor_property('Data',load('Data/DA_FR_Survivor_Closet'))
dg=unreal.get_default_object(cls('Core/BP_FR_GameMode')); dg.set_editor_property('default_pawn_class',cls('Core/BP_FR_Character'))
for n in ('Core/BP_FR_Character','Blueprints/BP_FR_Survivor','Core/BP_FR_GameMode'): RESULT[n]=await comp(load(n))
RESULT['chk']=[str(unreal.get_default_object(cls('Core/BP_FR_GameMode')).get_editor_property('default_pawn_class')),unreal.get_default_object(cls('Core/BP_FR_Character')).character_movement.nav_agent_props.can_crouch]
