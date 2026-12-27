"""Logic: game mode, fire (flare-ups), survivor, safe-path marker, exit zone."""
RESULT={}
P='/Game/FireRescue/'
CHR=P+'Core/BP_FR_Character'; GMR=P+'Core/BP_FR_GameMode'; FIR=P+'Blueprints/BP_FR_Fire'; SUR=P+'Blueprints/BP_FR_Survivor'; SPM=P+'Blueprints/BP_FR_SafePathMarker'; IF=P+'Core/BPI_FR_Interactable'; SG=P+'Core/BP_FR_SaveGame'
CH=load('Core/BP_FR_Character'); GM=load('Core/BP_FR_GameMode'); FI=load('Blueprints/BP_FR_Fire'); SU=load('Blueprints/BP_FR_Survivor'); SP=load('Blueprints/BP_FR_SafePathMarker'); EZ=load('Blueprints/BP_FR_ExitZone')
# stub so the fire can call it; the character script fills it in
if 'FlareHit' not in str(await CT('BlueprintToolsets.BlueprintToolset.ListEvents',blueprint=ref(CH))):
    await dsl(CH,'(event `FlareHit` (params (AirLoss :type Float)) (set `self.FlareKick` 1.0))','EventGraph'); await comp(CH)
# audio: one looping rumble per real fire, one owned warning sound that can be stopped, fades instead of hard cuts
await var(FI,'RumbleVolume','Float',1.0,'Tuning|Audio','Loudness of this fire; 0 = silent (background fires)',True); await var(GM,'bRestarting','Boolean','false','State')
component(FI,unreal.AudioComponent,'RumbleAudio').set_editor_property('auto_activate',False); component(FI,unreal.AudioComponent,'WarnAudio').set_editor_property('auto_activate',False); await comp(FI)
S1='SoundBase Object Reference'; SA='Array of SoundBase Object Reference'
for n,t in (('SndWin',S1),('SndFail',S1),('SndBeams',SA)): await var(GM,n,t,None,'Audio')
for n,v,tip in (('BeamGapMin',9.0,'Shortest wait between creaks of the building, seconds'),('BeamGapMax',20.0,'Longest wait between creaks of the building, seconds'),('BeamVolume',1.0,'Loudness of the creaking building')): await var(GM,n,'Float',v,'Tuning|Audio',tip,True)
await var(GM,'BeamT','Float',8.0,'State'); await var(GM,'EndAudio','AudioComponent Object Reference',None,'State'); await comp(GM)
await var(SU,'SndKnock2',S1,None,'Audio'); await var(SU,'SndKnock3',S1,None,'Audio'); await var(SU,'SndCoughs',SA,None,'Audio')
for n,v,tip in (('CoughGapMin',6.0,'Shortest wait between coughs while following, seconds'),('CoughGapMax',12.0,'Longest wait between coughs while following, seconds')): await var(SU,n,'Float',v,'Tuning|Audio',tip,True)
await var(SU,'CoughT','Float',1.2,'State'); await comp(SU)
await dsl(SP,"""
(event `SetMarkerActive` (params (bActive :type Boolean))
  (`PrimitiveComponent.SetRenderCustomDepth` @(`self.Marker`) :`bValue` bActive))
""",'EventGraph'); RESULT['SP']=await comp(SP)

flames=chr(10).join("""  (`SceneComponent.SetRelativeScale3D` @(`self.Flame%d`) :`NewScale3D` (`KismetMathLibrary.MakeVector` 1.0 (* %s _s) (* %s (* _s (+ 1.0 (* 0.18 (`KismetMathLibrary.PerlinNoise1D` (+ (* _t %s) %s))))))))"""%(i,s,h,1.1+i*.3,i*7.3) for i,(s,h) in enumerate([(.94,.90),(.68,.65),(.76,.71),(.54,.50),(.44,.40),(.38,.31),(.42,.35),(.40,.28),(.34,.44),(.36,.37),(.33,.25),(.35,.33)]))
glow="""  ; The same flicker drives the light, its small wander and the glow in the smoke
  (bind _loc (`Actor.K2_GetActorLocation`))
  (bind _wob (`KismetMathLibrary.MakeVector` (* (`self.LightWander`) (`KismetMathLibrary.PerlinNoise1D` (* _t 3.1))) (* (`self.LightWander`) (`KismetMathLibrary.PerlinNoise1D` (+ 40.0 (* _t 2.7)))) (+ 88.0 (* (* 1.6 (`self.LightWander`)) (`KismetMathLibrary.PerlinNoise1D` (+ 90.0 (* _t 3.7)))))))
  (`SceneComponent.K2_SetRelativeLocation` @(`self.FireLight`) :`NewLocation` _wob)
  (`SceneComponent.SetVisibility` @(`self.Embers`) :`bNewVisibility` (`self.bEnabled`))
  (if (!= (`self.GlowSlot`) "None")
    (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` (`self.GlowSlot`) :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _loc) (.y _loc) (+ (.z _loc) 95.0) (* (`self.SmokeGlowAmount`) _k))))"""
