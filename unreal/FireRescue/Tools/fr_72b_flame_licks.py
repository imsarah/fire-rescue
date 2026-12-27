"""Small flames at different depths among the fuel, all rooted on the floor: raised ones float as cut-off triangles (Flame4-Flame11 on BP_FR_Fire). Run after fr_72, before fr_41 (which animates their size)."""
RESULT={}; FI=load('Blueprints/BP_FR_Fire'); CARD=load('FX/SM_FR_FlameCard')
# x, y, height above the floor (cm), flipbook, phase: behind, inside and in front of the timbers
for i,(x,y,z,m,ph) in enumerate([(22,18,-2,'A',.13),(-25,14,-3,'B',.49),(20,-20,-2,'B',.72),(-18,-22,-3,'A',.29),(4,24,-1,'B',.91),(-4,-24,-2,'A',.55),(26,0,-3,'A',.79),(-26,-6,-2,'B',.07)]):
    c=component(FI,unreal.StaticMeshComponent,'Flame%d'%(i+4)); c.set_editor_property('static_mesh',CARD); c.set_editor_property('override_materials',[load('FX/MI_FR_Flame'+m)]); c.set_editor_property('relative_location',unreal.Vector(x,y,z)); c.set_collision_profile_name('NoCollision')
    c.set_editor_property('cast_shadow',False); c.set_editor_property('can_ever_affect_navigation',False); c.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE); c.set_editor_property('render_custom_depth',True); c.set_editor_property('custom_depth_stencil_value',2)
    c.set_default_custom_primitive_data_float(0,ph); c.set_editor_property('bounds_scale',2.0)
RESULT['FI']=await comp(FI)
