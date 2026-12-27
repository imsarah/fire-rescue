"""Stage 4: import our Blender-made meshes and textures from Saved/FR_Work (made by Tools/blender)."""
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
door=W+'door/'; fx=W+'fx/'
RESULT['m']=imp([door+f for f in sorted(os.listdir(door)) if f.endswith('.fbx')],'/Props/Door',True)+imp([fx+f for f in os.listdir(fx) if f.endswith('.fbx')],'/FX',True)
RESULT['t']=imp([door+f for f in sorted(os.listdir(door)) if f.startswith('T_') and f.endswith('.png')],'/Props/Door',False)+imp([fx+f for f in ('T_FR_NoiseVol.png','T_FR_Detail.png','T_FR_Grime.png','T_FR_FlameA.png','T_FR_FlameB.png') if os.path.exists(fx+f)],'/FX',False)
TC=unreal.TextureCompressionSettings
for p in EAL.list_assets(ROOT+'/Props/Door')+EAL.list_assets(ROOT+'/FX'):
    a=load(p.split('.')[0]); n=a.get_name()
    if isinstance(a,unreal.Texture2D):
        a.set_editor_property('srgb',n.endswith('_BC')); a.set_editor_property('compression_settings',TC.TC_NORMALMAP if n.endswith('_N') else TC.TC_DEFAULT if n.endswith('_BC') else TC.TC_VECTOR_DISPLACEMENTMAP if n=='T_FR_NoiseVol' else TC.TC_MASKS if n.endswith('_ORM') else TC.TC_BC7)
        if 'Flame' in n: a.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_SHARPEN0)
        if n=='T_FR_NoiseVol': a.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        save(a)
vp=ROOT+'/FX/VT_FR_Noise'
v=load(vp) if EAL.does_asset_exist(vp) else AT.create_asset('VT_FR_Noise',ROOT+'/FX',unreal.VolumeTexture,unreal.VolumeTextureFactory())
v.set_editor_property('source2d_tile_size_x',128); v.set_editor_property('source2d_tile_size_y',128); v.set_editor_property('source2d_texture',load('FX/T_FR_NoiseVol')); [v.set_editor_property('source2d_tile_size_'+q,128) for q in 'xy']; v.set_editor_property('srgb',False); v.set_editor_property('compression_settings',TC.TC_VECTOR_DISPLACEMENTMAP); save(v)
RESULT['vol']=[str(q) for q in (v.get_editor_property('source2d_tile_size_x'),)]
SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for p in EAL.list_assets(ROOT+'/Props/Door'):
    a=load(p.split('.')[0])
    if isinstance(a,unreal.StaticMesh):
        b=a.get_bounds().box_extent; n=a.get_name()
        if 'Piece' in n: SMS.remove_collisions(a); SMS.add_simple_collisions(a,unreal.ScriptCollisionShapeType.NDOP10_Z if hasattr(unreal.ScriptCollisionShapeType,'NDOP10_Z') else unreal.ScriptCollisionShapeType.BOX)
        RESULT[n]=[round(2*b.x,1),round(2*b.y,1),round(2*b.z,1),a.get_num_triangles(0),[str(s.material_slot_name) for s in a.static_materials]]; save(a)