await dsl(FI,"""
(event `self.ReceiveBeginPlay`
  (set `self.Seed` (`KismetMathLibrary.RandomFloatInRange` 0.0 100.0))
  (set `self.NextFlareIn` (`KismetMathLibrary.RandomFloatInRange` (* (`self.FlareIntervalMin`) 0.5) (`self.FlareIntervalMin`)))
  (`PointLightComponent.SetAttenuationRadius` @(`self.FireLight`) :`NewRadius` (`self.LightRadius`))
  (`LightComponentBase.SetCastShadows` @(`self.FireLight`) :`bNewValue` (`self.bCastsShadows`))
  (`AudioComponent.SetSound` @(`self.RumbleAudio`) :`NewSound` (`self.SndRumble`))
  (`AudioComponent.SetSound` @(`self.WarnAudio`) :`NewSound` (`self.SndWarn`))
  ; Random start point, so two fires never play the same samples in step
  (if (> (`self.RumbleVolume`) 0.0)
    (`AudioComponent.FadeIn` @(`self.RumbleAudio`) :`FadeInDuration` 1.2 :`FadeVolumeLevel` (* (`self.RumbleVolume`) (select `bool` (`self.bEnabled`) :`false` 0.25 :`true` 1.0)) :`StartTime` (`KismetMathLibrary.RandomFloatInRange` 0.0 10.0))))
(event `HushAudio`
  (`AudioComponent.FadeOut` @(`self.RumbleAudio`) :`FadeOutDuration` 0.2 :`FadeVolumeLevel` 0.0)
  (`AudioComponent.FadeOut` @(`self.WarnAudio`) :`FadeOutDuration` 0.2 :`FadeVolumeLevel` 0.0))
(event `StandDown`
  ; The run is over: no new warnings or flares over the end screen. A flare already burning finishes by itself
  (set `self.bAutoFlare` false)
  (if (== (`self.FireState`) 1)
    (set `self.FireState` 0)
    (`AudioComponent.FadeOut` @(`self.WarnAudio`) :`FadeOutDuration` 0.4 :`FadeVolumeLevel` 0.0)))
(event `HoldOff`
  ; Another fire is about to have its moment: drop a warning in progress and restart this one's clock, so two never overlap
  (if (< (`self.FireState`) 2)
    (if (== (`self.FireState`) 1) (`AudioComponent.FadeOut` @(`self.WarnAudio`) :`FadeOutDuration` 0.4 :`FadeVolumeLevel` 0.0))
    (set `self.FireState` 0)
    (set `self.StateTime` 0.0)))
(event `WakeUp`
  ; Fresh air through the axe hole: burn up, restart the flare clock so any flare still warns first
  (set `self.bEnabled` true)
  (set `self.StateTime` 0.0)
  (if (> (`self.RumbleVolume`) 0.0) (`AudioComponent.AdjustVolume` @(`self.RumbleAudio`) :`AdjustVolumeDuration` 0.8 :`AdjustVolumeLevel` (`self.RumbleVolume`))))
(event `TriggerFlare` (params (Warn :type Float))
  (set `self.bEnabled` true)
  (set `self.CurWarn` Warn)
  (set `self.FireState` 1)
  (set `self.StateTime` 0.0)
  ; The swell is 2.2 s long: a shorter warning starts part-way in, so it always peaks as the flare lands
  (`AudioComponent.FadeIn` @(`self.WarnAudio`) :`FadeInDuration` 0.08 :`FadeVolumeLevel` 1.0 :`StartTime` (`KismetMathLibrary.FMax` 0.0 (- 2.2 Warn))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.StateTime` (+ (`self.StateTime`) DeltaSeconds))
  ; State machine: idle, warning, flare
  (switch `int` (`self.FireState`)
    (:`0`
      (if (and (`self.bEnabled`) (`self.bAutoFlare`) (> (`self.StateTime`) (`self.NextFlareIn`)) (< (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation`) (`Actor.K2_GetActorLocation` @(`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0))) (`self.ActivationRadius`)))
        (`self.TriggerFlare` (`self.WarnDuration`))))
    (:`1`
      (if (> (`self.StateTime`) (`self.CurWarn`))
        (set `self.FireState` 2) (set `self.StateTime` 0.0) (set `self.bHitThisFlare` false) (set `self.FlareCount` (+ (`self.FlareCount`) 1))
        (`AudioComponent.FadeOut` @(`self.WarnAudio`) :`FadeOutDuration` 0.12 :`FadeVolumeLevel` 0.0)
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`self.SndFlare`) :`Location` (`Actor.K2_GetActorLocation`))))
    (:`2`
      (if (not (`self.bHitThisFlare`)) (`self.CheckFlareHit`))
      (if (> (`self.StateTime`) (`self.FlareDuration`))
        (set `self.FireState` 0) (set `self.StateTime` 0.0)
        (set `self.NextFlareIn` (`KismetMathLibrary.RandomFloatInRange` (`self.FlareIntervalMin`) (`self.FlareIntervalMax`))))))
  (set `self.WarnAmount` (`KismetMathLibrary.FInterpTo` (`self.WarnAmount`) (select `bool` (== (`self.FireState`) 1) :`false` 0.0 :`true` 1.0) DeltaSeconds 2.5))
  (set `self.FlareAmount` (`KismetMathLibrary.FInterpTo` (`self.FlareAmount`) (select `bool` (== (`self.FireState`) 2) :`false` 0.0 :`true` 1.0) DeltaSeconds (select `bool` (== (`self.FireState`) 2) :`false` 2.5 :`true` 9.0)))
  (`self.UpdateFireLook`))
(event `CheckFlareHit`
  ; Survive by crouching under it, being out of range, or having a shut door in between
  (bind _pawn (`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0))
  (bind _eye (`PlayerCameraManager.GetCameraLocation` @(`GameplayStatics.GetPlayerCameraManager` :`PlayerIndex` 0)))
  (bind _src (`KismetMathLibrary.Add_VectorVector` (`Actor.K2_GetActorLocation`) (0 0 120)))
  (if (and (< (`KismetMathLibrary.Vector_Distance` _eye _src) (`self.FlareRadius`)) (> (- (.z _eye) (.z (`Actor.K2_GetActorLocation`))) (`self.SafeHeadHeight`)))
    (bind (_hit _blocked) (`KismetSystemLibrary.LineTraceSingle` :`Start` _src :`End` _eye :`TraceChannel` "TraceTypeQuery1" :`ActorsToIgnore` (`|MakeArray` _pawn) :`bIgnoreSelf` true))
    (if (not _blocked)
      (set `self.bHitThisFlare` true)
      (bind _chr (cast `%s` _pawn))
      (`%s.FlareHit` :`self` _chr :`AirLoss` (`self.FlareAirLoss`)))))
(event `UpdateFireLook`
  (bind _t (+ (`GameplayStatics.GetTimeSeconds`) (`self.Seed`)))
  (bind _s (* (`self.FireScale`) (+ (* (`self.LowFireScale`) (select `bool` (`self.bEnabled`) :`false` 0.5 :`true` 1.0)) (* 0.3 (`self.WarnAmount`)) (* 1.4 (`self.FlareAmount`)))))
%s
  ; Flicker plus warning and flare brightening
  (bind _k (* (select `bool` (`self.bEnabled`) :`false` 0.35 :`true` 1.0) (* (+ 0.88 (* 0.22 (`KismetMathLibrary.PerlinNoise1D` (* _t 2.3))) (* 0.14 (`KismetMathLibrary.PerlinNoise1D` (* _t 7.1)))) (+ 1.0 (* 1.2 (`self.WarnAmount`)) (* (`self.FlareLightScale`) (`self.FlareAmount`))))))
  (`LightComponent.SetIntensity` @(`self.FireLight`) :`NewIntensity` (* (`self.LightIntensity`) _k))
%s
  ; Warning: smoke is drawn to the source. Flare: it is blown back out
  (if (!= (`self.PullSlot`) "None")
    (`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` (`self.PullSlot`) :`ParameterValue` (- (`self.WarnAmount`) (* 0.8 (`self.FlareAmount`))))))
"""%(CHR,CHR,flames,glow),'EventGraph'); RESULT['FI']=await comp(FI)

