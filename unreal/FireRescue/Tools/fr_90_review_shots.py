"""Captures the 8 review views from the running game (PIE, 1920x1080 window), player standing at each review camera."""
import fr_bot, asyncio, time, math, json, base64, os, importlib
importlib.reload(fr_bot)
D=load('Data/DA_FR_ReviewCameras'); names=[str(n) for n in D.get_editor_property('CameraNames')]; trs=D.get_editor_property('CameraTransforms')
b=fr_bot.Bot(CT); RESULT={'log':[],'img':{}}
out=TOOLS+'/../Saved/FR_Review'; os.makedirs(out,exist_ok=True)
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=1280)
    i=d['image']['data']; open(out+'/'+n+'.png','wb').write(base64.b64decode(i)); RESULT['img'][n]=i
async def pose(i,settle=2.6):
    t=trs[i]; r=t.rotation.rotator(); l=t.translation; k=math.radians(r.yaw)
    b.c.set_actor_location(unreal.Vector(l.x-8*math.cos(k),l.y-8*math.sin(k),92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=r.pitch,yaw=r.yaw)); await asyncio.sleep(settle)
try:
    await b.start('PlayMode_InEditorFloating',2.0)
    unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100')
    vs=b.pc.get_viewport_size(); b.note("viewport %s"%(vs,))
    if min(vs)<1000: raise Exception("play window is not 1080p: %s"%(vs,))
    await asyncio.sleep(5.5)
    for i in (0,1,2):
        await pose(i); await shot(names[i]); b.note(names[i])
    await pose(3,1.2); await b.key('T'); await asyncio.sleep(1.0); await shot(names[3]); b.note(names[3]); await b.key('T')
    await pose(4); await shot(names[4]); b.note(names[4])
    await pose(5,1.2)
    # a swing can miss when the PC hitches: count real hits, swing again on a miss, never wait forever
    for k in range(5):
        h=b.door.get_editor_property('Hits'); await b.key('LeftMouseButton',0.05); t0=time.time()
        while b.door.get_editor_property('Hits')==h and time.time()-t0<1.2: await asyncio.sleep(.01)
        ok=b.door.get_editor_property('Hits')>h; b.note('swing %d %s'%(k+1,'hit' if ok else 'MISSED'))
        if b.door.get_editor_property('bBroken'): break
        await asyncio.sleep(max(0,.85-(time.time()-t0)))
    else: raise Exception('door not broken after 5 swings')
    await asyncio.sleep(.12); await shot(names[5]); b.note(names[5]+' door broken')
    await asyncio.sleep(3.0); await pose(6); await shot(names[6]); b.note(names[6]+' living fire state %d'%b.fires['Fire_Living'].get_editor_property('FireState'))
    b.a('Door_Closet').set_editor_property('bOpen',True); await pose(7); await shot(names[7]); b.note(names[7])
except Exception as e: RESULT['err']=repr(e)[:800]
RESULT['log']=b.log
await b.stop()
