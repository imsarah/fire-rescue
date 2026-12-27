"""Fixes run after the level build: register nav bounds at full size, invisible (custom-depth only) safe-path marker material."""
import asyncio
RESULT={}
MEL=unreal.MaterialEditingLibrary
n='M_FR_MarkerGB'; p=ROOT+'/Materials/'+n
m=load(p) if EAL.does_asset_exist(p) else AT.create_asset(n,ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(m)
m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('allow_translucent_custom_depth_writes',True)
z=MEL.create_material_expression(m,unreal.MaterialExpressionConstant,-300,0); z.set_editor_property('r',0.01); m.set_editor_property('opacity_mask_clip_value',0.0)
MEL.connect_material_property(z,'',unreal.MaterialProperty.MP_OPACITY)
MEL.recompile_material(m); save(m)
SP=load('Blueprints/BP_FR_SafePathMarker'); c=components(SP)['Marker'][1]; c.set_editor_property('override_materials',[m]); c.set_editor_property('render_in_main_pass',True); await comp(SP)
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
v=[a for a in E.get_all_level_actors() if isinstance(a,unreal.NavMeshBoundsVolume)][0]
E.set_actor_transform(v,unreal.Transform(unreal.Vector(750,55,100),unreal.Rotator(),unreal.Vector(16,5.6,2.6)))
await asyncio.sleep(1)
nm=[a for a in E.get_all_level_actors() if isinstance(a,unreal.RecastNavMesh)][0]
RESULT['params']=[str(nm.get_editor_property('agent_radius'))]
rp=nm.get_editor_property('nav_mesh_resolution_params')
for i in range(len(rp)):
    q=rp[i]; q.set_editor_property('cell_size',6.0); q.set_editor_property('cell_height',5.0); rp[i]=q
nm.set_editor_property('nav_mesh_resolution_params',rp)
unreal.SystemLibrary.execute_console_command(w,'RebuildNavigation')
await asyncio.sleep(6)
RESULT['bounds']=await CT('NavMeshToolset.NavMeshToolset.ListNavBoundsVolumes',world=w)
path=unreal.NavigationSystemV1.find_path_to_location_synchronously(w,unreal.Vector(2150,0,10),unreal.Vector(-420,0,10))
RESULT['path']=[path.is_valid(),path.is_partial(),round(path.get_path_length()),[(round(q.x),round(q.y)) for q in path.path_points]]
RESULT['save']=LES.save_current_level()