await dsl(GM,"""
(event `self.ReceiveBeginPlay`
  (bind _all (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s"))
  (set `self.SurvivorsTotal` (`KismetArrayLibrary.Array_Length` _all))
  (if (`GameplayStatics.DoesSaveGameExist` :`SlotName` "FireRescue" :`UserIndex` 0)
    (bind _raw (`GameplayStatics.LoadGameFromSlot` :`SlotName` "FireRescue" :`UserIndex` 0))
    (bind _sg (cast `%s` _raw))
    (set `self.BestTime` (`%s.BestTime` _sg))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (== (`self.RunState`) 0)
    (set `self.RunTime` (+ (`self.RunTime`) DeltaSeconds))
    ; The building works in the heat: now and then a beam creaks somewhere above
    (set `self.BeamT` (- (`self.BeamT`) DeltaSeconds))
    (if (<= (`self.BeamT`) 0.0)
      (set `self.BeamT` (`KismetMathLibrary.RandomFloatInRange` (`self.BeamGapMin`) (`self.BeamGapMax`)))
      (bind (_bm _bi) (`KismetArrayLibrary.Array_Random` :`TargetArray` (`self.SndBeams`)))
      (bind _bp (`Actor.K2_GetActorLocation` @(`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0)))
      (`GameplayStatics.PlaySoundAtLocation` :`Sound` _bm :`Location` (`KismetMathLibrary.MakeVector` (+ (.x _bp) (`KismetMathLibrary.RandomFloatInRange` -500.0 700.0)) (+ (.y _bp) (`KismetMathLibrary.RandomFloatInRange` -300.0 300.0)) 290.0) :`VolumeMultiplier` (`self.BeamVolume`) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.85 1.1)))
   (else (set `self.EndTime` (+ (`self.EndTime`) DeltaSeconds)))))
(event `StartLeading`
  ; Thermal now also shows the cooler way out
  (set `self.bLeading` true)
  (bind _marks (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s"))
  (for _m _marks (`%s.SetMarkerActive` :`self` _m :`bActive` true)))
(event `Win` (params (Saved :type Integer))
  (if (== (`self.RunState`) 0)
    (set `self.RunState` 1)
    (`self.HushBreath` 1.6)
    (bind _wa (`GameplayStatics.SpawnSound2D` :`Sound` (`self.SndWin`)))
    (set `self.EndAudio` _wa)
    (set `self.SurvivorsSaved` Saved)
    (bind _sf1 (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s")) (for _s1 _sf1 (`%s.StandDown` :`self` _s1))
    (if (or (<= (`self.BestTime`) 0.0) (< (`self.RunTime`) (`self.BestTime`)))
      (set `self.bNewBest` true)
      (set `self.BestTime` (`self.RunTime`))
      (bind _new0 (`GameplayStatics.CreateSaveGameObject` :`SaveGameClass` "%s"))
      (bind _new (cast `%s` _new0))
      (set `%s.BestTime` _new (`self.RunTime`))
      (`GameplayStatics.SaveGameToSlot` :`SaveGameObject` _new :`SlotName` "FireRescue" :`UserIndex` 0))))
(event `Fail`
  (if (== (`self.RunState`) 0) (set `self.RunState` 2) (`self.HushBreath` 0.4) (bind _fa (`GameplayStatics.SpawnSound2D` :`Sound` (`self.SndFail`))) (set `self.EndAudio` _fa)
    (bind _sf2 (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s")) (for _s2 _sf2 (`%s.StandDown` :`self` _s2))))
(event `HushBreath` (params (Seconds :type Float))
  (bind _ba (cast `AudioComponent` (`Actor.GetComponentByClass` @(`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0) :`ComponentClass` "/Script/Engine.AudioComponent")))
  (`AudioComponent.FadeOut` :`self` _ba :`FadeOutDuration` Seconds :`FadeVolumeLevel` 0.0))
(event `RestartRun`
  ; Fade everything first: loading a level cuts sounds dead, which clicks. Ignores repeat presses
  (if (not (`self.bRestarting`))
    (set `self.bRestarting` true)
    (`self.HushBreath` 0.2)
    (if (`KismetSystemLibrary.IsValid` (`self.EndAudio`)) (`AudioComponent.FadeOut` @(`self.EndAudio`) :`FadeOutDuration` 0.2 :`FadeVolumeLevel` 0.0))
    (bind _fires (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s"))
    (for _fi _fires (`%s.HushAudio` :`self` _fi))
    (`KismetSystemLibrary.Delay` :`Duration` 0.25)
    (`GameplayStatics.OpenLevel` :`LevelName` (`KismetStringLibrary.Conv_StringToName` (`GameplayStatics.GetCurrentLevelName` :`bRemovePrefixString` true)))))
"""%(SUR+'.BP_FR_Survivor_C',SG,SG,SPM+'.BP_FR_SafePathMarker_C',SPM,FIR+'.BP_FR_Fire_C',FIR,SG+'.BP_FR_SaveGame_C',SG,SG,FIR+'.BP_FR_Fire_C',FIR,FIR+'.BP_FR_Fire_C',FIR),'EventGraph'); RESULT['GM']=await comp(GM)

