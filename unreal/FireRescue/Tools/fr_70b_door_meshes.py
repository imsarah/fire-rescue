"""Import only the door meshes (no textures, no FX) from Saved/FR_Work (made by Tools/blender)."""
import os,asyncio
W=TOOLS+'/../Saved/FR_Work/'; RESULT={}
def imp(files,dest,mesh):
    ts=[]
    for f in files:
        t=unreal.AssetImportTask(); t.filename=os.path.abspath(f); t.destination_path=ROOT+dest; t.automated=True; t.replace_existing=True; t.save=False
        if mesh:
            o=unreal.FbxImportUI(); o.import_mesh=True; o.import_materials=False; o.import_textures=False; o.import_as_skeletal=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type=False
            d=o.static_mesh_import_data; d.set_editor_property('combine_meshes',True); d.set_editor_property('auto_generate_collision',False); d.set_editor_property('vertex_color_import_option',unreal.VertexColorImportOption.REPLACE); t.options=o
        ts.append(t)
    AT.import_asset_tasks(ts); return [p for t in ts for p in t.imported_object_paths]
door=W+'door/'
RESULT['m']=len(imp([door+f for f in sorted(os.listdir(door)) if f.endswith('.fbx')],'/Props/Door',True))
SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for p in EAL.list_assets(ROOT+'/Props/Door'):
    a=load(p.split('.')[0])
    if isinstance(a,unreal.StaticMesh):
        b=a.get_bounds().box_extent; n=a.get_name()
        if 'Piece' in n: SMS.remove_collisions(a); SMS.add_simple_collisions(a,unreal.ScriptCollisionShapeType.NDOP10_Z if hasattr(unreal.ScriptCollisionShapeType,'NDOP10_Z') else unreal.ScriptCollisionShapeType.BOX)
        RESULT[n]=[round(2*b.x,1),round(2*b.y,1),round(2*b.z,1),a.get_num_triangles(0),[str(s.material_slot_name) for s in a.static_materials]]; save(a)
