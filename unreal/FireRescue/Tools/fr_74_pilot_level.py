"""Stage 4: per-actor settings and exposure for the lit hallway section. Run after fr_60/61."""
RESULT={}
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); A={a.get_actor_label():a for a in E.get_all_level_actors()}
for n,p in {'Fire_Branch':dict(GlowSlot='FireA',PullSlot='PullA',FireScale=1.15,LightIntensity=5200.0,LightRadius=1100.0),'Fire_BranchBack_Fake':dict(FireScale=.8,LightIntensity=700.0),'Fire_Living':dict(GlowSlot='FireB',PullSlot='PullB',FireScale=1.2,LightIntensity=5200.0,LightRadius=1100.0)}.items():
    for k,v in p.items(): A[n].set_editor_property(k,v)
pv=A['PP_FireRescue']; s=pv.get_editor_property('settings')
def pp(n,v): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
for k,v in dict(auto_exposure_min_brightness=-1.0,auto_exposure_max_brightness=3.5,auto_exposure_bias=-.8,bloom_intensity=.55,film_grain_intensity=.35,scene_fringe_intensity=.25,lens_flare_intensity=.0,white_temp=5600.0).items(): pp(k,v)
pv.set_editor_property('settings',s)
RESULT['save']=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
