"""Door pieces pulled apart as after the last hit. blender -b SM_FR_Door.blend --python preview_break.py -- <out.png>"""
import bpy,sys,random
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]; S=bpy.context.scene; D=bpy.data.objects; random.seed(4)
for o in S.objects: o.hide_render='Piece' not in o.name
for o in list(D):
    if 'Piece' in o.name: c=sum((Vector(v) for v in o.bound_box),Vector())/8; o.location=(random.uniform(0,.25),c.y*.42,(c.z-1.07)*.22); o.rotation_euler=(random.uniform(-.09,.09),random.uniform(-.1,.1),random.uniform(-.3,.3))
def light(l,e,s,c): d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=s; d.color=c; o=D.new('l',d); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector((0,0,1.1))-Vector(l)).to_track_quat('-Z','Y').to_euler()
light((-2.2,-1.5,2.0),70,.4,(1,.92,.82)); light((1.8,.9,1.0),60,.6,(1,.62,.3))
c=D.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); c.location=(-2.6,0,1.4); c.data.lens=36; c.rotation_euler=(Vector((0,0,1.07))-c.location).to_track_quat('-Z','Y').to_euler(); S.camera=c
w=bpy.data.worlds.new('w'); S.world=w; S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=True; S.cycles.device='CPU'; S.render.resolution_x,S.render.resolution_y=900,1100; S.view_settings.view_transform='AgX'; S.view_settings.exposure=.6; S.render.filepath=out; bpy.ops.render.render(write_still=True); print('PREVIEW DONE')
