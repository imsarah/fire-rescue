"""Logic: hinged door (shut it to block flare-ups). The breakable door is in fr_73."""
RESULT={}
IF='/Game/FireRescue/Core/BPI_FR_Interactable'
DO=load('Blueprints/BP_FR_Door')
await dsl(DO,"""
(event `self.ReceiveBeginPlay`
  (if (`self.bOpen`) (set `self.Angle` (`self.OpenAngle`))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  ; Swing towards the open or shut angle
  (set `self.Angle` (`KismetMathLibrary.FInterpTo` :`Current` (`self.Angle`) :`Target` (select `bool` (`self.bOpen`) :`false` 0.0 :`true` (`self.OpenAngle`)) :`DeltaTime` DeltaSeconds :`InterpSpeed` (`self.SwingSpeed`)))
  (`SceneComponent.K2_SetRelativeRotation` @(`self.Hinge`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Yaw` (`self.Angle`))))
(event `%s.Interact` (params (Interactor))
  (set `self.bOpen` (not (`self.bOpen`)))
  (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`self.SndCreak`) :`Location` (`Actor.K2_GetActorLocation`)))
"""%IF,'EventGraph')
RESULT['DO']=await comp(DO)
