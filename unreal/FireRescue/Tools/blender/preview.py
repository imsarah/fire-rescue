"""3-angle preview. blender -b <file.blend> --python preview.py -- <out.png> <view 0-3>"""
import bpy,sys,math
from mathutils import Vector
out,v=sys.argv[sys.argv.index('--')+1:][:2]; v=int(v); S=bpy.context.scene
for o in S.objects: o.hide_render=True
D=bpy.data.objects
for n in(['SM_FR_Door'] if v<3 else [o.name for o in D if 'Piece' in o.name]+['SM_FR_DoorGash']): D[n].hide_render=False
if v==3:
    import random; random.seed(1); D['SM_FR_DoorGash'].location=(-.0225,.0,1.2)
    for o in D:
        if 'Piece' in o.name: o.location=(random.uniform(-.02,.05),random.uniform(-.012,.012),random.uniform(-.02,.02)); o.rotation_euler=(random.uniform(-.03,.03),random.uniform(-.03,.03),0)
def light(l,e,s,c): d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=s; d.color=c; o=D.new('l',d); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector((0,0,1.1))-Vector(l)).to_track_quat('-Z','Y').to_euler()
light((-1.6,-1.7,2.0),38,.4,(1,.86,.7)); light((-2.2,1.8,1.0),9,1,(.7,.8,1))
loc,tgt,ln=[((-2.6,-.25,1.35),(0,0,1.07),40),((-.95,-.75,1.25),(0,-.32,1.02),40),((-.9,.5,1.75),(0,0,1.78),35),((-1.5,-.55,1.35),(0,0,1.2),30)][v]
c=D.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); c.location=loc; c.data.lens=ln; c.data.clip_start=.01; c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=c
w=bpy.data.worlds.new('w'); S.world=w; S.render.engine='CYCLES'; S.cycles.samples=40; S.cycles.use_denoising=True; S.cycles.device='CPU'
S.render.resolution_x,S.render.resolution_y=(520,960) if v in(0,3) else (760,760); S.view_settings.view_transform='AgX'; S.view_settings.exposure=.6; S.render.filepath=out; bpy.ops.render.render(write_still=True)
