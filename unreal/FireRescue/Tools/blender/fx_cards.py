"""Effect cards: SM_FR_FlameCard (1x2 m, origin bottom centre) and SM_FR_Embers (140 quads, random vertex colours).
blender -b --factory-startup --python fx_cards.py -- <outdir>"""
import bpy,sys,random
out=sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
def mk(n,V,F,UV,C):
    m=bpy.data.meshes.new(n); m.from_pydata(V,[],F); l=m.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[c for q in UV for c in q]); a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',[c for q in C for c in q])
    m.materials.append(bpy.data.materials.new('M_'+n)); o=bpy.data.objects.new(n,m); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=out+'/'+n+'.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False)
q=[(0,0),(1,0),(1,1),(0,1)]
mk('SM_FR_FlameCard',[(0,.5-u,2*v) for u,v in q],[(0,3,2,1)],[q[i] for i in(0,3,2,1)],[(1,1,1,1)]*4)
V=[];F=[];U=[];C=[]
for i in range(140):
    b=len(V); p=[random.uniform(-.4,.4),random.uniform(-.4,.4),random.uniform(0,2)]; c=(random.random(),random.random(),random.random(),1)
    V+=[(p[0],p[1]+u*.02,p[2]+v*.02) for u,v in q]; F.append((b,b+3,b+2,b+1)); U+=[q[k] for k in(0,3,2,1)]; C+=[c]*4
mk('SM_FR_Embers',V,F,U,C); print('DONE')
