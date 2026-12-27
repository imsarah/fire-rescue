"""Stage 6: colour grade in one place. Run last (after 71, 72, 74, 80): fire light nearer to its real colour as a camera sees it, white balance that keeps soot and paint neutral, cool air away from the fire. Saves the map."""
import builtins
G_=dict(fire=(255,175,104),glow=(1.0,.46,.185),white=5200.0,sat=1.0,cool=(.98,.995,1.02)); G_.update(getattr(builtins,'FR_GRADE',{}) or {}); RESULT={'grade':str(G_)}
FI=load('Blueprints/BP_FR_Fire'); L=components(FI)['FireLight'][1]; L.set_editor_property('light_color',unreal.Color(r=G_['fire'][0],g=G_['fire'][1],b=G_['fire'][2])); RESULT['FI']=await comp(FI); save(FI)
m=load('Materials/MPC_FR_Global'); vp=m.get_editor_property('vector_parameters')
for i in range(len(vp)):
    q=vp[i]
    if str(q.get_editor_property('parameter_name'))=='GlowColor': q.set_editor_property('default_value',unreal.LinearColor(*G_['glow'],1)); vp[i]=q; RESULT['glow']=True
m.set_editor_property('vector_parameters',vp); save(m)
A={a.get_actor_label():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
pv=A['PP_FireRescue']; s=pv.get_editor_property('settings')
def pp(n,v): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
pp('white_temp',G_['white']); pp('color_saturation',unreal.Vector4(1,1,1,G_['sat'])); pp('color_gain_shadows',unreal.Vector4(*G_['cool'],1.0))
pv.set_editor_property('settings',s); RESULT['save']=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
RESULT['lights']=[(n,str(a.get_editor_property('FireLight').get_editor_property('light_color'))) for n,a in A.items() if n.startswith('Fire_')][:6]