await dsl(SU,"""
(event `self.ReceiveBeginPlay`
  ; Everything about this person comes from the data asset
  (set `self.RiseT` (select `bool` (`self.bSheltering`) :`false` 1.0 :`true` 0.0))
  (if (`KismetSystemLibrary.IsValid` (`self.Data`))
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`%sData/PDA_FR_SurvivorData.WalkSpeed` (`self.Data`)))))
(event `%s.Interact` (params (Interactor))
  (if (== (`self.SurvivorState`) 0)
    (set `self.SurvivorState` 1)
    (bind _gm (cast `%s` (`GameplayStatics.GetGameMode`)))
    (`%s.StartLeading` :`self` _gm)))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (switch `int` (`self.SurvivorState`)
    (:`0`
      ; Knock until found: once they have looked up at you, they stop
      (set `self.KnockT` (- (`self.KnockT`) DeltaSeconds))
      (if (and (<= (`self.KnockT`) 0.0) (<= (`self.RiseT`) 0.0))
        (set `self.KnockT` (* (`%sData/PDA_FR_SurvivorData.KnockInterval` (`self.Data`)) (`KismetMathLibrary.RandomFloatInRange` 0.8 1.3)))
        (set `self.KnockCount` (+ (`self.KnockCount`) 1))
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` (select `bool` (== (`KismetMathLibrary.Percent_IntInt` (`self.KnockCount`) 3) 1) :`false` (select `bool` (== (`KismetMathLibrary.Percent_IntInt` (`self.KnockCount`) 3) 2) :`false` (`self.SndKnock3`) :`true` (`self.SndKnock2`)) :`true` (`self.SndKnock`)) :`Location` (`Actor.K2_GetActorLocation`) :`VolumeMultiplier` (`%sData/PDA_FR_SurvivorData.KnockVolume` (`self.Data`))))
      ; Look up when someone comes into view, and keep looking (the first part of the getting-up clip)
      (bind _seen (`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0))
      (if (and (< (`self.RiseT`) 0.27) (< (`Actor.GetDistanceTo` :`OtherActor` _seen) (`self.NoticeDistance`)))
        (if (or (> (`self.RiseT`) 0.0) (`Controller.LineOfSightTo` @(`Pawn.GetController`) :`Other` _seen))
          (set `self.RiseT` (`KismetMathLibrary.FMin` 0.27 (+ (`self.RiseT`) (/ DeltaSeconds (`self.RiseSeconds`))))))))
    (:`1`
      ; Get up first
      (if (< (`self.RiseT`) 1.0)
        (set `self.RiseT` (`KismetMathLibrary.FMin` 1.0 (+ (`self.RiseT`) (/ DeltaSeconds (`self.RiseSeconds`))))))
      ; Smoke in the lungs: a cough on getting up, then every so often
      (set `self.CoughT` (- (`self.CoughT`) DeltaSeconds))
      (if (<= (`self.CoughT`) 0.0)
        (set `self.CoughT` (`KismetMathLibrary.RandomFloatInRange` (`self.CoughGapMin`) (`self.CoughGapMax`)))
        (bind (_cgh _cgi) (`KismetArrayLibrary.Array_Random` :`TargetArray` (`self.SndCoughs`)))
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` _cgh :`Location` (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "head")))
      ; Follow on the NavMesh, stop at arm's length
      (set `self.RepathT` (- (`self.RepathT`) DeltaSeconds))
      (if (and (<= (`self.RepathT`) 0.0) (>= (`self.RiseT`) 1.0))
        (set `self.RepathT` 0.35)
        (bind _pawn (`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0))
        (if (> (`Actor.GetDistanceTo` :`OtherActor` _pawn) (`%sData/PDA_FR_SurvivorData.FollowDistance` (`self.Data`)))
          (`AIBlueprintHelperLibrary.SimpleMoveToActor` :`Controller` (`Pawn.GetController`) :`Goal` _pawn)
         (else (`Controller.StopMovement` @(`Pawn.GetController`)))))
      ; Once saved, stand beside the doorway, in the picture when you look back at the building
      (bind _gm2 (cast `%s` (`GameplayStatics.GetGameMode`)))
      (if (== (`%s.RunState` _gm2) 1)
        (set `self.SurvivorState` 2)
        (`AIBlueprintHelperLibrary.SimpleMoveToLocation` :`Controller` (`Pawn.GetController`) :`Goal` (-85 118 0)))))
  ; Tell the thermal camera where the warm joints really are, through any pose
  (bind _j0 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "head"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint0" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j0) (.y _j0) (.z _j0) 1.0))
  (bind _j1 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "neck_01"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint1" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j1) (.y _j1) (.z _j1) 1.0))
  (bind _j2 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "pelvis"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint2" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j2) (.y _j2) (.z _j2) 1.0))
  (bind _j3 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "upperarm_l"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint3" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j3) (.y _j3) (.z _j3) 1.0))
  (bind _j4 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "lowerarm_l"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint4" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j4) (.y _j4) (.z _j4) 1.0))
  (bind _j5 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "hand_l"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint5" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j5) (.y _j5) (.z _j5) 1.0))
  (bind _j6 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "upperarm_r"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint6" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j6) (.y _j6) (.z _j6) 1.0))
  (bind _j7 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "lowerarm_r"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint7" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j7) (.y _j7) (.z _j7) 1.0))
  (bind _j8 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "hand_r"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint8" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j8) (.y _j8) (.z _j8) 1.0))
  (bind _j9 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "calf_l"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint9" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j9) (.y _j9) (.z _j9) 1.0))
  (bind _j10 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "foot_l"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint10" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j10) (.y _j10) (.z _j10) 1.0))
  (bind _j11 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "calf_r"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint11" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j11) (.y _j11) (.z _j11) 1.0))
  (bind _j12 (`SceneComponent.GetSocketLocation` @(`self.Mesh`) :`InSocketName` "foot_r"))
  (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "/Game/FireRescue/Materials/MPC_FR_Global.MPC_FR_Global" :`ParameterName` "Joint12" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x _j12) (.y _j12) (.z _j12) 1.0))
  ; Drive the animation Blueprint
  (bind _spd (`KismetMathLibrary.VSizeXY` (`Actor.GetVelocity`)))
  (bind _an (cast `/Game/FireRescue/Blueprints/ABP_FR_Survivor` (`SkeletalMeshComponent.GetAnimInstance` @(`self.Mesh`))))
  (set `/Game/FireRescue/Blueprints/ABP_FR_Survivor.RiseTime` _an (* 3.0 (`self.RiseT`)))
  (set `/Game/FireRescue/Blueprints/ABP_FR_Survivor.Speed` _an _spd)
  (set `/Game/FireRescue/Blueprints/ABP_FR_Survivor.FollowRate` _an (`KismetMathLibrary.FClamp` (/ _spd (`self.FollowClipSpeed`)) 0.35 2.0)))
"""%(P,IF,GMR,GMR,P,P,P,GMR,GMR),'EventGraph'); RESULT['SU']=await comp(SU)

