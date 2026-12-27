"""Stage 5: real axe, gloves and sleeves on the firefighter, real interior door on BP_FR_Door. Swap the axe with AxeMesh's static mesh."""
RESULT={}; V=unreal.Vector; R=lambda p=0,y=0,r=0:unreal.Rotator(roll=r,pitch=p,yaw=y); SM=unreal.StaticMeshComponent; S_=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
CH=load('Core/BP_FR_Character'); c=components(CH); old=[c[n][0] for n in ('AxeHandle','AxeHead','AxePick','RightGlove','LeftGlove','RightSleeve','LeftSleeve') if n in c]
if old: S_.delete_subobjects(S_.k2_gather_subobject_data_for_blueprint(CH)[0],old,CH); await comp(CH)
def put(n,m,mi,loc,rot,sc):
    k=component(CH,SM,n,'HandsRoot'); k.set_editor_property('static_mesh',load(m)); k.set_editor_property('override_materials',[load(mi)]); k.set_editor_property('relative_location',V(*loc)); k.set_editor_property('relative_rotation',rot); k.set_editor_property('relative_scale3d',V(*sc)); k.set_collision_profile_name('NoCollision'); k.set_editor_property('cast_shadow',False); k.set_editor_property('can_ever_affect_navigation',False); k.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
put('AxeMesh','Props/Axe/SM_FR_Axe','Props/Axe/MI_FR_Axe',(0,0,2),R(),(1.08,1.08,1.08))
put('GloveRight','Props/Glove/SM_FR_Glove','Props/Glove/MI_FR_Glove',(0,0,12),R(0,8,0),(1.27,1.27,1.27))
put('GloveLeft','Props/Glove/SM_FR_Glove','Props/Glove/MI_FR_Glove',(0,0,-28),R(6,-14,0),(1.27,-1.27,1.27))
LCH=unreal.LightingChannels
for n in ('AxeMesh','GloveRight','GloveLeft'): k=components(CH)[n][1]; h=LCH(); h.set_editor_property('channel0',True); h.set_editor_property('channel1',True); k.set_editor_property('lighting_channels',h)
# spill from the helmet lamp on our own hands: lights only the hands and axe (channel 1)
f=component(CH,unreal.PointLightComponent,'HandsFill','Camera',relative_location=V(14,4,24),attenuation_radius=150.0,source_radius=6.0,light_color=unreal.Color(r=255,g=226,b=190),cast_shadows=False); f.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); f.set_editor_property('intensity',.5); f.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE); h=LCH(); h.set_editor_property('channel0',False); h.set_editor_property('channel1',True); f.set_editor_property('lighting_channels',h); f.set_editor_property('specular_scale',.25)
do=unreal.get_default_object(cls('Core/BP_FR_Character')); do.set_editor_property('HelmetLampScatter',.018)
RESULT['CH']=await comp(CH)
DO=load('Blueprints/BP_FR_Door'); c=components(DO)
k=c['DoorMesh'][1]; k.set_editor_property('static_mesh',load('Props/Intdoor/SM_FR_IntDoor')); k.set_editor_property('override_materials',[]); k.set_editor_property('relative_location',V(0,1,.6)); k.set_editor_property('relative_scale3d',V(1,1,1)); k.set_collision_profile_name('BlockAll')
if 'Knob' in c: S_.delete_subobjects(S_.k2_gather_subobject_data_for_blueprint(DO)[0],[c['Knob'][0]],DO)
RESULT['DO']=await comp(DO)