await var(EZ,'NearCount','Integer',0,'State'); await var(EZ,'TogetherRadius','Float',420.0,'Tuning|Exit',edit=True); await comp(EZ)
await dsl(EZ,"""
(event `self.ReceiveTick` (params (DeltaSeconds))
  ; Saved only when the player and at least one follower are out together
  (bind _pawn (`GameplayStatics.GetPlayerPawn` :`PlayerIndex` 0))
  (if (`PrimitiveComponent.IsOverlappingActor` @(`self.Zone`) :`Other` _pawn)
    (set `self.NearCount` 0)
    (bind _all (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "%s"))
    (for _s _all
      (if (and (== (`%s.SurvivorState` _s) 1) (< (`Actor.GetDistanceTo` :`self` _s :`OtherActor` _pawn) (`self.TogetherRadius`)) (< (.x (`Actor.K2_GetActorLocation` :`self` _s)) -20.0))
        (set `self.NearCount` (+ (`self.NearCount`) 1))))
    (if (> (`self.NearCount`) 0)
      (bind _gm (cast `%s` (`GameplayStatics.GetGameMode`)))
      (`%s.Win` :`self` _gm :`Saved` (`self.NearCount`)))))
"""%(SUR+'.BP_FR_Survivor_C',SUR,GMR,GMR),'EventGraph'); RESULT['EZ']=await comp(EZ)
